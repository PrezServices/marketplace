#!/usr/bin/env python3
"""Hook on Bash (PreToolUse, PostToolUse, PostToolUseFailure): the premise gate.

Usage: premise-gate.py pre|post|fail

A repo's verify command failing twice in a row on the same tests means the next fix
shares a premise with the last. The gate counts those failures and, on the third run,
refuses the verify command until the session has logged the premise it tested
(`scripts/decide premise ...`) in the decision log, with a time after the last failure.

- post: a verify run that passed resets the streak.
- fail: a verify run that failed records its signature (the sorted failing test ids) and
  counts the streak: the same signature again adds one, a different one restarts at one.
- pre: a verify run with a streak of two or more is denied unless the log has a `premise`
  row newer than the last failure.

State lives in <git-common-dir>/premise-gate.json, keyed by the repo's top folder.
Acts only in a workspace /pstack-rails:setup configured. A bug in this hook lets the call
through: it never wedges a session.
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _decisions import find_log, now, parse_time, read_rows
from _pstack import configured, newest_pstack, project_root

STATE_FILE = "premise-gate.json"
ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
SEGMENTS = re.compile(r"\|\||&&|;|\||\n")
VERIFY_SEGMENT = [re.compile(p) for p in (
    r"^(?:(?:\S*/)?(?:sh|bash)\s+)?(?:\S*/)?\.githooks/pre-push\s+--verify\b",
    r"^make\s+(?:-\S+\s+)*verify\b",
    r"^(?:pnpm|npm)\s+(?:run\s+)?verify\b",
    r"^(?:\S*/)?scripts/check\b",
)]
ENV_ASSIGNMENT = re.compile(r"^(?:[A-Za-z_][A-Za-z0-9_]*=\S*\s+)+")

FAIL_LINES = [re.compile(p) for p in (
    r"^\s*FAIL:?\s+(\S.*)$",              # vitest, scripts/check, these plugins' tests, unittest FAIL:
    r"^\s*ERROR:\s+(\S+\s+\(.+\))\s*$",   # unittest ERROR: test (module.Class)
    r"^\s*[×✗✘]\s+(\S.*)$",               # vitest and jest cases
    r"^\s*FAILED\s+(\S+)",                # pytest
    r"^\s*not ok\s+\d+\s+-\s+(\S.*)$",    # node --test, TAP
)]
DURATION = re.compile(r"[\(\[]?\b\d+(?:\.\d+)?\s*(?:ms|s|m)\b[\)\]]?")
HEX_SHA = re.compile(r"\b[0-9a-f]{7,40}\b")


def run(args, cwd):
    try:
        done = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=20)
        return done.stdout.strip() if done.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def command_dir(command, cwd):
    """The folder the command runs in, following its `cd X` segments."""
    here = cwd
    for segment in SEGMENTS.split(command):
        words = segment.split()
        if len(words) >= 2 and words[0] == "cd":
            here = os.path.normpath(os.path.join(here, os.path.expanduser(words[1].strip("'\""))))
    return here


def repo_verify_command(top):
    try:
        with open(os.path.join(top, ".githooks", "pre-push"), encoding="utf-8") as hook:
            match = re.search(r"^VERIFY_CMD='([^']*)'", hook.read(), re.M)
    except OSError:
        return None
    return " ".join(match.group(1).split()) if match else None


def is_verify_run(command, top):
    """True when a segment of the command, after leading `cd X &&`, is the repo's verify command."""
    verify_cmd = repo_verify_command(top)
    flat = " ".join(command.split())
    if verify_cmd:
        stripped = re.sub(r"^(?:cd\s+\S+\s*&&\s*)+", "", flat)
        if stripped == verify_cmd or stripped.startswith(verify_cmd + " "):
            return True
    for segment in SEGMENTS.split(command):
        segment = ENV_ASSIGNMENT.sub("", " ".join(segment.split()))
        if any(pattern.search(segment) for pattern in VERIFY_SEGMENT):
            return True
    return False


def response_text(event):
    parts = [str(event.get("error") or "")]
    response = event.get("tool_response")
    if isinstance(response, dict):
        parts += [str(response.get(key) or "") for key in ("stdout", "stderr", "output", "error", "content")]
    elif isinstance(response, str):
        parts.append(response)
    return "\n".join(parts)


