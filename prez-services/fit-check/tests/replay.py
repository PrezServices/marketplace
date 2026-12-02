#!/usr/bin/env python3
"""Live replay of the fit-check skill against the fixtures. Not part of the unit tests.

For each fixture it starts a fresh isolated `claude -p --plugin-dir <plugin>` session,
sends `/fit-check`, and then answers turn by turn through a second `claude -p` call (a
simulated person, sonnet or haiku) that sees only the fixture persona and the assistant's
last message. Every run uses a new temp working folder and a temp results folder, with no
MCP servers, no web tools, no network for shell commands, and none of the user's settings
(see harness.py). It records the tool calls, asserts the Recommendation matches the
fixture and that the outputs follow the template, and writes the transcript, the result
and the prep sheet back into the fixture.

Usage:
  python3 tests/replay.py                      # all six fixtures
  python3 tests/replay.py es-sprint en-sprint  # some of them
  python3 tests/replay.py --no-write es-sprint # do not touch the fixture file
Options: --model sonnet --sim-model haiku --max-turns 25 --plugin-dir <path>
"""

import argparse
import datetime
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fitcheck_lib as lib  # noqa: E402
import harness as h  # noqa: E402

ALL = ["%s-%s" % (lang, outcome) for lang in lib.LANGS for outcome in lib.OUTCOMES]


def blockquote(text):
    return "\n".join(("> " + line) if line.strip() else ">" for line in text.strip().split("\n"))


def recorded_block(name, fx, turns, files, args, mapping):
    result = h.scrub(files.get("fit-check.md", ""), mapping).strip()
    prep = h.scrub(files.get("prep-diagnostico.md", ""), mapping).strip()
    calls = []
    for t in turns:
        for call in t["calls"]:
            calls.append("- turn %d: %s" % (t["index"], h.call_summary(call, mapping)))
    parts = [
        lib.REC_MARK_START,
        "### Run",
        "run: %s, model: %s, simulated person: %s, turns: %d, tool calls: %d"
        % (datetime.date.today().isoformat(), args.model, args.sim_model, len(turns), len(calls)),
        "",
        "### Result",
        "```markdown",
        result,
        "```",
        "",
        "### Prep sheet",
        "```markdown",
        prep,
        "```",
        "",
        "### Tool calls",
        "\n".join(calls) if calls else "none",
        "",
        "### Transcript",
    ]
    for t in turns:
        if t["person"] is not None:
            parts += ["**Person:**", blockquote(h.scrub(t["person"], mapping)), ""]
        parts += ["**Fit Check:**", blockquote(h.scrub(t["text"] or "(no text)", mapping)), ""]
    parts.append(lib.REC_MARK_END)
    return "\n".join(parts) + "\n"


