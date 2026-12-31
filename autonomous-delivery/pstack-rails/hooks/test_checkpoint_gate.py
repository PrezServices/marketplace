#!/usr/bin/env python3
"""Tests for hooks/checkpoint-gate.py: drives the real hook as a subprocess on Stop events, in throwaway
workspaces. One row per case; add a row with every change to the hook.

Run: python3 hooks/test_checkpoint_gate.py
"""
import json, os, shutil, subprocess, sys, tempfile
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN = os.path.dirname(HERE)
HOOK = os.path.join(HERE, "checkpoint-gate.py")
CHECKPOINT = os.path.join(PLUGIN, "scripts", "checkpoint")

# Written out here and never read from the script.
LABELS = ("Level 0:", "Level 1:", "Level 2:", "Level 3:", "Level 4:", "Levels 0 to 3:", "Change:", "Next wave:",
          "Question:", "Experiment:")
FIRST = "Change: keep one store"
OTHER = "Question: can it sync offline"
CHECKED, OTHER_CHECKED = "aaaaaaaaaaaa", "bbbbbbbbbbbb"
QUESTIONS, SPENT = "Open questions: none", "Spent so far: at least $0.20 of a $3 target"


def stamp(checked):
    return json.dumps({"checkpoint": "unused", "hash": checked, "checked": checked})


def folder(first=FIRST, checked=CHECKED, stamped=None):
    return {"checkpoint.md": f"{first}\n\ntext\n", "stamp.json": stamp(checked) if stamped is None else stamped}


SHAPES = {"store": folder(), "sync": folder(OTHER, OTHER_CHECKED)}


def reply(*lines, first=FIRST):
    return "\n".join([first, "", *lines])


def shown(*more, first=FIRST):
    return reply(QUESTIONS, SPENT, *more, first=first)


# message: the reply, or with `raw` the whole stdin. shapes: slug -> {file: content}. extra: more event fields.
Row = namedtuple("Row", "name message blocked shapes extra configured raw",
                 defaults=(SHAPES, {}, True, False))

ROWS = [
    Row("a checkpoint with its stamp passes", shown(f"Checked: {CHECKED}"), False),
    Row("a checkpoint with no Checked line", shown(), True),
    Row("a missing cost line is still a checkpoint", reply(QUESTIONS), True),
    Row("a cost line alone is a checkpoint too", reply(SPENT), True),
    Row("a Checked value of no stamp", shown("Checked: cccccccccccc"), True),
    Row("another shape's stamp", shown(f"Checked: {OTHER_CHECKED}"), True),
    Row("no shape folder at all", shown(f"Checked: {CHECKED}"), True, shapes={}),
    Row("a bold label is a label", shown(first="**Change:** keep one store"), True),
    Row("bold marks are ignored on every line",
        reply("**Open questions:** none", f"__Checked:__ **{CHECKED}**", first="**Change: keep one store**"), False),
    Row("bold marks, a byte order mark and CRLF in checkpoint.md",
        shown(f"Checked: {CHECKED}").replace("\n", "\r\n"), False,
        shapes={"store": {"checkpoint.md": "\ufeff**Change:** keep one store \r\n\r\ntext\r\n",
                          "stamp.json": stamp(CHECKED)}}),
    Row("one of two label lines is enough", shown("Question: and another thing", f"Checked: {CHECKED}"), False),
    Row("an ordinary reply", "Done. The test passes.", False),
    Row("an ordinary reply with a Change: line", "Change: renamed the flag.\nTests pass.", False),
    Row("a cost line with no label", f"Fixed it.\n{SPENT}", False),
    Row("an indented label is no label", shown(first="  Change: keep one store"), False),
    Row("a malformed stamp.json is no stamp", shown(f"Checked: {CHECKED}"), True,
        shapes={"store": folder(stamped="{oops")}),
    Row("a stamp.json that is no object", shown(f"Checked: {CHECKED}"), True,
        shapes={"store": folder(stamped="[1]")}),
    Row("a checked that is not text", shown(f"Checked: {CHECKED}"), True,
        shapes={"store": folder(stamped=json.dumps({"checked": [CHECKED]}))}),
    Row("a folder with no stamp", shown(f"Checked: {CHECKED}"), True,
        shapes={"store": {"checkpoint.md": f"{FIRST}\n"}}),
    Row("a broken folder does not hide a good one", shown(f"Checked: {CHECKED}"), False,
        shapes={"broken": {"checkpoint.md": b"\xff\xfe", "stamp.json": "{"}, "store": folder()}),
    Row("never twice in a row", shown(), False, extra={"stop_hook_active": True}),
    Row("a workspace that is not set up", shown(), False, configured=False),
    Row("a reply that is not text", None, False),
    Row("an unreadable event", "not json", False, raw=True),
    Row("an event that is not an object", "[1]", False, raw=True),
    *[Row(f"{label} is a label of the table", shown(first=f"{label} agree it"), True) for label in LABELS],
]


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(content if isinstance(content, bytes) else content.encode())


