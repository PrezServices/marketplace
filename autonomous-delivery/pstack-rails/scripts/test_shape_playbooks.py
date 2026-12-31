#!/usr/bin/env python3
"""Tests that skills/shape agrees with what enforces it: each playbook's table against the first-line table of
scripts/checkpoint, the checkpoint template and the review brief of levels.md against `check` and
hooks/guard-agent.py, the steps every playbook takes, and what shape needs to run in the cloud.

Run: python3 scripts/test_shape_playbooks.py
"""
import json, os, re, shutil, subprocess, sys, tempfile
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader

sys.dont_write_bytecode = True  # loading scripts/checkpoint leaves no __pycache__
HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN = os.path.dirname(HERE)
SHAPE = os.path.join(PLUGIN, "skills", "shape")
PLAYBOOKS = os.path.join(SHAPE, "playbooks")
GUARD = os.path.join(PLUGIN, "hooks", "guard-agent.py")

loader = SourceFileLoader("pstack_rails_checkpoint", os.path.join(HERE, "checkpoint"))
checkpoint = module_from_spec(spec_from_loader(loader.name, loader))
loader.exec_module(checkpoint)
loader = SourceFileLoader("pstack_rails_shape_filing", os.path.join(HERE, "shape-filing"))
shape_filing = module_from_spec(spec_from_loader(loader.name, loader))
loader.exec_module(shape_filing)

# The playbook whose table holds each first line.
OWNS = {
    "change.md": ("Change:",),
    "experiment.md": ("Experiment:",),
    "next-wave.md": ("Next wave:",),
    "question.md": ("Question:",),
    "system.md": ("Level 0:", "Level 1:", "Level 2:", "Level 3:", "Level 4:", "Levels 0 to 3:"),
}
TWO_REVIEWERS = ("Level 2:", "Levels 0 to 3:")
# A diagram a playbook names outside its checkpoints: next-wave redraws the project description's.
ALSO_NAMES = {"next-wave.md": {"container"}}
HEADER = "| First line | Diagrams | Reviewers | plan.json |"
SLUG = "sync-store"


def read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as handle:
        return handle.read()


def flat(text):
    return " ".join(text.split())


# The table of each playbook

def diagrams_of(cell):
    """The cell as FIRST_LINES spells it, or the cell itself when it is not one of the three forms."""
    if cell == "none allowed":
        return None
    if cell == "none required":
        return ()
    names = re.findall(r"`([a-z]+)`", cell)
    return tuple(sorted(names)) if names and cell == ", ".join(f"`{name}`" for name in names) else cell


def table(text):
    """(first line, diagrams, reviewers, plan.json) per row of the playbook's one table."""
    lines = text.split("\n")
    if lines.count(HEADER) != 1:
        return []
    rows = []
    for line in lines[lines.index(HEADER) + 2:]:
        if not line.startswith("|"):
            break
        label, diagrams, reviewers, plan = (cell.strip() for cell in line.strip("|").split("|"))
        rows.append((label.strip("`"), diagrams_of(diagrams), reviewers, plan))
    return rows


def differences(folder):
    """What the playbooks' tables under `folder` say that scripts/checkpoint does not."""
    found, seen = [], []
    if sorted(os.listdir(folder)) != sorted(OWNS):
        found.append(f"playbooks {sorted(os.listdir(folder))}, want {sorted(OWNS)}")
    for name, owned in OWNS.items():
        for label, diagrams, reviewers, plan in table(read(folder, name)):
            seen.append(label)
            if label not in checkpoint.FIRST_LINES or label not in owned:
                found.append(f"{name}: {label!r} is not a first line of this playbook")
                continue
            required, needs_plan = checkpoint.FIRST_LINES[label]
            want = (None if required is None else tuple(sorted(required)),
                    "2" if label in TWO_REVIEWERS else "1", "yes" if needs_plan else "no")
            if (diagrams, reviewers, plan) != want:
                found.append(f"{name}: {label} has {(diagrams, reviewers, plan)}, want {want}")
    found += [f"{label} is in {seen.count(label)} tables, want 1"
              for label in checkpoint.FIRST_LINES if seen.count(label) != 1]
    return found


def the_tables_match_the_script(base):
    return differences(PLAYBOOKS)


def a_table_that_differs_is_found(base):
    problems = []
    for name, old, new, label in (
            ("change.md", "`before`, `after`", "`before`", "Change:"),
            ("next-wave.md", "| `waves` |", "| `waves`, `container` |", "Next wave:"),
            ("question.md", "none allowed", "none required", "Question:"),
            ("system.md", "| `Level 4:` | none required | 1 | yes |\n", "", "Level 4:")):
        folder = os.path.join(base, label[:-1])
        shutil.copytree(PLAYBOOKS, folder)
        text = read(folder, name)
        if text.count(old) != 1:
            problems.append(f"{name} no longer holds {old!r} once")
            continue
        with open(os.path.join(folder, name), "w", encoding="utf-8") as handle:
            handle.write(text.replace(old, new))
        found = differences(folder)
        if not any(label in problem for problem in found):
            problems.append(f"{name} with {old!r} as {new!r} was not found: {found}")
    return problems


