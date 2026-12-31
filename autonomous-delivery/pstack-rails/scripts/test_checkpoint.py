#!/usr/bin/env python3
"""Tests for scripts/checkpoint: drives the real script as a subprocess, in a throwaway workspace with its own
CLAUDE_CONFIG_DIR and session id. One row per case; the rows that cross every playbook with a failure are
generated from TABLE. Add a row with every change to the script.

Run: python3 scripts/test_checkpoint.py
"""
import datetime, hashlib, json, os, re, subprocess, sys, tempfile
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKPOINT = os.path.join(HERE, "checkpoint")
README = os.path.join(os.path.dirname(HERE), "README.md")

SESSION = "0f0e0d0c-1111-4222-8333-944455556666"
SLUG = "sync-store"
SHAPE = f".pstack-rails/shapes/{SLUG}"
REVIEWER = "a1b2c3"

# The ticket's diagram table, written out here and never read from the script:
# first line, the diagrams it needs (None: it may have none), whether it needs plan.json.
TABLE = [
    ("Level 0: agree the idea", ("context",), False),
    ("Level 1: agree the big picture", ("container", "sequence"), False),
    ("Level 2: agree the cut", ("container",), True),
    ("Level 3: agree the wave", (), True),
    ("Level 4: agree the design", (), True),
    ("Levels 0 to 3: agree it all", ("context", "container", "sequence"), True),
    ("Change: keep one store", ("before", "after"), False),
    ("Next wave: agree two tickets", ("waves",), True),
    ("Question: can it sync offline", None, False),
    ("Experiment: will anyone pay", None, False),
]
NAMES = ("context", "container", "sequence", "before", "after", "waves")
LINES = ("Principles applied:", "Ready checklist:", "Open questions:", "Spent so far:")
PLAN = json.dumps({"tickets": [{"key": "A"}]})
STUB_PLAN = json.dumps({"tickets": [{"key": "A", "stub": True, "ready": True}]})
OLD_STAMP = '{"old": true}\n'
STALE = "0" * 64
DROP = object()


def row_of(start):
    return next(row for row in TABLE if row[0].startswith(start))


# The checkpoint text

def body(name):
    return "sequenceDiagram\n  Ann->>Store: save" if name == "sequence" else "flowchart LR\n  Ann --> Store"


def fence(content, language="mermaid", marker="```"):
    return f"{marker}{language}\n{content}\n{marker}\n"


def diagram(name, content=None):
    return f"### Diagram: {name}\n\n" + fence(body(name) if content is None else content)


def lines(without=None):
    return "".join(f"{line} none\n" for line in LINES if line != without)


def document(first, *blocks, without=None):
    return f"{first}\n\n" + "".join(f"{block}\n" for block in blocks) + lines(without)


# Subagent transcripts, one row per content block, as the harness writes them

def message_row(kind, message, **extra):
    return {"type": kind, "isSidechain": True, "sessionId": SESSION, "agentId": REVIEWER, "message": message, **extra}


def said(content, **extra):
    return message_row("user", {"role": "user", "content": content}, **extra)


def reply(message_id, block, stop):
    return message_row("assistant", {"id": message_id, "role": "assistant", "content": [block], "stop_reason": stop})


def text(words):
    return {"type": "text", "text": words}


def call(tool_id, name="Read"):
    return {"type": "tool_use", "id": tool_id, "name": name, "input": {}}


def result(tool_id, **extra):
    return said([{"type": "tool_result", "tool_use_id": tool_id, "content": "done", **extra}])


THINKING = {"type": "thinking", "thinking": "weighing it"}
ATTACHMENT = {"type": "attachment", "attachment": {"type": "skill_listing"}, "isSidechain": True}
REMINDER = said("<system-reminder>\nReport when done.\n</system-reminder>", isMeta=True)
PROMPT = f"Review the checkpoint in /work/{SHAPE} and report what is wrong."


def started(prompt=PROMPT):
    return [ATTACHMENT, said(prompt), REMINDER, reply("m1", call("t1"), "tool_use"), result("t1")]


def ended_with_text(prompt=PROMPT):
    return started(prompt) + [reply("m2", THINKING, "end_turn"), reply("m2", text("Two findings."), "end_turn")]


def handed_back(**result_fields):
    return started() + [reply("m2", call("t2", "SubagentHandback"), "tool_use"), result("t2", **result_fields)]


# A shape folder and the transcripts around it

# review: fields laid over a complete review.json (DROP removes one), a string to write as it is, or None for no
# file. agents: id -> transcript rows, or a string to write as it is. files: more files of the shape folder.
Fixture = namedtuple("Fixture", "text plan review agents files", defaults=(None, {}, {REVIEWER: ended_with_text()}, {}))


def complete(start="Change:", **changes):
    first, diagrams, needs_plan = row_of(start)
    return Fixture(document(first, *map(diagram, diagrams or ())), PLAN if needs_plan else None)._replace(**changes)


def as_bytes(content):
    return content if isinstance(content, bytes) else content.encode()


def digest(fixture):
    return hashlib.sha256(as_bytes(fixture.text) + as_bytes(fixture.plan or "")).hexdigest()


def first_line(fixture):
    return as_bytes(fixture.text).decode("utf-8-sig").split("\n")[0].rstrip()


def review_of(fixture):
    if fixture.review is None or isinstance(fixture.review, str):
        return fixture.review
    review = {"checkpoint": first_line(fixture), "reviewed": digest(fixture), "reviewers": [REVIEWER],
              "findings": [{"title": "Lost update", "answer": "rejected", "reason": "one writer"}], **fixture.review}
    return json.dumps({key: value for key, value in review.items() if value is not DROP})


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(as_bytes(content))


