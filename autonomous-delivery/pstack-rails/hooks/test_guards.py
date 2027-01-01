#!/usr/bin/env python3
"""Tests for the guard hooks: runs each no-*.py guard on sample tool calls,
inside a throwaway workspace, and checks it denies or passes as expected. Add a
case here with every rule change.

It also checks the worktree commands the plugin ships, in the skills, orders.md
and the refusals: every Bash guard in hooks.json passes them, each is followed by
a step back to the root, and none uses `git -C` or a worktree target outside
<root>/, which a worktree-isolated session refuses.

Run: python3 hooks/test_guards.py
"""
import ast, glob, json, os, re, shlex, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SUB = "server"
SYNC = os.path.join(os.path.dirname(HERE), "scripts", "sync")


def workspace(configured):
    root = os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-test-"))
    with open(os.path.join(root, ".gitmodules"), "w") as gitmodules:
        gitmodules.write(f'[submodule "{SUB}"]\n\tpath = {SUB}\n\turl = ../{SUB}.git\n')
    os.makedirs(os.path.join(root, SUB))
    os.makedirs(os.path.join(root, "tickets", "b", SUB))
    if configured:
        os.makedirs(os.path.join(root, ".pstack-rails"))
        open(os.path.join(root, ".pstack-rails", "config.md"), "w").close()
    return root


CONFIGURED = workspace(True)
UNCONFIGURED = workspace(False)

# (guard, tool, input as a function of the root, cwd relative to the root, workspace, should deny)
CASES = [
    ("no-submodule-edits", "Edit", lambda r: {"file_path": f"{r}/{SUB}/x.ts"}, ".", CONFIGURED, True),
    ("no-submodule-edits", "Edit", lambda r: {"file_path": f"{r}/tickets/b/{SUB}/x.ts"}, ".", CONFIGURED, False),
    ("no-submodule-edits", "Bash", lambda r: {"command": "git commit -m x"}, SUB, CONFIGURED, True),
    ("no-submodule-edits", "Bash", lambda r: {"command": f"git -C {SUB} push"}, ".", CONFIGURED, True),
    ("no-submodule-edits", "Bash", lambda r: {"command": f"cd {SUB} && git add x"}, ".", CONFIGURED, True),
    ("no-submodule-edits", "Bash", lambda r: {"command": f"git -C {SUB} switch main"}, ".", CONFIGURED, True),
    ("no-submodule-edits", "Bash", lambda r: {"command": f"git -C {SUB} merge --ff-only origin/main"}, ".", CONFIGURED, True),
    ("no-submodule-edits", "Bash", lambda r: {"command": SYNC}, ".", CONFIGURED, False),
    ("no-submodule-edits", "Bash", lambda r: {"command": f'"{SYNC}" --pull'}, ".", CONFIGURED, False),
    ("no-submodule-edits", "Bash", lambda r: {"command": f'git pull --ff-only; "{SYNC}" {SUB}'}, ".", CONFIGURED, False),
    ("no-submodule-edits", "Bash", lambda r: {"command": "git status"}, SUB, CONFIGURED, False),
    ("no-sweeping-adds", "Bash", lambda r: {"command": "git add -A"}, ".", CONFIGURED, True),
    ("no-sweeping-adds", "Bash", lambda r: {"command": "git add ."}, ".", CONFIGURED, True),
    ("no-sweeping-adds", "Bash", lambda r: {"command": "git commit -am x"}, ".", CONFIGURED, True),
    ("no-sweeping-adds", "Bash", lambda r: {"command": "git add CLAUDE.md"}, ".", CONFIGURED, False),
    ("no-sweeping-adds", "Bash", lambda r: {"command": f"git -C tickets/b/{SUB} add -A"}, ".", CONFIGURED, False),
    ("no-force-push", "Bash", lambda r: {"command": "git push --force"}, ".", CONFIGURED, True),
    ("no-force-push", "Bash", lambda r: {"command": "git push -f origin x"}, ".", CONFIGURED, True),
    ("no-force-push", "Bash", lambda r: {"command": "git push origin main"}, ".", CONFIGURED, True),
    ("no-force-push", "Bash", lambda r: {"command": "git push -u origin feat/x"}, ".", CONFIGURED, False),
    ("no-force-push", "Bash", lambda r: {"command": "git pull origin main"}, ".", CONFIGURED, False),
    # Not set up with /pstack-rails:setup: every guard passes.
    ("no-submodule-edits", "Edit", lambda r: {"file_path": f"{r}/{SUB}/x.ts"}, ".", UNCONFIGURED, False),
    ("no-sweeping-adds", "Bash", lambda r: {"command": "git add -A"}, ".", UNCONFIGURED, False),
    ("no-force-push", "Bash", lambda r: {"command": "git push --force"}, ".", UNCONFIGURED, False),
]