def the_prose_names_no_other_diagram(base):
    every = {name for required, _ in checkpoint.FIRST_LINES.values() for name in required or ()}
    problems = []
    for playbook, owned in OWNS.items():
        allowed = {name for label in owned for name in checkpoint.FIRST_LINES[label][0] or ()}
        allowed |= ALSO_NAMES.get(playbook, set())
        prose = "\n".join(line for line in read(PLAYBOOKS, playbook).split("\n") if not line.startswith("|"))
        named = {name for name in every if f"`{name}`" in prose}
        named |= set(re.findall(r"### Diagram: (\w+)", prose))
        if named - allowed:
            problems.append(f"{playbook} names {sorted(named - allowed)}")
    return problems


def every_playbook_takes_the_steps(base):
    problems = []
    append, check, log = "`scripts/session-cost --append`", "`scripts/checkpoint check`", "`scripts/checkpoint log`"
    save, land = "`scripts/shape-save`", 'land the shape\'s files (`../SKILL.md`, "Landing the shape")'
    for playbook in OWNS:
        text = flat(read(PLAYBOOKS, playbook))
        parts = ('"Showing a checkpoint"', "the review", append, check, save, log, land)
        missing = [part for part in parts if part not in text]
        if missing:
            problems.append(f"{playbook} does not name {missing}")
        elif not (text.index(append) < text.index(check) < text.index(log) < text.rindex(append) < text.index(land)):
            problems.append(f"{playbook}: want session-cost, check, log, session-cost again, then the landing")
        elif not (text.index(check) < text.index(save) < text.index("reply", text.index(check))
                  and text.index(log) < text.rindex(save)):
            problems.append(f"{playbook}: want shape-save between check and the reply, and again after log")
    return problems


def section(name, heading):
    return flat(read(SHAPE, name).split(f"\n## {heading}\n")[1].split("\n## ")[0])


def holds(text, *parts):
    """A problem for each of `parts` that `text`, its blanks collapsed, does not hold."""
    return [f"does not say {part!r}" for part in parts if part not in text]


def a_checkpoint_is_pushed_before_it_waits(base):
    text = section("levels.md", "Showing a checkpoint")
    save, reply = "`scripts/shape-save <folder>`", "**Reply with the text of `checkpoint.md`"
    log, gone = "`scripts/checkpoint log <folder>", "**When `<folder>` is gone or holds another checkpoint**"
    problems = holds(text, save, reply, log, gone, "refuses `main`", "at origin's commit",
                     "never write the files again from the conversation")
    if not problems:
        if not text.rindex("`scripts/checkpoint check") < text.index(save) < text.index(reply):
            problems.append("want the save after the last check and before the reply")
        if not text.index(log) < text.index(save, text.index(log)) < text.index(gone):
            problems.append("want the save again after the log")
    return problems


def the_branch_is_made_before_a_file_is_written(base):
    text = section("levels.md", "Showing a checkpoint")
    branch, first = "make `shape/<slug>` from `origin/main`, just fetched", "**Write the files**"
    problems = holds(text, branch, first)
    if not problems and text.index(branch) > text.index(first):
        problems.append("the branch is made after the first file is written")
    return problems


def the_branch_comes_before_a_playbook_writes_plan_json(base):
    branch = "on the shape's own branch first (`../levels.md`, \"Showing a checkpoint\")"
    problems = []
    for playbook, writes in (("next-wave.md", "in `plan.json` in the project's shape folder"),
                             ("system.md", "Write `plan.json`")):
        text = flat(read(PLAYBOOKS, playbook))
        step = text[text.index(writes):].split("`scripts/graph`")[0] if writes in text else ""
        if branch not in step:
            problems.append(f"{playbook}: the step that writes plan.json does not name the branch before the graph")
    return problems


def the_folder_is_checked_against_the_reply_before_the_log(base):
    """A clone of main holds the previous checkpoint and its stamp, which `log` accepts."""
    text = section("levels.md", "Showing a checkpoint")
    log = "`scripts/checkpoint log <folder>"
    answer = text.split("**On the answer**")[-1].split(log)[0]
    return holds(answer, "`scripts/checkpoint hash <folder>`", "the first 12 characters",
                 "`Checked:` line of your reply", "read it back first")


