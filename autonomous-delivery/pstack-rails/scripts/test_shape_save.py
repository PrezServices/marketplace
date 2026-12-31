#!/usr/bin/env python3
"""Tests for scripts/shape-save: drives the real script with real git against a throwaway bare origin, and checks
its pure log merge on seeded random logs.

Run: python3 scripts/test_shape_save.py
"""
import os, random, shutil, subprocess, sys, tempfile
from collections import Counter
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader

sys.dont_write_bytecode = True  # loading the scripts leaves no __pycache__
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "shape-save")


def load(name):
    loader = SourceFileLoader("pstack_rails_test_" + name.replace("-", "_"), os.path.join(HERE, name))
    script = module_from_spec(spec_from_loader(loader.name, loader))
    loader.exec_module(script)
    return script


shape_save, session_cost = load("shape-save"), load("session-cost")

# Nothing here reads or writes the user's git config. The origin is a local path.
ENV = {**{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
       "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}

CHECKPOINTS, COSTS = ".pstack-rails/checkpoints.tsv", ".pstack-rails/costs.tsv"
CHECKPOINT_HEADER, COST_HEADER = shape_save.LOGS[CHECKPOINTS][0], shape_save.LOGS[COSTS][0]


def run_git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, env=ENV, capture_output=True, text=True)


def git(*args, cwd=None):
    result = run_git(*args, cwd=cwd)
    if result.returncode:
        raise RuntimeError(f"git {' '.join(args)} in {cwd}: {result.stderr.strip()}")
    return result.stdout.strip()


def write(root, name, content):
    path = os.path.join(root, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(content)


def read(root, name):
    with open(os.path.join(root, name), "rb") as handle:
        return handle.read()


def commit(root, files, message="work"):
    for name, content in files.items():
        write(root, name, content)
    git("add", *files, cwd=root)
    git("commit", "-q", "-m", message, cwd=root)


def folder_of(slug):
    return f".pstack-rails/shapes/{slug}"


def checkpoint_row(slug, answer="yes"):
    return "\t".join(("2026-12-31", slug, "none", "Change", "do it", answer, "their words", "0123456789ab"))


def cost_row(session, usd):
    return "\t".join(("2026-12-31", session, "p", "change", "Change", "claude-sonnet-5-6", usd, "3"))


def add_checkpoint(root, slug, answer="yes"):
    """As `checkpoint log` writes it."""
    path = os.path.join(root, CHECKPOINTS)
    header = "" if os.path.exists(path) else CHECKPOINT_HEADER + "\n"
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(header + checkpoint_row(slug, answer) + "\n")


def add_cost(root, session, usd):
    """As `session-cost --append` writes it."""
    session_cost.write_row(os.path.join(root, COSTS), session, cost_row(session, usd))


class World:
    """A bare origin whose main holds a workspace with the two empty logs, and clones of it."""

    def __init__(self, base):
        self.base = base
        self.origin = os.path.join(base, "origin.git")
        git("init", "-q", "--bare", "-b", "main", self.origin)
        self.seed = os.path.join(base, "seed")
        git("init", "-q", "-b", "main", self.seed)
        git("remote", "add", "origin", self.origin, cwd=self.seed)
        commit(self.seed, {".pstack-rails/config.md": "config\n", CHECKPOINTS: CHECKPOINT_HEADER + "\n",
                           COSTS: COST_HEADER + "\n", "README": "workspace\n"})
        git("push", "-q", "origin", "main", cwd=self.seed)

    def clone(self, name="work", branch="shape/a"):
        root = os.path.join(self.base, name)
        git("clone", "-q", self.origin, root)
        if branch:
            git("switch", "-q", "-c", branch, cwd=root)
        return root

    def shape(self, root, slug="a"):
        """A shape folder with a row in each log, as a playbook leaves them before its checkpoint."""
        write(root, f"{folder_of(slug)}/checkpoint.md", f"Change: {slug}\n")
        write(root, f"{folder_of(slug)}/stamp.json", '{"checked": "0123456789ab"}\n')
        add_checkpoint(root, slug)
        add_cost(root, f"session-{slug}", "1.00")

    def pull_seed(self):
        git("fetch", "-q", "origin", cwd=self.seed)
        git("merge", "-q", "--ff-only", "origin/main", cwd=self.seed)

    def squash_land(self, branch):
        self.pull_seed()
        git("merge", "-q", "--squash", f"origin/{branch}", cwd=self.seed)
        git("commit", "-q", "-m", f"land {branch}", cwd=self.seed)
        git("push", "-q", "origin", "main", cwd=self.seed)

    def move_main(self, files):
        self.pull_seed()
        commit(self.seed, files, "main moves")
        git("push", "-q", "origin", "main", cwd=self.seed)

    def tip(self, branch):
        done = run_git("rev-parse", "-q", "--verify", f"refs/heads/{branch}", cwd=self.origin)
        return done.stdout.strip() or None


def save(root, slug="a", cwd=None, env=ENV, args=None):
    args = [folder_of(slug)] if args is None else args
    return subprocess.run([SCRIPT, *args], cwd=cwd or root, env=env, capture_output=True, text=True, timeout=20)


def saved(done, slug="a", branch="shape/a"):
    ok = done.returncode == 0 and done.stdout.startswith(f"saved {slug} on {branch} at ")
    return [] if ok else [f"want saved, got {(done.returncode, done.stdout, done.stderr)}"]


def refused(done, code, *parts):
    ok = done.returncode == code and not done.stdout and "shape-save: " in done.stderr
    ok = ok and all(part in done.stderr for part in parts)
    return [] if ok else [f"want exit {code} naming {parts}, got {(done.returncode, done.stdout, done.stderr)}"]


def nothing(done, branch="shape/a"):
    ok = done.returncode == 0 and done.stdout == f"nothing to save on {branch}\n"
    return [] if ok else [f"want nothing to save, got {(done.returncode, done.stdout, done.stderr)}"]


def committed(root, rev="HEAD"):
    return sorted(git("diff-tree", "--no-commit-id", "--name-only", "-r", rev, cwd=root).split("\n"))


def table(root, rev, path):
    return git("show", f"{rev}:{path}", cwd=root).split("\n")[1:]


def lands_cleanly(world, branch, only):
    """The branch merges into main without a conflict, and its PR holds only the files of `only`."""
    world.pull_seed()
    git("fetch", "-q", "origin", cwd=world.seed)
    changed = git("diff", "--name-only", f"main...origin/{branch}", cwd=world.seed).split("\n")
    problems = [f"the PR also holds {path}" for path in changed if not path.startswith(tuple(only))]
    done = run_git("merge", "--no-ff", "-m", "land", f"origin/{branch}", cwd=world.seed)
    return problems + ([] if done.returncode == 0 else [f"the merge into main conflicts: {done.stdout}"])


def a_save_survives_the_machine(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    write(root, f"{folder_of('a')}/notes/facts.md", "inscripción & co\n")
    names = [f"{folder_of('a')}/{name}" for name in ("checkpoint.md", "stamp.json", "notes/facts.md")]
    before = {name: read(root, name) for name in [*names, CHECKPOINTS, COSTS]}
    problems = saved(save(root))
    shutil.rmtree(root)
    root = world.clone(branch=None)
    git("switch", "-q", "shape/a", cwd=root)
    problems += [f"{name} came back different" for name, content in before.items() if read(root, name) != content]
    if committed(root) != sorted(before):
        problems.append(f"the commit holds {committed(root)}")
    if git("log", "-1", "--format=%s", cwd=root) != "shape: save a":
        problems.append("another commit message")
    return problems


def two_shapes_end_with_both_rows(base):
    world = World(base)
    first, second = world.clone("first", "shape/a"), world.clone("second", "shape/b")
    world.shape(first, "a")
    world.shape(second, "b")
    problems = saved(save(first, "a"))
    world.squash_land("shape/a")
    problems += saved(save(second, "b"), "b", "shape/b")
    for path, want in ((CHECKPOINTS, [checkpoint_row("a"), checkpoint_row("b")]),
                       (COSTS, [cost_row("session-a", "1.00"), cost_row("session-b", "1.00")])):
        got = table(second, "HEAD", path)
        if got != want:
            problems.append(f"{path} has {got}")
    if len(git("rev-list", "--parents", "-1", "HEAD", cwd=second).split()) != 3:
        problems.append("main was not merged")
    if git("status", "--porcelain", cwd=second):
        problems.append("the tree is left dirty")
    return problems + lands_cleanly(world, "shape/b", (folder_of("b"), CHECKPOINTS, COSTS))


def the_first_two_shapes_of_a_workspace_end_with_both_rows(base):
    """main has no log yet, so both branches add each log."""
    world = World(base)
    git("rm", "-q", CHECKPOINTS, COSTS, cwd=world.seed)
    git("commit", "-q", "-m", "no logs yet", cwd=world.seed)
    git("push", "-q", "origin", "main", cwd=world.seed)
    first, second = world.clone("first", "shape/a"), world.clone("second", "shape/b")
    world.shape(first, "a")
    world.shape(second, "b")
    problems = saved(save(first, "a"))
    world.squash_land("shape/a")
    problems += saved(save(second, "b"), "b", "shape/b")
    for path, header, want in (
            (CHECKPOINTS, CHECKPOINT_HEADER, [checkpoint_row("a"), checkpoint_row("b")]),
            (COSTS, COST_HEADER, [cost_row("session-a", "1.00"), cost_row("session-b", "1.00")])):
        got = git("show", f"HEAD:{path}", cwd=second).split("\n")
        if got != [header, *want]:
            problems.append(f"{path} has {got}")
    return problems + lands_cleanly(world, "shape/b", (folder_of("b"), CHECKPOINTS, COSTS))


def a_session_cost_row_is_replaced_after_a_squash_landing(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    problems = saved(save(root))
    world.squash_land("shape/a")
    world.move_main({CHECKPOINTS: f"{CHECKPOINT_HEADER}\n{checkpoint_row('a')}\n{checkpoint_row('other')}\n"})
    add_cost(root, "session-a", "2.00")
    add_checkpoint(root, "a", "no")
    problems += saved(save(root))
    costs, answers = table(root, "HEAD", COSTS), table(root, "HEAD", CHECKPOINTS)
    if costs != [cost_row("session-a", "2.00")]:
        problems.append(f"costs: {costs}")
    if answers != [checkpoint_row("a"), checkpoint_row("other"), checkpoint_row("a", "no")]:
        problems.append(f"checkpoints: {answers}")
    return problems + lands_cleanly(world, "shape/a", (folder_of("a"), CHECKPOINTS, COSTS))


def main_is_refused(base):
    world = World(base)
    root = world.clone(branch=None)
    world.shape(root)
    before = git("status", "--porcelain", cwd=root), git("rev-parse", "HEAD", cwd=root), world.tip("main")
    problems = refused(save(root), 1, "main", "shape/a")
    if (git("status", "--porcelain", cwd=root), git("rev-parse", "HEAD", cwd=root), world.tip("main")) != before:
        problems.append("something was staged, committed or pushed on main")
    # The branch origin/HEAD names is refused too, and main stays refused beside it.
    git("switch", "-q", "-c", "trunk", cwd=root)
    git("push", "-q", "origin", "HEAD:refs/heads/trunk", cwd=root)
    git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk", cwd=root)
    problems += refused(save(root), 1, "on trunk")
    git("switch", "-q", "main", cwd=root)
    problems += refused(save(root), 1, "on main")
    git("switch", "-q", "--detach", cwd=root)
    return problems + refused(save(root), 1, "detached")


def other_work_is_left_alone(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    write(root, "README", "modified\n")
    write(root, "untracked", "new\n")
    write(root, "staged", "staged\n")
    write(root, ".pstack-rails/shapes/other/checkpoint.md", "another shape\n")
    git("add", "staged", cwd=root)
    others = ["README", "staged", "untracked", ".pstack-rails/shapes/other"]
    before = git("status", "--porcelain", "--", *others, cwd=root)
    problems = saved(save(root))
    if git("status", "--porcelain", "--", *others, cwd=root) != before or read(root, "README") != b"modified\n":
        problems.append(f"other work changed: {git('status', '--porcelain', cwd=root)}")
    wrong = [name for name in committed(root) if not name.startswith((folder_of("a") + "/", CHECKPOINTS, COSTS))]
    return problems + [f"the commit holds {name}" for name in wrong]


def a_deleted_file_is_deleted_on_origin(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    write(root, f"{folder_of('a')}/review.json", "[]\n")
    problems = saved(save(root))
    os.remove(os.path.join(root, folder_of("a"), "review.json"))
    problems += saved(save(root))
    if committed(root) != [f"{folder_of('a')}/review.json"]:
        problems.append(f"the commit holds {committed(root)}")
    if run_git("cat-file", "-e", f"shape/a:{folder_of('a')}/review.json", cwd=world.origin).returncode == 0:
        problems.append("origin still has the file")
    return problems


# Fails while <base>/broken is there. Each run adds a line to <base>/runs.
CHECK = """#!/bin/sh
echo checking
echo run >> ../runs
if read -r line; then echo stdin is open; exit 3; fi
test $# -eq 0 && test -d .pstack-rails && test ! -e ../broken
"""


def checked_world(base):
    world = World(base)
    world.move_main({"scripts/check": CHECK})
    os.chmod(os.path.join(world.seed, "scripts", "check"), 0o755)
    git("add", "scripts/check", cwd=world.seed)
    git("commit", "-q", "-m", "executable", cwd=world.seed)
    git("push", "-q", "origin", "main", cwd=world.seed)
    return world


def runs(base):
    return len(read(base, "runs").split()) if os.path.exists(os.path.join(base, "runs")) else 0


def the_workspace_check_runs_before_the_push(base):
    world = checked_world(base)
    root = world.clone()
    world.shape(root)
    write(base, "broken", "")
    done = save(root)
    problems = refused(done, 1, "scripts/check exited 1", "nothing is pushed", "checking")
    if world.tip("shape/a") or git("log", "-1", "--format=%s", cwd=root) != "shape: save a":
        problems.append("want the commit kept and nothing pushed")
    os.remove(os.path.join(base, "broken"))
    done = save(root)
    problems += saved(done)
    if "checking" not in done.stderr or done.stdout.count("\n") != 1:
        problems.append(f"the check's output is not on stderr: {done.stdout!r} {done.stderr!r}")
    problems += nothing(save(root))
    return problems + ([] if runs(base) == 2 else [f"the check ran {runs(base)} times, want 2"])


def a_check_that_cannot_run_refuses(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    write(root, "scripts/check", "#!/bin/sh\n")
    return refused(save(root), 1, "cannot run") + ([] if not world.tip("shape/a") else ["it pushed"])


def a_branch_with_no_new_commit_has_nothing_to_save(base):
    world = World(base)
    root = world.clone()
    os.makedirs(os.path.join(root, folder_of("a")))
    return nothing(save(root)) + ([] if not world.tip("shape/a") else ["it pushed"])


def a_branch_behind_origin_is_refused_before_committing(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    problems = saved(save(root))
    other = world.clone("other", branch=None)
    git("switch", "-q", "shape/a", cwd=other)
    commit(other, {f"{folder_of('a')}/elsewhere.md": "from another clone\n"})
    git("push", "-q", "origin", "shape/a", cwd=other)
    write(root, f"{folder_of('a')}/checkpoint.md", "Change: again\n")
    head = git("rev-parse", "HEAD", cwd=root)
    problems += refused(save(root), 1, "merge origin/shape/a")
    if git("rev-parse", "HEAD", cwd=root) != head:
        problems.append("it committed")
    if problems:
        return problems
    git("stash", "-q", cwd=root)
    git("merge", "-q", "origin/shape/a", cwd=root)
    git("stash", "pop", "-q", cwd=root)
    return problems + saved(save(root))


def a_conflict_outside_the_logs_is_aborted(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    world.move_main({f"{folder_of('a')}/checkpoint.md": "Change: main's own\n",
                     CHECKPOINTS: f"{CHECKPOINT_HEADER}\n{checkpoint_row('other')}\n"})
    problems = refused(save(root), 1, f"conflicts in {folder_of('a')}/checkpoint.md", "new branch")
    if git("status", "--porcelain", cwd=root) or run_git("rev-parse", "-q", "--verify", "MERGE_HEAD", cwd=root).stdout:
        problems.append(f"the merge is left behind: {git('status', '--porcelain', cwd=root)}")
    if table(root, "HEAD", CHECKPOINTS) != [checkpoint_row("a")] or world.tip("shape/a"):
        problems.append("the logs changed, or it pushed")
    return problems


def a_merge_that_cannot_start_keeps_the_tree(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    world.move_main({CHECKPOINTS: f"{CHECKPOINT_HEADER}\n{checkpoint_row('other')}\n"})
    write(root, "README", "staged\n")
    git("add", "README", cwd=root)
    problems = refused(save(root), 1, "cannot merge origin/main", "README")
    if git("diff", "--cached", "--name-only", cwd=root) != "README" or read(root, "README") != b"staged\n":
        problems.append("the staged change was lost")
    git("restore", "--staged", "README", cwd=root)
    return problems + saved(save(root))


def a_merge_in_progress_is_left_to_the_session(base):
    world = World(base)
    root = world.clone()
    world.move_main({"README": "moved\n"})
    git("fetch", "-q", "origin", cwd=root)
    git("merge", "-q", "--no-ff", "--no-commit", "origin/main", cwd=root)
    world.shape(root)
    problems = refused(save(root), 1, "a merge is in progress")
    return problems + ([] if run_git("rev-parse", "-q", "--verify", "MERGE_HEAD", cwd=root).stdout else ["aborted"])


def a_branch_with_no_merge_base_is_refused(base):
    world = World(base)
    root = world.clone(branch=None)
    git("switch", "-q", "--orphan", "shape/a", cwd=root)
    commit(root, {".pstack-rails/config.md": "config\n"})
    os.makedirs(os.path.join(root, ".pstack-rails", "shapes"), exist_ok=True)
    write(root, f"{folder_of('a')}/checkpoint.md", "Change: a\n")
    return refused(save(root), 1, "fetch more history") + ([] if not world.tip("shape/a") else ["it pushed"])


def a_log_with_another_header_is_refused_before_committing(base):
    world = World(base)
    problems = []
    for number, path in enumerate((CHECKPOINTS, COSTS)):
        root = world.clone(f"w{number}")
        world.shape(root)
        write(root, path, "date\tother\n")
        head = git("rev-parse", "HEAD", cwd=root)
        problems += refused(save(root), 2, f"{path} has another header")
        if git("rev-parse", "HEAD", cwd=root) != head or git("diff", "--cached", "--name-only", cwd=root):
            problems.append(f"{path}: something was staged or committed")
    return problems


def a_bad_argument_is_refused(base):
    world = World(base)
    root = world.clone()
    write(base, "loose/.pstack-rails/shapes/a/checkpoint.md", "Change: a\n")
    return (refused(save(root, args=[]), 2, "bad arguments")
            + refused(save(root, args=["a", "b"]), 2, "bad arguments")
            + refused(save(root, args=[".pstack-rails"]), 2, "not a shape folder")
            + refused(save(root, args=[folder_of("missing")]), 2, "not a shape folder")
            + refused(save(os.path.join(base, "loose")), 2, "not in a git work tree"))


def a_linked_rails_folder_saves_in_the_repo_that_holds_it(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    beside = os.path.join(base, "beside")
    os.makedirs(beside)
    os.symlink(os.path.join(root, ".pstack-rails"), os.path.join(beside, ".pstack-rails"))
    problems = saved(save(root, cwd=beside))
    return problems + ([] if world.tip("shape/a") == git("rev-parse", "HEAD", cwd=root) else ["origin lacks it"])


def git_variables_of_another_repo_are_ignored(base):
    world = World(base)
    root, other = world.clone(), world.clone("other", "shape/other")
    world.shape(root)
    env = {**ENV, "GIT_DIR": os.path.join(other, ".git"), "GIT_WORK_TREE": other}
    return saved(save(root, env=env))


def a_failed_push_prints_no_credential_and_runs_again(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    hook = os.path.join(root, ".git", "hooks", "pre-push")
    write(root, ".git/hooks/pre-push", "#!/bin/sh\necho 'no https://user:s3cret@example.com/x.git' >&2\nexit 1\n")
    os.chmod(hook, 0o755)
    done = save(root)
    problems = refused(done, 1, "cannot push shape/a", "https://example.com/x.git")
    if "s3cret" in done.stdout + done.stderr:
        problems.append("the credential is printed")
    if world.tip("shape/a"):
        problems.append("it pushed past the hook")
    os.remove(hook)
    problems += saved(save(root))
    if git("rev-parse", "--abbrev-ref", "@{upstream}", cwd=root) != "origin/shape/a":
        problems.append("the branch does not track origin's")
    return problems


def random_logs(rng, keyed):
    """(merge base, base, ours) as three logs that only append, or replace their own session's row."""
    def row(name, version):
        return f"d\t{name}\t{version}".encode()

    def grow(rows, prefix):
        rows = list(rows)
        if keyed:
            for index, old in enumerate(rows):
                if rng.random() < 0.3:
                    rows[index] = row(old.split(b"\t")[1].decode(), f"{prefix}{index}")
        # The pools overlap: a row can have landed on both sides.
        for number in rng.sample(range(8), rng.randrange(5)):
            name = f"s{number}"
            if keyed and any(old.split(b"\t")[1].decode() == name for old in rows):
                continue
            new = row(name, f"{prefix}{number}" if keyed and rng.random() < 0.5 else "same")
            if new not in rows:
                rows.append(new)
        return rows

    fork = grow([], "f")
    return [b"".join(line + b"\n" for line in (b"h", *rows))
            for rows in (fork, grow(fork, "b"), grow(fork, "o"))]


def the_merge_keeps_every_row_once(base):
    problems = []
    for seed in range(600):
        keyed = seed % 2 == 1
        key = 1 if keyed else None
        fork, onto, ours = random_logs(random.Random(seed), keyed)
        merged = shape_save.merge_log(fork, onto, ours, key)
        rows, base_rows, own = (shape_save.rows(log) for log in (merged, onto, ours))
        own = [row for row in own if row not in shape_save.rows(fork)]
        names = [row.split(b"\t")[1] for row in rows]
        replaced = {row.split(b"\t")[1] for row in own} if keyed else set()
        wrong = []
        if not merged.startswith(b"h\n"):
            wrong.append("the header")
        if [row for row in rows if row in base_rows] != [r for r in base_rows if r.split(b"\t")[1] not in replaced
                                                         or r in own]:
            wrong.append("a row of base moved or is gone")
        if any(row not in rows for row in own):
            wrong.append("a row of ours is gone")
        if Counter(rows) - Counter(set(base_rows) | set(own)):
            wrong.append("a row is there twice or from nowhere")
        if keyed and len(names) != len(set(names)):
            wrong.append("two rows of one session")
        if shape_save.merge_log(fork, onto, merged, key) != merged:
            wrong.append("merging again changes it")
        if wrong:
            problems.append(f"seed {seed}: {wrong} {fork!r} {onto!r} {ours!r} -> {merged!r}")
    return problems[:3]


def a_row_repeated_on_purpose_is_counted(base):
    """The log can hold one row twice: each side's own count is kept."""
    fork, onto, ours = b"h\n", b"h\nx\n", b"h\nx\nx\n"
    merged = shape_save.merge_log(fork, onto, ours)
    return [] if merged == b"h\nx\nx\n" else [f"got {merged!r}"]


CASES = [
    a_save_survives_the_machine,
    two_shapes_end_with_both_rows,
    the_first_two_shapes_of_a_workspace_end_with_both_rows,
    a_session_cost_row_is_replaced_after_a_squash_landing,
    main_is_refused,
    other_work_is_left_alone,
    a_deleted_file_is_deleted_on_origin,
    the_workspace_check_runs_before_the_push,
    a_check_that_cannot_run_refuses,
    a_branch_with_no_new_commit_has_nothing_to_save,
    a_branch_behind_origin_is_refused_before_committing,
    a_conflict_outside_the_logs_is_aborted,
    a_merge_that_cannot_start_keeps_the_tree,
    a_merge_in_progress_is_left_to_the_session,
    a_branch_with_no_merge_base_is_refused,
    a_log_with_another_header_is_refused_before_committing,
    a_bad_argument_is_refused,
    a_linked_rails_folder_saves_in_the_repo_that_holds_it,
    git_variables_of_another_repo_are_ignored,
    a_failed_push_prints_no_credential_and_runs_again,
    the_merge_keeps_every_row_once,
    a_row_repeated_on_purpose_is_counted,
]

failed = 0
for case in CASES:
    base = os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-shape-save-"))
    try:
        problems = case(base)
    finally:
        shutil.rmtree(base)
    if problems:
        failed += 1
        print(f"FAIL {case.__name__}: " + "; ".join(problems))
print(f"{len(CASES) - failed}/{len(CASES)} pass")
sys.exit(1 if failed else 0)