def run(guard, tool, tool_input, cwd, root):
    event = {"tool_name": tool, "tool_input": tool_input, "cwd": os.path.join(root, cwd)}
    return subprocess.run([sys.executable, os.path.join(HERE, guard + ".py")], input=json.dumps(event),
                          capture_output=True, text=True, env={**os.environ, "CLAUDE_PROJECT_DIR": root})


failed = 0
for guard, tool, make_input, cwd, root, want in CASES:
    tool_input = make_input(root)
    result = run(guard, tool, tool_input, cwd, root)
    got = '"deny"' in result.stdout
    if got != want or result.returncode:
        failed += 1
        label = "configured" if root == CONFIGURED else "unconfigured"
        print(f"FAIL {guard}: {tool_input} in {cwd} ({label}): want deny={want}, got {got} {result.stderr.strip()}")

# What the deny says follows the configured-branch rule: it never sends the session to main, and the
# worktree line takes its base from the sync.
TEXTS = [("Edit", {"file_path": f"{CONFIGURED}/{SUB}/x.ts"}), ("Bash", {"command": f"git -C {SUB} push"})]
for tool, tool_input in TEXTS:
    reason = json.loads(run("no-submodule-edits", tool, tool_input, ".", CONFIGURED).stdout)["hookSpecificOutput"]["permissionDecisionReason"]
    wrong = [text for text in ("on main", "origin/main") if text in reason]
    if wrong or (tool == "Edit" and "origin/<base>" not in reason):
        failed += 1
        print(f"FAIL no-submodule-edits text for {tool}: {reason}")

PLUGIN = os.path.dirname(HERE)
# A fenced block, or an inline code span, which may wrap but not cross a blank line.
CODE = re.compile(r"^[ \t]*```[^\n]*\n(?P<block>.*?)^[ \t]*```|`(?P<span>(?:[^`\n]|\n(?![ \t]*\n))+)`", re.M | re.S)
GIT_C = re.compile(r"\bgit\s+-C\b")
WORKTREE = re.compile(r"\bgit\s+(?:-C\s+(?:<[^<>\n]*>|\S+)\s+)?worktree\s+(?:add|remove)\b")
WORD = re.compile(r"""\s*((?:<[^<>\n]*>|"[^"]*"|'[^']*'|[^\s<>;&|`#"'])+)""")


def target_of(arguments):
    """The first argument of `git worktree add|remove` that is no option and no option's value, or None."""
    at, value = 0, False
    while word := WORD.match(arguments, at):
        at, text = word.end(), word[1].strip("\"'")
        if not value and not text.startswith("-"):
            return text
        value = text in ("-b", "-B", "--reason")
    return None


def lint(file, text, line_of=None):
    """`file:line: what` for each command in the text that a worktree-isolated session refuses."""
    line_of = line_of or (lambda at: text.count("\n", 0, at) + 1)
    found = [(match.start(), "git -C") for match in GIT_C.finditer(text)]
    spans = [match.span("span") for match in CODE.finditer(text) if match["span"] is not None]
    for match in WORKTREE.finditer(text):
        end = next((stop for start, stop in spans if start <= match.start() < stop), None)
        if end is None:
            newline = re.compile(r"(?<!\\)\n").search(text, match.end())
            end = newline.start() if newline else len(text)
        target = target_of(text[match.end():end].replace("\\\n", " "))
        if target and (not target.startswith("<root>/") or re.search(r"\.\.|[~$*?\[{]", target)):
            found.append((match.start(), f"worktree target {target}"))
    return [f"{file}:{line_of(at)}: {what}" for at, what in sorted(found)]