def shape_keeps_and_lands_its_own_files(base):
    skill = read(SHAPE, "SKILL.md")
    problems = holds(flat(skill.split("**How many times")[0]), "with one exception: the shape's own files",
                     "`scripts/shape-save`", '("Landing the shape")')
    problems += holds(section("SKILL.md", "Landing the shape"), "After the hand-over, or after a logged `no`",
                      "one PR", "`scripts/shape-save <folder>`", "`.pstack-rails/checkpoints.tsv`",
                      "`.pstack-rails/costs.tsv`", "**Delivery**", "from `origin/main`, just fetched",
                      "puts back the rows of `main`", "saves on the same branch",
                      "A run that ends with neither a hand-over nor a logged `no` lands its cost and nothing else",
                      "`scripts/shape-save --cost`", "Its folder and its checkpoint rows stay on the shape's branch",
                      "A checkpoint that still waits for its answer has not ended the run",
                      "When the cost PR conflicts",
                      "A run that ends before it has a folder lands its cost alone too, with "
                      "`scripts/session-cost --append` and `scripts/shape-save --cost`",
                      "puts back the uncommitted `.pstack-rails/costs.tsv`",
                      "When it prints `nothing to save`, close the PR, since `main` has the cost",
                      "A session that only answered with the cloud link, or stopped because there is no tracker, is "
                      "not a run and lands nothing")
    problems += holds(section("SKILL.md", "Scripts"), 'scripts/shape-save" --cost')
    for name in sorted(OWNS):
        playbook = flat(read(PLAYBOOKS, name))
        if "After a hand-over or a logged `no`, then land the shape's files" not in playbook:
            problems.append(f"{name} lands without a hand-over or a logged `no`")
        if "Every other way out lands the cost alone" not in playbook:
            problems.append(f"{name} does not land the cost of the other ways out")
    return problems + holds(section("SKILL.md", "Anti-patterns"), "other than the shape's own files",
                            "A checkpoint shown before `scripts/shape-save` pushed it")


def a_cloud_config_answers_with_the_link(base):
    text = flat(read(SHAPE, "SKILL.md"))
    problems = holds(text, "**Where it runs.** Before anything else", "`Shape runs`", "`cloud`",
                     "`CLAUDE_CODE_REMOTE` is not `true`", "did not ask for a local run", "`scripts/shape-link`",
                     "reply with the link and stop", "With `local`, or no such line, go on here", "`cloud.md`")
    scripts = section("SKILL.md", "Scripts")
    return problems + holds(scripts, "scripts/shape-link\" '<idea>'", "scripts/shape-save\" <folder>")


def the_guide_covers_a_cloud_run(base):
    guide = read(SHAPE, "cloud.md")
    problems = [] if guide.startswith("# Running shape in the cloud\n") else ["another title"]
    wanted = {
        "Launch it": ("scripts/shape-link", "answers with a link and stops", "`claude --cloud`"),
        "Repos to pick": ("The workspace's own repo, always", "Every repo the idea touches", "Never fewer than two",
                          "`disableClaudeAiConnectors: true`"),
        "What isn't there from the Mac": ("claude.ai connector", "Files never pushed", "`scripts/shape-save`"),
        "The environment": ("no plugin hook acts",
                            "ln -sfn /home/user/<workspace repo>/.pstack-rails /home/user/.pstack-rails",
                            "setup script", "`Shape environment`"),
        "Continue a session": ("**Cloud:** send a message in the same session", "`claude attach <id>`",
                               "`claude stop <id>` first", "`claude --resume <id>`", "starts a copy"),
    }
    for heading, parts in wanted.items():
        if f"\n## {heading}\n" not in guide:
            problems.append(f"no section {heading!r}")
        else:
            problems += [f"{heading}: {problem}" for problem in holds(section("cloud.md", heading), *parts)]
    return problems


def the_config_template_has_the_shape_lines(base):
    template = read(PLUGIN, "templates", "config.md").split("\n")
    problems = [f"no line starts with {start!r}" for start in (
        "- **Shape runs:** `cloud`", "- **Shape environment:** `<", "- **Shape repos:** `<")
        if not any(line.startswith(start) for line in template)]
    rows = {line.split("|")[1].strip(): line.split("|")[3].strip()
            for line in template if line.startswith("| `") and line.count("|") == 4}
    for name, missing in (("`Shape runs`", "As `local`"), ("`Shape environment`", "selects no environment"),
                          ("`Shape repos`", "the workspace's own repo")):
        if missing not in rows.get(name, ""):
            problems.append(f"the row of {name} does not say {missing!r} for a missing line")
    return problems


# What a cloud session does not have.
MAC_ONLY = ("~/.claude", "$HOME/.claude", "${HOME}/.claude", "/Users/", "CLAUDE_CONFIG_DIR", "keychain")


def mac_reads(folder):
    """`file:line` of each line under `folder` that names something only the Mac has."""
    found = []
    for base, _, names in os.walk(folder):
        for name in names:
            path = os.path.join(base, name)
            with open(path, encoding="utf-8", errors="replace") as handle:
                found += [f"{os.path.relpath(path, folder)}:{number}" for number, line in enumerate(handle, 1)
                          if any(word.lower() in line.lower() for word in MAC_ONLY)]
    return sorted(found)


