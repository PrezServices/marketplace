#!/usr/bin/env python3
"""Tests for hooks/premise-gate.py: drives the hook as a subprocess with JSON events inside
a throwaway workspace and git repo. Add a case with every change to the gate.

Run: python3 hooks/test_premise_gate.py
"""
import importlib.util, io, json, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.join(HERE, "premise-gate.py")
DECIDE = os.path.join(os.path.dirname(HERE), "scripts", "decide")
sys.path.insert(0, HERE)
from _decisions import HEADER, read_rows

ENV = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
       "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}

failed = 0
total = 0


def check(name, ok, detail=""):
    global failed, total
    total += 1
    if not ok:
        failed += 1
        print(f"FAIL: {name} {detail}")


class World:
    """A configured workspace holding tickets/b/decisions.tsv and tickets/b/repo, a git repo."""

    def __init__(self, configured=True, pre_push=None):
        self.ws = os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-premise-"))
        if configured:
            os.makedirs(os.path.join(self.ws, ".pstack-rails"))
            open(os.path.join(self.ws, ".pstack-rails", "config.md"), "w").close()
        self.ticket = os.path.join(self.ws, "tickets", "b")
        self.repo = os.path.join(self.ticket, "repo")
        os.makedirs(self.repo)
        self.log = os.path.join(self.ticket, "decisions.tsv")
        with open(self.log, "w") as handle:
            handle.write(HEADER + "\n")
        subprocess.run(["git", "init", "-q"], cwd=self.repo, env=ENV, check=True)
        if pre_push:
            os.makedirs(os.path.join(self.repo, ".githooks"))
            with open(os.path.join(self.repo, ".githooks", "pre-push"), "w") as handle:
                handle.write(f"#!/bin/sh\nVERIFY_CMD='{pre_push}'\n")

    def fire(self, mode, command, error=None, response=None, cwd=None):
        event = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": cwd or self.repo}
        if error is not None:
            event["error"] = error
        if response is not None:
            event["tool_response"] = response
        done = subprocess.run([sys.executable, GATE, mode], input=json.dumps(event), capture_output=True, text=True,
                              env={**ENV, "CLAUDE_PROJECT_DIR": self.ws})
        assert done.returncode == 0, done.stderr
        return done.stdout

    def fail(self, output, command="make verify"):
        return self.fire("fail", command, error="Exit code 1\n" + output)

    def blocked(self, command="make verify"):
        out = self.fire("pre", command)
        return json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"] if '"deny"' in out else None

    def state(self):
        common = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=self.repo,
                                capture_output=True, text=True, env=ENV).stdout.strip()
        path = os.path.join(common, "premise-gate.json")
        return json.load(open(path)).get(self.repo) if os.path.isfile(path) else None

    def add_premise(self, time_text):
        with open(self.log, "a") as handle:
            handle.write(f"{time_text}\tpremise\tthe shared assumption\tran a check\tnext\n")


A = " FAIL  src/a.test.ts > parses > handles empty (12ms)\n FAIL  src/b.test.ts > reads\n"
B = " FAIL  src/c.test.ts > other\n"

# One failure: the next run is allowed.
w = World()
w.fail(A)
check("one failure allows the next run", w.blocked() is None, str(w.state()))

# Two identical failures: the third run is blocked, with the ids and the way out.
w.fail(A.replace("(12ms)", "(15ms)"))
reason = w.blocked() or ""
check("two identical failures block", bool(reason) and reason.startswith("premise-gate: blocked."), str(reason))
check("block names the first ids", "src/a.test.ts > parses > handles empty" in reason and "src/b.test.ts > reads" in reason, str(reason))
check("block points at the principle and decide", "principle-attack-the-premise/SKILL.md" in reason and "scripts/decide premise" in reason, str(reason))
check("block names the log the gate reads", f"--log {w.log}" in reason, str(reason))
check("blocked_since recorded", bool((w.state() or {}).get("blocked_since")), str(w.state()))
check("state keyed by repo top", (w.state() or {}).get("streak") == 2, str(w.state()))
check("every verify form is gated", all(w.blocked(c) for c in (
    "cd " + w.repo + " && make verify", "pnpm run verify", "npm verify", "sh .githooks/pre-push --verify",
    "scripts/check --ticket b", "FOO=1 make verify")))
# A different failing set restarts the streak.
w.fail(B)
check("fail A then B is not blocked", w.blocked() is None, str(w.state()))
check("streak restarts at one", (w.state() or {}).get("streak") == 1, str(w.state()))

# A premise row older than the last failure keeps it blocked; a newer one lets it through.
w = World()
w.fail(A)
w.fail(A)
w.add_premise("2000-01-01T00:00:00Z")
check("older premise row still blocks", w.blocked() is not None)
w.add_premise("2099-01-01T00:00:00Z")
check("newer premise row unblocks", w.blocked() is None)