def refusals(source):
    """(text, line_of) for each string in a hook's source but its docstrings, since a refusal can be built from
    any of them. An f-string is read once, its fields as placeholders, and the line of a finding is the source
    line of the `git` it starts at."""
    tree = ast.parse(source)
    skipped = {id(node.body[0].value) for node in ast.walk(tree)
               if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
               and ast.get_docstring(node) is not None}
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            parts = node.values
            skipped.update(map(id, parts))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skipped:
            parts = [node]
        else:
            continue
        text = "".join(str(part.value) if isinstance(part, ast.Constant) else "<field>" for part in parts)
        # In the source, the `git` of "\ngit" is glued to the escape's letter: blank the escapes to find it.
        segment = ast.get_source_segment(source, node)
        gits = [node.lineno + segment.count("\n", 0, match.start())
                for match in re.finditer(r"\bgit\b", re.sub(r"\\[nt]", "  ", segment))]
        yield text, lambda at, text=text, gits=gits: gits[len(re.findall(r"\bgit\b", text[:at]))]


def commands(text):
    """The text's code in order: each line of a fenced block without its comment, and each inline span."""
    for match in CODE.finditer(text):
        rows = match["block"].split("\n") if match["span"] is None else [" ".join(match["span"].split())]
        for row in rows:
            row = re.sub(r"(^|\s)#.*", "", row).strip()
            if row:
                yield row


def bash_guards():
    """The argv of every PreToolUse hook that hooks.json runs on a Bash call."""
    with open(os.path.join(HERE, "hooks.json")) as handle:
        groups = json.load(handle)["hooks"]["PreToolUse"]
    return [shlex.split(hook["command"].replace("${CLAUDE_PLUGIN_ROOT}", PLUGIN))
            for group in groups if "Bash" in group.get("matcher", "Bash").split("|") for hook in group["hooks"]]


def passes(argv, command, cwd):
    event = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": cwd}
    result = subprocess.run([sys.executable, *argv], input=json.dumps(event), capture_output=True, text=True,
                            env={**os.environ, "CLAUDE_PROJECT_DIR": CONFIGURED, "CLAUDE_PLUGIN_ROOT": PLUGIN})
    return '"deny"' not in result.stdout and result.returncode == 0


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


checked = 0


def check(ok, message):
    global checked, failed
    checked += 1
    if not ok:
        failed += 1
        print(f"FAIL {message}")


DOCUMENTS = [(os.path.relpath(path, PLUGIN), read(path)) for path in
             sorted(glob.glob(os.path.join(PLUGIN, "skills", "**", "*.md"), recursive=True)) + [os.path.join(PLUGIN, "orders.md")]]
REFUSAL = json.loads(run("no-submodule-edits", "Edit", {"file_path": f"{CONFIGURED}/{SUB}/x.ts"}, ".", CONFIGURED)
                     .stdout)["hookSpecificOutput"]["permissionDecisionReason"]

# The shipped commands, with a real workspace's values in their placeholders.
VALUES = {"<root>": CONFIGURED, "<repo>": SUB, "<branch>": "b", "<base>": "main",
          "<worktree's full path>": f"{CONFIGURED}/tickets/b/{SUB}"}
SHIPPED = re.compile(r"git worktree (?:add|remove) \S|git status --short|sh \.githooks/install|^cd <root>$")
GUARDS = bash_guards()
found = []
for name, text in DOCUMENTS + [("the submodule refusal", REFUSAL)]:
    listed = list(commands(text))
    for command, following in zip(listed, listed[1:] + [""]):
        if not SHIPPED.search(command):
            continue
        found.append((name, command))
        if " && " in command:
            check(following == "cd <root>", f"{name}: `{command}` is not followed by the step back `cd <root>`")
        filled = command
        for placeholder, value in VALUES.items():
            filled = filled.replace(placeholder, value)
        # A step back runs where the command before it left the shell.
        cwd = os.path.join(CONFIGURED, SUB) if command == "cd <root>" else CONFIGURED
        denied = [os.path.basename(argv[0]) for argv in GUARDS if not passes(argv, filled, cwd)]
        check(not denied and "<" not in filled, f"{name}: `{filled}`: denied by {denied}, or a placeholder is left")