def shape_reads_nothing_only_the_mac_has(base):
    return [f"{where} names something only the Mac has" for where in mac_reads(SHAPE)]


def a_mac_only_read_is_found(base):
    problems = []
    for number, planted in enumerate((*MAC_ONLY, "the KeyChain", "Read ~/.Claude/settings.json")):
        folder = os.path.join(base, str(number))
        shutil.copytree(SHAPE, folder)
        with open(os.path.join(folder, "playbooks", "change.md"), "a", encoding="utf-8") as handle:
            handle.write(f"Read {planted} first.\n")
        last = len(read(folder, "playbooks", "change.md").splitlines())
        if mac_reads(folder) != [f"playbooks/change.md:{last}"]:
            problems.append(f"{planted!r} was not found: {mac_reads(folder)}")
    return problems


def a_checkpoint_is_checked_before_the_paid_review(base):
    text = section("levels.md", "Showing a checkpoint")
    check, digest = "`scripts/checkpoint check", "`scripts/checkpoint hash"
    ok = check in text and text.index(check) < text.index(digest) and text.rindex(check) > text.index("`review.json`")
    return [] if ok else ["want check before hash, and again after review.json"]


def an_earlier_review_is_removed_before_the_first_check(base):
    text = section("levels.md", "Showing a checkpoint")
    before = text.split("`scripts/checkpoint check")[0]
    return [] if "Remove the `review.json` of an earlier round" in before else ["an old review.json can pass check"]


def spent_so_far_leaves_out_earlier_work(base):
    since = "scripts/session-cost --since"
    return [f"{name} does not name {since}" for name, heading in (
        ("levels.md", "Showing a checkpoint"), ("SKILL.md", "Scripts"))
        if since not in section(name, heading).replace('"', "")]


def create_task_takes_next_waves_last_step(base):
    text = flat(read(PLUGIN, "skills", "create-task", "SKILL.md"))
    return [] if "finish with its step 8" in text else ["create-task stops before next-wave's step 8"]


def any_level_0_checkpoint_draws_context(base):
    rows = [line for line in read(SHAPE, "levels.md").split("\n") if line.startswith("| 0. The idea")]
    problems = [] if len(rows) == 1 and "`Level 0:` checkpoint adds a `context`" in rows[0] else [
        "the row of level 0 does not tie `context` to a `Level 0:` checkpoint"]
    if "`Level 0:` row of `system.md`'s table" not in section("levels.md", "One yes, or a yes per level"):
        problems.append("a playbook left out of `One yes` is not sent to the `Level 0:` row")
    return problems


def shape_says_no_whiteboard_or_ascii(base):
    """Also the diagram rule, said the same way in both files that state it."""
    problems = []
    for folder, _, names in os.walk(SHAPE):
        for name in names:
            text = read(folder, name).lower()
            problems += [f"{name} says {word}" for word in ("whiteboard", "ascii") if word in text]
    rule = "one diagram of each required kind, none beyond them"
    problems += [f"{name} does not say {rule!r}" for name in ("levels.md", "SKILL.md")
                 if rule not in flat(read(SHAPE, name)).lower()]
    return problems


# The template and the brief of levels.md

def fenced(opening):
    """The body of the fence of levels.md that the line `opening` opens."""
    lines = read(SHAPE, "levels.md").split("\n")
    start = lines.index(opening) + 1
    return "\n".join(lines[start:lines.index(re.match("`+", opening)[0], start)]) + "\n"


def brief_for(root, pstack):
    brief = fenced("```text")
    for name, value in (("<root>", root), ("<slug>", SLUG), ("<pstack>", pstack), ("<plugin>", PLUGIN)):
        brief = brief.replace(name, value)
    return brief


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(content)


def workspace(base):
    """(workspace root, config folder, the fake installed pstack in it)."""
    root, config = os.path.join(base, "work"), os.path.join(base, "config")
    write(os.path.join(root, ".pstack-rails", "config.md"), "")
    pstack = os.path.join(config, "plugins", "cache", "cursor-plugins", "pstack", "0.15.36")
    for skill in ("poteto-mode", "interrogate"):
        write(os.path.join(pstack, "skills", skill, "SKILL.md"), "")
    return root, config, pstack


def guard_allows(root, config, prompt, **call):
    """`call` replaces fields of the Agent call; None leaves one out."""
    given = {"subagent_type": "general-purpose", "model": "sonnet", "effort": "high", "prompt": prompt, **call}
    payload = json.dumps({"tool_name": "Agent",
                          "tool_input": {name: value for name, value in given.items() if value is not None}})
    done = subprocess.run([sys.executable, GUARD], input=payload, capture_output=True, text=True, timeout=20,
                          env={**os.environ, "CLAUDE_PROJECT_DIR": root, "CLAUDE_CONFIG_DIR": config})
    if done.returncode:
        raise RuntimeError(f"guard-agent exited {done.returncode}: {done.stderr}")
    if not done.stdout.strip():
        return True
    return json.loads(done.stdout)["hookSpecificOutput"]["permissionDecision"] != "deny"