# The same through the real CLI, and a third identical failure blocks again until a newer row.
w = World()
w.fail(A)
w.fail(A)
check("blocked before the row", w.blocked() is not None)
time.sleep(1.1)
done = subprocess.run([DECIDE, "premise", "the shared assumption", "the check, and its result", "next step", "--log", w.log],
                      capture_output=True, text=True, env=ENV)
check("decide wrote the premise row", done.returncode == 0 and read_rows(w.log)[-1]["unit"] == "premise", done.stderr)
check("decide row unblocks", w.blocked() is None)
time.sleep(1.1)
w.fail(A)
check("third identical failure blocks again", w.blocked() is not None, str(w.state()))
time.sleep(1.1)
subprocess.run([DECIDE, "premise", "p2", "c2", "n2", "--log", w.log], capture_output=True, text=True, env=ENV)
check("a newer row unblocks again", w.blocked() is None)

# A pass resets the streak.
w = World()
w.fail(A)
w.fail(A)
w.fire("post", "make verify", response={"stdout": "ok", "stderr": "", "interrupted": False})
check("pass resets", w.blocked() is None and (w.state() or {}).get("streak") == 0, str(w.state()))
w.fail(A)
check("failure after a pass counts from one", w.blocked() is None and (w.state() or {}).get("streak") == 1, str(w.state()))

# PostToolUse with a non-zero exit code counts as a failure.
w = World()
w.fire("post", "make verify", response={"stdout": A, "stderr": "", "exit_code": 2})
w.fire("post", "make verify", response={"stdout": A, "stderr": "", "exitCode": 1})
check("non-zero post counts as failure", w.blocked() is not None, str(w.state()))

# Quoted text and heredoc bodies are not commands: after two failures none of these is a verify run.
w = World()
w.fail(A)
w.fail(A)
HEREDOC_PR = "gh pr create --draft --title t --body \"$(cat <<'EOF'\n## Verification\n```\nmake verify\nok\n```\nEOF\n)\""
check("quoted and heredoc text is not a verify run", all(w.blocked(c) is None for c in (
    'git commit -m "fix; make verify passes now"', DECIDE + ' premise "p" "ran grep; make verify still fails" "next"',
    "scripts/decide premise p c n", HEREDOC_PR, "cat <<EOF > notes.md\nmake verify\nEOF", 'echo "a && scripts/check"',
    'grep "make verify" Makefile')), str(w.state()))
check("a quoted segment is still blocked when real", w.blocked('git commit -m "x"; make verify') is not None
      and w.blocked("make verify\nls") is not None and w.blocked("(make verify)") is not None)
w.fire("post", HEREDOC_PR, response={"stdout": "https://github.com/x/y/pull/1", "stderr": "", "interrupted": False})
check("a heredoc PR create does not reset the streak", (w.state() or {}).get("streak") == 2 and w.blocked() is not None, str(w.state()))
check("an unbalanced quote lets the call through", w.blocked('echo "make verify') is None)

# A run that hides the verify command's exit status is not a pass.
w = World()
PIPED = "make verify 2>&1 | tail -20"
for _ in range(2):
    w.fire("post", PIPED, response={"stdout": A, "stderr": "", "interrupted": False})
check("two piped failing runs block the third", w.blocked(PIPED) is not None, str(w.state()))
w.fire("post", PIPED, response={"stdout": "all 12 tests passed", "stderr": "", "interrupted": False})
check("a piped run with no failing ids changes nothing", (w.state() or {}).get("streak") == 2, str(w.state()))
for command in ("make verify || true", "make verify; echo done", "make verify | head", "make verify &"):
    v = World()
    v.fire("post", command, response={"stdout": A, "stderr": "", "interrupted": False})
    v.fire("post", command, response={"stdout": A, "stderr": "", "interrupted": False})
    check(f"masked run counts its failure: {command}", (v.state() or {}).get("streak") == 2, str(v.state()))
v = World()
v.fail(A)
v.fail(A)
v.fire("post", "make verify && echo ok", response={"stdout": "ok", "stderr": "", "interrupted": False})
check("verify && more is a known pass", (v.state() or {}).get("streak") == 0, str(v.state()))
v.fail(A)
v.fail(A)
v.fire("post", "make verify;", response={"stdout": "ok", "stderr": "", "interrupted": False})
check("a trailing semicolon hides nothing", (v.state() or {}).get("streak") == 0, str(v.state()))
v.fail(A)
v.fail(A)
v.fire("post", PIPED, response={"stdout": "ok", "stderr": "", "interrupted": False})
check("a piped pass is not a reset", (v.state() or {}).get("streak") == 2, str(v.state()))
v.fire("post", "make verify", response={"stdout": "ok", "stderr": ""})
check("a plain post with no exit code still resets", (v.state() or {}).get("streak") == 0, str(v.state()))