def normalise(text):
    text = DURATION.sub("", text)
    text = HEX_SHA.sub("<sha>", text)
    return " ".join(text.split())


def signature(text):
    """The failing test ids in the output, sorted and unique, one per line; or, when the output
    names none, its last five non-empty lines with digits removed."""
    text = ANSI.sub("", text)
    ids = set()
    for line in text.splitlines():
        for pattern in FAIL_LINES:
            match = pattern.match(line)
            if match:
                name = normalise(re.split(r"\s+-\s+(?=[A-Z]\w*(?:Error|Exception))", match.group(1))[0])
                if name:
                    ids.add(name)
                break
    if ids:
        return "\n".join(sorted(ids))
    tail = [re.sub(r"\d+", "", line).strip() for line in text.splitlines() if line.strip()][-5:]
    return "output: " + " / ".join(tail)


def failed_response(event):
    """True when a PostToolUse payload says the command did not succeed."""
    response = event.get("tool_response")
    if not isinstance(response, dict):
        return False
    if response.get("interrupted"):
        return True
    for key in ("exit_code", "exitCode", "returncode", "returnCode", "code"):
        code = response.get(key)
        if isinstance(code, int) and not isinstance(code, bool) and code != 0:
            return True
    return False


def state_path(top):
    common = run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], top)
    return os.path.join(common, STATE_FILE) if common else None


def load(path):
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=1, sort_keys=True)
    os.replace(tmp, path)


def premise_logged_after(top, since):
    log = find_log(top)
    cutoff = parse_time(since or "")
    if not log or not cutoff:
        return False
    return any(row["unit"] == "premise" and (parse_time(row["time"]) or cutoff) > cutoff for row in read_rows(log))


def deny(reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }))


def block_reason(top, sig):
    plugin_root = os.environ.get("CLAUDE_PLUGIN_ROOT") or os.path.dirname(HERE)
    pstack = newest_pstack() or "<pstack>"
    if sig.startswith("output: "):
        shown = "no test ids in the output: " + sig[len("output: "):][:200]
    else:
        shown = "; ".join([line for line in sig.split("\n") if line][:3])
    where = "" if find_log(top) else (" No decision log exists yet: create tickets/<branch>/decisions.tsv (see "
                                       "implement-task) or pass --log PATH to decide.")
    return (f"premise-gate: blocked. The same tests failed twice in a row ({shown}). Stop rerunning the verify command. "
            f"Read and run the attack-the-premise principle ({pstack}/skills/principle-attack-the-premise/SKILL.md): write down "
            "the one assumption both failed fixes shared and test it directly, with a check that would come out differently "
            f"if it were false. Then log it: {plugin_root}/scripts/decide premise \"<the shared assumption, one sentence>\" "
            f"\"<the check you ran and its result>\" \"<next step>\", and rerun.{where}")


def main(mode):
    event = json.load(sys.stdin)
    if not configured(project_root()) or event.get("tool_name") != "Bash":
        return
    command = (event.get("tool_input") or {}).get("command") or ""
    cwd = os.path.realpath(event.get("cwd") or os.getcwd())
    here = command_dir(command, cwd)
    top = run(["git", "rev-parse", "--show-toplevel"], here) if os.path.isdir(here) else None
    if not top or not is_verify_run(command, top):
        return
    path = state_path(top)
    if not path:
        return
    store = load(path)
    state = store.get(top) if isinstance(store.get(top), dict) else {}
    if mode == "post" and failed_response(event):
        mode = "fail"
    if mode == "post":
        state.update(sig=None, streak=0, blocked_since=None)
    elif mode == "fail":
        sig = signature(response_text(event))
        state["streak"] = state.get("streak", 0) + 1 if state.get("sig") == sig else 1
        state.update(sig=sig, last_fail_at=now())
    elif mode == "pre":
        if state.get("streak", 0) >= 2 and not premise_logged_after(top, state.get("last_fail_at")):
            if not state.get("blocked_since"):
                state["blocked_since"] = now()
                store[top] = state
                save(path, store)
            deny(block_reason(top, state.get("sig") or ""))
        return
    store[top] = state
    save(path, store)


try:
    main(sys.argv[1] if len(sys.argv) > 1 else "")
except Exception:
    pass