def the_brief_passes_the_guard(base):
    root, config, pstack = workspace(base)
    brief = brief_for(root, pstack)
    problems = [] if guard_allows(root, config, brief) else ["the guard refuses the brief"]
    skill = os.path.join(pstack, "skills", "interrogate", "SKILL.md")
    if guard_allows(root, config, brief.replace(skill, "the interrogate skill")):
        problems.append("the guard allows the brief without the skill's path, so the check above proves nothing")
    review = section("levels.md", "The review")
    problems += [f"the review section does not say {part!r}" for part in (
        '`subagent_type: "general-purpose"`', "`model` and `effort` passed", "`interrogate reviewers`",
        "`shape reviewer`", "`sonnet high`") if part not in review]
    return problems


def the_brief_names_what_the_reviewer_reads(base):
    root, _, pstack = workspace(base)
    brief = brief_for(root, pstack)
    wanted = (f"{root}/.pstack-rails/shapes/{SLUG}\n", f"{PLUGIN}/skills/shape/ticket-rules.md",
              f"{root}/.pstack-rails/principles.md", f"{root}/.pstack-rails/ready-checklist.md",
              "start no helpers", "$0.50")
    problems = [f"the brief does not say {part!r}" for part in wanted if part not in brief]
    if re.search(r"<\w", brief):
        problems.append(f"the brief keeps a placeholder: {brief}")
    if not os.path.isfile(os.path.join(PLUGIN, "skills", "shape", "ticket-rules.md")):
        problems.append("ticket-rules.md is not there")
    return problems


def filled(first, diagrams):
    """The template with `first`, a block per (name, mermaid source) and `none` for every other placeholder."""
    template = fenced("````markdown")
    blocks = "".join(f"### Diagram: {name}\n\n```mermaid\n{source}```\n\n" for name, source in diagrams)
    text, count = re.subn(r"### Diagram: <name>\n\n```mermaid\n.*?\n```\n\n", lambda _: blocks, template, flags=re.S)
    if count != 1:
        raise RuntimeError("the template no longer holds one diagram block")
    return re.sub(r"<[^<>\n]*>", "none", first + "\n" + text.split("\n", 1)[1])


def checked(base, first, diagrams, plan=None):
    """What the real `check` says of the filled template, reviewed by an agent whose prompt is the brief."""
    root, config, pstack = workspace(base)
    folder = os.path.join(root, ".pstack-rails", "shapes", SLUG)
    text = filled(first, diagrams)
    write(os.path.join(folder, "checkpoint.md"), text)
    if plan:
        write(os.path.join(folder, "plan.json"), plan)
    rows = [{"type": "user", "message": {"content": brief_for(root, pstack)}},
            {"type": "assistant", "message": {"id": "m1", "stop_reason": "end_turn",
                                              "content": [{"type": "text", "text": "no findings"}]}}]
    write(os.path.join(config, "projects", "-work", "s1", "subagents", "agent-a1.jsonl"),
          "".join(json.dumps(row) + "\n" for row in rows))
    env = {**os.environ, "CLAUDE_CONFIG_DIR": config, "CLAUDE_CODE_SESSION_ID": "s1"}

    def run(command):
        return subprocess.run([os.path.join(HERE, "checkpoint"), command, folder], capture_output=True, text=True,
                              timeout=20, env=env)

    write(os.path.join(folder, "review.json"), json.dumps(
        {"checkpoint": first, "reviewed": run("hash").stdout.strip(), "reviewers": ["a1"], "findings": []}))
    done = run("check")
    ok = done.returncode == 0 and done.stdout.startswith("findings: none\n")
    return [] if ok else [f"{first}: check exited {done.returncode}: {done.stdout}{done.stderr}\n{text}"]


def the_template_has_every_required_line(base):
    template = fenced("````markdown").split("\n")
    return [f"no line of the template starts with {required!r}" for required in checkpoint.REQUIRED_LINES
            if not any(line.startswith(required) for line in template)]


def a_filled_template_passes_check(base):
    flowchart = "flowchart LR\n  A --> B\n"
    return checked(base, "Change: keep one store", [("before", flowchart), ("after", flowchart)])


