#!/usr/bin/env python3
"""Hook on Bash (PreToolUse, PostToolUse, PostToolUseFailure): the premise gate.

Usage: premise-gate.py pre|post|fail

A repo's verify command failing twice in a row on the same tests means the next fix
shares a premise with the last. The gate counts those failures and, on the third run,
refuses the verify command until the session has logged the premise it tested
(`scripts/decide premise ...`) in the decision log, with a time after the last failure.

- post: a verify run that passed resets the streak. Only a known pass counts: a foreground
  run, not interrupted, with nothing after the verify command that hides its exit status
  (`| tail`, `|| true`, `; echo`, `&`). A piped or masked run whose output holds failing
  test ids is recorded as a failure; any other post leaves the state as it is.
- fail: a verify run that failed records its signature (the sorted failing test ids) and
  counts the streak: the same signature again adds one, a different one restarts at one.
  An interrupted run (timeout, Esc) changes nothing. A run whose output is redirected to a
  file has no test ids to read, so its signature is the output's last lines.
- pre: a verify run with a streak of two or more is denied unless the log has a `premise`
  row newer than the last failure.

State lives in <git-common-dir>/premise-gate.json, keyed by the repo's top folder.
Acts only in a workspace /pstack-rails:setup configured. Commands are read as a shell
would: quoted text and heredoc bodies are never commands, and `scripts/decide` is never a
verify run. A bug in this hook lets the call through: it never wedges a session.
"""
import json, os, re, shlex, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _decisions import find_log, now, parse_time, read_rows
from _pstack import configured, newest_pstack, project_root

STATE_FILE = "premise-gate.json"
ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
PUNCT = set(";&|()<>\n")
OPERATORS = re.compile(r"\|\||&&|\|&|\||;|&|\n|\(|\)")
HEREDOC_MARK = re.compile(r"(?<!<)<<(?!<)-?\s*(['\"]?)([A-Za-z_]\w*)\1")
ENV_WORD = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
VERIFY_SEGMENT = [re.compile(p) for p in (
    r"^(?:(?:\S*/)?(?:sh|bash)\s+)?(?:\S*/)?\.githooks/pre-push\s+--verify\b",
    r"^make\s+(?:-\S+\s+)*verify\b",
    r"^(?:pnpm|npm)\s+(?:run\s+)?verify\b",
    r"^(?:\S*/)?scripts/check\b",
)]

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


def strip_heredocs(command):
    """The command without the bodies of its heredocs: the lines after a `<<WORD` line, up to the
    line that is WORD, are text for another program, not commands."""
    out, waiting = [], []
    for line in command.replace("\\\n", " ").split("\n"):
        if waiting:
            if line.strip() == waiting[0]:
                waiting.pop(0)
            continue
        out.append(line)
        waiting = [match.group(2) for match in HEREDOC_MARK.finditer(line)]
    return "\n".join(out)


def tokens_of(command):
    lexer = shlex.shlex(strip_heredocs(command), posix=True, punctuation_chars="".join(sorted(PUNCT)))
    lexer.whitespace, lexer.commenters, lexer.whitespace_split = " \t\r", "", True
    return list(lexer)


def parse(command):
    """(tokens, segments): the command's tokens, and its simple commands as (words, index of the
    last word in tokens). Quoted text stays inside one word. A command that does not tokenise
    has none."""
    try:
        tokens = tokens_of(command)
    except ValueError:
        return [], []
    segments, words = [], []
    for index, token in enumerate(tokens):
        if set(token) <= PUNCT:
            if "<" in token or ">" in token:
                continue
            if words:
                segments.append((words, index - 1))
                words = []
        else:
            words.append(token)
    if words:
        segments.append((words, len(tokens) - 1))
    return tokens, segments


def command_dir(command, cwd):
    """The folder the command runs in, following its `cd X` segments."""
    here = cwd
    for words, _ in parse(command)[1]:
        if len(words) >= 2 and words[0] == "cd":
            here = os.path.normpath(os.path.join(here, os.path.expanduser(words[1])))
    return here


def repo_verify_command(top):
    try:
        with open(os.path.join(top, ".githooks", "pre-push"), encoding="utf-8") as hook:
            match = re.search(r"^VERIFY_CMD='([^']*)'", hook.read(), re.M)
    except OSError:
        return None
    return match.group(1) if match else None


def hides_status(rest):
    """True when the tokens after a verify command change the command's exit status: a pipe, `||`,
    `;` or a newline with another command after it, or `&`. `&&` does not: a failed verify ends it."""
    pending = False
    for token in rest:
        if set(token) <= PUNCT:
            if "<" in token or ">" in token:
                continue
            ops = OPERATORS.findall(token)
            if "&" in ops:
                return True
            pending = pending or any(op != "&&" for op in ops)
        elif pending:
            return True
    return False