def contents(path):
    try:
        with open(path, "rb") as handle:
            return handle.read().decode()
    except FileNotFoundError:
        return None


class Workspace:
    def __init__(self, base, fixture):
        self.root = os.path.join(base, "work")
        self.folder = os.path.join(self.root, SHAPE)
        self.home = os.path.join(base, "home")
        self.config = os.path.join(base, "config")
        self.log = os.path.join(self.root, ".pstack-rails", "checkpoints.tsv")
        os.makedirs(self.folder)
        files = {"checkpoint.md": fixture.text, "plan.json": fixture.plan, "review.json": review_of(fixture),
                 **fixture.files}
        for name, content in files.items():
            if content is not None:
                write(os.path.join(self.folder, name), content)
        for agent, rows in fixture.agents.items():
            self.transcript(self.config, agent, rows)

    def transcript(self, config, agent, rows, session=SESSION):
        if not isinstance(rows, str):
            rows = "".join(json.dumps(row) + "\n" for row in rows)
        write(os.path.join(config, "projects", "-work", session, "subagents", f"agent-{agent}.jsonl"), rows)

    def path(self, name):
        return os.path.join(self.folder, name)

    def run(self, *args, cwd=None, **env):
        """env overrides the variables; a None value unsets one."""
        variables = {**os.environ, "HOME": self.home, "CLAUDE_CONFIG_DIR": self.config,
                     "CLAUDE_CODE_SESSION_ID": SESSION, **env}
        variables = {name: value for name, value in variables.items() if value is not None}
        return subprocess.run([CHECKPOINT, *args], capture_output=True, text=True, timeout=20, env=variables,
                              cwd=cwd or os.path.dirname(self.root))


def compare(done, code, out="", err=""):
    problems = []
    if done.returncode != code:
        problems.append(f"exit {done.returncode}, want {code}")
    if done.stdout != out:
        problems.append(f"stdout {done.stdout!r}, want {out!r}")
    if done.stderr != err:
        problems.append(f"stderr {done.stderr!r}, want {err!r}")
    return problems


def findings(found):
    return "findings:\n" + "".join(f"  {line}\n" for line in found)


def refusal(reason):
    return f"checkpoint: {reason}\n"


# `check`

# found: the finding lines, which mean exit 1. err: the reason on stderr, which means exit 2; "{folder}" in it is
# the shape folder. seeded: a stamp of an earlier run is there before the check.
Row = namedtuple("Row", "name fixture found err env seeded", defaults=((), None, {}, True))


def check_row(row, base):
    space = Workspace(base, row.fixture)
    if row.seeded:
        write(space.path("stamp.json"), OLD_STAMP)
    done = space.run("check", space.folder, **row.env)
    stamp = contents(space.path("stamp.json"))
    if row.err:
        problems = compare(done, 2, err=refusal(row.err.replace("{folder}", space.folder)))
        if stamp != (OLD_STAMP if row.seeded else None):
            problems.append(f"stamp.json {stamp!r}, want it untouched")
    elif row.found:
        problems = compare(done, 1, out=findings(row.found))
        if stamp is not None:
            problems.append(f"stamp.json {stamp!r}, want none")
    else:
        whole = digest(row.fixture)
        problems = compare(done, 0, out=f"findings: none\nChecked: {whole[:12]}\n")
        want = {"checkpoint": first_line(row.fixture), "hash": whole, "checked": whole[:12]}
        if stamp is None or json.loads(stamp) != want:
            problems.append(f"stamp.json {stamp!r}, want {want}")
    return problems


STALE_FINDING = "text changed since the review and no finding is answered fixed"
UNANSWERED = "finding not answered: Lost update"


def answered(**fields):
    return {"findings": [{"title": "Lost update", **fields}]}


FIXED = answered(answer="fixed", reason="locked the row")

REVIEW_FAILURES = [
    ("no review.json", None, "no review.json"),
    ("no reviewer", {"reviewers": []}, "no reviewer"),
    ("no reviewers key", {"reviewers": DROP}, "no reviewer"),
    ("a review of another first line", {"checkpoint": "Level 9: other"},
     'review is of another first line: "Level 9: other"'),
    ("another first line with a fixed finding", {"checkpoint": "Level 9: other", **FIXED},
     'review is of another first line: "Level 9: other"'),
    ("a review naming no first line", {"checkpoint": DROP}, 'review is of another first line: ""'),
    ("text changed since the review", {"reviewed": STALE}, STALE_FINDING),
    ("a review with no hash, though a finding is fixed", {"reviewed": DROP, **FIXED}, STALE_FINDING),
    ("a finding with no answer", answered(reason="r"), UNANSWERED),
    ("a finding with another answer", answered(answer="later", reason="r"), UNANSWERED),
    ("a finding with no reason", answered(answer="open"), UNANSWERED),
    ("a finding with a blank reason", answered(answer="fixed", reason="  "), UNANSWERED),
]


def playbook_rows():
    for first, diagrams, needs_plan in TABLE:
        start = first[:first.index(":") + 1]
        good = complete(start)
        yield Row(f"{start} a complete fixture is checked", good)
        yield Row(f"{start} with no stamp before", good, seeded=False)
        for name, review, finding in REVIEW_FAILURES:
            yield Row(f"{start} {name}", good._replace(review=review), found=[finding])
        for line in LINES:
            yield Row(f"{start} without {line}",
                      good._replace(text=document(first, *map(diagram, diagrams or ()), without=line)),
                      found=[f"missing line: {line}"])
        if needs_plan:
            yield Row(f"{start} without plan.json", good._replace(plan=None), found=["no plan.json"])
            yield Row(f"{start} a plan with a finding", good._replace(plan=STUB_PLAN), found=["plan: ready stub: A"])
        else:
            yield Row(f"{start} a plan.json it does not need is hashed and not checked",
                      good._replace(plan="not a plan"))