def the_waves_diagram_of_graph_passes_check(base):
    plan = json.dumps({"tickets": [
        {"key": "A", "kind": "contracts", "title": "Store \"port\""},
        {"key": "end", "kind": "feature", "blockedBy": [{"key": "A", "artifact": "`Store` and its fake"}]}]})
    drawn = subprocess.run([os.path.join(HERE, "graph"), "--mermaid"], input=plan, capture_output=True, text=True,
                           timeout=20)
    if drawn.returncode:
        return [f"graph --mermaid exited {drawn.returncode}: {drawn.stderr}"]
    problems = checked(base, "Next wave: agree two tickets", [("waves", drawn.stdout)], plan)
    empty = json.dumps({"tickets": []})
    drawn = subprocess.run([os.path.join(HERE, "graph"), "--mermaid"], input=empty, capture_output=True, text=True,
                           timeout=20)
    return problems + checked(os.path.join(base, "empty"), "Next wave: cancel the last stubs",
                              [("waves", drawn.stdout)], empty)


# Filing: facts.md, the helper's brief and create-task's filing mode

FILING = "Filing the tickets"


def every_playbook_writes_the_facts_and_files_from_them(base):
    problems = []
    append, log, save = "`scripts/session-cost --append`", "`scripts/checkpoint log`", "`scripts/shape-save`"
    for playbook in OWNS:
        text = flat(read(PLAYBOOKS, playbook))
        filed = f'`../filing.md`, "{FILING}"'
        if "`facts.md`" not in text and "**Write the facts**" not in text:
            problems.append(f"{playbook} does not say what facts.md holds")
        elif min(text.find("`facts.md`") % len(text), text.find("**Write the facts**") % len(text)) > text.index(append):
            problems.append(f"{playbook}: the facts come after the checkpoint")
        if filed not in text:
            problems.append(f"{playbook} does not file from the folder")
        elif not (text.index(save, text.index(log)) < text.index(filed) < text.rindex(append)):
            problems.append(f"{playbook}: want the log, shape-save, the filing, then the last session-cost")
        if "create-task` stands" in text or "through `create-task`" in text:
            problems.append(f"{playbook} still writes a ticket itself")
    return problems


def the_checkpoint_steps_check_the_facts(base):
    text = section("levels.md", "Showing a checkpoint")
    facts, check = '`facts.md` (`filing.md`, "The facts")', "`scripts/shape-filing check <folder>`"
    problems = holds(text, facts, check)
    if not problems and not (text.index(facts) < text.index(check) < text.index("`scripts/checkpoint hash")):
        problems.append("want facts.md written, then checked, then the hash")
    return problems + holds(section("levels.md", "The review"), "an entry of facts.md that does not match checkpoint.md")


def the_filing_step_stops_without_a_yes_and_names_its_model(base):
    text = section("filing.md", FILING)
    check, agent = "`scripts/shape-filing check <folder> --yes`", "Make one `Agent` call"
    problems = holds(text, check, agent, "stop: start no helper", "With no logged yes", "nothing is filed",
                     '`subagent_type: "pstack:poteto-agent"`', "`model` and `effort` passed", "`shape filing` line",
                     "`sonnet high` when that line is missing", "nothing from the conversation",
                     "writes nothing to the tracker", "one more fresh helper", "no third", "Finished or not",
                     "`scripts/session-cost --append`", "`scripts/shape-save`", "reach `main`")
    if not problems and text.index(check) > text.index(agent):
        problems.append("the helper is started before the yes is checked")
    return problems


def filing_brief(root="<root>", slug="<slug>", pstack="<pstack>", plugin="<plugin>", adapter="<adapter>"):
    lines = read(SHAPE, "filing.md").split("\n")
    if lines.count("```text") != 1:
        raise RuntimeError("filing.md no longer holds one text fence")
    start = lines.index("```text") + 1
    brief = "\n".join(lines[start:lines.index("```", start)]) + "\n"
    for name, value in (("<root>", root), ("<slug>", slug), ("<pstack>", pstack), ("<plugin>", plugin),
                        ("<adapter>", adapter)):
        brief = brief.replace(name, value)
    return brief


def the_filing_brief_holds_paths_and_nothing_from_the_conversation(base):
    brief = filing_brief()
    named = set(re.findall(r"<[^<>\n]*>", brief))
    problems = [] if named <= {"<root>", "<slug>", "<pstack>", "<plugin>", "<adapter>"} else [
        f"the brief has other placeholders: {sorted(named)}"]
    problems += holds(brief, "<pstack>/skills/poteto-mode/SKILL.md", "<plugin>/skills/create-task/SKILL.md",
                      "Shape folder: <root>/.pstack-rails/shapes/<slug>", "<root>/.pstack-rails/config.md",
                      "Tracker adapter: <adapter>", "<plugin>/skills/shape/ticket-rules.md", "Start no helpers",
                      "$1.50")
    root, _, pstack = workspace(base)
    filled_in = filing_brief(root, SLUG, pstack, PLUGIN, os.path.join(PLUGIN, "trackers", "linear.md"))
    problems += [f"{path} is not there" for path in re.findall(rf"{re.escape(PLUGIN)}/\S+", filled_in)
                 if not os.path.exists(path)]
    return problems


