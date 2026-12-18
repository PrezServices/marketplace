#!/usr/bin/env python3
"""PreToolUse hook on Bash: a PR that is created ready, marked ready or merged carries its
verification output.

Denies `gh pr create` (unless --draft), `gh pr ready` (unless --undo) and `gh pr merge` when
the PR body has no `## Verification` section (a `###` heading counts, in any case) holding a
fenced code block with at least one non-blank line: the output of what was run, not a claim.
A draft PR opens without one, so work can be pushed and shown early.

For `create` the body is the one on the command line (--body, -b, --body-file, -F). For `ready`
and `merge` it is read with `gh pr view <target> --json body`, so the gate checks what the PR
says now. `gh` is `$PSTACK_RAILS_GH` when that is set (tests use it).
"""
import os, re, shlex, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import cwd, deny, inp, tool

PLUGIN_ROOT = os.environ.get("CLAUDE_PLUGIN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(PLUGIN_ROOT, "templates", "pull_request.md")
OPERATORS = {";", "&&", "||", "|", "&", "(", ")", "\n"}
ENV_ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
HEREDOC = re.compile(r"\A\$\(\s*cat\s+<<-?\s*(['\"]?)(\w+)\1[^\n]*\n(.*?)\n\s*\2\s*\)\s*\Z", re.S)
BODY_FLAGS = ("--body", "-b")
FILE_FLAGS = ("--body-file", "-F")
VALUE_FLAGS = {"-R", "--repo", "-t", "--title", "-b", "--body", "-F", "--body-file", "-B", "--base", "-H", "--head",
               "-a", "--assignee", "-l", "--label", "-m", "--milestone", "-p", "--project", "-r", "--reviewer",
               "--template", "-A", "--author-email", "-s", "--subject", "--match-head-commit"}


def tokens_of(command):
    """The command as words, with the shell's operators as words of their own."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    return list(lexer)


def segments_of(command):
    try:
        tokens = tokens_of(command)
    except ValueError:
        tokens = command.split()
    segment, out = [], []
    for token in tokens:
        if token in OPERATORS or set(token) <= set(";&|()"):
            out.append(segment)
            segment = []
        else:
            segment.append(token)
    out.append(segment)
    return [s for s in out if s]


def verification_output(body):
    """True when the body has a Verification section (## or ###) with a non-blank fenced code block.
    HTML comments are dropped first: the template's fill hints hold a fence that is not output."""
    body = HTML_COMMENT.sub("", body)
    level, fence, block_has_text, found = None, None, False, False
    for line in body.splitlines():
        marker = FENCE.match(line)
        if fence:
            if marker and marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence) and not line.strip().strip(fence[0]):
                fence = None
                if level and block_has_text:
                    found = True
            elif line.strip():
                block_has_text = True
            continue
        if marker:
            fence, block_has_text = marker.group(1), False
            continue
        heading = HEADING.match(line)
        if heading:
            depth = len(heading.group(1))
            if level and depth <= level:
                level = None
            if not level and depth in (2, 3) and heading.group(2).strip().lower() == "verification":
                level = depth
    return found


def blocked(reason):
    deny(f"pr-verification: blocked. {reason} Fill the PR's Verification section from {TEMPLATE}: one fenced block of "
         "real output per method that ran (the command, then what it printed). A check that could not run is written "
         "`inconclusive`, with the reason, under Not verified; it is never a pass. "
         "`gh pr create --draft` opens a draft with none, and `gh pr ready` then checks it.")


def option_value(args, names):
    """The value of the first of `names` in args (`--body x`, `--body=x`, `-b x`), else None."""
    for i, arg in enumerate(args):
        for name in names:
            if arg == name and i + 1 < len(args):
                return args[i + 1]
            if arg.startswith(name + "=") and name.startswith("--"):
                return arg[len(name) + 1:]
    return None


def create_body(args, here):
    """(body text, problem) of a `gh pr create` command."""
    inline = option_value(args, BODY_FLAGS)
    if inline is not None:
        match = HEREDOC.match(inline.strip())
        return (match.group(3) if match else inline), None
    path = option_value(args, FILE_FLAGS)
    if path is not None:
        if path == "-":
            return None, "The body comes from stdin (`-F -`), so it cannot be checked."
        try:
            with open(os.path.join(here, os.path.expanduser(path)), encoding="utf-8") as handle:
                return handle.read(), None
        except OSError:
            return None, f"The body file {path} cannot be read."
    if any(arg in ("-f", "--fill", "--fill-first", "--fill-verbose") for arg in args):
        return None, "The body is filled from the commits (`--fill`), so it has no Verification section."
    return None, "The command gives no body (`--body` or `--body-file`)."


def view_body(action_args, here):
    """(body text, problem) of an existing PR, read with gh."""
    target, repo, i = [], [], 0
    while i < len(action_args):
        arg = action_args[i]
        if arg in ("-R", "--repo") and i + 1 < len(action_args):
            repo = ["-R", action_args[i + 1]]
            i += 2
        elif arg.startswith("--repo="):
            repo = ["-R", arg[len("--repo="):]]
            i += 1
        elif arg in VALUE_FLAGS:
            i += 2
        elif arg.startswith("-"):
            i += 1
        else:
            target.append(arg)
            i += 1
    gh = shlex.split(os.environ.get("PSTACK_RAILS_GH") or "gh")
    try:
        done = subprocess.run(gh + ["pr", "view", *target[:1], *repo, "--json", "body", "-q", ".body"], cwd=here,
                              capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None, "`gh pr view` could not run, so the PR body could not be read."
    if done.returncode:
        return None, "The PR body could not be read (`gh pr view` failed" + (f": {done.stderr.strip()[:200]}" if done.stderr.strip() else "") + ")."
    return done.stdout, None


def check(segment, here):
    words = list(segment)
    while words and ENV_ASSIGNMENT.match(words[0]):
        words.pop(0)
    if len(words) < 3 or os.path.basename(words[0]) != "gh" or words[1] != "pr" or words[2] not in ("create", "ready", "merge"):
        return
    action, args = words[2], words[3:]
    if action == "create":
        if "--draft" in args or "-d" in args:
            return
        body, problem = create_body(args, here)
    elif action == "ready":
        if "--undo" in args:
            return
        body, problem = view_body(args, here)
    else:
        body, problem = view_body(args, here)
    if problem:
        blocked(problem)
    if not verification_output(body or ""):
        blocked("The PR body has no `## Verification` section holding a fenced code block with the output of what was run.")


def main():
    if tool != "Bash":
        return
    command = inp.get("command", "") or ""
    if not re.search(r"\bgh\b.*\bpr\b.*\b(?:create|ready|merge)\b", command, re.S):
        return
    here = cwd
    for segment in segments_of(command):
        if segment[0] == "cd" and len(segment) > 1:
            here = os.path.normpath(os.path.join(here, os.path.expanduser(segment[1])))
            continue
        check(segment, here)


try:
    main()
except Exception:
    pass