def diagram_rows():
    for first, diagrams, _ in TABLE:
        start = first[:first.index(":") + 1]
        for name in diagrams or ():
            needed, other = (("sequenceDiagram", "flowchart") if name == "sequence"
                             else ("flowchart", "sequenceDiagram"))
            for case, block, finding in (
                    ("missing", "", f"missing diagram: {name}"),
                    ("empty", diagram(name, needed), f"empty diagram: {name}"),
                    ("of the wrong type", diagram(name, f"{other}\n  A->>B: x"),
                     f"wrong type: {name} is {other}, needs {needed}")):
                blocks = [block if each == name else diagram(each) for each in diagrams]
                yield Row(f"{start} the {name} diagram {case}",
                          complete(start, text=document(first, *blocks)), found=[finding])
        if diagrams is None:
            for name in NAMES:
                yield Row(f"{start} may not have a {name} diagram",
                          complete(start, text=document(first, diagram(name))),
                          found=[f"diagram not allowed: {name}"])
            yield Row(f"{start} may not have a mermaid fence with no heading",
                      complete(start, text=document(first, fence(body("context")))),
                      found=["diagram not allowed: mermaid fence at line 3"])
            yield Row(f"{start} may not have an empty diagram heading",
                      complete(start, text=document(first, "### Diagram: context\n")),
                      found=["diagram not allowed: context"])


CHANGE = row_of("Change:")[0]
AFTER = diagram("after")


def change(before, after=AFTER):
    """A Change: checkpoint with `before` in the place of its first diagram."""
    return complete(text=document(CHANGE, before, after))


def before_is(name, content, finding=None):
    return Row(name, change(diagram("before", content)), found=[finding] if finding else [])


def empty_before(name, block):
    return Row(name, change(block), found=["empty diagram: before"])


def hidden_mermaid(name, block, line):
    """A mermaid fence under a row that may have none."""
    return Row(f"a mermaid fence {name} is seen", complete("Question:", text=document(row_of("Question:")[0], block)),
               found=[f"diagram not allowed: mermaid fence at line {line}"])