def the_guard_takes_the_filing_call_only_with_model_and_effort(base):
    root, config, pstack = workspace(base)
    brief = filing_brief(root, SLUG, pstack, PLUGIN, "adapter.md")
    agent = {"subagent_type": "pstack:poteto-agent"}
    problems = [] if guard_allows(root, config, brief, **agent) else ["the guard refuses the filing call"]
    return problems + [f"the guard allows the call without {field}" for field in ("model", "effort")
                       if guard_allows(root, config, brief, **agent, **{field: None})]


def the_facts_template_is_what_the_script_reads(base):
    lines = read(SHAPE, "filing.md").split("\n")
    start = lines.index("````markdown") + 1
    template = "\n".join(lines[start:lines.index("````", start)]) + "\n"
    for name, value in (
            ('<new "<name>" | the key or URL of the open one | none>', 'new "Sync"'),
            ('--project <name> --playbook <name> --level "<level>" --target <usd>',
             '--project sync --playbook change --level "Change" --target 3'),
            ("<full | stub | setup | pass | none>", "full"),
            ("Key: <the tracker key, only when the ticket is already in the tracker>\n", ""),
            ("### <ticket>: <title>", "### A: Keep one store")):
        if name not in template:
            return [f"the template no longer holds {name!r}"]
        template = template.replace(name, value)
    for part in shape_filing.PARTS:
        template = template.replace(f"#### {part}\n", f"#### {part}\n\n- one\n\n")
    template = re.sub(r"<[^<>\n]*>", "text", template)
    folder = os.path.join(base, ".pstack-rails", "shapes", SLUG)
    write(os.path.join(folder, "facts.md"), template)
    write(os.path.join(folder, "checkpoint.md"), "Change: keep one store\n")
    done = subprocess.run([os.path.join(HERE, "shape-filing"), "check", folder], capture_output=True, text=True,
                          timeout=20)
    problems = [] if done.stdout == "findings: none\n" else [f"check says {done.stdout}{done.stderr}"]
    # Not `section`: the template's own headings would end it.
    return problems + holds(flat(read(SHAPE, "filing.md")), *(f"| `{kind}` |" for kind in shape_filing.KINDS),
                            "<" + " | ".join(shape_filing.KINDS) + ">")


def step(playbook, number):
    """The text of one numbered step of a playbook, its blanks collapsed."""
    return flat(read(PLAYBOOKS, playbook).split(f"\n{number}. ")[1].split(f"\n{number + 1}. ")[0])


def cells(text, first):
    """The cells of the one table row of `text` that starts with the cell `first`."""
    rows = [line for line in text.split("\n") if line.startswith(f"| {first} |")]
    return [cell.strip() for cell in rows[0].strip("|").split("|")] if len(rows) == 1 else []


def the_file_table_sets_the_same_status_and_label_in_both_files(base):
    skill, filing = read(PLUGIN, "skills", "create-task", "SKILL.md"), read(SHAPE, "filing.md")
    unblocked = "`ready` when nothing blocks it, else `backlog`"
    problems = []
    for kind, status, label, both in (("full", "`ready`", "the `Ready cue`", "`ready` and the `Ready cue`"),
                                      ("stub", "`backlog`", "none", "`backlog`, no cue"),
                                      ("setup", unblocked, "none", f"{unblocked}; no cue"),
                                      ("pass", "`backlog`", "the `Human QA label`",
                                       "`backlog` and the `Human QA label`")):
        for name, got, want in (("create-task", cells(skill, f"`{kind}`")[2:], [status, label]),
                                ("filing.md", cells(filing, f"`{kind}`")[2:], [both])):
            problems += [] if got == want else [f"{name}'s {kind} row sets {got}, want {want}"]
    return problems


def filing_mode_looks_a_ticket_up_before_it_creates_one(base):
    skill = read(PLUGIN, "skills", "create-task", "SKILL.md")
    found = " ".join(cells(skill, "`find, then create <ticket>: <title>`")[1:])
    problems = holds(found, "One with exactly that title, or one the line gives after `or:`",
                     "is this ticket: set what it lacks. Else create it")
    update = cells(skill, "`update <KEY> (<ticket>): <title>`")[1:]
    if update != ["Send the whole body and the fields once"]:
        problems.append(f"the update row says {update}")
    return problems


def each_wave_writes_the_persons_and_pass_entries(base):
    level_3 = section(os.path.join("playbooks", "system.md"), "Level 3: the wave")
    all_levels = section(os.path.join("playbooks", "system.md"), "One checkpoint for all levels")
    wave = step("next-wave.md", 5)
    problems = holds(level_3, "Each is a `File: full` entry", "Every other entry is `File: none`")
    for passage in (level_3, all_levels, wave):
        problems += holds(passage, "a person's ticket is `File: setup`")
    for passage in (level_3, all_levels, wave, step("change.md", 2), step("question.md", 4)):
        problems += holds(passage, "`File: pass`")
    return problems