# A backgrounded run has no result yet: it changes nothing.
w = World()
w.fail(A)
w.fire("post", "make verify", response={"backgroundTaskId": "b1", "stdout": "", "stderr": ""})
w.fire("post", "make verify", response={"background_task_id": "b2", "stdout": "", "stderr": ""})
check("a backgrounded post changes nothing", (w.state() or {}).get("streak") == 1, str(w.state()))
w.fail(A)
check("fail, backgrounded post, fail blocks", w.blocked() is not None, str(w.state()))

# An interrupted run, as a failure or as a post, changes nothing.
w = World()
w.fail(A)
w.fire("fail", "make verify", error="Exit code 1\n" + A, response={"interrupted": True})
w.fire("fail", "make verify", error="Interrupted\n" + A)  # no flag: counts
check("an unflagged failure counts", (w.state() or {}).get("streak") == 2, str(w.state()))
before = w.state()
w.fire("fail", "make verify", error="Interrupted\n" + A, response={"interrupted": True})
w.fire("post", "make verify", response={"stdout": "", "stderr": "", "interrupted": True})
event = {"tool_name": "Bash", "tool_input": {"command": "make verify"}, "cwd": w.repo, "error": A, "is_interrupt": True}
subprocess.run([sys.executable, GATE, "fail"], input=json.dumps(event), capture_output=True, text=True, env={**ENV, "CLAUDE_PROJECT_DIR": w.ws})
check("interrupted runs change nothing", w.state() == before, f"{before} -> {w.state()}")

# With no log the block says where to create it, for a ticket checkout and for a plain repo.
w = World()
os.remove(w.log)
w.fail(A)
w.fail(A)
reason = w.blocked() or ""
check("no log: the block names where to create it", f"--log {w.log}" in reason and "does not exist yet" in reason, reason)

# A command that is not a verify run is never blocked and never counted.
w = World()
w.fail(A)
w.fail(A)
check("non-verify command passes", all(w.blocked(c) is None for c in (
    "git status", 'git commit -m "make verify is slow"', "echo scripts/check", "pnpm test", "ls .githooks/pre-push")))
w.fail(A, command="pnpm test")
check("non-verify failure not counted", (w.state() or {}).get("streak") == 2, str(w.state()))

# The repo's own VERIFY_CMD counts as a verify run.
w = World(pre_push="./gate.sh --all")
w.fail(A, command="./gate.sh --all")
w.fail(A, command="cd " + w.repo + " && ./gate.sh --all")
check("VERIFY_CMD is a verify run", w.blocked("./gate.sh --all") is not None, str(w.state()))
check("a different command is not", w.blocked("./other.sh") is None)

# Output with no test ids falls back to its last lines, digits removed.
w = World()
w.fail("building\nstep 1 of 9\ncompile error at line 41\n")
w.fail("building\nstep 2 of 9\ncompile error at line 57\n")
check("no ids: tail without digits matches", w.blocked() is not None, str(w.state()))

# Not a configured workspace: nothing is counted or blocked.
w = World(configured=False)
w.fail(A)
w.fail(A)
check("unconfigured workspace passes", w.blocked() is None and w.state() is None, str(w.state()))

# Signature extraction per runner.
sys.stdin = io.StringIO("")
spec = importlib.util.spec_from_file_location("premise_gate", GATE)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
sys.stdin = sys.__stdin__
SIG = [
    ("vitest", " FAIL  a.test.ts > s > t (5ms)\n × other case 12ms\n", "a.test.ts > s > t\nother case"),
    ("pytest", "FAILED tests/x.py::test_a - AssertionError: no\nFAILED tests/x.py::test_b\n", "tests/x.py::test_a\ntests/x.py::test_b"),
    ("node", "not ok 3 - handles input\nok 4 - fine\n", "handles input"),
    ("unittest", "FAIL: test_x (mod.Case)\nERROR: test_y (mod.Case)\n", "test_x (mod.Case)\ntest_y (mod.Case)"),
    ("check", "FAIL repo typecheck\nPASS repo test\n", "repo typecheck"),
    ("plugin tests", "FAIL no-force-push: {'command': 'git push'} in . (configured): want deny=True\n",
     "no-force-push: {'command': 'git push'} in . (configured): want deny=True"),
    ("ansi", "\x1b[31m FAIL \x1b[39m a.test.ts > t\n", "a.test.ts > t"),
    ("sha", "FAIL: test_sha (mod.Case) at 0123abc4\n", "test_sha (mod.Case) at <sha>"),
    ("sorted and unique", "FAIL b\nFAIL a\nFAIL b\n", "a\nb"),
]
for name, text, want in SIG:
    check(f"signature {name}", gate.signature(text) == want, repr(gate.signature(text)))

print(f"{total - failed}/{total} pass")
sys.exit(1 if failed else 0)
