#!/usr/bin/env python3
"""Tests for scripts/shape-check: drives the real script as a subprocess. One row per finding of the script's
table, per reason it cannot read a plan or an argument, and per build command. Add a row with every change to the
script.

Run: python3 scripts/test_shape_check.py
"""
import json, os, subprocess, sys, tempfile
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
SHAPE_CHECK = os.path.join(HERE, "shape-check")

Result = namedtuple("Result", "code out err")

# stdin: the plan, as an object, text or bytes. None keeps stdin open and unwritten, so a run that reads it times out.
# found: the finding lines. err: the start of the reason on stderr, which means exit 2. files: path -> text, written
# to a temporary folder that "{dir}" names in args, found and err.
Row = namedtuple("Row", "name stdin found err args files", defaults=(None, (), None, (), None))

C1 = {"id": "C1", "measure": "median seconds to sync", "guardrail": "none needed"}


def ticket(key, **fields):
    return {"key": key, "kind": "feature", "criterion": "C1", "stub": False, "ready": False, "blockedBy": [], **fields}


def plan(*tickets, criteria=(C1,)):
    return {"criteria": list(criteria), "tickets": list(tickets)}


def waits(*entries):
    return ticket("B", blockedBy=list(entries))


def unreadable(name, stdin, reason):
    return Row(name, stdin, err=reason)


def bad_argument(name, args, reason, files=None):
    return Row(name, args=args, err=reason, files=files)


def playbooks(name, files, *found):
    return Row(name, args=("--playbooks", "{dir}"), files=files, found=found)


def without(field):
    return {key: value for key, value in C1.items() if key != field}


CASES = [
    Row("a clean plan has no findings",
        plan(ticket("A", kind="contracts", ready=True, title="Store"),
             ticket("B", stub=True, blockedBy=[{"key": "A", "artifact": "the Store port"}]),
             ticket("S", kind="setup", criterion=None),
             ticket("D", kind="docs", criterion=None))),
    Row("an empty ticket list is clean", plan()),
    Row("a ticket needs only its key when there are no criteria", {"tickets": [{"key": "A"}]}),
    # no criterion
    Row("no criterion for a ticket that names none",
        plan({"key": "A", "kind": "feature"}), found=["no criterion: A"]),
    Row("no criterion for an id the plan does not have",
        plan(ticket("A", criterion="C9")), found=["no criterion: A"]),
    Row("no criterion for every kind but setup and docs",
        plan(*[ticket(key, kind=kind, criterion=None) for key, kind in zip(
            "ABCDEFGH", ["setup", "scaffold", "contracts", "core", "spike", "feature", "integration", "docs"])]),
        found=[f"no criterion: {key}" for key in "BCDEFG"]),
    Row("findings of one kind come in natural key order",
        plan(ticket("PRE-10", criterion=None), ticket("PRE-9", criterion=None)),
        found=["no criterion: PRE-9", "no criterion: PRE-10"]),
    Row("an empty criteria list does not skip the check",
        plan(ticket("A"), criteria=()), found=["no criterion: A"]),
    Row("a plan with no criteria key skips the three criterion findings",
        {"tickets": [ticket("A", criterion=None), ticket("B", criterion="C9", stub=True, ready=True)]},
        found=["ready stub: B"]),
    # no measure, no guardrail
    Row("no measure when it is missing", plan(ticket("A"), criteria=[without("measure")]), found=["no measure: C1"]),
    Row("no measure when it is blank",
        plan(ticket("A"), criteria=[{**C1, "measure": " \t "}]), found=["no measure: C1"]),
    Row("no guardrail when it is missing",
        plan(ticket("A"), criteria=[without("guardrail")]), found=["no guardrail: C1"]),
    Row("no guardrail when it is blank",
        plan(ticket("A"), criteria=[{**C1, "guardrail": ""}]), found=["no guardrail: C1"]),
    Row("every no measure comes before every no guardrail, each in natural id order",
        plan(criteria=[{"id": "C10"}, {"id": "C2"}]),
        found=["no measure: C2", "no measure: C10", "no guardrail: C2", "no guardrail: C10"]),
    # ready stub
    Row("ready stub when both are true", plan(ticket("A", stub=True, ready=True)), found=["ready stub: A"]),
    Row("no ready stub for a stub with no cue or a full ticket with it",
        plan(ticket("A", stub=True), ticket("B", ready=True))),
    # no artifact
    Row("no artifact when the entry has none",
        plan(ticket("A"), waits({"key": "A"})), found=["no artifact: B waits on A"]),
    Row("no artifact when it is blank",
        plan(ticket("A"), waits({"key": "A", "artifact": "  "})), found=["no artifact: B waits on A"]),
    Row("no artifact when it is null",
        plan(ticket("A"), waits({"key": "A", "artifact": None})), found=["no artifact: B waits on A"]),
    Row("a pair listed twice, once without an artifact, is one finding",
        plan(ticket("A"), waits({"key": "A", "artifact": "x"}, {"key": "A"}, {"key": "A"})),
        found=["no artifact: B waits on A"]),
    Row("no artifact is ordered by ticket then blocker",
        plan(ticket("C", blockedBy=[{"key": "B"}, {"key": "A"}]), waits({"key": "A"})),
        found=["no artifact: B waits on A", "no artifact: C waits on A", "no artifact: C waits on B"]),
    Row("kinds of finding come in the order of the table",
        plan(waits({"key": "A"}), ticket("A", criterion=None, stub=True, ready=True),
             criteria=[{"id": "C1"}]),
        found=["no criterion: A", "no measure: C1", "no guardrail: C1", "ready stub: A",
               "no artifact: B waits on A"]),
    # unreadable
    unreadable("an empty stdin", "", "not JSON"),
    unreadable("text that is not JSON", "{oops", "not JSON"),
    unreadable("bytes that are not UTF-8", b'{"tickets": "\xff"}', "not JSON"),
    unreadable("JSON nested too deep", "[" * 100_000, "not JSON"),
    unreadable("a plan that is a list", [], "the plan is not an object"),
    unreadable("a plan with no tickets", {"criteria": []}, "the plan has no tickets list"),
    unreadable("tickets that is not a list", {"tickets": {}}, "tickets is not a list"),
    unreadable("a ticket that is not an object", {"tickets": ["A"]}, "tickets[0] is not an object with a string key"),
    unreadable("a ticket with no string key",
               {"tickets": [{"key": "A"}, {"key": 2}]}, "tickets[1] is not an object with a string key"),
    unreadable("criteria that is not a list", {"criteria": {}, "tickets": []}, "criteria is not a list"),
    unreadable("criteria that is null", {"criteria": None, "tickets": []}, "criteria is not a list"),
    unreadable("a criterion with no string id",
               {"criteria": [{"measure": "m"}], "tickets": []}, "criteria[0] is not an object with a string id"),
    unreadable("blockedBy that is not a list",
               plan(ticket("A", blockedBy="B")), "ticket A: blockedBy is not a list of objects with a string key"),
    unreadable("a blocker with no key",
               plan(ticket("A", blockedBy=["B"])), "ticket A: blockedBy is not a list of objects with a string key"),
    unreadable("a stub that is not a boolean", plan(ticket("A", stub="yes")), "ticket A: stub is not true or false"),
    unreadable("a ready that is null", plan(ticket("A", ready=None)), "ticket A: ready is not true or false"),
    # bad arguments
    bad_argument("help is not an argument", ("--help",), "bad arguments: --help"),
    bad_argument("playbooks with no value", ("--playbooks",), "bad arguments: --playbooks"),
    bad_argument("playbooks with an extra argument",
                 ("--playbooks", "{dir}", "x"), "bad arguments: --playbooks", files={"a.md": "ok\n"}),
    bad_argument("playbooks on a directory that is missing",
                 ("--playbooks", "{dir}/nope"), "no such directory: {dir}/nope", files={}),
    bad_argument("playbooks on a file",
                 ("--playbooks", "{dir}/a.md"), "no such directory: {dir}/a.md", files={"a.md": "ok\n"}),
    bad_argument("playbooks on a directory with no Markdown",
                 ("--playbooks", "{dir}"), "no Markdown files under {dir}", files={"notes.txt": "git push\n"}),
    # builds
    playbooks("each build command is a finding on its own line",
              {"a.md": "git worktree add x\n`git checkout` main\ngit switch -c x\nThen git commit.\ngit push -u\n"
                       "gh pr create\ngh pr merge 1\n"},
              *[f"builds: {{dir}}/a.md:{number}" for number in range(1, 8)]),
    playbooks("a playbook deeper down builds, and a line with two commands is one finding",
              {"b.md": "one\n\ngit commit && git push\n", "playbooks/a.md": "git push\n"},
              "builds: {dir}/b.md:3", "builds: {dir}/playbooks/a.md:1"),
    playbooks("only Markdown files are read", {"a.md": "Writes no code.\n", "a.txt": "git push\n"}),
    playbooks("a word that only ends like a command does not build", {"a.md": "legit push back\n"}),
    Row("the plugin's own shape skill builds nothing",
        args=("--playbooks", os.path.join(os.path.dirname(HERE), "skills", "shape"))),
]


