#!/usr/bin/env python3
"""Tests for hooks/pr-verification.py: runs the hook on sample `gh pr` commands inside a
throwaway workspace, with a fake gh that prints a chosen PR body. Add a case with every
rule change.

Run: python3 hooks/test_pr_verification.py
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(HERE, "pr-verification.py")

ROOT = os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-prverif-"))
CONFIGURED = os.path.join(ROOT, "configured")
UNCONFIGURED = os.path.join(ROOT, "unconfigured")
os.makedirs(os.path.join(CONFIGURED, ".pstack-rails"))
open(os.path.join(CONFIGURED, ".pstack-rails", "config.md"), "w").close()
os.makedirs(UNCONFIGURED)

# A fake gh: `pr view` prints $FAKE_GH_BODY, or fails when FAKE_GH_FAIL is set.
FAKE_GH = os.path.join(ROOT, "fake-gh")
with open(FAKE_GH, "w") as handle:
    handle.write('#!/bin/sh\n[ -n "$FAKE_GH_FAIL" ] && { echo "no pull requests found" >&2; exit 1; }\n'
                 'printf "%s" "$FAKE_GH_BODY"\n')
os.chmod(FAKE_GH, 0o755)

FENCE = "```"
GOOD = f"## Why\nx\n\n## Verification\n- `make verify`\n{FENCE}\n12 passed\n{FENCE}\n\n## Not verified\nnone\n"
HEADING_ONLY = "## Why\nx\n\n## Verification\n\n## Not verified\nnone\n"
PROSE_ONLY = "## Verification\nI ran the tests and they pass.\n\n## Not verified\nnone\n"
NO_SECTION = "## Why\nx\n\n## What changed\ny\n"
EMPTY_FENCE = f"## Verification\n{FENCE}\n\n{FENCE}\n"
FENCE_ELSEWHERE = f"## Verification\nprose\n\n## Not verified\n{FENCE}\nout\n{FENCE}\n"
H3 = f"### verification\n{FENCE}sh\nok\n{FENCE}\n"
UNDER_H2_WITH_SUBHEADING = f"## Verification\n### Method one\n{FENCE}\nok\n{FENCE}\n## Not verified\nnone\n"
HEADING_IN_FENCE = f"{FENCE}\n## Verification\n{FENCE}\nprose\n"


def run(command, body=None, fail=False, root=CONFIGURED, cwd=None):
    event = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": cwd or root}
    env = {**os.environ, "CLAUDE_PROJECT_DIR": root, "PSTACK_RAILS_GH": FAKE_GH, "FAKE_GH_BODY": body or ""}
    env.pop("FAKE_GH_FAIL", None)
    if fail:
        env["FAKE_GH_FAIL"] = "1"
    done = subprocess.run([sys.executable, HOOK], input=json.dumps(event), capture_output=True, text=True, env=env)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)["hookSpecificOutput"]["permissionDecisionReason"] if '"deny"' in done.stdout else None


def write_body(text):
    path = os.path.join(ROOT, "body.md")
    with open(path, "w") as handle:
        handle.write(text)
    return path


def shq(text):
    return "'" + text.replace("'", "'\\''") + "'"


failed = 0
total = 0


def expect(name, reason, deny, contains=None):
    global failed, total
    total += 1
    ok = (reason is not None) == deny and (not contains or (reason and contains in reason))
    if not ok:
        failed += 1
        print(f"FAIL: {name}: want deny={deny}{' with ' + contains if contains else ''}, got {reason!r}")


# gh pr create: the body is on the command line.
expect("create with verification output", run(f"gh pr create --title t --body {shq(GOOD)}"), False)
expect("create -b", run(f"gh pr create -t t -b {shq(GOOD)}"), False)
expect("create --body=", run(f"gh pr create --body={shq(GOOD)}"), False)
expect("create h3 verification", run(f"gh pr create --body {shq(H3)}"), False)
expect("create sub-heading under verification", run(f"gh pr create --body {shq(UNDER_H2_WITH_SUBHEADING)}"), False)
expect("create heredoc body", run(f"gh pr create --title t --body \"$(cat <<'EOF'\n{GOOD}EOF\n)\""), False)
expect("create body with && inside", run(f"cd . && gh pr create --body {shq(GOOD + 'a && b; c')} && echo done"), False)
expect("create no section", run(f"gh pr create --body {shq(NO_SECTION)}"), True, "pr-verification: blocked.")
expect("create heading only", run(f"gh pr create --body {shq(HEADING_ONLY)}"), True, "pr-verification: blocked.")
expect("create prose only", run(f"gh pr create --body {shq(PROSE_ONLY)}"), True, "pr-verification: blocked.")
expect("create empty fence", run(f"gh pr create --body {shq(EMPTY_FENCE)}"), True)
expect("create fence under another heading", run(f"gh pr create --body {shq(FENCE_ELSEWHERE)}"), True)
expect("create heading inside a fence", run(f"gh pr create --body {shq(HEADING_IN_FENCE)}"), True)
expect("create no body", run("gh pr create --title t"), True, "no body")
expect("create --fill", run("gh pr create --fill"), True, "--fill")
expect("create body from stdin", run("cat b.md | gh pr create -F -"), True, "stdin")
reason = run(f"gh pr create --body {shq(NO_SECTION)}")
expect("deny names the template and inconclusive", reason, True, "templates/pull_request.md")
expect("deny says inconclusive", reason, True, "inconclusive")

# The unfilled template is not verification output: its hint comment holds a fence.
TEMPLATE = os.path.join(os.path.dirname(HERE), "templates", "pull_request.md")
expect("unfilled template body-file is denied", run(f"gh pr create --title t --body-file {TEMPLATE}"), True, "pr-verification: blocked.")
AFTER_COMMENT = (f"## Verification\n<!-- hint\n{FENCE}\nexample\n{FENCE}\n-->\n- `make verify`\n{FENCE}\n12 passed\n{FENCE}\n\n"
                 "## Not verified\nnone\n")
COMMENT_ONLY = f"## Verification\n<!-- {FENCE}\nx\n{FENCE} -->\n"
expect("filled section after a comment passes", run(f"gh pr create --body {shq(AFTER_COMMENT)}"), False)
expect("a fence inside a comment alone is denied", run(f"gh pr create --body {shq(COMMENT_ONLY)}"), True)

# Drafts open without a Verification section.
expect("draft create", run("gh pr create --draft --title t --body x"), False)
expect("draft create -d", run("gh pr create -d --fill"), False)

# Body file.
expect("body-file with output", run(f"gh pr create --body-file {write_body(GOOD)}"), False)
expect("body-file -F", run(f"gh pr create -F {write_body(GOOD)}"), False)
expect("body-file relative to cwd", run("gh pr create -F body.md", cwd=ROOT), False)
expect("body-file without output", run(f"gh pr create --body-file {write_body(NO_SECTION)}"), True)
expect("body-file missing", run(f"gh pr create --body-file {ROOT}/nope.md"), True, "cannot be read")

# ready and merge read the PR as it is now.
expect("merge with output", run("gh pr merge 5 --squash", body=GOOD), False)
expect("merge without output", run("gh pr merge 5 --squash", body=NO_SECTION), True, "pr-verification: blocked.")
expect("merge target and repo", run("gh pr merge https://github.com/o/r/pull/5 -R o/r --squash --delete-branch", body=GOOD), False)
expect("merge --subject does not hide the body check", run("gh pr merge 5 --subject s --body 'b'", body=NO_SECTION), True)
expect("merge unreadable body", run("gh pr merge 5", fail=True), True, "could not be read")
expect("ready with output", run("gh pr ready 5", body=GOOD), False)
expect("ready without output", run("gh pr ready 5", body=PROSE_ONLY), True)
expect("ready --undo", run("gh pr ready 5 --undo", body=NO_SECTION), False)
expect("cd then merge", run(f"cd {ROOT} && gh pr merge 5", body=NO_SECTION), True)

# Everything else passes.
expect("pr view", run("gh pr view 5", body=NO_SECTION), False)
expect("pr checks", run("gh pr checks 5", body=NO_SECTION), False)
expect("echo mentioning it", run("echo gh pr merge 5", body=NO_SECTION), False)
expect("git push", run("git push -u origin HEAD"), False)
expect("unconfigured workspace", run("gh pr merge 5", body=NO_SECTION, root=UNCONFIGURED), False)
expect("unconfigured create", run("gh pr create --fill", root=UNCONFIGURED), False)

print(f"{total - failed}/{total} pass")
sys.exit(1 if failed else 0)