def a_change_keeps_its_facts_to_itself(base):
    problems = holds(step("change.md", 2), "to a temporary file", "its own shape folder", "no `plan.json`",
                     "one for the ticket and one for each sub-task")
    problems += holds(step("next-wave.md", 2), "voids the yes of a filing run that stopped", "`finished: no`",
                      "finish that run first")
    return problems + holds(step("next-wave.md", 7), "rebuild the plan from the tracker",
                            "to a temporary file, never to the folder's `plan.json`",
                            "no short label reaches **Waves**")


def a_later_session_goes_on_from_origins_branch(base):
    problems = []
    for text in (section("filing.md", FILING), section("SKILL.md", "Landing the shape")):
        problems += holds(text, "looks for the branch on origin that last changed `<folder>`",
                          "keys or rows that `main` lacks", "at origin's commit",
                          "Only when it holds nothing `main` lacks")
    problems += holds(flat(read(SHAPE, "filing.md")), "before a new checkpoint, look in the tracker",
                      "give each its `Key:`")
    return problems + holds(section("filing.md", FILING), "`finished: no` means the run stopped")


def create_task_has_a_filing_mode(base):
    text = section(os.path.join("..", "create-task", "SKILL.md"), "Filing mode")
    done = 'shape-filing" done <folder>'
    problems = holds(text, done, "**Read back once**")
    if not problems and text.index(done) < text.index("**Read back once**"):
        problems.append("`done` comes before the read-back")
    problems += holds(section("SKILL.md", "Scripts"), done)
    return problems + holds(text, "shape-filing\" start <folder>`", "create nothing", "With no shape folder, none of this",
                 "start no explorer and no helper", "**No second yes.**", "Never start `shape` or `next-wave`",
                 "Each ticket** is created once", "with its full body", "body, labels, status, assignee, container and blockers",
                 "key <folder> <ticket> <KEY>", "write it once, whole", "after the last ticket",
                 "ask only for status, labels and blockers", "`find, then create container: <name>`",
                 "found by its title alone", "before the first create", "Run each `key` in a command of its own",
                 "**A status never goes back.**", "keeps it: report it", "at the read-back",
                 "gets the current title and the whole body", "sets it as the parent")


def the_config_template_has_the_filing_line(base):
    rows = [line for line in read(PLUGIN, "templates", "config.md").split("\n") if line.startswith("| `shape filing` |")]
    ok = len(rows) == 1 and "`sonnet high`" in rows[0]
    return [] if ok else [f"the template's `shape filing` row is {rows}"]


CASES = [
    every_playbook_writes_the_facts_and_files_from_them,
    the_checkpoint_steps_check_the_facts,
    the_filing_step_stops_without_a_yes_and_names_its_model,
    the_filing_brief_holds_paths_and_nothing_from_the_conversation,
    the_guard_takes_the_filing_call_only_with_model_and_effort,
    the_facts_template_is_what_the_script_reads,
    create_task_has_a_filing_mode,
    the_file_table_sets_the_same_status_and_label_in_both_files,
    filing_mode_looks_a_ticket_up_before_it_creates_one,
    each_wave_writes_the_persons_and_pass_entries,
    a_change_keeps_its_facts_to_itself,
    a_later_session_goes_on_from_origins_branch,
    the_config_template_has_the_filing_line,
    the_tables_match_the_script,
    a_table_that_differs_is_found,
    the_prose_names_no_other_diagram,
    every_playbook_takes_the_steps,
    a_checkpoint_is_pushed_before_it_waits,
    the_branch_is_made_before_a_file_is_written,
    the_branch_comes_before_a_playbook_writes_plan_json,
    the_folder_is_checked_against_the_reply_before_the_log,
    shape_keeps_and_lands_its_own_files,
    a_cloud_config_answers_with_the_link,
    the_guide_covers_a_cloud_run,
    the_config_template_has_the_shape_lines,
    shape_reads_nothing_only_the_mac_has,
    a_mac_only_read_is_found,
    a_checkpoint_is_checked_before_the_paid_review,
    an_earlier_review_is_removed_before_the_first_check,
    spent_so_far_leaves_out_earlier_work,
    create_task_takes_next_waves_last_step,
    any_level_0_checkpoint_draws_context,
    shape_says_no_whiteboard_or_ascii,
    the_brief_passes_the_guard,
    the_brief_names_what_the_reviewer_reads,
    the_template_has_every_required_line,
    a_filled_template_passes_check,
    the_waves_diagram_of_graph_passes_check,
]

failed = 0
for case in CASES:
    base = os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-playbooks-"))
    try:
        problems = case(base)
    finally:
        shutil.rmtree(base)
    if problems:
        failed += 1
        print(f"FAIL {case.__name__}: " + "; ".join(problems))
print(f"{len(CASES) - failed}/{len(CASES)} pass")
sys.exit(1 if failed else 0)