def verify_run(command, top):
    """None when the command is not a verify run. Otherwise "plain" when the verify command's exit
    status is the command's, or "masked" when something after it can hide that status. A verify
    run is the repo's VERIFY_CMD or a known verify form at the start of a segment, after env
    assignments; `scripts/decide` is never one."""
    tokens, segments = parse(command)
    verify_cmd = repo_verify_command(top)
    try:
        want = tokens_of(verify_cmd) if verify_cmd else []
    except ValueError:
        want = []
    for i in range(len(tokens) if want else 0):
        if (i == 0 or set(tokens[i - 1]) <= PUNCT) and tokens[i:i + len(want)] == want:
            return "masked" if hides_status(tokens[i + len(want):]) else "plain"
    for words, last in segments:
        if os.path.basename(words[0]) == "decide":
            continue
        rest = list(words)
        while rest and ENV_WORD.match(rest[0]):
            rest.pop(0)
        if any(pattern.search(" ".join(rest)) for pattern in VERIFY_SEGMENT):
            return "masked" if hides_status(tokens[last + 1:]) else "plain"
    return None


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


def test_ids(text):
    """The failing test ids in the output, as a set."""
    ids = set()
    for line in ANSI.sub("", text).splitlines():
        for pattern in FAIL_LINES:
            match = pattern.match(line)
            if match:
                name = normalise(re.split(r"\s+-\s+(?=[A-Z]\w*(?:Error|Exception))", match.group(1))[0])
                if name:
                    ids.add(name)
                break
    return ids


def signature(text):
    """The failing test ids in the output, sorted and unique, one per line; or, when the output
    names none, its last five non-empty lines with digits removed."""
    ids = test_ids(text)
    if ids:
        return "\n".join(sorted(ids))
    tail = [re.sub(r"\d+", "", line).strip() for line in ANSI.sub("", text).splitlines() if line.strip()][-5:]
    return "output: " + " / ".join(tail)


def exit_failed(event):
    """True when a PostToolUse payload carries a non-zero exit code."""
    response = event.get("tool_response")
    if not isinstance(response, dict):
        return False
    for key in ("exit_code", "exitCode", "returncode", "returnCode", "code"):
        code = response.get(key)
        if isinstance(code, int) and not isinstance(code, bool) and code != 0:
            return True
    return False


def interrupted(event):
    response = event.get("tool_response")
    return bool(event.get("is_interrupt") or (isinstance(response, dict) and response.get("interrupted")))


def backgrounded(event):
    response = event.get("tool_response")
    return isinstance(response, dict) and bool(response.get("backgroundTaskId") or response.get("background_task_id"))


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


def log_target(top):
    """(path, exists): the log the gate reads, or where to create it: tickets/<branch>/decisions.tsv
    (the branch folder holding the repo checkout) for a ticket checkout, else .pstack/decisions.tsv inside the repo."""
    log = find_log(top)
    if log:
        return log, True
    parent = os.path.dirname(top)
    if "tickets" in parent.split(os.sep):
        return os.path.join(parent, "decisions.tsv"), False
    return os.path.join(top, ".pstack", "decisions.tsv"), False


def block_reason(top, sig):
    plugin_root = os.environ.get("CLAUDE_PLUGIN_ROOT") or os.path.dirname(HERE)
    pstack = newest_pstack() or "<pstack>"
    if sig.startswith("output: "):
        shown = "no test ids in the output: " + sig[len("output: "):][:200]
    else:
        shown = "; ".join([line for line in sig.split("\n") if line][:3])
    log, exists = log_target(top)
    where = "" if exists else f" That log does not exist yet; decide creates it at {log}."
    return (f"premise-gate: blocked. The same tests failed twice in a row ({shown}). Stop rerunning the verify command. "
            f"Read and run the attack-the-premise principle ({pstack}/skills/principle-attack-the-premise/SKILL.md): write down "
            "the one assumption both failed fixes shared and test it directly, with a check that would come out differently "
            f"if it were false. Then log it: {plugin_root}/scripts/decide premise \"<the shared assumption, one sentence>\" "
            f"\"<the check you ran and its result>\" \"<next step>\" --log {log}, and rerun. "
            f"The gate reads that log; a row in another one does not lift the block.{where}")


def main(mode):
    event = json.load(sys.stdin)
    if not configured(project_root()) or event.get("tool_name") != "Bash":
        return
    command = (event.get("tool_input") or {}).get("command") or ""
    cwd = os.path.realpath(event.get("cwd") or os.getcwd())
    here = command_dir(command, cwd)
    top = run(["git", "rev-parse", "--show-toplevel"], here) if os.path.isdir(here) else None
    kind = verify_run(command, top) if top else None
    if not kind:
        return
    path = state_path(top)
    if not path:
        return
    store = load(path)
    state = store.get(top) if isinstance(store.get(top), dict) else {}
    if mode == "pre":
        if state.get("streak", 0) >= 2 and not premise_logged_after(top, state.get("last_fail_at")):
            if not state.get("blocked_since"):
                state["blocked_since"] = now()
                store[top] = state
                save(path, store)
            deny(block_reason(top, state.get("sig") or ""))
        return
    if interrupted(event):
        return
    text = response_text(event)
    if mode == "post":
        if backgrounded(event):
            return
        if not (exit_failed(event) or (kind == "masked" and test_ids(text))):
            if kind == "masked":
                return
            state.update(sig=None, streak=0, blocked_since=None)
            store[top] = state
            save(path, store)
            return
    sig = signature(text)
    state["streak"] = state.get("streak", 0) + 1 if state.get("sig") == sig else 1
    state.update(sig=sig, last_fail_at=now())
    store[top] = state
    save(path, store)


try:
    main(sys.argv[1] if len(sys.argv) > 1 else "")
except Exception:
    pass
