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
ENV = {**{key: value for key, value in os.environ.items()
          if not key.startswith("GIT_") and key != "CLAUDE_CODE_SESSION_ID"},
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
    problems = refused(save(root), 1, "main", "shape/a from origin/main, just fetched")
    if (git("status", "--porcelain", cwd=root), git("rev-parse", "HEAD", cwd=root), world.tip("main")) != before:
        problems.append("something was staged, committed or pushed on main")
    # The branch origin/HEAD names is refused too, and main stays refused beside it.
    git("switch", "-q", "-c", "trunk", cwd=root)
    git("push", "-q", "origin", "HEAD:refs/heads/trunk", cwd=root)
    git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk", cwd=root)
    problems += refused(save(root), 1, "on trunk", "from origin/trunk, just fetched")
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
    problems = refused(save(root), 1, f"conflicts in {folder_of('a')}/checkpoint.md", "`git merge origin/main` by hand")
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


def on_origin(world, rev, path):
    """The rows of a log of origin's `rev`."""
    return git("show", f"{rev}:{path}", cwd=world.origin).split("\n")[1:]


def files_of(world, rev, slug="a"):
    listed = git("ls-tree", "-r", "--name-only", rev, "--", folder_of(slug), cwd=world.origin)
    return [name.removeprefix(folder_of(slug) + "/") for name in listed.split("\n") if name]


def status(root):
    merging = run_git("rev-parse", "-q", "--verify", "MERGE_HEAD", cwd=root).stdout
    return git("status", "--porcelain", cwd=root) + merging


def a_landed_branch_goes_on_being_used(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    write(root, f"{folder_of('a')}/review.json", "[]\n")
    problems = saved(save(root))
    world.squash_land("shape/a")
    world.move_main({CHECKPOINTS: f"{CHECKPOINT_HEADER}\n{checkpoint_row('a')}\n{checkpoint_row('other')}\n",
                     COSTS: f"{COST_HEADER}\n{cost_row('session-a', '1.00')}\n{cost_row('session-o', '1.00')}\n"})
    write(root, f"{folder_of('a')}/checkpoint.md", "Change: a, again\n")
    os.remove(os.path.join(root, folder_of("a"), "review.json"))
    add_checkpoint(root, "a", "no")
    add_cost(root, "session-a", "2.00")
    problems += saved(save(root))
    for path, want in ((CHECKPOINTS, [checkpoint_row("a"), checkpoint_row("other"), checkpoint_row("a", "no")]),
                       (COSTS, [cost_row("session-a", "2.00"), cost_row("session-o", "1.00")])):
        if on_origin(world, "shape/a", path) != want:
            problems.append(f"{path} has {on_origin(world, 'shape/a', path)}")
    if files_of(world, "shape/a") != ["checkpoint.md", "stamp.json"]:
        problems.append(f"the folder holds {files_of(world, 'shape/a')}")
    if git("show", f"shape/a:{folder_of('a')}/checkpoint.md", cwd=world.origin) != "Change: a, again":
        problems.append("checkpoint.md is not this branch's")
    if status(root):
        problems.append(f"the tree is left dirty: {status(root)}")
    return problems + lands_cleanly(world, "shape/a", (folder_of("a"), CHECKPOINTS, COSTS))


def logs_copied_to_a_new_branch_keep_mains_rows(base):
    world = World(base)
    world.move_main({COSTS: f"{COST_HEADER}\n{cost_row('session-o', '1.00')}\n"})
    root = world.clone()
    world.shape(root)
    problems = saved(save(root))
    world.squash_land("shape/a")
    world.move_main({CHECKPOINTS: f"{CHECKPOINT_HEADER}\n{checkpoint_row('a')}\n{checkpoint_row('other')}\n",
                     COSTS: f"{COST_HEADER}\n{cost_row('session-o', '2.00')}\n{cost_row('session-a', '1.00')}\n"
                            f"{cost_row('session-new', '1.00')}\n"})
    write(root, f"{folder_of('a')}/checkpoint.md", "Change: a, again\n")
    add_checkpoint(root, "a", "no")
    add_cost(root, "session-a", "3.00")
    again = world.clone("again", "shape/a2")
    git("checkout", "-q", "origin/shape/a", "--", folder_of("a"), CHECKPOINTS, COSTS, cwd=again)
    for name in (f"{folder_of('a')}/checkpoint.md", CHECKPOINTS, COSTS):
        write(again, name, read(root, name).decode())
    done = save(again, env={**ENV, "CLAUDE_CODE_SESSION_ID": "session-a"})
    problems += saved(done, branch="shape/a2")
    for path, want in ((CHECKPOINTS, [checkpoint_row("a"), checkpoint_row("other"), checkpoint_row("a", "no")]),
                       (COSTS, [cost_row("session-o", "2.00"), cost_row("session-a", "3.00"),
                                cost_row("session-new", "1.00")])):
        if on_origin(world, "shape/a2", path) != want:
            problems.append(f"{path} has {on_origin(world, 'shape/a2', path)}")
        if path not in done.stderr:
            problems.append(f"stderr does not name {path}: {done.stderr!r}")
    return problems + lands_cleanly(world, "shape/a2", (folder_of("a"), CHECKPOINTS, COSTS))


def a_branch_made_again_from_main_saves_over_the_landed_one(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    problems = saved(save(root))
    world.squash_land("shape/a")
    shutil.rmtree(root)
    root = world.clone()
    write(root, f"{folder_of('a')}/checkpoint.md", "Next wave: a\n")
    add_checkpoint(root, "a", "no")
    add_cost(root, "session-later", "1.00")
    problems += saved(save(root))
    for path, want in ((CHECKPOINTS, [checkpoint_row("a"), checkpoint_row("a", "no")]),
                       (COSTS, [cost_row("session-a", "1.00"), cost_row("session-later", "1.00")])):
        if on_origin(world, "shape/a", path) != want:
            problems.append(f"{path} has {on_origin(world, 'shape/a', path)}")
    if status(root):
        problems.append(f"the tree is left dirty: {status(root)}")
    return problems + lands_cleanly(world, "shape/a", (folder_of("a"), CHECKPOINTS, COSTS))


def a_row_that_main_replaced_after_the_landing_does_not_block(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    problems = saved(save(root))
    world.squash_land("shape/a")
    world.move_main({COSTS: f"{COST_HEADER}\n{cost_row('session-a', '2.00')}\n"})
    shutil.rmtree(root)
    root = world.clone()
    add_cost(root, "session-later", "1.00")
    problems += saved(save(root))
    want = [cost_row("session-a", "2.00"), cost_row("session-later", "1.00")]
    if on_origin(world, "shape/a", COSTS) != want:
        problems.append(f"costs: {on_origin(world, 'shape/a', COSTS)}")
    return problems + lands_cleanly(world, "shape/a", (folder_of("a"), CHECKPOINTS, COSTS))


def a_shallow_clone_without_the_landed_history_is_told_to_unshallow(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    problems = saved(save(root))
    world.squash_land("shape/a")
    for number in range(60):
        git("commit", "-q", "--allow-empty", "-m", f"main moves {number}", cwd=world.seed)
    git("push", "-q", "origin", "main", cwd=world.seed)
    shallow = os.path.join(base, "shallow")
    git("clone", "-q", "--depth", "50", "file://" + world.origin, shallow)
    git("switch", "-q", "-c", "shape/a", cwd=shallow)
    write(shallow, f"{folder_of('a')}/checkpoint.md", "Next wave: a\n")
    add_checkpoint(shallow, "a", "no")
    add_cost(shallow, "session-later", "1.00")
    before = git("rev-parse", "HEAD", cwd=shallow), world.tip("shape/a")
    done = save(shallow)
    problems += refused(done, 1, "git fetch --unshallow origin")
    if "merge origin/" in done.stderr:
        problems.append(f"it says to merge: {done.stderr!r}")
    if (git("rev-parse", "HEAD", cwd=shallow), world.tip("shape/a")) != before:
        problems.append("it committed or pushed")
    git("fetch", "-q", "--unshallow", "origin", cwd=shallow)
    problems += saved(save(shallow))
    for path, want in ((CHECKPOINTS, [checkpoint_row("a"), checkpoint_row("a", "no")]),
                       (COSTS, [cost_row("session-a", "1.00"), cost_row("session-later", "1.00")])):
        if on_origin(world, "shape/a", path) != want:
            problems.append(f"{path} has {on_origin(world, 'shape/a', path)}")
    return problems + lands_cleanly(world, "shape/a", (folder_of("a"), CHECKPOINTS, COSTS))


def a_waiting_version_on_origin_is_never_lost(base):
    """origin's branch holds, after the landing, a checkpoint or a row that the new clone never had."""
    problems = []
    for number, waiting in enumerate((
            lambda root: write(root, f"{folder_of('a')}/checkpoint.md", "Change: waiting\n"),
            lambda root: add_checkpoint(root, "a", "changes"),
            lambda root: add_cost(root, "session-waiting", "1.00"),
            lambda root: commit(root, {"notes": "other work\n"}),
            lambda root: add_cost(root, "session-a", "5.00"))):
        world = World(os.path.join(base, str(number)))
        root = world.clone()
        world.shape(root)
        problems += saved(save(root))
        world.squash_land("shape/a")
        waiting(root)
        if number == 3:
            git("push", "-q", "origin", "shape/a", cwd=root)
        else:
            problems += saved(save(root))
        again = world.clone("again")
        write(again, f"{folder_of('a')}/checkpoint.md", "Change: from the conversation\n")
        head, tip = git("rev-parse", "HEAD", cwd=again), world.tip("shape/a")
        problems += refused(save(again), 1, "merge origin/shape/a")
        if (git("rev-parse", "HEAD", cwd=again), world.tip("shape/a")) != (head, tip):
            problems.append(f"{number}: it committed or pushed")
    return problems


def a_folder_that_only_main_changed_is_merged_too(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    world.move_main({f"{folder_of('a')}/checkpoint.md": "Change: another session's\n"})
    problems = refused(save(root), 1, f"conflicts in {folder_of('a')}/checkpoint.md")
    if status(root) or world.tip("shape/a"):
        problems.append(f"the merge is left behind, or it pushed: {status(root)}")
    return problems


def a_landed_shape_has_nothing_to_save(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    problems = saved(save(root))
    world.squash_land("shape/a")
    world.move_main({CHECKPOINTS: f"{CHECKPOINT_HEADER}\n{checkpoint_row('a')}\n{checkpoint_row('other')}\n"})
    before = git("rev-parse", "HEAD", cwd=root), world.tip("shape/a")
    problems += nothing(save(root))
    if (git("rev-parse", "HEAD", cwd=root), world.tip("shape/a")) != before or status(root):
        problems.append("it committed, pushed or left the tree dirty")
    return problems


def a_file_of_the_folder_that_git_ignores_is_refused(base):
    world = World(base)
    world.move_main({".gitignore": "*.json\n.DS_Store\n"})
    root = world.clone()
    world.shape(root)
    write(root, f"{folder_of('a')}/.DS_Store", "mac\n")
    head = git("rev-parse", "HEAD", cwd=root)
    problems = refused(save(root), 1, "ignores", f"{folder_of('a')}/stamp.json")
    if git("rev-parse", "HEAD", cwd=root) != head or world.tip("shape/a"):
        problems.append("it committed or pushed")
    os.remove(os.path.join(root, folder_of("a"), "stamp.json"))
    problems += saved(save(root))
    return problems + ([] if files_of(world, "shape/a") == ["checkpoint.md"] else [f"{files_of(world, 'shape/a')}"])


def a_later_session_does_not_lower_a_landed_cost(base):
    """shape/a keeps session-a's older row while main gets a newer one through shape/b. Whoever saves shape/a next, the
    higher of the two lands."""
    problems = []
    for number, (on_branch, on_main, later) in enumerate((
            ("1.00", "6.00", "session-b"),
            ("3.00", "2.00", "session-b"),
            ("1.00", "6.00", "session-a"))):
        world = World(os.path.join(base, str(number)))
        first = world.clone("first")
        world.shape(first)
        add_cost(first, "session-a", on_branch)
        problems += saved(save(first))
        if float(on_main) > float(on_branch):
            problems += saved_cost(cost(first))
            world.squash_land("shape/cost-session-a")
            other = world.clone("other", "shape/b")
            write(other, f"{folder_of('b')}/checkpoint.md", "Change: b\n")
            add_cost(other, "session-a", on_main)
            problems += saved(save(other, "b"), "b", "shape/b")
            world.squash_land("shape/b")
        else:
            world.move_main({COSTS: ledger(cost_row("session-a", on_main))})
        again = world.clone("again", branch=None)
        git("switch", "-q", "shape/a", cwd=again)
        want = [cost_row("session-a", max(on_branch, on_main, key=float))]
        if later != "session-a":
            add_cost(again, later, "0.50")
            want.append(cost_row(later, "0.50"))
        problems += saved(save(again, env={**ENV, "CLAUDE_CODE_SESSION_ID": later}))
        world.squash_land("shape/a")
        if on_origin(world, "main", COSTS) != want:
            problems.append(f"{number}: main has {on_origin(world, 'main', COSTS)}")
    return problems


def a_lower_row_in_the_work_tree_does_not_replace_heads(base):
    """A ledger copied from an older branch holds the session, at a lower cost."""
    world = World(base)
    root = world.clone()
    world.shape(root)
    add_cost(root, "session-a", "6.00")
    problems = saved(save(root))
    write(root, COSTS, ledger(cost_row("session-a", "1.00")))
    done = save(root, env={**ENV, "CLAUDE_CODE_SESSION_ID": "session-a"})
    problems += nothing(done)
    if on_origin(world, "shape/a", COSTS) != [cost_row("session-a", "6.00")] or status(root):
        problems.append(f"costs: {on_origin(world, 'shape/a', COSTS)}, tree: {status(root)!r}")
    return problems


class Sequence:
    """Two shapes, each worked on in its own clone, saved, squash-landed and reclaimed in a seeded order. `done`
    counts the paths of shape-save the run took."""

    def __init__(self, base, seed, done):
        self.rng, self.world, self.done, self.step = random.Random(seed), World(base), done, 0
        self.roots, self.sessions, self.waiting = {}, {}, {}
        self.answers, self.usd = set(), {}  # every checkpoint row and each session's latest cost that was saved
        self.main_answers, self.main_usd = set(), {}
        for slug in ("a", "b"):
            self.roots[slug] = self.world.clone(f"{slug}-0", f"shape/{slug}")
            self.sessions[slug] = f"{slug}-0"
            self.waiting[slug] = False

    def change(self, slug):
        root, folder = self.roots[slug], folder_of(slug)
        first = not os.path.exists(os.path.join(root, folder))
        if first or self.rng.random() < 0.8:
            write(root, f"{folder}/checkpoint.md", f"Change: {slug} {self.step}\n")
        if self.rng.random() < 0.6:
            add_checkpoint(root, slug, f"answer-{self.step}")
            self.answers.add(checkpoint_row(slug, f"answer-{self.step}"))
        if self.rng.random() < 0.7:
            self.spend(slug)
        review = os.path.join(root, folder, "review.json")
        if self.rng.random() < 0.3:
            os.remove(review) if os.path.exists(review) else write(root, f"{folder}/review.json", "[]\n")

    def spend(self, slug):
        """A session's cost only grows: the step is the clock."""
        add_cost(self.roots[slug], self.sessions[slug], f"{self.step}.00")
        self.usd[self.sessions[slug]] = cost_row(self.sessions[slug], f"{self.step}.00")

    def rows_are_wrong(self, rev, own):
        """What the two logs of origin's `rev` lack or repeat. `own` are the slugs whose saved rows it must hold."""
        answers, costs = on_origin(self.world, rev, CHECKPOINTS), on_origin(self.world, rev, COSTS)
        sessions = [row.split("\t")[1] for row in costs]
        found = []
        if len(answers) != len(set(answers)) or len(sessions) != len(set(sessions)):
            found.append(f"a row twice on {rev}: {answers} {costs}")
        mine = {row for row in self.answers if row.split("\t")[1] in own}
        lost = sorted((self.main_answers | mine) - set(answers))
        lost += sorted(set(self.main_usd) - set(sessions))
        lost += [row for session, row in self.usd.items() if session[0] in own and row not in costs]
        return found + ([f"{rev} lacks {lost}"] if lost else [])

    def save(self, slug):
        root, branch = self.roots[slug], f"shape/{slug}"
        done = save(root, slug, env={**ENV, "CLAUDE_CODE_SESSION_ID": self.sessions[slug]})
        if done.returncode or not done.stdout.startswith(("saved ", "nothing to save ")):
            return [f"save {slug}: {(done.returncode, done.stdout, done.stderr)}"]
        folder = git("rev-parse", f"HEAD:{folder_of(slug)}", cwd=root)
        held = [rev for rev in (branch, "main")
                if run_git("rev-parse", "-q", "--verify", f"{rev}:{folder_of(slug)}", cwd=self.world.origin)
                .stdout.strip() == folder]
        if status(root) or not held:
            return [f"save {slug}: origin lacks the folder, or the tree is dirty: {status(root)}"]
        if not done.stdout.startswith("saved "):
            return []
        self.waiting[slug] = True
        for subject in git("log", "--format=%s", f"{branch}", "--not", "main", cwd=self.world.origin).split("\n"):
            self.done[subject] += 1
        merged = run_git("merge-tree", "--write-tree", "main", branch, cwd=self.world.origin)
        return self.rows_are_wrong(branch, slug) + (
            [f"{branch} does not merge: {merged.stdout}"] if merged.returncode else [])

    def land(self, slug):
        branch = f"shape/{slug}"
        if not os.path.exists(os.path.join(self.roots[slug], folder_of(slug))):
            return []
        problems = self.save(slug)
        if problems or not self.waiting[slug]:
            return problems
        self.world.squash_land(branch)
        self.waiting[slug] = False
        self.done["landed"] += 1
        problems = self.rows_are_wrong("main", slug)
        if git("rev-parse", f"main:{folder_of(slug)}", cwd=self.world.origin) != git(
                "rev-parse", f"{branch}:{folder_of(slug)}", cwd=self.world.origin):
            problems.append(f"main's folder of {slug} is not the branch's")
        problems += self.main_moved()
        if self.rng.random() < 0.2:
            git("branch", "-q", "-D", branch, cwd=self.world.origin)
        return problems

    def main_moved(self):
        """What a landing did to each session's cost on main, which never goes down."""
        costs = {row.split("\t")[1]: float(row.split("\t")[6]) for row in on_origin(self.world, "main", COSTS)}
        lower = sorted(session for session, usd in self.main_usd.items() if costs.get(session, -1) < usd)
        self.main_answers, self.main_usd = set(on_origin(self.world, "main", CHECKPOINTS)), costs
        return [f"main's cost went down for {lower}"] if lower else []

    def land_cost(self, slug):
        """The run ends without a hand-over: its cost lands alone, and the shape's branch keeps what it had."""
        if not os.path.exists(os.path.join(self.roots[slug], folder_of(slug))):
            return []
        self.spend(slug)
        session = self.sessions[slug]
        done = cost(self.roots[slug], session)
        if done.returncode or not done.stdout.startswith("saved the cost on "):
            return [f"cost {slug}: {(done.returncode, done.stdout, done.stderr)}"]
        self.world.squash_land(f"shape/cost-{session}")
        self.done["cost landed"] += 1
        return self.main_moved()

    def reclaim(self, slug):
        """The clone is gone. A shape that waits comes back from its branch, and a landed one from main too."""
        branch = f"shape/{slug}"
        if not os.path.exists(os.path.join(self.roots[slug], folder_of(slug))):
            return []
        shutil.rmtree(self.roots[slug])
        root = self.roots[slug] = self.world.clone(f"{slug}-{self.step}", branch=None)
        if not self.waiting[slug] and (not self.world.tip(branch) or self.rng.random() < 0.7):
            git("switch", "-q", "-c", branch, cwd=root)
            self.done["made again from main"] += 1
            if self.rng.random() < 0.5:
                self.sessions[slug] = f"{slug}-{self.step}"
        else:
            git("switch", "-q", branch, cwd=root)
            if self.rng.random() < 0.5:
                self.sessions[slug] = f"{slug}-{self.step}"
        return []

    def run(self, steps):
        for self.step in range(1, steps + 1):
            slug = self.rng.choice("ab")
            operation = self.rng.choices((self.save, self.land, self.reclaim, self.land_cost), (5, 3, 2, 2))[0]
            if operation == self.save:
                self.change(slug)
            try:
                problems = operation(slug)
            except RuntimeError as error:  # a git command of the harness, such as a landing, failed
                problems = [str(error)]
            if problems:
                return [f"step {self.step}: {problem}" for problem in problems]
        return []


def random_sequences_keep_every_row(base):
    done = Counter()
    for seed in (6, 9, 11, 13):
        problems = Sequence(os.path.join(base, str(seed)), seed, done).run(22)
        if problems:
            return [f"seed {seed}, {problem}" for problem in problems[:3]]
    paths = ("landed", "cost landed", "made again from main", "shape: merge origin/main into shape/a",
             "shape: merge origin/shape/a into shape/a")
    return [f"no sequence took the path {path!r}: {dict(done)}" for path in paths if not done[path]]


def random_logs(rng, keyed):
    """(merge base, base, ours) as three logs that only append, or replace their own session's row. A keyed row has a
    usd, at times one that is no finite number."""
    def row(name, version):
        usd = rng.choice(("1.00", "2.00", "3.00", "nan", "inf", "", "x")) if keyed else ""
        return f"d\t{name}\t{version}\tp\tc\tm\t{usd}".encode()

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


def worth(row):
    """What a keyed row of the random logs cost, below every cost when its usd is no finite number."""
    usd = row.split(b"\t")[6]
    return float(usd) if usd in (b"1.00", b"2.00", b"3.00") else -1.0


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
        paid = {row.split(b"\t")[1]: worth(row) for row in base_rows} if keyed else {}
        own = [row for row in own if not keyed or worth(row) >= paid.get(row.split(b"\t")[1], -1.0)]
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
        if keyed and any(worth(row) < paid.get(row.split(b"\t")[1], -1.0) for row in rows):
            wrong.append("a session's cost went down")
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


def cost(root, session="session-a", cwd=None, env=ENV):
    return save(root, cwd=cwd, env={**env, "CLAUDE_CODE_SESSION_ID": session}, args=["--cost"])


def saved_cost(done, session="session-a"):
    ok = done.returncode == 0 and done.stdout.startswith(f"saved the cost on shape/cost-{session} at ")
    return [] if ok and done.stdout.count("\n") == 1 else [
        f"want the cost saved, got {(done.returncode, done.stdout, done.stderr)}"]


def ledger(*rows, header=COST_HEADER):
    return "".join(line + "\n" for line in (header, *rows))


def bytes_on_origin(world, rev, path=COSTS):
    return subprocess.run(["git", "show", f"{rev}:{path}"], cwd=world.origin, env=ENV, capture_output=True).stdout


def changed_from_main(world, branch):
    return git("diff", "--name-only", f"main...{branch}", cwd=world.origin).split("\n")


def state(root):
    """What a save of the cost must leave as it was: HEAD, the index, the work tree and the list of worktrees."""
    head = run_git("symbolic-ref", "-q", "HEAD", cwd=root).stdout, git("rev-parse", "HEAD", cwd=root)
    files = {}
    for base, folders, names in os.walk(root):
        folders[:] = [folder for folder in folders if folder != ".git"]
        files.update({os.path.join(base, name): read(base, name) for name in names})
    return (head, git("ls-files", "-s", cwd=root), git("status", "--porcelain", cwd=root), files,
            git("worktree", "list", cwd=root))


def the_cost_lands_without_the_shape(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    problems = saved(save(root))
    add_cost(root, "session-a", "2.00")
    problems += saved_cost(cost(root))
    branch = "shape/cost-session-a"
    if changed_from_main(world, branch) != [COSTS]:
        problems.append(f"the PR holds {changed_from_main(world, branch)}")
    if files_of(world, branch) or on_origin(world, branch, CHECKPOINTS):
        problems.append("the folder or a checkpoint row is on the cost branch")
    world.squash_land(branch)
    if on_origin(world, "main", COSTS) != [cost_row("session-a", "2.00")] or files_of(world, "main"):
        problems.append(f"main has {on_origin(world, 'main', COSTS)} and {files_of(world, 'main')}")
    if files_of(world, "shape/a") != ["checkpoint.md", "stamp.json"]:
        problems.append(f"the shape's branch holds {files_of(world, 'shape/a')}")
    return problems


def the_cost_is_saved_from_anywhere_and_the_session_is_left_alone(base):
    world = checked_world(base)
    write(base, "tmp/keep", "")
    env = {**ENV, "TMPDIR": os.path.join(base, "tmp")}
    root = world.clone(branch=None)
    problems = []

    def one(session, where):
        add_cost(root, session, "1.00")
        before = state(root)
        found = saved_cost(cost(root, session, env=env), session)
        if state(root) != before:
            found.append("HEAD, the index, the work tree or the worktrees changed")
        if os.listdir(os.path.join(base, "tmp")) != ["keep"]:
            found.append(f"left behind: {os.listdir(os.path.join(base, 'tmp'))}")
        return [f"{where}: {problem}" for problem in found]

    problems += one("on-main", "main")
    git("switch", "-q", "--detach", cwd=root)
    problems += one("on-detached", "a detached HEAD")
    git("switch", "-q", "-c", "other", cwd=root)
    write(root, "README", "modified\n")
    write(root, "untracked", "new\n")
    write(root, "staged", "staged\n")
    git("add", "staged", cwd=root)
    problems += one("on-other", "a branch with other work")
    write(base, "broken", "")
    write(base, "tree/broken", "")  # the check looks beside the temporary worktree
    add_cost(root, "on-failure", "1.00")
    before = state(root)
    check = "#!/bin/sh\nexit 1\n"
    world.move_main({"scripts/check": check})
    problems += refused(cost(root, "on-failure", env=env), 1, "scripts/check exited 1", "nothing is pushed")
    if state(root) != before or os.listdir(os.path.join(base, "tmp")) != ["keep"]:
        problems.append("a failure left something behind")
    if world.tip("shape/cost-on-failure"):
        problems.append("it pushed")
    return problems


def mains_rows_keep_their_bytes(base):
    world = World(base)
    main = [cost_row("session-o", "2.00") + "\r", cost_row("session-a", "1.00"), cost_row("session-p", "1.00")]
    world.move_main({COSTS: ledger(*main)})
    root = world.clone()
    # An older row of session-o, a row of a session main lacks and this session's new row, in another order.
    write(root, COSTS, ledger(cost_row("session-x", "4.00"), cost_row("session-o", "1.00"),
                              cost_row("session-a", "3.00")))
    problems = saved_cost(cost(root))
    want = ledger(main[0], cost_row("session-a", "3.00"), main[2], cost_row("session-x", "4.00")).encode()
    got = bytes_on_origin(world, "shape/cost-session-a")
    return problems + ([] if got == want else [f"costs are {got!r}"])


def the_cost_is_saved_again_after_its_pr_landed(base):
    world = World(base)
    root = world.clone()
    add_cost(root, "session-a", "1.00")
    problems = saved_cost(cost(root))
    branch = "shape/cost-session-a"
    world.squash_land(branch)
    world.move_main({COSTS: ledger(cost_row("session-a", "1.00"), cost_row("session-o", "1.00"))})
    old = world.tip(branch)
    add_cost(root, "session-a", "2.00")
    problems += saved_cost(cost(root))
    if run_git("merge-base", "--is-ancestor", old, branch, cwd=world.origin).returncode:
        problems.append("the push was not a fast-forward")
    want = [cost_row("session-a", "2.00"), cost_row("session-o", "1.00")]
    if on_origin(world, branch, COSTS) != want:
        problems.append(f"costs: {on_origin(world, branch, COSTS)}")
    problems += lands_cleanly(world, branch, (COSTS,))
    git("push", "-q", "origin", "main", cwd=world.seed)
    return problems + ([] if on_origin(world, "main", COSTS) == want else ["main has another ledger"])


def the_cost_is_saved_again_while_its_pr_is_open(base):
    world = checked_world(base)
    # Keeps what it saw, to tell which content the check ran on.
    world.move_main({"scripts/check": f"#!/bin/sh\ngit rev-parse HEAD > '{base}/head'\n"
                                      f"cp .pstack-rails/costs.tsv '{base}/seen'\necho run >> '{base}/runs'\n"})
    root = world.clone()
    add_cost(root, "session-a", "1.00")
    problems = saved_cost(cost(root))
    branch = "shape/cost-session-a"

    def checked(where):
        seen = read(base, "seen"), read(base, "head").decode().strip()
        return [] if seen == (bytes_on_origin(world, branch), world.tip(branch)) else [
            f"{where}: the check ran on {seen}, not on what was pushed"]

    problems += checked("first")
    first = world.tip(branch)
    again = cost(root)
    problems += saved_cost(again)
    if world.tip(branch) != first or runs(base) != 1 or not again.stdout.endswith(f"{first[:7]}\n"):
        problems.append(f"the same content was pushed or checked again: {again.stdout!r}, {runs(base)} runs")
    for number, usd in enumerate(("2.00", "3.00")):
        old = world.tip(branch)
        if number:
            world.move_main({"README": "moved\n"})
        add_cost(root, "session-a", usd)
        problems += saved_cost(cost(root)) + checked(usd)
        if run_git("merge-base", "--is-ancestor", old, branch, cwd=world.origin).returncode:
            problems.append(f"{usd}: the push was not a fast-forward")
        if on_origin(world, branch, COSTS) != [cost_row("session-a", usd)]:
            problems.append(f"costs: {on_origin(world, branch, COSTS)}")
        if changed_from_main(world, branch) != [COSTS]:
            problems.append(f"the PR holds {changed_from_main(world, branch)}")
    # The same ledger, on top of a main that has moved.
    world.move_main({"README": "moved again\n"})
    old = world.tip(branch)
    problems += saved_cost(cost(root)) + checked("main moved")
    if world.tip(branch) == old or run_git("merge-base", "--is-ancestor", "main", branch, cwd=world.origin).returncode:
        problems.append("the branch is not on top of main")
    return problems + lands_cleanly(world, branch, (COSTS,))


def a_cost_that_main_has_is_not_saved(base):
    world = World(base)
    world.move_main({COSTS: ledger(cost_row("session-a", "1.00"))})
    root = world.clone()
    done = cost(root)
    ok = done.returncode == 0 and done.stdout == "nothing to save: main has the cost\n"
    problems = [] if ok else [f"want nothing to save, got {(done.returncode, done.stdout, done.stderr)}"]
    return problems + (["it pushed"] if world.tip("shape/cost-session-a") else [])


def the_shape_goes_on_after_its_cost_landed(base):
    world = World(base)
    root = world.clone()
    world.shape(root)
    problems = saved(save(root)) + saved_cost(cost(root))
    world.squash_land("shape/cost-session-a")
    add_checkpoint(root, "a", "no")
    add_cost(root, "session-a", "2.00")
    add_cost(root, "session-later", "1.00")
    problems += saved(save(root)) + lands_cleanly(world, "shape/a", (folder_of("a"), CHECKPOINTS, COSTS))
    git("push", "-q", "origin", "main", cwd=world.seed)
    for path, want in ((CHECKPOINTS, [checkpoint_row("a"), checkpoint_row("a", "no")]),
                       (COSTS, [cost_row("session-a", "2.00"), cost_row("session-later", "1.00")])):
        if on_origin(world, "main", path) != want:
            problems.append(f"main's {path} has {on_origin(world, 'main', path)}")
    return problems + ([] if files_of(world, "main") else ["main lacks the folder"])


def a_cost_that_cannot_be_saved_is_refused(base):
    world = World(base)
    root = world.clone()
    before = world.tip("main")
    problems = refused(cost(root), 1, "session-cost --append")
    add_cost(root, "session-other", "1.00")
    problems += refused(cost(root), 1, "no row of this session")
    add_cost(root, "session-a", "1.00")
    problems += refused(save(root, args=["--cost"]), 2, "CLAUDE_CODE_SESSION_ID")
    for session in ("", "a/b", "a..b", "a b"):
        problems += refused(cost(root, session), 2, "CLAUDE_CODE_SESSION_ID")
    problems += (refused(save(root, args=["--cost", folder_of("a")]), 2, "bad arguments")
                 + refused(save(root, args=[]), 2, "bad arguments"))
    loose = os.path.join(base, "loose")
    os.makedirs(loose)
    problems += refused(cost(loose), 2, "no .pstack-rails folder")
    write(base, "loose/.pstack-rails/costs.tsv", ledger(cost_row("session-a", "1.00")))
    problems += refused(cost(loose), 2, "not in a git work tree")

    hook = os.path.join(root, ".git", "hooks", "pre-push")
    write(root, ".git/hooks/pre-push", "#!/bin/sh\necho 'no https://user:s3cret@example.com/x.git' >&2\nexit 1\n")
    os.chmod(hook, 0o755)
    done = cost(root)
    problems += refused(done, 1, "cannot push shape/cost-session-a", "https://example.com/x.git")
    if "s3cret" in done.stdout + done.stderr:
        problems.append("the credential is printed")
    if len(git("worktree", "list", cwd=root).split("\n")) != 1:
        problems.append("a worktree is left behind")
    os.remove(hook)

    write(root, COSTS, "date\tother\n")
    problems += refused(cost(root), 2, f"{COSTS} has another header")
    git("restore", COSTS, cwd=root)
    add_cost(root, "session-a", "1.00")
    git("stash", "-q", cwd=root)
    commit(root, {COSTS: ledger(cost_row("session-b", "1.00"))})
    run_git("stash", "pop", "-q", cwd=root)
    problems += refused(cost(root), 1, "merge conflict")
    git("reset", "-q", "--hard", "origin/main", cwd=root)
    add_cost(root, "session-a", "1.00")
    if world.tip("shape/cost-session-a") or world.tip("main") != before:
        problems.append("it pushed")
    world.move_main({COSTS: "date\tother\n"})
    return problems + refused(cost(root), 2, f"origin/main's {COSTS} has another header")


def a_fetch_while_the_cost_is_saved_drops_no_row(base):
    """Something else fetches the clone while `--cost` waits for origin, after main has moved."""
    world = World(base)
    world.move_main({COSTS: ledger(cost_row("session-o", "1.00"))})
    root = world.clone()
    add_cost(root, "session-a", "1.00")
    commit(world.seed, {COSTS: ledger(cost_row("session-o", "2.00"), cost_row("session-p", "1.00"))}, "main moves")
    git("push", "-q", "origin", "HEAD:refs/heads/later", cwd=world.seed)
    # A git that moves main and fetches it into the clone when the script asks origin for the cost branch.
    real = shutil.which("git")
    write(base, "bin/git", f"""#!/bin/sh
for arg in "$@"; do
  if [ "$arg" = ls-remote ]; then
    '{real}' -C '{world.origin}' update-ref refs/heads/main refs/heads/later
    '{real}' -C '{root}' fetch -q origin
  fi
done
exec '{real}' "$@"
""")
    os.chmod(os.path.join(base, "bin", "git"), 0o755)
    env = {**ENV, "PATH": os.path.join(base, "bin") + os.pathsep + ENV["PATH"]}
    problems = saved_cost(cost(root, env=env))
    if world.tip("main") != world.tip("later"):
        problems.append("main did not move during the run")
    branch = "shape/cost-session-a"
    fork = git("merge-base", "main", branch, cwd=world.origin)

    def others(rev):
        return [row for row in on_origin(world, rev, COSTS) if row.split("\t")[1] != "session-a"]

    if others(branch) != others(fork):
        problems.append(f"the PR changes other sessions' rows: {others(fork)} to {others(branch)}")
    return problems


def what_the_cost_branch_holds_is_never_dropped(base):
    problems = []
    branch = "shape/cost-session-a"

    def held_by_another_clone(number, foreign):
        """The cost is saved, then someone else commits `foreign` on its branch, and the cost grows."""
        world = World(os.path.join(base, str(number)))
        root = world.clone()
        add_cost(root, "session-a", "1.00")
        found = saved_cost(cost(root))
        other = world.clone("other", branch=None)
        git("switch", "-q", branch, cwd=other)
        commit(other, foreign)
        git("push", "-q", "origin", branch, cwd=other)
        add_cost(root, "session-a", "2.00")
        return world, root, found

    # A row that only the branch has, or has higher, goes into the ledger that is pushed.
    for number, (held, want) in enumerate((
            ((cost_row("session-a", "1.00"), cost_row("session-z", "9.00")),
             [cost_row("session-a", "2.00"), cost_row("session-z", "9.00")]),
            ((cost_row("session-a", "5.00"),), [cost_row("session-a", "5.00")]))):
        world, root, found = held_by_another_clone(number, {COSTS: ledger(*held)})
        problems += found + saved_cost(cost(root))
        if on_origin(world, branch, COSTS) != want:
            problems.append(f"{number}: the branch has {on_origin(world, branch, COSTS)}")
        tip = world.tip(branch)
        problems += saved_cost(cost(root))
        if world.tip(branch) != tip:
            problems.append(f"{number}: a second run pushed again")
    # Another file is refused: the push would drop it.
    for number, name in enumerate(("notes", f"{folder_of('a')}/checkpoint.md"), 2):
        world, root, found = held_by_another_clone(number, {name: "a person's\n"})
        tip = world.tip(branch)
        problems += found + refused(cost(root), 1, "would drop", name)
        if world.tip(branch) != tip:
            problems.append(f"{number}: it pushed")
    # What main has by now is not dropped.
    world.move_main({f"{folder_of('a')}/checkpoint.md": "a person's\n"})
    return problems + saved_cost(cost(root))


def what_an_open_cost_pr_holds_higher_lands(base):
    """The work tree's row of this session is lower than the one on its open cost branch, and main has moved."""
    problems = []
    branch = "shape/cost-session-a"
    for number, moved in enumerate((
            # Another session's row: the open PR conflicts.
            cost_row("session-o", "1.00"),
            # main has what the work tree has: that is not all the cost, so it is not `nothing to save`.
            cost_row("session-a", "4.90"))):
        world = World(os.path.join(base, str(number)))
        root = world.clone()
        add_cost(root, "session-a", "5.00")
        problems += saved_cost(cost(root))
        world.move_main({COSTS: ledger(moved)})
        write(root, COSTS, ledger(cost_row("session-a", "4.90")))
        problems += saved_cost(cost(root))
        tip = world.tip(branch)
        problems += saved_cost(cost(root))
        if world.tip(branch) != tip:
            problems.append(f"{number}: a second run pushed again")
        problems += lands_cleanly(world, branch, (COSTS,))
        git("push", "-q", "origin", "main", cwd=world.seed)
        want = [cost_row("session-a", "5.00")]
        if "session-a" not in moved:
            want.insert(0, moved)
        if on_origin(world, "main", COSTS) != want:
            problems.append(f"{number}: main has {on_origin(world, 'main', COSTS)}")
        if problems:
            return problems
    # The branch landed, and main's row has grown since: nothing on the branch comes back.
    done = cost(root)
    if done.returncode or done.stdout != "nothing to save: main has the cost\n" or world.tip(branch) != tip:
        problems.append(f"after landing: {(done.returncode, done.stdout, done.stderr)}")
    world.move_main({COSTS: ledger(cost_row("session-a", "6.00"))})
    done = cost(root)
    if done.returncode or done.stdout != "nothing to save: main has the cost\n" or world.tip(branch) != tip:
        problems.append(f"after main grew: {(done.returncode, done.stdout, done.stderr)}")
    return problems


def a_workspace_with_no_ledger_on_main_gets_one(base):
    world = World(base)
    git("rm", "-q", "-r", ".pstack-rails", cwd=world.seed)
    git("commit", "-q", "-m", "no .pstack-rails yet", cwd=world.seed)
    git("push", "-q", "origin", "main", cwd=world.seed)
    root = world.clone()
    os.makedirs(os.path.join(root, ".pstack-rails"))
    add_cost(root, "session-a", "1.00")
    problems = saved_cost(cost(root))
    got = bytes_on_origin(world, "shape/cost-session-a")
    return problems + ([] if got == ledger(cost_row("session-a", "1.00")).encode() else [f"costs are {got!r}"])


def a_shallow_clone_saves_the_cost(base):
    """A cloud clone is 50 commits deep, and the cost branch can start below that."""
    problems = []
    for number, landed in enumerate((True, False)):
        world = World(os.path.join(base, str(number)))
        root = world.clone()
        add_cost(root, "session-a", "1.00")
        problems += saved_cost(cost(root))
        branch = "shape/cost-session-a"
        if landed:
            world.squash_land(branch)
        world.pull_seed()
        for step in range(60):
            git("commit", "-q", "--allow-empty", "-m", f"main moves {step}", cwd=world.seed)
        git("push", "-q", "origin", "main", cwd=world.seed)
        shallow = os.path.join(world.base, "shallow")
        git("clone", "-q", "--depth", "50", "file://" + world.origin, shallow)
        old = world.tip(branch)
        add_cost(shallow, "session-a", "2.00")
        problems += saved_cost(cost(shallow))
        if run_git("merge-base", "--is-ancestor", old, branch, cwd=world.origin).returncode:
            problems.append(f"{number}: the push was not a fast-forward")
        if on_origin(world, branch, COSTS) != [cost_row("session-a", "2.00")]:
            problems.append(f"{number}: costs: {on_origin(world, branch, COSTS)}")
        problems += lands_cleanly(world, branch, (COSTS,))
    return problems


def the_cost_is_read_through_a_linked_rails_folder(base):
    world = World(base)
    root = world.clone(branch=None)
    add_cost(root, "session-a", "1.00")
    beside = os.path.join(base, "beside", "deeper")
    os.makedirs(beside)
    os.symlink(os.path.join(root, ".pstack-rails"), os.path.join(base, "beside", ".pstack-rails"))
    problems = saved_cost(cost(root, cwd=beside))
    got = on_origin(world, "shape/cost-session-a", COSTS)
    return problems + ([] if got == [cost_row("session-a", "1.00")] else [f"costs: {got}"])


def the_cost_ledger_keeps_every_row_of_main(base):
    """On random ledgers of main and of the work tree, what `--cost` lands."""
    problems = []
    for seed in range(600):
        rng = random.Random(seed)

        def rows_of(source, names):
            return [f"d\t{name}\t{source}\tp\tc\tm\t{rng.choice(('1.00', '2.00', '3.00', 'nan'))}".encode()
                    + (b"\r" if rng.random() < 0.2 else b"") for name in names]

        def paid(row):
            return worth(row.rstrip(b"\r"))

        def name(row):
            return row.split(b"\t")[1]

        sessions = [f"s{number}" for number in range(8)]
        theirs = rows_of("b", rng.sample(sessions, rng.randrange(6)))
        # One row per session, as `session-cost --append` leaves a ledger.
        work = rows_of("w", rng.sample(sessions, rng.randrange(1, 6)))
        main = b"".join(line + b"\n" for line in (b"h", *theirs)) if theirs or rng.random() < 0.5 else None
        tree = b"".join(line + b"\n" for line in (b"h", *work))
        got = shape_save.with_own_rows(main, tree, 1)

        rows = shape_save.rows(got)
        ours = {name(row): row for row in work}
        wrong = []
        if not got.startswith(b"h\n"):
            wrong.append("the header")
        for at, row in enumerate(theirs):
            mine = ours.get(name(row))
            if rows[at:at + 1] != [mine if mine and paid(mine) >= paid(row) else row]:
                wrong.append("a session both have lacks its higher row, or a row of main lost its bytes or its place")
        if sorted(map(name, rows)) != sorted({name(row) for row in [*theirs, *work]}):
            wrong.append("not one row per session")
        others = {name(row) for row in theirs}
        if any(row not in rows for row in work if name(row) not in others):
            wrong.append("a row of a session main lacks is gone")
        if shape_save.with_own_rows(got, tree, 1) != got:
            wrong.append("running again changes it")
        if wrong:
            problems.append(f"seed {seed}: {sorted(set(wrong))} {main!r} {tree!r} -> {got!r}")
    return problems[:3]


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
    a_landed_branch_goes_on_being_used,
    logs_copied_to_a_new_branch_keep_mains_rows,
    a_branch_made_again_from_main_saves_over_the_landed_one,
    a_waiting_version_on_origin_is_never_lost,
    a_row_that_main_replaced_after_the_landing_does_not_block,
    a_later_session_does_not_lower_a_landed_cost,
    a_lower_row_in_the_work_tree_does_not_replace_heads,
    a_shallow_clone_without_the_landed_history_is_told_to_unshallow,
    a_folder_that_only_main_changed_is_merged_too,
    a_landed_shape_has_nothing_to_save,
    a_file_of_the_folder_that_git_ignores_is_refused,
    random_sequences_keep_every_row,
    the_merge_keeps_every_row_once,
    a_row_repeated_on_purpose_is_counted,
    the_cost_lands_without_the_shape,
    the_cost_is_saved_from_anywhere_and_the_session_is_left_alone,
    mains_rows_keep_their_bytes,
    the_cost_is_saved_again_after_its_pr_landed,
    the_cost_is_saved_again_while_its_pr_is_open,
    a_cost_that_main_has_is_not_saved,
    the_shape_goes_on_after_its_cost_landed,
    a_cost_that_cannot_be_saved_is_refused,
    a_fetch_while_the_cost_is_saved_drops_no_row,
    what_the_cost_branch_holds_is_never_dropped,
    what_an_open_cost_pr_holds_higher_lands,
    a_workspace_with_no_ledger_on_main_gets_one,
    a_shallow_clone_saves_the_cost,
    the_cost_is_read_through_a_linked_rails_folder,
    the_cost_ledger_keeps_every_row_of_main,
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