def run_script(args, stdin):
    if stdin is not None and not isinstance(stdin, (str, bytes)):
        stdin = json.dumps(stdin)
    if isinstance(stdin, str):
        stdin = stdin.encode()
    read, write = os.pipe()
    try:
        feed = {"stdin": read} if stdin is None else {"input": stdin}
        done = subprocess.run([SHAPE_CHECK, *args], capture_output=True, timeout=10, **feed)
    except subprocess.TimeoutExpired:
        return Result(None, "", "no exit after 10 s")
    finally:
        os.close(read)
        os.close(write)
    return Result(done.returncode, done.stdout.decode(), done.stderr.decode())


def check(row):
    with tempfile.TemporaryDirectory() as folder:
        for path, text in (row.files or {}).items():
            os.makedirs(os.path.dirname(os.path.join(folder, path)), exist_ok=True)
            with open(os.path.join(folder, path), "w", encoding="utf-8") as handle:
                handle.write(text)

        def here(text):
            return text.replace("{dir}", folder)

        result = run_script([here(arg) for arg in row.args], row.stdin)
        found = [here(line) for line in row.found]
        code = 2 if row.err else 1 if found else 0
        out = "" if row.err else "findings:\n" + "".join(f"  {line}\n" for line in found) if found else "findings: none\n"
        problems = []
        if result.code != code:
            problems.append(f"exit {result.code}, want {code}")
        if result.out != out:
            problems.append(f"stdout {result.out!r}, want {out!r}")
        if row.err:
            want = f"shape-check: {here(row.err)}"
            if not result.err.startswith(want) or result.err.count("\n") != 1:
                problems.append(f"stderr {result.err!r}, want one line starting {want!r}")
        elif result.err:
            problems.append(f"stderr {result.err!r}, want nothing")
        return problems


failed = 0
for row in CASES:
    problems = check(row)
    if problems:
        failed += 1
        print(f"FAIL {row.name}: " + "; ".join(problems))
print(f"{len(CASES) - failed}/{len(CASES)} pass")
sys.exit(1 if failed else 0)