PARSING_ROWS = [
    before_is("a directive, a comment and front matter come before the type",
              "---\ntitle: Now\n---\n%%{init: {\n 'theme': 'dark'\n}}%%\n%% why\n\nflowchart LR\n  A --> B"),
    before_is("a diagram on one line has content", "flowchart LR; A-->B"),
    before_is("graph is not flowchart", "graph LR\n  A --> B", "wrong type: before is graph, needs flowchart"),
    before_is("a header with a semicolon and no more is empty", "flowchart TD;", "empty diagram: before"),
    before_is("a header and a comment is empty", "flowchart LR\n%% todo", "empty diagram: before"),
    before_is("front matter and a header is empty", "---\ntitle: Now\n---\nflowchart LR", "empty diagram: before"),
    before_is("only a comment is empty", "%% todo", "empty diagram: before"),
    before_is("a blank fence is empty", "  \n", "empty diagram: before"),
    empty_before("a heading with no fence", "### Diagram: before\n\nlater\n"),
    empty_before("a fence in another language", "### Diagram: before\n\n" + fence(body("before"), "text")),
    empty_before("a fence after the next heading", "### Diagram: before\n\n## Notes\n\n" + fence(body("before"))),
    Row("the first mermaid fence after the heading is the diagram",
        change(diagram("before", "flowchart LR") + fence(body("before"))), found=["empty diagram: before"]),
    Row("another language before the mermaid fence is skipped",
        change("### Diagram: before\n\n" + fence("x", "text") + fence(body("before")))),
    Row("a heading inside a fence does not count",
        change(fence(diagram("before"), "md", "````")), found=["missing diagram: before"]),
    Row("a heading inside a tilde fence does not count",
        change(fence(diagram("before"), "md", "~~~")), found=["missing diagram: before"]),
    Row("extra diagrams are fine", change(diagram("before"), AFTER + diagram("later", "pie title X"))),
    Row("a name that appears twice must be right both times",
        change(diagram("before") + diagram("before", "flowchart LR")), found=["empty diagram: before"]),
    Row("a heading may close with hashes",
        change(diagram("before").replace("Diagram: before", "Diagram: before ###"))),
    *[Row(f"a required line inside a {name} does not count",
          complete(text=document(CHANGE, diagram("before"), AFTER, without="Open questions:")
                   + fence("Open questions: none", "", marker).replace(marker, indent + marker)),
          found=["missing line: Open questions:"])
      for name, marker, indent in (("backtick fence", "```", ""), ("tilde fence", "~~~~", ""),
                                   ("fence indented three spaces", "```", "   "))],
    Row("a shorter fence does not close a longer one",
        complete(text=document(CHANGE, diagram("before"), AFTER, without="Spent so far:")
                 + "````\n```\nSpent so far: $1\n````\n"),
        found=["missing line: Spent so far:"]),
    Row("a required line must start its line",
        complete(text=document(CHANGE, diagram("before"), AFTER, without="Spent so far:") + "- Spent so far: $1\n"),
        found=["missing line: Spent so far:"]),
    Row("CRLF line endings", complete(text=complete().text.replace("\n", "\r\n"))),
    Row("a byte order mark", complete(text="\ufeff" + complete().text)),
    Row("facts.md is not checked",
        complete(files={"facts.md": "### Diagram: before\n```mermaid\n```\nnothing else"})),
    Row("a first line that matches no row",
        complete(text=document("Level 5: more", diagram("context"))),
        found=['first line matches no row: "Level 5: more"']),
    Row("a blank first line still gets the other findings",
        complete(text="\nChange: late\n", review=None),
        found=['first line matches no row: ""', *[f"missing line: {line}" for line in LINES], "no review.json"]),
    Row("an empty checkpoint.md",
        complete(text="", review=None),
        found=['first line matches no row: ""', *[f"missing line: {line}" for line in LINES], "no review.json"]),
    Row("every finding is reported in one run, in the order of the script's table",
        Fixture("Level 2: cut\n", STUB_PLAN,
                {"reviewers": [], "reviewed": STALE, "findings": [{"title": "Two\nlines"}]}),
        found=["missing diagram: container", *[f"missing line: {line}" for line in LINES], "plan: ready stub: A",
               "no reviewer", STALE_FINDING, "finding not answered: Two lines"]),
    Row("text changed since the review and a finding is fixed", complete(review={"reviewed": STALE, **FIXED})),
    Row("plan.json edited after the review",
        complete("Level 2:", plan=PLAN + "\n",
                 review={"reviewed": digest(complete("Level 2:"))}), found=[STALE_FINDING]),
    Row("rejected and open answers stand",
        complete(review={"findings": [{"title": "a", "answer": "rejected", "reason": "r"},
                                      {"title": "b", "answer": "open", "reason": "r"}]})),
    Row("a review with no findings", complete(review={"findings": []})),
    *[hidden_mermaid(name, block, line) for name, block, line in (
        ("in a quote", "> ```mermaid\n> flowchart LR\n>   Ann --> Store\n> ```\n", 3),
        ("indented under a list item", "- item\n\n    ```mermaid\n    flowchart LR\n    ```\n", 5),
        ("opened on a list marker", "- ```mermaid\n  flowchart LR\n  ```\n", 3),
        ("tagged Mermaid", fence(body("context"), "Mermaid"), 3),
        ("after a list fence that its item left open", "- ```sh\n  ls\n\n" + fence(body("context")), 6),
        ("after an indented fence that was left open", "    ```\n\n" + fence(body("context")), 5),
        ("after a comment, at its own line number", "<!--\nnote\n-->\n" + fence(body("context")), 6))],
    Row("a list item's fence closes and swallows nothing",
        change(diagram("before"), AFTER + "\n- ```sh\n  ls\n  ```\n")),
    Row("a fence left open in a quote ends with the quote", change(diagram("before"), AFTER + "\n> ```sh\n> ls\n")),
    Row("a required diagram in a quote is read",
        change("### Diagram: before\n\n> ```mermaid\n> flowchart LR\n>   Ann --> Store\n> ```\n")),
    Row("everything inside an HTML comment does not count",
        complete(text=f"{CHANGE}\n\n<!--\n" + "".join(diagram(name, "flowchart LR\n  Ann --- Store")
                                                      for name in ("before", "after")) + lines() + "-->\n"),
        found=["missing diagram: before", "missing diagram: after", *[f"missing line: {line}" for line in LINES]]),
    Row("required lines inside an HTML comment do not count",
        complete(text=f"{CHANGE}\n\n{diagram('before')}\n{AFTER}\n  <!--\n{lines()}-->\n"),
        found=[f"missing line: {line}" for line in LINES]),
    Row("a comment opened mid-line hides nothing", change(diagram("before"), AFTER + "\nWrite `<!--` to hide.\n")),
    Row("a comment closed on its own line hides nothing more", change(diagram("before"), AFTER + "\n<!-- note -->\n")),
    *[Row(f"a first line like {first!r} matches no row", complete(text=document(first)),
          found=[f'first line matches no row: "{first}"'])
      for first in ("My Change: x", "Level 0 agree")],
]


def agent(name, rows, problem=None, **env):
    return Row(name, complete(agents={REVIEWER: rows}),
               found=[f"reviewer {REVIEWER}: {problem}"] if problem else [], env=env)


NOT_NAMED = f"its first prompt does not name {SHAPE}"
NO_REPORT = "returned no report"
NO_TRANSCRIPT = "no transcript in this session"


def prompted(name, prompt, problem=None):
    return agent(name, ended_with_text(prompt), problem)


