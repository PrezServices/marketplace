#!/usr/bin/env python3
"""Tests for scripts/shape-filing: drives the real script with real git against a throwaway bare origin, on a copy of
the workspace of scripts/fixtures/filing. A fake tracker is driven only by what `start` prints.

Run: python3 scripts/test_shape_filing.py
"""
import hashlib, json, os, random, shutil, subprocess, sys, tempfile
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader

sys.dont_write_bytecode = True  # loading the scripts leaves no __pycache__
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "shape-filing")
FIXTURE = os.path.join(HERE, "fixtures", "filing")


def load(name):
    loader = SourceFileLoader("pstack_rails_test_" + name.replace("-", "_"), os.path.join(HERE, name))
    script = module_from_spec(spec_from_loader(loader.name, loader))
    loader.exec_module(script)
    return script


session_cost = load("session-cost")

# Nothing here reads or writes the user's git config or transcripts. The origin is a local path.
ENV = {**{key: value for key, value in os.environ.items()
          if not key.startswith("GIT_") and key not in ("CLAUDE_CODE_SESSION_ID", "CLAUDE_CONFIG_DIR")},
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
       "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}
SESSION = "planning-session"
BRANCH = "shape/five-tickets"
FOLDER = ".pstack-rails/shapes/five-tickets"
CHECKPOINTS, COSTS = ".pstack-rails/checkpoints.tsv", ".pstack-rails/costs.tsv"
NAMES = ["A", "B", "C", "D", "E"]
PARTS = ("Criterion", "Goals", "Non-goals", "Acceptance criteria", "Paths", "Known facts")


def git(*args, cwd=None):
    result = subprocess.run(["git", *args], cwd=cwd, env=ENV, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"git {' '.join(args)} in {cwd}: {result.stderr.strip()}")
    return result.stdout.strip()


def write(root, name, content):
    path = os.path.join(root, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(content)


def read(root, name):
    with open(os.path.join(root, name), encoding="utf-8") as handle:
        return handle.read()


def edit(root, name, old, new):
    text = read(root, f"{FOLDER}/{name}")
    if old not in text:
        raise RuntimeError(f"{name} no longer holds {old!r}")
    write(root, f"{FOLDER}/{name}", text.replace(old, new, 1))


def entry_of(facts, ticket):
    """The text of one `### ` entry of facts.md."""
    start = facts.index(f"\n### {ticket}: ") + 1
    end = facts.find("\n### ", start)
    return facts[start:] if end < 0 else facts[start:end + 1]


class World:
    """A bare origin whose main holds the fixture's workspace without its shape, and clones of it. The planning
    session's clone then has the shape on its branch, pushed."""

    def __init__(self, base):
        self.base = base
        self.origin = os.path.join(base, "origin.git")
        self.config = os.path.join(base, "claude")
        self.clones = 0
        git("init", "-q", "--bare", "-b", "main", self.origin)
        write(self.origin, "hooks/pre-receive", f"#!/bin/sh\ntest ! -e {base}/refuse-push\n")
        os.chmod(os.path.join(self.origin, "hooks", "pre-receive"), 0o755)
        seed = os.path.join(base, "seed")
        git("init", "-q", "-b", "main", seed)
        git("remote", "add", "origin", self.origin, cwd=seed)
        write(seed, ".pstack-rails/config.md", read(FIXTURE, ".pstack-rails/config.md"))
        for name in (CHECKPOINTS, COSTS):
            write(seed, name, read(FIXTURE, name).split("\n")[0] + "\n")
        git("add", ".", cwd=seed)
        git("commit", "-q", "-m", "workspace", cwd=seed)
        git("push", "-q", "origin", "main", cwd=seed)
        self.seed = seed
        self.root = self.clone(first=True)

    def clone(self, first=False):
        """A clone on the shape's branch: of origin's, or with `first` a new one that holds the fixture's shape."""
        self.clones += 1
        root = os.path.join(self.base, f"clone{self.clones}")
        git("clone", "-q", self.origin, root)
        if first:
            git("switch", "-q", "-c", BRANCH, cwd=root)
            shutil.copytree(os.path.join(FIXTURE, FOLDER), os.path.join(root, FOLDER))
            write(root, CHECKPOINTS, read(FIXTURE, CHECKPOINTS))
            git("add", ".", cwd=root)
            git("commit", "-q", "-m", "shape: save five-tickets", cwd=root)
            git("push", "-q", "origin", BRANCH, cwd=root)
        else:
            git("switch", "-q", BRANCH, cwd=root)
        return root

    def refuse_pushes(self, on=True):
        path = os.path.join(self.base, "refuse-push")
        if on:
            write(self.base, "refuse-push", "")
        elif os.path.exists(path):
            os.remove(path)

    def tip(self):
        return git("rev-parse", BRANCH, cwd=self.origin)

    def on_origin(self, path, rev=BRANCH):
        return git("show", f"{rev}:{path}", cwd=self.origin)

    def filed_on_origin(self):
        return json.loads(self.on_origin(f"{FOLDER}/filed.json"))

    def land(self):
        """The planning session lands the shape's branch on main, as one squashed commit."""
        git("fetch", "-q", "origin", cwd=self.seed)
        git("merge", "-q", "--squash", f"origin/{BRANCH}", cwd=self.seed)
        git("commit", "-q", "-m", "land", cwd=self.seed)
        git("push", "-q", "origin", "main", cwd=self.seed)

    def spend(self, output_tokens, session=SESSION):
        """One more message in a planning session's transcript."""
        path = os.path.join(self.config, "projects", "-work", f"{session}.jsonl")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as handle:
            number = os.path.getsize(path)
            handle.write(json.dumps({"type": "assistant", "message": {
                "id": f"m{number}", "model": next(iter(session_cost.PRICES)),
                "usage": {"input_tokens": 1, "output_tokens": output_tokens}}}) + "\n")

    def run(self, command, *args, root=None, session=SESSION):
        env = {**ENV, "CLAUDE_CONFIG_DIR": self.config, "CLAUDE_CODE_SESSION_ID": session}
        return subprocess.run([SCRIPT, command, FOLDER, *args], cwd=root or self.root, env=env, capture_output=True,
                              text=True, timeout=30)


def shown(done):
    return (done.returncode, done.stdout, done.stderr)


def want(done, code, out=None, err=()):
    """A problem unless `done` exited `code`, printed `out` when given, and said each of `err` on stderr."""
    ok = done.returncode == code and (out is None or done.stdout == out) and all(part in done.stderr for part in err)
    return [] if ok else [f"want exit {code}, {out!r} and {err} on stderr, got {shown(done)}"]


def findings(done, *lines):
    return want(done, 1, "".join(["findings:\n", *(f"  {line}\n" for line in lines)]))


def work(done):
    if done.returncode:
        raise RuntimeError(f"start: {shown(done)}")
    return done.stdout.splitlines()


def restamp(root, answer="yes"):
    """A new checkpoint of the folder as it is now, as `checkpoint check` stamps it and `log` answers it."""
    text = read(root, f"{FOLDER}/checkpoint.md")
    plan = read(root, f"{FOLDER}/plan.json") if os.path.exists(os.path.join(root, FOLDER, "plan.json")) else ""
    digest = hashlib.sha256((text + plan).encode()).hexdigest()
    write(root, f"{FOLDER}/stamp.json",
          json.dumps({"checkpoint": text.split("\n")[0], "hash": digest, "checked": digest[:12]}) + "\n")
    if answer:
        answered(root, answer, digest[:12])


def answered(root, answer, checked=None):
    checked = checked or json.loads(read(root, f"{FOLDER}/stamp.json"))["checked"]
    write(root, CHECKPOINTS, read(root, CHECKPOINTS)
          + "\t".join(("2026-12-31", "five-tickets", "none", "Levels 0 to 3", "it", answer, "words", checked)) + "\n")


# The fake tracker, and a helper that does only what the printed lines say

class Crash(Exception):
    pass


class Tracker:
    def __init__(self):
        self.tickets = {}  # key -> title
        self.creates = []  # the title of each create call

    def create(self, title, key=None):
        self.creates.append(title)
        key = key or f"FIX-{len(self.tickets) + 1}"
        self.tickets[key] = title
        return key

    def find(self, title):
        return next((key for key, other in self.tickets.items() if other == title), None)


def helper(world, root, tracker, stop=lambda point, name: False, session=SESSION):
    """One filing run. `stop(point, name)` kills it before a create, between a create and its key, or after a key."""
    for line in work(world.run("start", root=root, session=session)):
        verb, _, rest = line.partition(" ")
        if verb in ("done", "description:", "started:"):
            continue
        finds = line.startswith("find, then create ")
        if not (finds or verb == "create" or verb == "update"):
            raise RuntimeError(f"a line the helper does not know: {line!r}")
        if verb == "update":
            key, _, rest = rest.partition(" (")
            name, _, title = rest.partition("): ")
        else:
            name, _, title = line.removeprefix("find, then create ").removeprefix("create ").partition(": ")
        if stop("before", name):
            raise Crash
        title, *earlier = title.split(" (or: ")
        if verb == "update":
            tracker.tickets[key] = title
        else:
            titles = [title, *(old.removesuffix(")") for old in earlier)] if finds else []
            key = next(filter(None, map(tracker.find, titles)), None) or tracker.create(
                title, "FIX-P" if name == "container" else None)
            tracker.tickets[key] = title  # one found under an earlier title takes the current one
        if stop("between", name):
            raise Crash
        done = world.run("key", name, key, root=root, session=session)
        if done.returncode and "not on origin" not in done.stderr:
            raise RuntimeError(f"key: {shown(done)}")
        if stop("after", name):
            raise Crash
    if stop("done", ""):
        raise Crash
    done = world.run("done", root=root, session=session)
    if done.returncode and "not on origin" not in done.stderr:
        raise RuntimeError(f"done: {shown(done)}")


TITLES = ["Roster sync", "Roster record and store port", "Read the source roster page by page",
          "Apply a batch of roster changes once", "Sync the roster every 15 minutes",
          "Show the last sync run to an operator"]


def filed_once(world, tracker):
    """Exactly the container and the five tickets, each created once, and their keys on origin, finished."""
    problems = []
    if sorted(tracker.creates) != sorted(TITLES):
        problems.append(f"the tracker got these creates: {tracker.creates}")
    groups = list(world.filed_on_origin().values())
    keys = groups[0]["keys"] if len(groups) == 1 else {}
    if sorted(keys) != [*NAMES, "container"] or sorted(keys.values()) != sorted(tracker.tickets):
        problems.append(f"origin has the keys {groups}")
    if "finished" not in (groups[0] if groups else {}):
        problems.append("origin does not say the filing is finished")
    return problems


# Cases

def the_fixture_is_valid(base):
    world = World(base)
    problems = want(world.run("check"), 0, "findings: none\n")
    problems += want(world.run("check", "--yes"), 0,
                     "findings: none\nfiled: 0 of 5\nmissing: container, A, B, C, D, E\nfinished: no\n")
    digest = subprocess.run([os.path.join(HERE, "checkpoint"), "hash", os.path.join(FIXTURE, FOLDER)],
                            capture_output=True, text=True, timeout=20).stdout.strip()
    stamp = json.loads(read(FIXTURE, f"{FOLDER}/stamp.json"))
    row = read(FIXTURE, CHECKPOINTS).rstrip("\n").split("\n")[-1].split("\t")
    if (stamp["hash"], stamp["checked"], row[-1], row[-3]) != (digest, digest[:12], digest[:12], "yes"):
        problems.append(f"the fixture's stamp or row is not true of its text: {stamp} {row}")
    return problems


def a_stop_after_two_of_five_files_only_the_rest(base):
    world, tracker = World(base), Tracker()
    try:
        helper(world, world.root, tracker, stop=lambda point, name: point == "before" and name == "C")
        return ["the run was not stopped"]
    except Crash:
        pass
    problems = want(world.run("check", "--yes"), 0,
                    "findings: none\nfiled: 2 of 5\nmissing: C, D, E\nfinished: no\n")
    shutil.rmtree(world.root)  # the machine is gone
    root = world.clone()
    lines = work(world.run("start", root=root))
    wanted = ["done container: FIX-P", "done A: FIX-2", "done B: FIX-3",
              "find, then create C: Apply a batch of roster changes once",
              "find, then create D: Sync the roster every 15 minutes",
              "find, then create E: Show the last sync run to an operator",
              "description: write it whole, after the tickets",
              f"started: {next(iter(world.filed_on_origin().values()))['started']}"]
    if lines != wanted:
        problems.append(f"the second run prints {lines}")
    helper(world, root, tracker)
    problems += filed_once(world, tracker)
    return problems + want(world.run("check", "--yes", root=root), 0,
                           "findings: none\nfiled: 5 of 5\nmissing: none\nfinished: yes\n")


def the_first_run_creates_without_looking_up(base):
    world = World(base)
    lines = work(world.run("start"))
    wanted = ["create container: Roster sync", *(f"create {name}: {title}" for name, title in zip(NAMES, TITLES[1:])),
              "description: write it whole, after the tickets"]
    problems = [] if lines[:-1] == wanted and lines[-1].startswith("started: 2") else [f"the first run prints {lines}"]
    if "started" not in next(iter(world.filed_on_origin().values())):
        problems.append("the mark is not on origin before the first create")
    return problems


def a_death_between_create_and_key_is_found_by_title(base):
    world, tracker = World(base), Tracker()
    try:
        helper(world, world.root, tracker, stop=lambda point, name: point == "between" and name == "B")
    except Crash:
        pass
    problems = []
    if "find, then create B: Read the source roster page by page" not in work(world.run("start")):
        problems.append("the run that goes on does not look B up first")
    helper(world, world.root, tracker)
    return problems + filed_once(world, tracker)


def a_renamed_ticket_is_found_by_its_earlier_title(base):
    world, tracker = World(base), Tracker()
    try:
        helper(world, world.root, tracker, stop=lambda point, name: point == "between" and name == "B")
    except Crash:
        pass
    # A new yes renames B, which the tracker has and filed.json has no key for.
    old, new = TITLES[2], "Read the source roster in pages"
    facts = read(world.root, f"{FOLDER}/facts.md").replace(f"### B: {old}", f"### B: {new}")
    facts = facts.replace('Container: new "Roster sync"', "Container: FIX-P").replace("File: full",
                                                                                   "File: full\nKey: FIX-2", 1)
    write(world.root, f"{FOLDER}/facts.md", facts)
    write(world.root, f"{FOLDER}/checkpoint.md", "Level 3: the first wave.\n")
    restamp(world.root)
    wanted = f"find, then create B: {new} (or: {old})"
    lines = work(world.run("start"))
    problems = [] if wanted in lines else [f"want {wanted!r} in {lines}"]
    # And the run after one that died between finding it and saving its key prints the same.
    again = work(world.run("start"))
    problems += [] if wanted in again else [f"the next run prints {again}"]
    helper(world, world.root, tracker)
    created = [title for title in tracker.creates if title in (old, new)]
    if created != [old] or sorted(tracker.tickets.values()) != sorted([*TITLES[:2], new, *TITLES[3:]]):
        problems.append(f"the tracker got {tracker.creates} and holds {tracker.tickets}")
    return problems


def random_interruptions_file_each_ticket_once(base):
    problems, hit = [], set()
    for seed in range(5):
        rng = random.Random(seed)
        world, tracker = World(os.path.join(base, str(seed))), Tracker()
        root = world.root
        for run in range(12):
            chance = 0 if run > 3 else 0.2

            def stop(point, name):
                if rng.random() < chance:
                    hit.add(point)
                    return True
                return False

            world.refuse_pushes(False)
            try:
                if rng.random() < chance:
                    # A push that fails from here on: `start` or a `key` cannot reach origin.
                    hit.add("push")
                    started = world.run("start", root=root)
                    world.refuse_pushes()
                    if started.returncode == 0:
                        helper_without_start(world, root, tracker, work(started))
                else:
                    helper(world, root, tracker, stop)
                    break
            except Crash:
                pass
            world.refuse_pushes(False)
            if rng.random() < 0.5:
                hit.add("machine")
                shutil.rmtree(root)
                root = world.clone()
        found = filed_once(world, tracker)
        problems += [f"seed {seed}: {problem}" for problem in found]
    missed = {"before", "between", "after", "done", "push", "machine"} - hit
    return problems + ([f"no seed hit {sorted(missed)}"] if missed else [])


def helper_without_start(world, root, tracker, lines):
    """What a run does with the lines it has when origin refuses every push: one create, whose key stays local."""
    for line in lines:
        finds = line.startswith("find, then create ")
        if not (finds or line.startswith("create ")):
            continue
        name, _, title = line.removeprefix("find, then create ").removeprefix("create ").partition(": ")
        key = (tracker.find(title) if finds else None) or tracker.create(title, "FIX-P" if name == "container" else None)
        done = world.run("key", name, key, root=root)
        if done.returncode != 1 or done.stdout != f"filed {name} as {key}\n":
            raise RuntimeError(f"key with a refused push: {shown(done)}")
        return


def an_interrupted_run_has_its_cost_on_origin(base):
    world = World(base)
    world.spend(1000)
    problems = want(world.run("start"), 0)

    def row():
        return [line.split("\t") for line in world.on_origin(COSTS).split("\n")[1:] if line]

    first = row()
    if len(first) != 1 or first[0][1:5] != [SESSION, "roster-sync", "system", "Levels 0 to 3"] or first[0][7] != "5":
        problems.append(f"after start origin's costs are {first}")
    world.spend(900_000)
    problems += want(world.run("key", "A", "FIX-1"), 0, "filed A as FIX-1\n")
    second = row()
    if len(second) != 1 or float(second[0][6]) <= float(first[0][6]):
        problems.append(f"the key did not replace the session's row: {first} then {second}")
    # The run stops here. The planning session lands the branch: main has the row and the key.
    world.land()
    if world.on_origin(COSTS, "main") != world.on_origin(COSTS) or SESSION not in world.on_origin(COSTS, "main"):
        problems.append(f"main has {world.on_origin(COSTS, 'main')!r}")
    if '"FIX-1"' not in world.on_origin(f"{FOLDER}/filed.json", "main"):
        problems.append("main lacks the key")
    return problems


def a_cost_that_cannot_be_priced_does_not_lose_a_key(base):
    world = World(base)
    problems = want(world.run("start"), 0, err=("shape-filing: the cost row is not recorded: no transcript",))
    problems += want(world.run("key", "A", "FIX-1"), 0, "filed A as FIX-1\n",
                     ("shape-filing: the cost row is not recorded",))
    if '"FIX-1"' not in world.on_origin(f"{FOLDER}/filed.json"):
        problems.append("the key is not on origin")
    return problems


def nothing_is_filed_without_a_logged_yes(base):
    problems = []

    def no_stamp(root):
        os.remove(os.path.join(root, FOLDER, "stamp.json"))
        return "no stamp: run check first"

    def stale_stamp(root):
        write(root, f"{FOLDER}/checkpoint.md", read(root, f"{FOLDER}/checkpoint.md") + "\nOne more line.\n")
        return "text changed since the stamp"

    def no_row(root):
        write(root, CHECKPOINTS, read(root, CHECKPOINTS).split("\n")[0] + "\n")
        return None

    def refused(root):
        restamp(root, answer=None)
        write(root, CHECKPOINTS, read(root, CHECKPOINTS).split("\n")[0] + "\n")
        answered(root, "no")
        return None

    def yes_then_changes(root):
        answered(root, "changes")
        return None

    def yes_then_no(root):
        answered(root, "no")
        return None

    for number, change in enumerate((no_stamp, stale_stamp, no_row, refused, yes_then_changes, yes_then_no)):
        world = World(os.path.join(base, str(number)))
        said = change(world.root) or f"no logged yes for {json.loads(read(FIXTURE, FOLDER + '/stamp.json'))['checked']}"
        before = world.tip(), git("status", "--porcelain", cwd=world.root)
        found = findings(world.run("start"), said)
        found += findings(world.run("check", "--yes"), said)
        found += want(world.run("key", "A", "FIX-1"), 1, "", (f"shape-filing: {said}",))
        found += want(world.run("done"), 1, "", (f"shape-filing: {said}",))
        if (world.tip(), git("status", "--porcelain", cwd=world.root)) != before:
            found.append("something was written or pushed")
        problems += [f"{change.__name__}: {problem}" for problem in found]
    # A yes after a no of the same text is a yes again.
    world = World(os.path.join(base, "again"))
    answered(world.root, "no")
    answered(world.root, "yes")
    return problems + want(world.run("start"), 0)


def a_ticket_with_no_entry_or_part_is_named(base):
    world = World(base)
    facts = read(world.root, f"{FOLDER}/facts.md")
    problems = []

    def with_facts(text, *lines):
        write(world.root, f"{FOLDER}/facts.md", text)
        found = findings(world.run("check"), *lines)
        return found + findings(world.run("start"), *lines)

    entry = entry_of(facts, "C")
    problems += with_facts(facts.replace(entry, ""), "ticket C has no entry in facts.md")
    for part in PARTS:
        start = entry.index("Criterion: " if part == "Criterion" else f"#### {part}\n")
        end = entry.find("\n#### ", start + 4)
        cut = entry[:start] + (entry[end + 1:] if end >= 0 else "")
        problems += with_facts(facts.replace(entry, cut), f"ticket C: no {part}")
        if part != "Criterion":
            empty = entry[:start] + f"#### {part}\n\n<!-- nothing -->\n\n" + (entry[end + 1:] if end >= 0 else "")
            problems += with_facts(facts.replace(entry, empty), f"ticket C: no {part}")
    # A heading in a fence is not one, so it neither gives a part nor makes an entry.
    goals = entry[entry.index("#### Goals\n"):entry.index("#### Non-goals\n")]
    fenced = entry.replace(goals, "```markdown\n" + goals + "```\n\n")
    problems += with_facts(facts.replace(entry, fenced), "ticket C: no Goals")
    problems += with_facts(facts.replace(entry, f"```markdown\n{entry}```\n"), "ticket C has no entry in facts.md")
    problems += with_facts(facts.replace("## North star\n", "```\n## North star\n```\n"), "no North star")
    # A fence is content.
    known = entry[entry.index("#### Known facts\n"):]
    write(world.root, f"{FOLDER}/facts.md", facts.replace(known, "#### Known facts\n\n```sql\nselect 1;\n```\n\n"))
    problems += want(world.run("check"), 0, "findings: none\n")
    if os.path.exists(os.path.join(world.root, FOLDER, "filed.json")):
        problems.append("a start with a finding wrote filed.json")
    return problems


def the_other_findings_are_told(base):
    world = World(base)
    facts = read(world.root, f"{FOLDER}/facts.md")
    cost = next(line for line in facts.split("\n") if line.startswith("Cost row: "))
    problems = []
    cases = (
        ('Container: new "Roster sync"\n', "", "no Container line"),
        ('new "Roster sync"', "new Roster sync", 'Container: new needs a name, as in Container: new "Sync"'),
        (cost + "\n", "", "no Cost row line"),
        ("--target 5", "--target 0", "Cost row: bad arguments: --target is not a number over 0: 0"),
        ("--target 5", "", "Cost row: bad arguments: --append needs --target"),
        ("--target 5", "--target 5 --since 2026-01-01",
         "Cost row: bad arguments: --append records the whole session, so it takes no --since"),
        ("--target 5", "--target 5 /etc/passwd", "Cost row: bad arguments: not a flag: /etc/passwd"),
        ('"Levels 0 to 3"', '"Levels 0 to 3', "Cost row: No closing quotation"),
        ("## Big picture", "## Small picture", "no Big picture"),
        ("### A: Roster record and store port\n\nFile: full", "### A: Roster record and store port\n\nFile: whole",
         "ticket A: File is not one of full, stub, setup, pass, none"),
        ("### A: Roster record and store port", "### A", "ticket A: no title"),
    )
    for old, new, line in cases:
        write(world.root, f"{FOLDER}/facts.md", facts.replace(old, new, 1))
        problems += findings(world.run("check"), line)
    # Two entries of one tracker ticket, whatever their kinds.
    twice = facts.replace("File: full", "File: full\nKey: FIX-7", 1).replace(
        "### B: Read the source roster page by page\n\nFile: full",
        "### B: Read the source roster page by page\n\nFile: none\nKey: FIX-7")
    write(world.root, f"{FOLDER}/facts.md", twice)
    problems += findings(world.run("check"), "tickets A and B: both have Key: FIX-7")
    # A person's ticket is never written as one that is handed over.
    plan = read(world.root, f"{FOLDER}/plan.json")
    data = json.loads(plan)
    data["tickets"][0]["kind"] = "setup"
    write(world.root, f"{FOLDER}/plan.json", json.dumps(data))
    for kind in ("full", "stub"):
        write(world.root, f"{FOLDER}/facts.md", facts.replace("File: full", f"File: {kind}", 1))
        problems += findings(world.run("check"),
                             'ticket A is setup in plan.json, a person\'s work: write "File: setup"')
    write(world.root, f"{FOLDER}/facts.md", facts.replace("File: full", "File: setup", 1))
    problems += want(world.run("check"), 0, "findings: none\n")
    write(world.root, f"{FOLDER}/plan.json", plan)
    write(world.root, f"{FOLDER}/facts.md", facts + "\n" + entry_of(facts, "E"))
    problems += findings(world.run("check"), "ticket E: two entries")
    write(world.root, f"{FOLDER}/facts.md", facts + "\n### container: Extra\n\nFile: none\n")
    problems += findings(world.run("check"), "ticket container: the name is reserved")
    # An entry after a fence or comment that is never closed is swallowed, so the open one is told.
    hidden = entry_of(facts, "E").replace("### E: ", "### Q: ").replace("File: full", "File: pass")
    line = facts.count("\n") + 2
    for opener, what in (("```", "a code fence"), ("<!-- a note", "an HTML comment")):
        write(world.root, f"{FOLDER}/facts.md", f"{facts}\n{opener}\n\n{hidden}")
        problems += findings(world.run("check"), f"facts.md ends inside {what} opened at line {line}")
    # A closed fence at the end is not open, and neither is one that ends with its list item or quote.
    for tail in ("```\nx\n```\n", "- ```\n  x\n", "> ```\n> x\n"):
        write(world.root, f"{FOLDER}/facts.md", f"{facts}\n{tail}")
        problems += want(world.run("check"), 0, "findings: none\n")
    os.remove(os.path.join(world.root, FOLDER, "facts.md"))
    problems += findings(world.run("check"), "no facts.md")
    write(world.root, f"{FOLDER}/facts.md", facts.split("## Tickets")[0] + "## Tickets\n")
    os.remove(os.path.join(world.root, FOLDER, "plan.json"))
    problems += want(world.run("check"), 0, "findings: none\n")
    restamp(world.root)
    problems += findings(world.run("start"), "no ticket to file")
    with open(os.path.join(world.root, FOLDER, "facts.md"), "wb") as handle:
        handle.write(b"\xff\n")
    problems += want(world.run("check"), 2, "", ("shape-filing: facts.md is not UTF-8",))
    problems += want(world.run("check", "--no-such"), 2, "", ("shape-filing: bad arguments",))
    return problems


def the_work_is_in_order(base):
    world = World(base)
    plan = json.loads(read(world.root, f"{FOLDER}/plan.json"))
    plan["tickets"].reverse()
    write(world.root, f"{FOLDER}/plan.json", json.dumps(plan))
    restamp(world.root)
    facts = read(world.root, f"{FOLDER}/facts.md")
    facts = facts.replace('Container: new "Roster sync"', "Container: FIX-P")
    facts = facts.replace("### C: Apply a batch of roster changes once\n\nFile: full",
                          "### C: Apply a batch of roster changes once\n\nFile: full\nKey: FIX-9")
    facts = facts.replace("### E: Show the last sync run to an operator\n\nFile: full",
                          "### E: Show the last sync run to an operator\n\nFile: none")
    part = entry_of(facts, "A").replace("### A: Roster record and store port", "### Q: Roster sync: human QA pass") \
        .replace("File: full", "File: pass")
    sub = entry_of(facts, "A").replace("### A: Roster record and store port", "### S1: The first slice") \
        .replace("File: full", "File: setup\nParent: D")
    # The plan has no row for either slice, so S2 takes its blocker from its own line.
    then = sub.replace("### S1: The first slice", "### S2: The second slice") \
        .replace("#### Known facts\n", "#### Known facts\n\n- **Blocked by** S1: the first slice\n")
    facts = facts.replace("## Tickets\n\n", f"## Tickets\n\n{part}{then}{sub}")
    write(world.root, f"{FOLDER}/facts.md", facts)
    lines = work(world.run("start"))
    wanted = ["create A: Roster record and store port",  # first: every other one waits for it
              "update FIX-9 (C): Apply a batch of roster changes once",  # then the plan's order, C before B here
              "create B: Read the source roster page by page", "create D: Sync the roster every 15 minutes",
              "create S1: The first slice", "create S2: The second slice",
              "find, then create Q: Roster sync: human QA pass",
              "description: write it whole, after the tickets"]
    problems = [] if lines[:-1] == wanted else [f"the work is {lines}"]

    # Without plan.json the blockers are the lines under Known facts, and there is no description to write.
    world = World(os.path.join(base, "no-plan"))
    os.remove(os.path.join(world.root, FOLDER, "plan.json"))
    restamp(world.root)
    facts = read(world.root, f"{FOLDER}/facts.md")
    head, tickets = facts.split("## Tickets\n")
    first = entry_of(facts, "A").replace("#### Known facts\n",
                                         "#### Known facts\n\n- **Blocked by** B: the reader\n")
    second = entry_of(facts, "B")
    # D names its blocker by the tracker key that C's entry gives, and comes before C.
    fourth = entry_of(facts, "D").replace("#### Known facts\n",
                                          "#### Known facts\n\n- **Blocked by** FIX-9: the writer\n")
    third = entry_of(facts, "C").replace("File: full", "File: full\nKey: FIX-9")
    write(world.root, f"{FOLDER}/facts.md", f"{head}## Tickets\n\n{first}{second}{fourth}{third}")
    lines = work(world.run("start"))
    wanted = ["create container: Roster sync", "create B: Read the source roster page by page",
              "create A: Roster record and store port", "update FIX-9 (C): Apply a batch of roster changes once",
              "create D: Sync the roster every 15 minutes"]
    problems += [] if lines[:-1] == wanted else [f"without a plan the work is {lines}"]

    # A cycle drops nothing: it is told and nothing is written.
    world = World(os.path.join(base, "cycle"))
    edit(world.root, "plan.json", '"blockedBy": []', '"blockedBy": [{"key": "D", "artifact": "it"}]')
    restamp(world.root)
    for command in (("check",), ("start",)):
        problems += want(world.run(*command), 2, "", ("shape-filing: cycle in the blockers among: A, B, C, D, E",))
    if os.path.exists(os.path.join(world.root, FOLDER, "filed.json")):
        problems.append("a cycle left filed.json")
    return problems


def a_key_is_saved_once(base):
    world = World(base)
    problems = want(world.run("key", "A", "FIX-1"), 1, "", ("this yes has no start",))
    problems += want(world.run("start"), 0)
    problems += want(world.run("key", "A", "FIX-1"), 0, "filed A as FIX-1\n")
    before = read(world.root, f"{FOLDER}/filed.json")
    for args, said in ((("A", "FIX-2"), "ticket A already has the key FIX-1"),
                       (("B", "FIX-1"), "the key FIX-1 is that of ticket A"),
                       (("Z", "FIX-3"), "facts.md has no ticket Z to file"),
                       (("B", " "), "the key is blank or holds a tab or a newline"),
                       (("B", "FIX\t3"), "the key is blank or holds a tab or a newline")):
        problems += want(world.run("key", *args), 1, "", (said,))
    if read(world.root, f"{FOLDER}/filed.json") != before:
        problems.append("a refused key was written")
    tip = world.tip()
    problems += want(world.run("key", "A", "FIX-1"), 0, "filed A as FIX-1\n")
    if world.tip() != tip:
        problems.append("the same key again made a new commit")
    world.refuse_pushes()
    problems += want(world.run("key", "B", "FIX-2"), 1, "filed B as FIX-2\n",
                     ("shape-filing: B is saved in the folder and not on origin: cannot push",))
    if '"FIX-2"' in world.on_origin(f"{FOLDER}/filed.json") or '"FIX-2"' not in read(world.root, f"{FOLDER}/filed.json"):
        problems.append("want the key in the folder and not on origin")
    world.refuse_pushes(False)
    problems += want(world.run("key", "C", "FIX-3"), 0, "filed C as FIX-3\n")
    keys = next(iter(world.filed_on_origin().values()))["keys"]
    if keys != {"A": "FIX-1", "B": "FIX-2", "C": "FIX-3"}:
        problems.append(f"origin has {keys}")
    left = [name for name in os.listdir(os.path.join(world.root, FOLDER)) if name.endswith(".tmp")]
    return problems + ([f"temporary files stay: {left}"] if left else [])


def filing_is_done_only_after_done(base):
    world = World(base)
    world.spend(1000)
    problems = want(world.run("done"), 1, "", ("this yes has no start",))
    problems += want(world.run("start"), 0)
    problems += want(world.run("done"), 1, "", ("not finished: no key for container, A, B, C, D, E",))
    for number, name in enumerate(NAMES, 2):
        problems += want(world.run("key", name, f"FIX-{number}"), 0, f"filed {name} as FIX-{number}\n")
    # The new container counts.
    status = "findings: none\nfiled: 5 of 5\nmissing: {}\nfinished: {}\n"
    problems += want(world.run("check", "--yes"), 0, status.format("container", "no"))
    problems += want(world.run("done"), 1, "", ("not finished: no key for container",))
    problems += want(world.run("key", "container", "FIX-P"), 0, "filed container as FIX-P\n")
    # Every key is saved and the run died before the description: it is not finished.
    problems += want(world.run("check", "--yes"), 0, status.format("none", "no"))
    lines = work(world.run("start"))
    if "description: write it whole, after the tickets" not in lines:
        problems.append(f"an unfinished run has no description to write: {lines}")

    def cost():
        return float(world.on_origin(COSTS).split("\n")[1].split("\t")[6])

    before = cost()
    world.spend(900_000)
    world.refuse_pushes()
    problems += want(world.run("done"), 1, "finished\n",
                     ("finished is saved in the folder and not on origin: cannot push",))
    world.refuse_pushes(False)
    problems += want(world.run("done"), 0, "finished\n")
    if "finished" not in next(iter(world.filed_on_origin().values())) or cost() <= before:
        problems.append("`done` did not save the finish and the cost row")
    finished = read(world.root, f"{FOLDER}/filed.json")
    problems += want(world.run("done"), 0, "finished\n")
    if read(world.root, f"{FOLDER}/filed.json") != finished:
        problems.append("a second `done` changed filed.json")
    problems += want(world.run("check", "--yes"), 0, status.format("none", "yes"))
    lines = work(world.run("start"))
    if [line for line in lines if not line.startswith(("done ", "started: "))]:
        problems.append(f"a finished run has work: {lines}")
    return problems


def a_start_that_cannot_push_prints_no_work(base):
    world = World(base)
    world.refuse_pushes()
    problems = want(world.run("start"), 1, "", ("not on origin, so create no ticket", "cannot push"))
    world.refuse_pushes(False)
    lines = work(world.run("start"))
    if "find, then create A: Roster record and store port" not in lines:
        problems.append(f"the next start does not look up first: {lines}")
    return problems


def the_plan_takes_the_tracker_keys(base):
    world = World(base)
    stamped = {name: read(world.root, f"{FOLDER}/{name}") for name in ("plan.json", "stamp.json", "checkpoint.md")}
    helper(world, world.root, Tracker())
    problems = [f"the run changed {name}" for name, text in stamped.items()
                if read(world.root, f"{FOLDER}/{name}") != text or world.on_origin(f"{FOLDER}/{name}") != text.strip()]
    done = world.run("plan")
    plan = json.loads(done.stdout)
    got = {ticket["key"]: [blocker["key"] for blocker in ticket["blockedBy"]] for ticket in plan["tickets"]}
    want_keys = {"FIX-2": [], "FIX-3": ["FIX-2"], "FIX-4": ["FIX-2"], "FIX-5": ["FIX-3", "FIX-4"], "FIX-6": ["FIX-2"]}
    if done.returncode or got != want_keys:
        problems.append(f"plan printed {got}: {done.stderr}")
    drawn = subprocess.run([os.path.join(HERE, "graph"), "--mermaid"], input=done.stdout, capture_output=True,
                           text=True, timeout=20)
    if drawn.returncode or "FIX-5 Sync the roster" not in drawn.stdout:
        problems.append(f"graph cannot read it: {shown(drawn)}")
    os.remove(os.path.join(world.root, FOLDER, "plan.json"))
    return problems + want(world.run("plan"), 2, "", ("shape-filing: no plan.json",))


def a_later_yes_updates_what_an_earlier_one_filed(base):
    world, tracker = World(base), Tracker()
    helper(world, world.root, tracker)
    write(world.root, f"{FOLDER}/checkpoint.md", "Level 3: the first wave.\n")
    restamp(world.root)
    facts = read(world.root, f"{FOLDER}/facts.md")
    problems = findings(
        world.run("start"),
        *(f'ticket {name} was filed as FIX-{number} under an earlier yes: give it "Key: FIX-{number}", or another name'
          for number, name in enumerate(NAMES, 2)),
        'the container was created as FIX-P under an earlier yes: write "Container: FIX-P"')
    # A is written in full again, B to E stay as they are, and F is new.
    facts = facts.replace('Container: new "Roster sync"', "Container: FIX-P")
    # An entry named by the tracker key it was filed under, as a plan rebuilt from the tracker names it.
    named = facts.split("## Tickets")[0].replace('Container: new "Roster sync"', "Container: FIX-P")
    write(world.root, f"{FOLDER}/facts.md", named + "## Tickets\n\n" + entry_of(facts, "B").replace("### B: ", "### FIX-3: "))
    os.rename(os.path.join(world.root, FOLDER, "plan.json"), os.path.join(base, "plan.json"))
    restamp(world.root)
    problems += findings(world.run("start"), 'ticket FIX-3 is in the tracker: give it "Key: FIX-3"')
    os.rename(os.path.join(base, "plan.json"), os.path.join(world.root, FOLDER, "plan.json"))
    facts = facts.replace("File: full", "File: full\nKey: FIX-2", 1)
    head, rest = facts.split("\n### B: ", 1)
    rest = ("\n### B: " + rest).replace("File: full", "File: none")
    added = entry_of(facts, "E").replace("### E: Show the last sync run to an operator", "### F: Alert on a late run")
    write(world.root, f"{FOLDER}/facts.md", head + rest + "\n" + added)
    edit(world.root, "plan.json", "\n]}", ',\n  {"key": "F", "title": "Alert on a late run", "kind": "feature",'
         ' "blockedBy": [{"key": "D", "artifact": "the runs"}]}\n]}')
    restamp(world.root)
    lines = work(world.run("start"))
    started = sorted(group["started"] for group in world.filed_on_origin().values())
    wanted = ["update FIX-2 (A): Roster record and store port", "find, then create F: Alert on a late run",
              "description: write it whole, after the tickets", f"started: {started[0]}"]
    if lines != wanted:
        problems.append(f"the later run prints {lines}")
    plan = json.loads(world.run("plan").stdout)
    if [ticket["key"] for ticket in plan["tickets"]] != ["FIX-2", "FIX-3", "FIX-4", "FIX-5", "FIX-6", "F"]:
        problems.append(f"the plan lacks the earlier keys: {plan['tickets']}")
    # A key that an earlier yes saved for another ticket is not this one's.
    before = read(world.root, f"{FOLDER}/filed.json")
    for key, name in (("FIX-3", "B"), ("FIX-P", "container")):
        problems += want(world.run("key", "F", key), 1, "",
                         (f"the key {key} is that of ticket {name}, saved under an earlier yes",))
    if read(world.root, f"{FOLDER}/filed.json") != before:
        problems.append("the key of another ticket was written")
    # A pass ticket is found by its title, so it may take a key saved under another name.
    with_pass = read(world.root, f"{FOLDER}/facts.md")
    pass_entry = entry_of(with_pass, "F").replace("### F: ", "### P: ").replace("File: full", "File: pass")
    write(world.root, f"{FOLDER}/facts.md", with_pass + "\n" + pass_entry)
    problems += want(world.run("key", "P", "FIX-6"), 0, "filed P as FIX-6\n")
    write(world.root, f"{FOLDER}/facts.md", with_pass)
    helper(world, world.root, tracker)
    if tracker.creates.count("Alert on a late run") != 1 or len(tracker.creates) != 7:
        problems.append(f"creates: {tracker.creates}")
    return problems + want(world.run("check", "--yes"), 0,
                           "findings: none\nfiled: 2 of 2\nmissing: none\nfinished: yes\n")


def a_later_session_is_sent_to_the_branch_on_origin(base):
    world, tracker = World(base), Tracker()
    world.spend(1000)
    helper(world, world.root, tracker)
    world.land()

    def from_main(name):
        root = os.path.join(base, name)
        git("clone", "-q", world.origin, root)
        git("switch", "-q", "-c", BRANCH, "origin/main", cwd=root)
        return root

    # The landed branch is still on origin and holds nothing that main lacks.
    problems = want(world.run("check", "--yes", root=from_main("after-landing")), 0,
                    "findings: none\nfiled: 5 of 5\nmissing: none\nfinished: yes\n")
    # A second yes on the branch, whose filing run dies after 1 of 3.
    facts = read(world.root, f"{FOLDER}/facts.md")
    last = entry_of(facts, "E")
    facts = facts.replace('Container: new "Roster sync"', "Container: FIX-P").replace("File: full", "File: none")
    plan = json.loads(read(world.root, f"{FOLDER}/plan.json"))
    for name in "FGH":
        title = f"Alert {name} on a late run"
        facts += "\n" + last.replace("### E: Show the last sync run to an operator", f"### {name}: {title}")
        plan["tickets"].append({"key": name, "title": title, "kind": "feature", "blockedBy": []})
    write(world.root, f"{FOLDER}/facts.md", facts)
    write(world.root, f"{FOLDER}/plan.json", json.dumps(plan))
    write(world.root, f"{FOLDER}/checkpoint.md", "Level 3: the first wave.\n")
    restamp(world.root)
    try:
        helper(world, world.root, tracker, stop=lambda point, name: point == "before" and name == "G")
        return problems + ["the run was not stopped"]
    except Crash:
        pass
    shutil.rmtree(world.root)  # the machine is gone
    later, tip = from_main("later"), world.tip()
    behind = f"origin's {BRANCH} has commits this clone lacks: work on that branch at origin's commit"
    for command in (("check", "--yes"), ("start",)):
        problems += findings(world.run(*command, root=later, session="later-session"), behind)
    if world.tip() != tip or git("status", "--porcelain", cwd=later):
        problems.append("something was written or pushed from the branch made again from main")
    root = world.clone()
    world.spend(2000, session="later-session")
    helper(world, root, tracker, session="later-session")
    new = [title for title in tracker.creates if title.startswith("Alert ")]
    if new != [f"Alert {name} on a late run" for name in "FGH"]:
        problems.append(f"the second wave's creates: {new}")
    world.land()
    rows = [line.split("\t")[1] for line in world.on_origin(COSTS, "main").split("\n")[1:] if line]
    if sorted(rows) != ["later-session", SESSION]:
        problems.append(f"main's cost rows are of {rows}")
    # An origin that cannot be reached is a warning, and check goes on.
    git("remote", "set-url", "origin", os.path.join(base, "gone.git"), cwd=root)
    done = world.run("check", "--yes", root=root)
    problems += want(done, 0, err=("shape-filing: not compared with origin: ",))
    return problems + ([] if done.stdout.startswith("findings: none\n") else [f"with no origin: {shown(done)}"])


CASES = [
    the_fixture_is_valid,
    a_stop_after_two_of_five_files_only_the_rest,
    the_first_run_creates_without_looking_up,
    a_death_between_create_and_key_is_found_by_title,
    a_renamed_ticket_is_found_by_its_earlier_title,
    random_interruptions_file_each_ticket_once,
    an_interrupted_run_has_its_cost_on_origin,
    a_cost_that_cannot_be_priced_does_not_lose_a_key,
    nothing_is_filed_without_a_logged_yes,
    a_ticket_with_no_entry_or_part_is_named,
    the_other_findings_are_told,
    the_work_is_in_order,
    a_key_is_saved_once,
    filing_is_done_only_after_done,
    a_start_that_cannot_push_prints_no_work,
    the_plan_takes_the_tracker_keys,
    a_later_yes_updates_what_an_earlier_one_filed,
    a_later_session_is_sent_to_the_branch_on_origin,
]

failed = 0
for case in CASES:
    base = os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-shape-filing-"))
    try:
        problems = case(base)
    finally:
        shutil.rmtree(base)
    if problems:
        failed += 1
        print(f"FAIL {case.__name__}: " + "; ".join(problems))
print(f"{len(CASES) - failed}/{len(CASES)} pass")
sys.exit(1 if failed else 0)