def workspace(base, shapes, configured=True):
    root = os.path.join(base, "work")
    os.makedirs(os.path.join(root, ".pstack-rails"))
    if configured:
        write(os.path.join(root, ".pstack-rails", "config.md"), "")
    for slug, files in shapes.items():
        for name, content in files.items():
            write(os.path.join(root, ".pstack-rails", "shapes", slug, name), content)
    return root


def stop(root, stdin):
    return subprocess.run([HOOK], input=stdin, capture_output=True, text=True, timeout=20,
                          env={**os.environ, "CLAUDE_PROJECT_DIR": root})


def event(message, **extra):
    return json.dumps({"hook_event_name": "Stop", "stop_hook_active": False, "last_assistant_message": message,
                       **extra})


def verdict(done, blocked):
    if not blocked:
        return [] if (done.returncode, done.stdout, done.stderr) == (0, "", "") else [
            f"want a silent pass, got exit {done.returncode}: {done.stdout}{done.stderr}"]
    problems = [] if done.returncode == 2 else [f"exit {done.returncode}, want 2"]
    for part in ("scripts/checkpoint check", f'"{CHECKPOINT}" check', "`Checked:`"):
        if part not in done.stderr:
            problems.append(f"the reason does not name {part!r}: {done.stderr!r}")
    return problems


def check_row(row, base):
    root = workspace(base, row.shapes, row.configured)
    stdin = row.message if row.raw else event(row.message, **row.extra)
    return verdict(stop(root, stdin), row.blocked)


def end_to_end(base):
    """A real `check` writes the stamp, and the hook accepts exactly what it printed."""
    text = (f"{FIRST}\n\n### Diagram: before\n\n```mermaid\nflowchart LR\n  A --> B\n```\n\n"
            "### Diagram: after\n\n```mermaid\nflowchart LR\n  A --> C\n```\n\n"
            f"Principles applied: none applied\nReady checklist: no file\n{QUESTIONS}\n{SPENT}\n")
    review = {"checkpoint": FIRST, "reviewed": "0", "reviewers": ["a1"],
              "findings": [{"title": "t", "answer": "fixed", "reason": "r"}]}
    root = workspace(base, {"store": {"checkpoint.md": text, "review.json": json.dumps(review)}})
    config, session = os.path.join(base, "config"), "s1"
    rows = [{"type": "user", "message": {"content": f"Review {root}/.pstack-rails/shapes/store"}},
            {"type": "assistant", "message": {"id": "m1", "stop_reason": "end_turn",
                                              "content": [{"type": "text", "text": "no findings"}]}}]
    write(os.path.join(config, "projects", "-work", session, "subagents", "agent-a1.jsonl"),
          "".join(json.dumps(row) + "\n" for row in rows))
    checked = subprocess.run([CHECKPOINT, "check", os.path.join(root, ".pstack-rails", "shapes", "store")],
                             capture_output=True, text=True, timeout=20,
                             env={**os.environ, "CLAUDE_CONFIG_DIR": config, "CLAUDE_CODE_SESSION_ID": session})
    if checked.returncode:
        return [f"check exited {checked.returncode}: {checked.stdout}{checked.stderr}"]
    line = checked.stdout.splitlines()[-1]
    return verdict(stop(root, event(f"{text}\n{line}\n")), False) + verdict(stop(root, event(text)), True)


def registered(base):
    """hooks.json runs it on Stop, with nothing that turns a crash into a block."""
    with open(os.path.join(HERE, "hooks.json")) as handle:
        groups = json.load(handle)["hooks"].get("Stop", [])
    commands = [hook["command"] for group in groups for hook in group["hooks"]]
    want = '"${CLAUDE_PLUGIN_ROOT}"/hooks/checkpoint-gate.py'
    return [] if commands == [want] else [f"Stop commands {commands}, want {[want]}"]


CASES = [(row.name, lambda base, row=row: check_row(row, base)) for row in ROWS]
CASES += [(case.__doc__, case) for case in (end_to_end, registered)]

failed = 0
for name, case in CASES:
    base = os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-gate-"))
    try:
        problems = case(base)
    finally:
        shutil.rmtree(base)
    if problems:
        failed += 1
        print(f"FAIL {name}: " + "; ".join(problems))
print(f"{len(CASES) - failed}/{len(CASES)} pass")
sys.exit(1 if failed else 0)