REVIEWER_ROWS = [
    agent("a reviewer that handed back through SubagentHandback", handed_back()),
    agent("a handback whose result says is_error false", handed_back(is_error=False)),
    agent("an explorer", ended_with_text("Find where the store is written."), NOT_NAMED),
    agent("a reviewer still running", started(), NO_REPORT),
    agent("a reviewer that has only its prompt", [ATTACHMENT, said(PROMPT)], NO_REPORT),
    agent("a handback with no result yet", handed_back()[:-1], NO_REPORT),
    agent("a handback that failed", handed_back(is_error=True), NO_REPORT),
    agent("an end of turn with no text", started() + [reply("m2", THINKING, "end_turn")], NO_REPORT),
    agent("an end of turn with blank text", started() + [reply("m2", text(" \n"), "end_turn")], NO_REPORT),
    agent("text beside a tool call is not an end of turn",
          started() + [reply("m2", text("Reading on."), "tool_use"), reply("m2", call("t3"), "tool_use")], NO_REPORT),
    agent("an API error for a last message",
          started() + [reply("m2", text("API Error: 529"), "stop_sequence")], NO_REPORT),
    agent("a meta row before the prompt is not the prompt", [ATTACHMENT, REMINDER, *ended_with_text()[1:]]),
    agent("text followed by more work", ended_with_text() + [reply("m3", call("t3"), "tool_use")], NO_REPORT),
    agent("one message over two lines, the stop reason on the other one",
          started() + [reply("m2", text("Done."), None), reply("m2", THINKING, "end_turn")]),
    agent("a last line still being written",
          "".join(json.dumps(row) + "\n" for row in ended_with_text()) + '{"type": "assi'),
    agent("an empty transcript", "", NOT_NAMED),
    prompted("a prompt that names the folder relative to the workspace", f"Review {SHAPE}/checkpoint.md"),
    prompted("a prompt that ends a sentence with the folder", f"Review {SHAPE}."),
    prompted("a prompt as a list of text blocks", [text("Review this."), text(f"Folder: {SHAPE}")]),
    prompted("a longer slug", f"Review {SHAPE}-2", NOT_NAMED),
    prompted("a dotted longer slug", f"Review {SHAPE}.v2", NOT_NAMED),
    agent("the folder named only after the first prompt",
          [said("Look around."), said(f"Now review {SHAPE}"), reply("m1", text("Done."), "end_turn")], NOT_NAMED),
    Row("a reviewer with no transcript", complete(agents={}), found=[f"reviewer {REVIEWER}: {NO_TRANSCRIPT}"]),
    Row("every listed reviewer must count",
        complete(review={"reviewers": [REVIEWER, "gone", "busy"]},
                 agents={REVIEWER: ended_with_text(), "busy": started()}),
        found=[f"reviewer gone: {NO_TRANSCRIPT}", f"reviewer busy: {NO_REPORT}"]),
    *[Row(f"an id that is not safe: {bad}", complete(review={"reviewers": [bad]}),
          found=[f"reviewer {bad}: {NO_TRANSCRIPT}"])
      for bad in ("*", "a1b2c?", f"../subagents/agent-{REVIEWER}", "a.b", "")],
    Row("no session id", complete(), env={"CLAUDE_CODE_SESSION_ID": None},
        err="CLAUDE_CODE_SESSION_ID is not set, so no reviewer's transcript can be found"),
    Row("a transcript of another session", complete(), env={"CLAUDE_CODE_SESSION_ID": "another"},
        found=[f"reviewer {REVIEWER}: {NO_TRANSCRIPT}"]),
    Row("no session id and no reviewer is a finding, not a refusal",
        complete(review={"reviewers": []}), found=["no reviewer"], env={"CLAUDE_CODE_SESSION_ID": None}),
]


def unreadable(name, reason, **changes):
    return Row(name, complete(**changes), err=reason)


UNREADABLE_ROWS = [
    unreadable("no checkpoint.md", "no checkpoint.md in {folder}", text=None, review=None),
    unreadable("checkpoint.md is not UTF-8", "checkpoint.md is not UTF-8", text=b"Change: \xff\n", review=None),
    unreadable("review.json is not JSON", "review.json: not JSON", review="{oops"),
    unreadable("review.json is nested too deep", "review.json: not JSON", review="[" * 100_000),
    unreadable("review.json is not an object", "review.json: not an object", review="[]"),
    unreadable("reviewers that is not a list", "review.json: reviewers is not a list of strings",
               review={"reviewers": REVIEWER}),
    unreadable("a reviewer that is not a string", "review.json: reviewers is not a list of strings",
               review={"reviewers": [1]}),
    *[unreadable(f"findings {name}", "review.json: findings is not a list of objects with a string title",
                 review={"findings": value})
      for name, value in (("missing", DROP), ("not a list", {}), ("of strings", ["a"]),
                          ("with no title", [{"answer": "fixed"}]))],
    Row("a required plan.json shape-check cannot read", complete("Level 2:", plan="[]"),
        err="plan.json: the plan is not an object"),
    Row("exit 2 writes no stamp", complete(review="[]"), err="review.json: not an object", seeded=False),
]


def stubbed(name, key, printed, **env):
    plan = json.dumps({"tickets": [{"key": key, "stub": True, "ready": True}]})
    return Row(name, complete("Level 2:", plan=plan), found=[f"plan: ready stub: {printed}"], env=env)


ASCII = {"PYTHONIOENCODING": "ascii"}

PRINTING_ROWS = [
    stubbed("a plan finding with a lone surrogate is printed escaped", "\ud800", r"\ud800"),
    stubbed("a plan finding an ASCII stdout cannot hold is still a finding", "\u00e9", r"\xe9", **ASCII),
    Row("a title with a lone surrogate is printed escaped",
        complete(review={"findings": [{"title": "\ud800"}]}), found=[r"finding not answered: \ud800"]),
    Row("a title an ASCII stdout cannot hold is printed escaped",
        complete(review={"findings": [{"title": "\u00e9"}]}), found=[r"finding not answered: \xe9"], env=ASCII),
    Row("a reviewer id with a lone surrogate is printed escaped",
        complete(review={"reviewers": ["\ud800"]}), found=[rf"reviewer \ud800: {NO_TRANSCRIPT}"]),
    Row("a reviewed first line with a lone surrogate is printed escaped",
        complete(review={"checkpoint": "\ud800"}), found=[r'review is of another first line: "\ud800"']),
]


# Other commands and the log

