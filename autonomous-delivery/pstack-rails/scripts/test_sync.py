#!/usr/bin/env python3
"""Tests for scripts/sync: drives the real script against throwaway origins and a
throwaway workspace repo in a temp dir, one row per outcome of the script's
table plus the cases that decide which outcome a folder gets. Add a row with
every change to the script.

Run: python3 scripts/test_sync.py
"""
import itertools, os, shutil, subprocess, sys, tempfile
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
SYNC = os.path.join(HERE, "sync")

# Nothing here reads or writes the user's git config. Origins are local paths, which need the file
# transport, so it is switched on for these processes only.
ENV = {**{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
       "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
       "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "protocol.file.allow", "GIT_CONFIG_VALUE_0": "always"}


def run_git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, env=ENV, capture_output=True, text=True)


def git(*args, cwd=None):
    result = run_git(*args, cwd=cwd)
    if result.returncode:
        raise RuntimeError(f"git {' '.join(args)} in {cwd}: {result.stderr.strip()}")
    return result.stdout.strip()


def write(folder, name, content):
    with open(os.path.join(folder, name), "w") as handle:
        handle.write(content)


def read(folder, name):
    with open(os.path.join(folder, name)) as handle:
        return handle.read()


def commit(folder, name, content):
    write(folder, name, content)
    git("add", name, cwd=folder)
    git("commit", "-q", "-m", name, cwd=folder)
    return git("rev-parse", "HEAD", cwd=folder)


class World:
    """Bare origins, seed clones to move them forward from, and a workspace repo recording each
    origin as a submodule. Every origin has main and development, each with its own commits."""

    def __init__(self):
        self.base = os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-sync-"))
        self.root = os.path.join(self.base, "workspace")
        self.recorded, self.extra, self.result = {}, {}, None
        self.counter = itertools.count(1)
        git("init", "-q", "-b", "main", self.root)

    def origin(self, name):
        return os.path.join(self.base, "origins", name + ".git")

    def seed(self, name):
        return os.path.join(self.base, "seeds", name)

    def folder(self, path):
        return os.path.join(self.root, path)

    def add(self, name, path=None, branch=None, default_branch="main"):
        path = path or name
        seed = self.seed(name)
        git("init", "-q", "-b", "main", seed)
        commit(seed, "README", "one\n")
        git("switch", "-q", "-c", "development", cwd=seed)
        commit(seed, "development", "dev\n")
        git("init", "-q", "--bare", self.origin(name))
        git("remote", "add", "origin", self.origin(name), cwd=seed)
        git("push", "-q", "origin", "main", "development", cwd=seed)
        git("--git-dir", self.origin(name), "symbolic-ref", "HEAD", f"refs/heads/{default_branch}")
        git("submodule", "add", "-q", "--name", name, self.origin(name), path, cwd=self.root)
        if branch:
            git("config", "-f", ".gitmodules", f"submodule.{name}.branch", branch, cwd=self.root)
        git("add", ".gitmodules", path, cwd=self.root)
        git("commit", "-q", "-m", f"add {name}", cwd=self.root)
        self.recorded[path] = git("rev-parse", "HEAD", cwd=self.folder(path))

    def advance(self, name, branch="main"):
        seed = self.seed(name)
        git("switch", "-q", branch, cwd=seed)
        commit(seed, f"moved{next(self.counter)}", "x\n")
        git("push", "-q", "origin", branch, cwd=seed)

    def tip(self, name, branch="main", short=False):
        return git("--git-dir", self.origin(name), "rev-parse", *(["--short"] if short else []), branch)

    def line(self, name, branch="main", path=None):
        return f"{path or name}: {branch} at {self.tip(name, branch, short=True)}"

    def detach(self, path):
        git("switch", "-q", "--detach", cwd=self.folder(path))

    def edit(self, path):
        write(self.folder(path), "README", "edited\n")

    def clone_workspace(self):
        clone = os.path.join(self.base, "clone")
        git("clone", "-q", self.root, clone)
        self.root = clone

    def state(self, path):
        folder = self.folder(path)
        branch = run_git("symbolic-ref", "--short", "-q", "HEAD", cwd=folder).stdout.strip() or None
        return branch, git("rev-parse", "HEAD", cwd=folder)

    def cloned(self, path):
        return os.path.exists(os.path.join(self.folder(path), ".git"))

    def run(self, args):
        self.result = subprocess.run([SYNC, *args], cwd=self.root, env=ENV, capture_output=True, text=True)
        return self.result


def tip(name, branch="main"):
    return lambda w: w.tip(name, branch)


def recorded(path):
    return lambda w: w.recorded[path]


Row = namedtuple("Row", "name repos setup args exit out err folders extra",
                 defaults=([], None, [], 0, lambda w: [], lambda w: [], {}, None))


def anything(w):
    """For git's own wording: the row's folders carry the check."""
    return None


def moved_on(w):
    w.advance("alpha")


def moved_on_detached(w):
    w.advance("alpha")
    w.detach("alpha")


def detached_with_a_commit_on_no_branch(w):
    moved_on_detached(w)
    w.extra["local"] = commit(w.folder("alpha"), "local", "mine\n")


def detached_at_a_recorded_commit_on_no_branch(w):
    detached_with_a_commit_on_no_branch(w)
    git("add", "alpha", cwd=w.root)
    git("commit", "-q", "-m", "record alpha", cwd=w.root)


def detached_on_a_remote_branch_only(w):
    w.advance("alpha")
    folder = w.folder("alpha")
    git("fetch", "-q", "origin", cwd=folder)
    git("switch", "-q", "--detach", "origin/main", cwd=folder)
    git("branch", "-q", "-D", "main", cwd=folder)


def detached_on_a_local_branch_only(w):
    w.advance("alpha")
    folder = w.folder("alpha")
    git("switch", "-q", "-c", "wip", cwd=folder)
    commit(folder, "wip", "mine\n")
    git("switch", "-q", "--detach", cwd=folder)


def never_cloned(w):
    w.advance("alpha")
    w.clone_workspace()


def local_change(w):
    w.advance("alpha")
    w.edit("alpha")


def local_change_ahead_of_recorded(w):
    w.advance("alpha")
    folder = w.folder("alpha")
    git("fetch", "-q", "origin", cwd=folder)
    git("merge", "-q", "--ff-only", "origin/main", cwd=folder)
    w.edit("alpha")


def diverged(w):
    w.advance("alpha")
    w.extra["local"] = commit(w.folder("alpha"), "local", "mine\n")


def main_in_another_worktree(w):
    w.advance("alpha")
    w.detach("alpha")
    git("worktree", "add", "-q", os.path.join(w.base, "elsewhere"), "main", cwd=w.folder("alpha"))


def development_moved_on(w):
    w.advance("alpha", "development")


def origin_default_is_development(w):
    w.advance("alpha", "main")


def unknown_name(w):
    w.advance("alpha")
    w.detach("alpha")


def each_moved_on(w):
    for name in w.recorded:
        w.advance(name)


def unreachable(*names, cloned=True):
    def setup(w):
        each_moved_on(w)
        for name in names:
            shutil.rmtree(w.origin(name))
        if not cloned:
            w.clone_workspace()
    return setup


def beta_unreachable_with_a_local_change(w):
    unreachable("beta")(w)
    w.edit("beta")


def beta_unreachable_with_files_and_no_clone(w):
    unreachable("beta", cloned=False)(w)
    write(w.folder("beta"), "notes", "mine\n")


def beta_back_after_a_failed_clone(w):
    """The first run could not clone beta. Its origin answers again before the second."""
    each_moved_on(w)
    w.clone_workspace()
    away = w.origin("beta") + ".away"
    os.rename(w.origin("beta"), away)
    if w.run([]).returncode != 2:
        raise RuntimeError(f"the first run exited {w.result.returncode}: {w.result.stderr}")
    os.rename(away, w.origin("beta"))


def recorded_commit_gone_from_origin(w):
    """git clones alpha, then fails to check out the commit the workspace records."""
    w.advance("alpha")
    commit(w.folder("alpha"), "local", "never pushed\n")
    git("commit", "-q", "-am", "record it", cwd=w.root)
    w.clone_workspace()


def recorded_commit_gone_and_an_earlier_failed_checkout(w):
    recorded_commit_gone_from_origin(w)
    if not run_git("submodule", "update", "--init", "alpha", cwd=w.root).returncode:
        raise RuntimeError("the checkout of the missing commit did not fail")


def git_dir(w, path):
    return git("rev-parse", "--absolute-git-dir", cwd=w.folder(path))


def no_checkout_and_a_stale_lock(w):
    recorded_commit_gone_and_an_earlier_failed_checkout(w)
    w.advance("beta")
    write(git_dir(w, "alpha"), "index.lock", "")


def local_change_and_no_index(w):
    local_change(w)
    os.remove(os.path.join(git_dir(w, "alpha"), "index"))


def staged_change_in_an_emptied_folder(w):
    local_change(w)
    git("add", "README", cwd=w.folder("alpha"))
    os.remove(os.path.join(w.folder("alpha"), "README"))


def every_folder_empty_and_no_upstream(w):
    """An Anthropic cloud project thread: a fresh clone on a branch of its own, only landing reachable."""
    unreachable("alpha", "beta", cloned=False)(w)
    git("switch", "-q", "-c", "claude/project-thread", cwd=w.root)


def workspace_behind(w):
    """The workspace's upstream is one commit ahead, and that commit makes alpha follow development."""
    w.advance("alpha", "development")
    origin = w.root
    w.clone_workspace()
    git("config", "-f", ".gitmodules", "submodule.alpha.branch", "development", cwd=origin)
    git("commit", "-q", "-am", "alpha follows development", cwd=origin)
    w.extra["ahead"] = git("rev-parse", "HEAD", cwd=origin)


def workspace_diverged(w):
    workspace_behind(w)
    w.extra["root"] = commit(w.root, "local", "mine\n")


def workspace_detached(w):
    workspace_behind(w)
    w.extra["root"] = git("rev-parse", "HEAD", cwd=w.root)
    git("switch", "-q", "--detach", cwd=w.root)


def beta_never_cloned_update_none(where):
    """beta is never cloned because `update = none` tells git not to. The workspace is on a branch of its
    own, clean (`ignore = all`, as setup writes it, hides the moved folders), with origin's main one commit
    ahead of it: the commit a sync run on the workspace by mistake would switch to and fast-forward."""
    def setup(w):
        each_moved_on(w)
        origin = w.root
        for name in w.recorded:
            git("config", "-f", ".gitmodules", f"submodule.{name}.ignore", "all", cwd=w.root)
        if where == ".gitmodules":
            git("config", "-f", ".gitmodules", "submodule.beta.update", "none", cwd=w.root)
        git("commit", "-q", "-am", "workspace settings", cwd=w.root)
        w.clone_workspace()
        if where == ".git/config":
            git("config", "submodule.beta.update", "none", cwd=w.root)
        commit(origin, "ahead", "x\n")
        git("switch", "-q", "-c", "feature", cwd=w.root)
        w.extra["root"] = git("rev-parse", "HEAD", cwd=w.root)
    return setup


def beta_has_a_git_folder_that_is_no_repo(w):
    """git skips a .git that is not a repository and acts on the nearest repo above it: the workspace."""
    beta_never_cloned_update_none(".git/config")(w)
    os.makedirs(os.path.join(w.folder("beta"), ".git"))


def alpha_edited_beta_moved_on(w):
    each_moved_on(w)
    w.edit("alpha")


def gamma_development_moved_on(w):
    w.extra["development"] = w.tip("gamma-lib", "development")
    w.advance("gamma-lib", "development")


def problems_in_branch_only(w):
    if git("rev-parse", "origin/development", cwd=w.folder("libs/gamma")) != w.extra["development"]:
        return ["--branch fetched"]
    return []


def problems_in_local_change(w):
    folder = w.folder("alpha")
    found = []
    if read(folder, "README") != "edited\n":
        found.append("the local change was touched")
    if git("rev-parse", "origin/main", cwd=folder) != w.tip("alpha"):
        found.append("origin/main was not fetched before the skip")
    return found


def problems_in_unknown_name(w):
    if git("rev-parse", "origin/main", cwd=w.folder("alpha")) != w.recorded["alpha"]:
        return ["alpha was fetched before the unknown name was refused"]
    return []


def problems_in_tracking(w):
    if git("config", "branch.main.remote", cwd=w.folder("alpha")) != "origin":
        return ["the branch created from origin does not track it"]
    return []


def problems_in_beta_local_change(w):
    return [] if read(w.folder("beta"), "README") == "edited\n" else ["the local change was touched"]


def problems_in_beta_notes(w):
    return [] if os.listdir(w.folder("beta")) == ["notes"] else ["beta's files were touched"]


def problems_in_staged_change(w):
    staged = run_git("show", ":README", cwd=w.folder("alpha")).stdout
    return [] if staged == "edited\n" else ["the staged change was lost"]


def problems_in_pulled(w):
    return [] if "Fast-forward" in w.result.stdout else ["git's own pull output is missing"]


def problems_in_beta_not_cloned(w):
    return ["beta was cloned"] if w.cloned("beta") else []


def problems_named_beta_only(w):
    if git("rev-parse", "origin/main", cwd=w.folder("alpha")) != w.recorded["alpha"]:
        return ["alpha was fetched though only beta was named"]
    return []


CASES = [
    # Synced.
    Row("behind origin, then synced", repos=[{"name": "alpha"}], setup=moved_on,
        out=lambda w: [w.line("alpha")], folders={"alpha": ("main", tip("alpha"))}),
    Row("detached and clean ends on the branch at origin's tip", repos=[{"name": "alpha"}], setup=moved_on_detached,
        out=lambda w: [w.line("alpha")], folders={"alpha": ("main", tip("alpha"))}),
    Row("detached on a commit only a remote-tracking branch holds still syncs", repos=[{"name": "alpha"}],
        setup=detached_on_a_remote_branch_only, out=lambda w: [w.line("alpha")],
        folders={"alpha": ("main", tip("alpha"))}),
    Row("detached on a commit only a local branch holds still syncs", repos=[{"name": "alpha"}],
        setup=detached_on_a_local_branch_only, out=lambda w: [w.line("alpha")],
        folders={"alpha": ("main", tip("alpha"))}),
    Row("never cloned gets cloned and synced", repos=[{"name": "alpha"}], setup=never_cloned,
        out=lambda w: [w.line("alpha")], folders={"alpha": ("main", tip("alpha"))}),
    Row("a configured branch other than main", repos=[{"name": "alpha", "branch": "development"}],
        setup=development_moved_on, out=lambda w: [w.line("alpha", "development")],
        folders={"alpha": ("development", tip("alpha", "development"))}),
    Row("no branch configured means main, not origin's default branch",
        repos=[{"name": "alpha", "default_branch": "development"}], setup=origin_default_is_development,
        out=lambda w: [w.line("alpha")], folders={"alpha": ("main", tip("alpha"))}, extra=problems_in_tracking),
    Row("a submodule whose name differs from its path, named with a trailing slash",
        repos=[{"name": "alpha-lib", "path": "libs/alpha", "branch": "development"}],
        setup=lambda w: w.advance("alpha-lib", "development"), args=["libs/alpha/"],
        out=lambda w: [w.line("alpha-lib", "development", path="libs/alpha")],
        folders={"libs/alpha": ("development", tip("alpha-lib", "development"))}),
    Row("a detached HEAD at the commit the workspace records syncs even when no branch holds it",
        repos=[{"name": "alpha"}], setup=detached_at_a_recorded_commit_on_no_branch,
        out=lambda w: [w.line("alpha")], folders={"alpha": ("main", tip("alpha"))}),
    Row("every repo behind origin syncs, with nothing on stderr",
        repos=[{"name": "alpha"}, {"name": "beta"}, {"name": "gamma"}], setup=each_moved_on,
        out=lambda w: [w.line("alpha"), w.line("beta"), w.line("gamma")],
        folders={name: ("main", tip(name)) for name in ("alpha", "beta", "gamma")}),
    Row("a clone whose recorded commit is gone from origin still syncs to the branch", repos=[{"name": "alpha"}],
        setup=recorded_commit_gone_from_origin, out=lambda w: [w.line("alpha")], err=anything,
        folders={"alpha": ("main", tip("alpha"))}),
    Row("a clone an earlier run left without a checkout syncs", repos=[{"name": "alpha"}],
        setup=recorded_commit_gone_and_an_earlier_failed_checkout, out=lambda w: [w.line("alpha")],
        folders={"alpha": ("main", tip("alpha"))}),
    Row("a workspace with no submodules has nothing to sync"),
    Row("--branch prints the configured branch of a submodule whose name differs from its path, and syncs nothing",
        repos=[{"name": "gamma-lib", "path": "libs/gamma", "branch": "development"}], setup=gamma_development_moved_on,
        args=["--branch", "libs/gamma"], out=lambda w: ["development"],
        folders={"libs/gamma": ("main", recorded("libs/gamma"))}, extra=problems_in_branch_only),
    Row("--branch prints main when no branch is configured, for a name written with a trailing slash",
        repos=[{"name": "alpha"}], args=["--branch", "alpha/"], out=lambda w: ["main"]),
    # --pull: the workspace repo first. Whatever becomes of the pull, the sync and its exit stay the same.
    Row("--pull fast-forwards the workspace, then syncs by the .gitmodules it brought", repos=[{"name": "alpha"}],
        setup=workspace_behind, args=["--pull"], out=anything, err=anything, extra=problems_in_pulled,
        folders={".": ("main", lambda w: w.extra["ahead"]), "alpha": ("development", tip("alpha", "development"))}),
    Row("--pull on a branch with no upstream is a notice", repos=[{"name": "alpha"}], setup=moved_on, args=["--pull"],
        out=lambda w: [w.line("alpha")], err=lambda w: ["workspace: main has no upstream, not pulled"],
        folders={"alpha": ("main", tip("alpha"))}),
    Row("--pull on a detached HEAD is a notice", repos=[{"name": "alpha"}], setup=workspace_detached, args=["--pull"],
        out=lambda w: [w.line("alpha")], err=lambda w: ["workspace: on no branch, not pulled"],
        folders={".": (None, lambda w: w.extra["root"])}),
    Row("--pull that fails is reported and the sync still runs", repos=[{"name": "alpha"}], setup=workspace_diverged,
        args=["--pull"], out=lambda w: [w.line("alpha")], err=lambda w: ["workspace: could not pull main, left as is"],
        folders={".": ("main", lambda w: w.extra["root"])}),
    Row("a cloud thread: no upstream, and only one submodule within reach",
        repos=[{"name": "alpha"}, {"name": "beta"}, {"name": "landing"}], setup=every_folder_empty_and_no_upstream,
        args=["--pull"], exit=2, out=lambda w: [w.line("landing")],
        err=lambda w: ["workspace: claude/project-thread has no upstream, not pulled",
                       "alpha: could not clone, skipped", "beta: could not clone, skipped"],
        folders={"landing": ("main", tip("landing"))}),
    # Skipped: exit 2, the line on stderr.
    Row("local changes are skipped and left alone", repos=[{"name": "alpha"}], setup=local_change, exit=2,
        err=lambda w: ["alpha: has local changes, skipped"], folders={"alpha": ("main", recorded("alpha"))},
        extra=problems_in_local_change),
    Row("local changes in a clone with no index are left alone", repos=[{"name": "alpha"}],
        setup=local_change_and_no_index, exit=2, err=lambda w: ["alpha: has local changes, skipped"],
        folders={"alpha": ("main", recorded("alpha"))}, extra=problems_in_local_change),
    Row("a staged change in a folder with no files is left alone", repos=[{"name": "alpha"}],
        setup=staged_change_in_an_emptied_folder, exit=2, err=lambda w: ["alpha: has local changes, skipped"],
        folders={"alpha": ("main", recorded("alpha"))}, extra=problems_in_staged_change),
    Row("a clone that still cannot be checked out is skipped, and the later ones still sync",
        repos=[{"name": "alpha"}, {"name": "beta"}], setup=no_checkout_and_a_stale_lock, exit=2,
        out=lambda w: [w.line("beta")], err=lambda w: ["alpha: has local changes, skipped"],
        folders={"beta": ("main", tip("beta"))}),
    Row("a detached HEAD holding commits on no branch is skipped and left alone", repos=[{"name": "alpha"}],
        setup=detached_with_a_commit_on_no_branch, exit=2,
        err=lambda w: ["alpha: has commits on no branch, skipped"], folders={"alpha": (None, lambda w: w.extra["local"])}),
    Row("an initialised folder ahead of the recorded commit is not moved back to it", repos=[{"name": "alpha"}],
        setup=local_change_ahead_of_recorded, exit=2, err=lambda w: ["alpha: has local changes, skipped"],
        folders={"alpha": ("main", tip("alpha"))}),
    Row("a branch checked out in another worktree is skipped", repos=[{"name": "alpha"}], setup=main_in_another_worktree,
        exit=2, err=lambda w: ["alpha: could not switch to main, skipped"],
        folders={"alpha": (None, recorded("alpha"))}),
    Row("a diverged branch is left as is", repos=[{"name": "alpha"}], setup=diverged, exit=2,
        err=lambda w: ["alpha: main has diverged from origin/main, left as is"],
        folders={"alpha": ("main", lambda w: w.extra["local"])}),
    Row("a skip does not stop the other repos, and the exit is 2",
        repos=[{"name": "alpha"}, {"name": "beta"}, {"name": "gamma"}], setup=alpha_edited_beta_moved_on, exit=2,
        out=lambda w: [w.line("beta"), w.line("gamma")], err=lambda w: ["alpha: has local changes, skipped"],
        folders={"alpha": ("main", recorded("alpha")), "beta": ("main", tip("beta")), "gamma": ("main", tip("gamma"))}),
    Row("only the named repos are synced", repos=[{"name": "alpha"}, {"name": "beta"}], setup=each_moved_on,
        args=["beta"], out=lambda w: [w.line("beta")],
        folders={"alpha": ("main", recorded("alpha")), "beta": ("main", tip("beta"))}, extra=problems_named_beta_only),
    Row("a folder git is told not to clone is skipped, and the workspace is left alone",
        repos=[{"name": "alpha"}, {"name": "beta"}], setup=beta_never_cloned_update_none(".git/config"), exit=2,
        out=lambda w: [w.line("alpha")], err=lambda w: ["beta: not cloned, skipped"],
        folders={"alpha": ("main", tip("alpha")), ".": ("feature", lambda w: w.extra["root"])},
        extra=problems_in_beta_not_cloned),
    Row("the same when .gitmodules says update = none",
        repos=[{"name": "alpha"}, {"name": "beta"}], setup=beta_never_cloned_update_none(".gitmodules"), exit=2,
        out=lambda w: [w.line("alpha")], err=lambda w: ["beta: not cloned, skipped"],
        folders={"alpha": ("main", tip("alpha")), ".": ("feature", lambda w: w.extra["root"])},
        extra=problems_in_beta_not_cloned),
    Row("a folder whose .git is not a repository is skipped, and the workspace is left alone",
        repos=[{"name": "alpha"}, {"name": "beta"}], setup=beta_has_a_git_folder_that_is_no_repo, exit=2,
        out=lambda w: [w.line("alpha")], err=lambda w: ["beta: not cloned, skipped"],
        folders={"alpha": ("main", tip("alpha")), ".": ("feature", lambda w: w.extra["root"])}),
    Row("a folder that cannot be cloned is skipped, and the later ones are still cloned",
        repos=[{"name": "alpha"}, {"name": "beta"}, {"name": "gamma"}], setup=unreachable("beta", cloned=False), exit=2,
        out=lambda w: [w.line("alpha"), w.line("gamma")], err=lambda w: ["beta: could not clone, skipped"],
        folders={"alpha": ("main", tip("alpha")), "gamma": ("main", tip("gamma"))}, extra=problems_in_beta_not_cloned),
    Row("the same when it is the first, and more than one",
        repos=[{"name": "alpha"}, {"name": "beta"}, {"name": "gamma"}], setup=unreachable("alpha", "beta", cloned=False), exit=2,
        out=lambda w: [w.line("gamma")],
        err=lambda w: ["alpha: could not clone, skipped", "beta: could not clone, skipped"],
        folders={"gamma": ("main", tip("gamma"))}, extra=problems_in_beta_not_cloned),
    Row("a repo named on its own that cannot be cloned is a skip too",
        repos=[{"name": "alpha"}, {"name": "beta"}], setup=unreachable("beta", cloned=False), args=["beta"], exit=2,
        err=lambda w: ["beta: could not clone, skipped"], extra=problems_in_beta_not_cloned),
    Row("a folder that could not be cloned is cloned by a later run, once its origin answers",
        repos=[{"name": "alpha"}, {"name": "beta"}, {"name": "gamma"}], setup=beta_back_after_a_failed_clone,
        out=lambda w: [w.line("alpha"), w.line("beta"), w.line("gamma")], folders={"beta": ("main", tip("beta"))}),
    Row("files in a folder that cannot be cloned are left alone",
        repos=[{"name": "alpha"}, {"name": "beta"}, {"name": "gamma"}], setup=beta_unreachable_with_files_and_no_clone, exit=2,
        out=lambda w: [w.line("alpha"), w.line("gamma")], err=lambda w: ["beta: could not clone, skipped"],
        extra=problems_in_beta_notes),
    Row("a cloned folder that cannot be fetched is skipped where it is, and the later ones still sync",
        repos=[{"name": "alpha"}, {"name": "beta"}, {"name": "gamma"}], setup=unreachable("beta"), exit=2,
        out=lambda w: [w.line("alpha"), w.line("gamma")], err=lambda w: ["beta: could not fetch, skipped"],
        folders={"alpha": ("main", tip("alpha")), "beta": ("main", recorded("beta")), "gamma": ("main", tip("gamma"))}),
    Row("a local change in a folder that cannot be fetched is left alone",
        repos=[{"name": "alpha"}, {"name": "beta"}, {"name": "gamma"}], setup=beta_unreachable_with_a_local_change, exit=2,
        out=lambda w: [w.line("alpha"), w.line("gamma")], err=lambda w: ["beta: could not fetch, skipped"],
        folders={"beta": ("main", recorded("beta"))}, extra=problems_in_beta_local_change),
    # Hard failures: exit 1.
    Row("an unknown name exits 1 before touching anything", repos=[{"name": "alpha"}], setup=unknown_name,
        args=["alpha", "nosuch"], exit=1, err=lambda w: ["error: 'nosuch' is not a submodule of this workspace"],
        folders={"alpha": (None, recorded("alpha"))}, extra=problems_in_unknown_name),
    Row("--branch of an unknown name exits 1", repos=[{"name": "alpha"}], args=["--branch", "nosuch"], exit=1,
        err=lambda w: ["error: 'nosuch' is not a submodule of this workspace"]),
    Row("--branch takes exactly one repo", repos=[{"name": "alpha"}, {"name": "beta"}],
        args=["--branch", "alpha", "beta"], exit=1, err=lambda w: ["usage: sync --branch <repo>"]),
    Row("--branch does not go with --pull, and nothing is pulled", repos=[{"name": "alpha"}], setup=workspace_diverged,
        args=["--pull", "--branch", "alpha"], exit=1, err=lambda w: ["usage: sync --branch <repo>"],
        folders={".": ("main", lambda w: w.extra["root"])}),
]


def check(row):
    world = World()
    try:
        for repo in row.repos:
            world.add(**repo)
        if row.setup:
            row.setup(world)
        result = world.run(row.args)
        problems = []
        if result.returncode != row.exit:
            problems.append(f"exit {result.returncode}")
        wanted_out, wanted_err = row.out(world), row.err(world)
        if wanted_out is not None and result.stdout.splitlines() != wanted_out:
            problems.append(f"stdout {result.stdout.splitlines()}, want {wanted_out}")
        err_lines = result.stderr.splitlines()
        if wanted_err is not None and (
                (not wanted_err and err_lines) or any(line not in err_lines for line in wanted_err)):
            problems.append(f"stderr {err_lines}, want {wanted_err}")
        for path, (branch, head) in row.folders.items():
            if world.state(path) != (branch, head(world)):
                problems.append(f"{path} is {world.state(path)}, want {(branch, head(world))}")
        if row.extra:
            problems.extend(row.extra(world))
        return problems
    except RuntimeError as error:
        return [str(error)]
    finally:
        shutil.rmtree(world.base, ignore_errors=True)


failed = 0
for row in CASES:
    problems = check(row)
    if problems:
        failed += 1
        print(f"FAIL {row.name}: " + "; ".join(problems))
print(f"{len(CASES) - failed}/{len(CASES)} pass")
sys.exit(1 if failed else 0)