def run_fixture(name, args):
    lang, outcome = name.split("-", 1)
    fx = lib.parse_fixture(lib.fixture_path(lang, outcome))
    share = fx["meta"]["share"] or "none"
    share_expected = share != "none"
    run_dir = h.new_run_dir("replay-" + name)
    cwd = os.path.join(run_dir, "cwd")
    results = os.path.join(run_dir, "results")
    os.makedirs(cwd)
    settings = h.build_settings(results)
    notes = ("When you are asked where to save the results, do not accept the proposed folder: say you prefer "
             "this other folder and give its path exactly: %s" % results)
    turns, person, session, cost = [], None, None, 0.0
    prompt = "/fit-check"
    complete = False
    folder_named = False
    for i in range(args.max_turns):
        turn = h.run_turn(prompt, cwd=cwd, settings=settings, model=args.model, plugin_dir=args.plugin_dir,
                          session_id=session, log_path=os.path.join(run_dir, "turn-%02d.jsonl" % i))
        turn["index"], turn["person"] = i, person
        turns.append(turn)
        # total_cost_usd is cumulative for a resumed session, so keep the latest value.
        cost = max(cost, float((turn["result"] or {}).get("total_cost_usd") or 0.0))
        if turn["returncode"] != 0 or not turn["session_id"]:
            return (name, ["turn %d failed: exit %s %s" % (i, turn["returncode"], turn["stderr"][:300])], run_dir,
                    cost, sum(len(t["noops"]) for t in turns))
        session = turn["session_id"]
        files = h.read_results(results)
        if "fit-check.md" in files and h.CLOSING_RE.search(turn["text"]) and (
                not share_expected or "email-to-prez.eml" in files):
            complete = True
            break
        if i == args.max_turns - 1:
            break
        # The folder note applies only while the assistant is asking about the folder and until the person has
        # named it; left on for every turn it makes the simulated person keep talking about the folder and
        # answer nothing else.
        ask_folder = not folder_named and "prez-fit-check" in (turn["text"] or "")
        person = h.simulate_person(fx["persona"], turn["text"] or "(no message)", model=args.sim_model, cwd=cwd,
                                   extra_notes=notes if ask_folder else "")
        if ask_folder and results in person:
            folder_named = True
        prompt = person
    files = h.read_results(results)
    problems = []
    if not complete:
        problems.append("the conversation did not reach its close in %d turns" % len(turns))
    first = turns[0]["text"]
    for needle, label in (("10", "about 10 minutes"), ("Español", "language choice"), ("English", "language choice")):
        if needle not in first:
            problems.append("opening lacks %s (%r)" % (label, needle))
    if "read-only" not in first and "solo lectura" not in first:
        problems.append("opening does not say it is read-only")
    problems += h.check_init_isolation(turns)
    problems += h.check_conversation_only(turns, results, share_expected)
    problems += h.check_no_offer_to_send(turns)
    problems += h.check_no_question_ids(turns)
    problems += h.check_result_files(files, lang, outcome)
    problems += h.check_outputs_clean(files, [t["text"] for t in turns])
    problems += h.check_share_order(turns, share_expected)
    problems += h.check_share_offered(turns)
    if share_expected:
        problems += h.check_share_files(files, lang, share)
        problems += h.check_mailto(turns, lang)
    mapping = {results: "<results>", cwd: "<tmp>", run_dir: "<tmp>", os.path.dirname(results): "<tmp>"}
    mapping.update({"/private" + k if not k.startswith("/private") else k[len("/private"):]: v
                    for k, v in list(mapping.items())})
    if not problems and args.write:
        block = recorded_block(name, fx, turns, files, args, mapping)
        head = fx["text"].split(lib.REC_MARK_START)[0].rstrip() + "\n\n"
        with open(fx["path"], "w", encoding="utf-8") as fh:
            fh.write(head + block)
    else:
        with open(os.path.join(run_dir, "recorded-candidate.md"), "w", encoding="utf-8") as fh:
            fh.write(recorded_block(name, fx, turns, files, args, mapping))
    return name, problems, run_dir, cost, sum(len(t["noops"]) for t in turns)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("fixtures", nargs="*", help="fixture names, for example es-sprint (default: all six)")
    parser.add_argument("--model", default="sonnet")
    parser.add_argument("--sim-model", default="haiku")
    parser.add_argument("--max-turns", type=int, default=25)
    parser.add_argument("--plugin-dir", default=lib.PLUGIN_DIR)
    parser.add_argument("--no-write", dest="write", action="store_false")
    args = parser.parse_args(argv)
    names = args.fixtures or ALL
    for n in names:
        if n not in ALL:
            parser.error("unknown fixture %r; choose from %s" % (n, ", ".join(ALL)))
    failed = 0
    for n in names:
        started = time.time()
        name, problems, run_dir, cost, noops = run_fixture(n, args)
        status = "PASS" if not problems else "FAIL"
        print("%s %s (%.0fs, about $%.2f, logs %s)" % (status, name, time.time() - started, cost, run_dir))
        if noops:
            print("  note: %d no-op call(s) ignored (the literal command `true`, or the disabled Yield tool); "
                  "they read, write and reach nothing" % noops)
        for p in problems:
            print("  - " + p)
        failed += bool(problems)
    print("replay: %s" % ("PASS" if not failed else "FAIL (%d of %d)" % (failed, len(names))))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