def hash_prints_the_sha256(base):
    problems = []
    for number, fixture in enumerate((complete(), complete("Level 2:"), complete(plan=STUB_PLAN),
                                      complete(text="anything\r\n", review=None))):
        space = Workspace(os.path.join(base, str(number)), fixture)
        problems += compare(space.run("hash", space.folder, CLAUDE_CODE_SESSION_ID=None), 0, out=f"{digest(fixture)}\n")
        if os.path.exists(space.path("stamp.json")):
            problems.append("hash wrote a stamp")
    return problems


def the_config_defaults_to_the_home_folder(base):
    space = Workspace(base, complete(agents={}))
    space.transcript(os.path.join(space.home, ".claude"), REVIEWER, ended_with_text())
    done = space.run("check", space.folder, CLAUDE_CONFIG_DIR=None)
    return compare(done, 0, out=f"findings: none\nChecked: {digest(complete())[:12]}\n")


def a_link_to_the_shape_folder_is_followed(base):
    space = Workspace(base, complete())
    link = os.path.join(base, "link")
    os.symlink(space.folder, link)
    return compare(space.run("check", link), 0, out=f"findings: none\nChecked: {digest(complete())[:12]}\n")


def linked(base, target, part=""):
    """A complete workspace whose .pstack-rails, or its `part`, is a link to `target` under `base`."""
    space = Workspace(base, complete())
    link = os.path.join(space.root, ".pstack-rails", part).rstrip(os.sep)
    store = os.path.join(base, target)
    os.makedirs(os.path.dirname(store), exist_ok=True)
    os.rename(link, store)
    os.symlink(store, link)
    return space, store


def checked_then_logged(space, folder, **where):
    """Problems of `check` then `log` on `folder`, with the row expected in space.log."""
    done = space.run("check", folder, **where)
    problems = compare(done, 0, out=f"findings: none\nChecked: {digest(complete())[:12]}\n")
    return problems or logged(space, folder=folder, **where)


def a_link_to_another_folders_pstack_rails_logs_there(base):
    # As in a cloud session: ~/.pstack-rails links to the .pstack-rails of the repo that commits the log.
    space, store = linked(base, "repo/.pstack-rails")
    space.log = os.path.join(store, "checkpoints.tsv")
    return checked_then_logged(space, space.folder)


def a_link_to_a_store_with_another_name_keeps_the_workspace(base):
    problems = []
    for number, (argument, inside, pwd) in enumerate((
            (lambda space: space.folder, None, None),
            (lambda space: SHAPE, "root", "root"),
            (lambda space: SHAPE, "root", None),
            (lambda space: SHAPE, "root", "config"),  # A PWD left over from another folder.
            (lambda space: SHAPE, "root", "home"),  # A PWD that points nowhere.
            (lambda space: ".", "folder", "folder"))):
        space, store = linked(os.path.join(base, str(number)), "store/rails")
        where = {"cwd": getattr(space, inside) if inside else None, "PWD": getattr(space, pwd) if pwd else None}
        problems += checked_then_logged(space, argument(space), **where)
        if not os.path.islink(os.path.join(space.root, ".pstack-rails")):
            problems.append(".pstack-rails is no longer a link")
        if not contents(os.path.join(store, "checkpoints.tsv")):
            problems.append("no row in the store")
    return problems


def a_link_at_shapes_keeps_the_workspace(base):
    problems = []
    for number, inside in enumerate((False, True)):
        space, _ = linked(os.path.join(base, str(number)), "elsewhere/kept", "shapes")
        where = {"cwd": space.folder, "PWD": space.folder} if inside else {}
        problems += checked_then_logged(space, "." if inside else space.folder, **where)
    return problems


def a_store_with_another_name_names_no_workspace(base):
    space, store = linked(base, "store/rails")
    bare = os.path.join(store, "shapes", SLUG)
    problems = []
    runs = [(bare, {})] + [(".", {"cwd": bare, "PWD": pwd})
                           for pwd in (None, "", ".", space.root, os.path.join(base, "gone"))]
    for folder, where in runs:
        reason = f"not a shape folder: {folder} (want <root>/.pstack-rails/shapes/<slug>)"
        for args in (("check", folder), ("hash", folder), ("log", folder, *flags_of())):
            problems += compare(space.run(*args, **where), 2, err=refusal(reason))
    if os.path.exists(space.path("stamp.json")) or os.path.exists(space.log):
        problems.append("a refused run wrote a file")
    return problems


def dot_dot_after_a_link_does_not_point_at_another_folder(base):
    space, _ = linked(base, "store/rails")
    # As typed, hop/../work collapses to the workspace. On disk it is other/work.
    other, _ = linked(os.path.join(base, "other"), "store/rails")
    os.makedirs(os.path.join(base, "other", "deep"))
    os.symlink(os.path.join(base, "other", "deep"), os.path.join(base, "hop"))
    folder = os.path.join(base, "hop", "..", "work", SHAPE)
    reason = f"not a shape folder: {folder} (want <root>/.pstack-rails/shapes/<slug>)"
    problems = compare(space.run("check", folder), 2, err=refusal(reason))
    if os.path.exists(space.path("stamp.json")) or os.path.exists(other.path("stamp.json")):
        problems.append("a refused check wrote a stamp")
    return problems


def the_workspace_is_read_from_the_folder_alone(base):
    space, _ = linked(base, "store/rails")
    other = Workspace(os.path.join(base, "other"), complete())
    write(os.path.join(other.root, ".pstack-rails", "config.md"), "configured\n")
    cwd = os.path.join(base, "unrelated")
    os.makedirs(cwd)
    problems = checked_then_logged(space, space.folder, cwd=cwd, PWD=other.root, CLAUDE_PROJECT_DIR=other.root)
    if os.path.exists(other.log):
        problems.append("the row went to CLAUDE_PROJECT_DIR")
    return problems