# Each skill holds its own commands: a copy of one elsewhere does not stand in for it.
IMPLEMENT, SHIP = "skills/implement-task/SKILL.md", "skills/ship-task/SKILL.md"
for file, what, pattern in [(IMPLEMENT, "new-branch add", r"^cd \S+ && git worktree add --no-track -b <branch> <root>/\S+ origin/<base>$"),
                            (IMPLEMENT, "only-on-origin add", r"^cd \S+ && git worktree add --track -b <branch> <root>/\S+ origin/<branch>$"),
                            (IMPLEMENT, "local-branch add", r"^cd \S+ && git worktree add <root>/\S+ <branch>$"),
                            (IMPLEMENT, "gate install", r"&& sh \.githooks/install$"),
                            (SHIP, "status", r"&& git status --short$"),
                            (SHIP, "remove", r"^cd \S+ && git worktree remove <root>/\S+$"),
                            (None, "step back", r"^cd <root>$")]:
    check(any(re.search(pattern, command) for name, command in found if file in (None, name)),
          f"{file or 'shipped commands'}: found no {what}")

# Nothing shipped holds a command a worktree-isolated session refuses.
findings = [finding for name, text in DOCUMENTS for finding in lint(name, text)]
refused = []
for path in sorted(glob.glob(os.path.join(HERE, "*.py"))):
    if not os.path.basename(path).startswith("test_"):
        for text, line_of in refusals(read(path)):
            refused.append(text)
            findings += lint(os.path.relpath(path, PLUGIN), text, line_of)
check(any("git worktree add" in text for text in refused), "refusals: read no worktree command from any hook")
check(not findings, "shipped text:\n  " + "\n  ".join(findings))

# (text, the lines the lint reports)
LINTED = [
    ("a\nRun `git -C <repo> status`.\n", [2]),
    ("Run `git\n-C <repo> status`.\n", [1]),
    ("a\n\n```sh\ncd <repo> && git worktree add ../tickets/<branch>/<repo> <branch>\n```\n", [4]),
    ("`cd server && git worktree add tickets/b/server b`", [1]),
    ("`git worktree add ~/tickets/b/server b`", [1]),
    ("`git worktree add <root>/tickets/$BRANCH/server b`", [1]),
    ("`git worktree add <root>/tickets/*/server b`", [1]),
    ("`git worktree add <root>/../server b`", [1]),
    ("a\n`cd server && git worktree remove ../tickets/b/server`", [2]),
    ("`git worktree remove --force tickets/b/server`", [1]),
    ("`git worktree add --reason why -B b ../server`", [1]),
    ("a\n`cd server && git worktree add --no-track -b <branch>\n../server origin/<base>`\n", [2]),
    ("```sh\ngit worktree add -b b \\\n  ../server\n```\n", [2]),
    ("`cd <repo> && git worktree add --no-track -b <branch> <root>/tickets/<branch>/<repo> origin/<base>`", []),
    ("`cd <repo> && git worktree add --track -b <branch>\n<root>/tickets/<branch>/<repo> origin/<branch>`", []),
    ("`cd <repo> && git worktree remove <root>/tickets/<branch>/<repo>`", []),
    ("`git worktree add` and `git worktree remove` need a full path.", []),
]
for text, lines in LINTED:
    got = [finding.split(": ")[0] for finding in lint("f.md", text)]
    check(got == [f"f.md:{line}" for line in lines], f"lint {text!r}: want lines {lines}, got {got}")

SOURCE = '''deny(f"{sub}/ is a submodule folder. "
     f"Run `git -C {sub} status`, then "
     f"`git worktree add ../tickets/{sub} b`.")
deny("`git worktree add <root>/tickets/b/server b`")
RULE = "Run `git -C <repo> log`."
def reason():
    """Never run `git -C <repo> log`."""
    return "Run `git -C <repo> log`."
blocked("Run `git -C <repo> log`.")
print("pstack-rails: blocked. "
      + "Run:\\ngit -C <repo> log", file=sys.stderr)'''
got = sorted(int(finding.split(":")[1]) for text, line_of in refusals(SOURCE) for finding in lint("h.py", text, line_of))
want = [2, 3, 5, 8, 9, 11]
check(got == want, f"lint on refusals: want lines {want}, got {got}")

total = len(CASES) + len(TEXTS) + checked
print(f"{total - failed}/{total} pass")
sys.exit(1 if failed else 0)