def only_a_shape_folder_is_taken(base):
    space = Workspace(base, complete())
    stray = os.path.join(space.root, "shapes", SLUG)
    write(os.path.join(stray, "checkpoint.md"), complete().text)
    problems = []
    flags = ("--project", "p", "--link", "l", "--answer", "yes", "--reason", "r")
    for folder in (stray, space.root, os.path.dirname(space.folder), space.folder + "-gone",
                   space.path("checkpoint.md")):
        for args in (("check", folder), ("hash", folder), ("log", folder, *flags)):
            reason = f"not a shape folder: {folder} (want <root>/.pstack-rails/shapes/<slug>)"
            problems += compare(space.run(*args), 2, err=refusal(reason))
    return problems


def a_missing_checkpoint_refuses_hash_and_log(base):
    space = Workspace(base, complete(text=None, review=None))
    problems = []
    for args in (("hash", space.folder), ("log", space.folder, *flags_of())):
        problems += compare(space.run(*args), 2, err=refusal(f"no checkpoint.md in {space.folder}"))
    return problems


def bad_arguments_are_refused(base):
    space = Workspace(base, complete())
    folder = space.folder
    full = ["log", folder, *flags_of()]

    def less(flag):
        at = full.index(flag)
        return full[:at] + full[at + 2:]

    cases = [
        ([], "the following arguments are required: command"),
        (["check"], "the following arguments are required: folder"),
        (["check", folder, "extra"], "unrecognized arguments: extra"),
        (["check", folder, "--help"], "unrecognized arguments: --help"),
        (["hash", folder, "--project", "p"], "unrecognized arguments: --project p"),
        *[(less(flag), f"the following arguments are required: {flag}")
          for flag in ("--project", "--link", "--answer", "--reason")],
        *[(["log", folder, *flags_of(**{name: " \t"})], f"--{name} is blank")
          for name in ("project", "link", "answer", "reason")],
        (["log", folder, *flags_of(answer="maybe")], "--answer is not yes, no or changes: maybe"),
        (full[:-1], "argument --reason: expected one argument"),
        (["log", folder, *flags_of(reason=b"\xff")], "--reason is not UTF-8"),
        (less("--project") + ["--proj", "p"], "the following arguments are required: --project"),
    ]
    problems = []
    for args, reason in cases:
        problems += compare(space.run(*args), 2, err=refusal(f"bad arguments: {reason}"))
    done = space.run("stamp", folder)
    if done.returncode != 2 or done.stdout or not done.stderr.startswith(
            "checkpoint: bad arguments: argument command: invalid choice: 'stamp'") or done.stderr.count("\n") != 1:
        problems.append(f"an unknown command: {done.returncode} {done.stdout!r} {done.stderr!r}")
    if os.path.exists(space.log):
        problems.append("a refused log wrote a row")
    return problems


def flags_of(**changes):
    values = {"project": "Sync", "link": "https://example.test/u/1", "answer": "yes", "reason": "small enough",
              **changes}
    return [part for name, value in values.items() for part in (f"--{name}", value)]


HEADER = "date\tproject\tlink\tlevel\tproposed\tanswer\treason\tchecked\n"


def checked_space(base, start="Change:", before=None):
    """A workspace with a checked checkpoint and no transcripts, and the log as `before`."""
    space = Workspace(base, complete(start))
    done = space.run("check", space.folder)
    assert done.returncode == 0, done.stdout + done.stderr
    for root, _, names in os.walk(space.config):
        for name in names:
            os.remove(os.path.join(root, name))
    if before is not None:
        write(space.log, before)
    return space


def logged(space, start="Change:", answer="yes", reason="small enough", before=HEADER, project="Sync", folder=None,
           **env):
    """Problems of one `log` run that should add one row after `before`."""
    first = row_of(start)[0]
    level, proposed = first.split(": ", 1)
    days = [datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")]
    done = space.run("log", folder or space.folder, *flags_of(answer=answer, reason=reason, project=project), **env)
    days.append(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"))
    problems = compare(done, 0, out=f"logged {level} ({answer}) in {space.log}\n")
    checked = digest(complete(start))[:12]
    clean = re.sub(r"[\t\r\n]", " ", reason).strip()
    rows = [before + f"{day}\tSync\thttps://example.test/u/1\t{level}\t{proposed}\t{answer}\t{clean}\t{checked}\n"
            for day in days]
    if contents(space.log) not in rows:
        problems.append(f"log {contents(space.log)!r}, want {rows[0]!r}")
    return problems


def log_creates_the_file_and_appends(base):
    space = checked_space(base)
    problems = logged(space, CLAUDE_CODE_SESSION_ID=None)
    problems += logged(space, answer="changes", reason="split it", before=contents(space.log))
    return problems + logged(space, answer="no", reason="not now", before=contents(space.log))


def log_takes_level_and_proposed_from_the_first_line(base):
    problems = []
    for number, (first, _, _) in enumerate(TABLE):
        start = first[:first.index(":") + 1]
        problems += logged(checked_space(os.path.join(base, str(number)), start), start)
    return problems


def log_keeps_each_cell_on_one_line(base):
    return logged(checked_space(base), reason="too\tbig,\r\nfor now\n", project=" Sync\n")


def log_works_with_no_review_and_no_config(base):
    space = checked_space(base)
    os.remove(space.path("review.json"))
    return logged(space, CLAUDE_CONFIG_DIR=os.path.join(base, "nowhere"), CLAUDE_CODE_SESSION_ID=None)


def log_writes_the_header_into_an_empty_file(base):
    return logged(checked_space(base, before=""))


def log_does_not_glue_a_row_to_an_unfinished_line(base):
    space = checked_space(base, before=HEADER + "old row")
    return logged(space, before=HEADER + "old row\n")


def log_refuses(space, code, out="", err=""):
    before = contents(space.log)
    problems = compare(space.run("log", space.folder, *flags_of()), code, out, err)
    if contents(space.log) != before:
        problems.append(f"log changed to {contents(space.log)!r}")
    return problems


def log_refuses_another_header(base):
    problems = []
    for number, header in enumerate(("date\tproject\n", HEADER.replace("\n", "\tmore\n"), "\n")):
        space = checked_space(os.path.join(base, str(number)), before=header)
        problems += log_refuses(space, 2, err=refusal(f"{space.log} has another header"))
    return problems


def log_refuses_text_changed_since_the_stamp(base):
    problems = []
    for number, (name, content) in enumerate((("checkpoint.md", complete().text + "more\n"), ("plan.json", PLAN))):
        space = checked_space(os.path.join(base, str(number)))
        write(space.path(name), content)
        problems += log_refuses(space, 1, out=findings(["text changed since the stamp: run check again"]))
    return problems


def log_needs_a_stamp(base):
    space = Workspace(base, complete())
    return log_refuses(space, 1, out=findings(["no stamp: run check first"]))


def log_refuses_a_stamp_it_cannot_read(base):
    problems = []
    partial = json.dumps({"checkpoint": CHANGE, "hash": digest(complete())})
    for number, (stamp, reason) in enumerate((
            ("{oops", "stamp.json: not JSON"), ("[]", "stamp.json: not an object"),
            (partial, "stamp.json: checkpoint, hash and checked are not all strings"))):
        space = checked_space(os.path.join(base, str(number)))
        write(space.path("stamp.json"), stamp)
        problems += log_refuses(space, 2, err=refusal(reason))
    return problems


def a_crash_of_shape_check_is_not_a_clean_plan(base):
    plan = json.dumps({"tickets": [{"key": "A" + "1" * 5000}]})
    space = Workspace(base, complete("Level 2:", plan=plan))
    done = space.run("check", space.folder)
    # The reason is Python's own last line, whose words differ between versions.
    problems = [] if (done.returncode, done.stdout) == (2, "") else [f"exit {done.returncode}, stdout {done.stdout!r}"]
    if not done.stderr.startswith("checkpoint: plan.json: ValueError: ") or done.stderr.count("\n") != 1:
        problems.append(f"stderr {done.stderr!r}")
    if os.path.exists(space.path("stamp.json")):
        problems.append("a stamp was written")
    return problems


def log_appends_under_a_crlf_header(base):
    header = HEADER.replace("\n", "\r\n")
    return logged(checked_space(base, before=header), before=header)


def log_prints_a_path_an_ascii_stdout_cannot_hold(base):
    space = checked_space(os.path.join(base, "\u00e9"))
    done = space.run("log", space.folder, *flags_of(), PYTHONIOENCODING="ascii")
    problems = compare(done, 0, out=f"logged Change (yes) in {space.log}\n".replace("\u00e9", r"\xe9"))
    if (contents(space.log) or "").count("\n") != 2:
        problems.append(f"log {contents(space.log)!r}, want the header and one row")
    return problems


def the_readme_lists_this_test(base):
    tests = contents(README).split("\n## Tests\n")[1].split("```")[1].splitlines()
    return [] if "python3 scripts/test_checkpoint.py" in tests else ["the README's test list does not name this file"]


FUNCTIONS = [
    hash_prints_the_sha256, the_config_defaults_to_the_home_folder, a_link_to_the_shape_folder_is_followed,
    a_link_to_another_folders_pstack_rails_logs_there, a_link_to_a_store_with_another_name_keeps_the_workspace,
    a_link_at_shapes_keeps_the_workspace, a_store_with_another_name_names_no_workspace,
    dot_dot_after_a_link_does_not_point_at_another_folder, the_workspace_is_read_from_the_folder_alone,
    only_a_shape_folder_is_taken, a_missing_checkpoint_refuses_hash_and_log, bad_arguments_are_refused,
    log_creates_the_file_and_appends, log_takes_level_and_proposed_from_the_first_line,
    log_keeps_each_cell_on_one_line, log_works_with_no_review_and_no_config,
    log_writes_the_header_into_an_empty_file, log_does_not_glue_a_row_to_an_unfinished_line,
    log_refuses_another_header, log_refuses_text_changed_since_the_stamp, log_needs_a_stamp,
    log_refuses_a_stamp_it_cannot_read, a_crash_of_shape_check_is_not_a_clean_plan, log_appends_under_a_crlf_header,
    log_prints_a_path_an_ascii_stdout_cannot_hold, the_readme_lists_this_test,
]

ROWS = [*playbook_rows(), *diagram_rows(), *PARSING_ROWS, *REVIEWER_ROWS, *UNREADABLE_ROWS, *PRINTING_ROWS]
CASES = ([(row.name, lambda base, row=row: check_row(row, base)) for row in ROWS]
         + [(function.__name__.replace("_", " "), function) for function in FUNCTIONS])

failed = 0
for name, case in CASES:
    with tempfile.TemporaryDirectory() as base:
        try:
            problems = case(os.path.realpath(base))
        except Exception as error:
            problems = [f"{type(error).__name__}: {error}"]
    if problems:
        failed += 1
        print(f"FAIL {name}: " + "; ".join(problems))
print(f"{len(CASES) - failed}/{len(CASES)} pass")
sys.exit(1 if failed else 0)
