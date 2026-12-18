#!/usr/bin/env python3
"""Tests for scripts/review-verdict: drives the real script in throwaway repos with a bare
origin. A verdict must survive a rebase onto a moved main and a merge of main, and must not
survive a changed line. Add a case with every change to the script.

Run: python3 scripts/test_review_verdict.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "review-verdict")

ENV = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
       "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}

failed = 0
total = 0


def check(name, ok, detail=""):
    global failed, total
    total += 1
    if not ok:
        failed += 1
        print(f"FAIL: {name} {detail}")


def git(cwd, *args):
    done = subprocess.run(["git", *args], cwd=cwd, env=ENV, capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {done.stderr}")
    return done.stdout.strip()


def commit(cwd, name, content, message=None):
    with open(os.path.join(cwd, name), "w") as handle:
        handle.write(content)
    git(cwd, "add", name)
    git(cwd, "commit", "-q", "-m", message or name)


def verdict(cwd, log, *args):
    done = subprocess.run([sys.executable, SCRIPT, *args, "--log", log], cwd=cwd, env=ENV, capture_output=True, text=True)
    return done.returncode, done.stdout.strip(), done.stderr.strip()


class World:
    """A bare origin with main, the clone `marketplace` on branch feat (one commit ahead), and a
    second clone that moves main."""

    def __init__(self):
        self.base = os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-verdict-"))
        origin = os.path.join(self.base, "origin.git")
        git(self.base, "init", "-q", "--bare", "-b", "main", origin)
        seed = os.path.join(self.base, "seed")
        git(self.base, "clone", "-q", origin, seed)
        git(seed, "checkout", "-q", "-b", "main")
        commit(seed, "base.txt", "".join(f"line {i}\n" for i in range(30)))
        git(seed, "push", "-q", "origin", "main")
        self.repo = os.path.join(self.base, "marketplace")
        git(self.base, "clone", "-q", origin, self.repo)
        git(self.repo, "checkout", "-q", "-b", "feat")
        commit(self.repo, "feature.txt", "one\ntwo\nthree\n")
        self.seed = seed
        self.log = os.path.join(self.base, "decisions.tsv")

    def advance_main(self):
        commit(self.seed, "unrelated.txt", "somebody else's change\n")
        git(self.seed, "push", "-q", "origin", "main")
        git(self.repo, "fetch", "-q", "origin")


w = World()
code, out, err = verdict(w.repo, w.log, "check")
check("no row exits 2", code == 2 and "no verdict logged for review:marketplace" in err, f"{code} {out} {err}")
code, out, err = verdict(w.repo, w.log, "record", "PASS")
check("record exits 0", code == 0 and "recorded PASS" in out, f"{code} {out} {err}")
rows = [line.split("\t") for line in open(w.log).read().splitlines()[1:]]
check("record logs unit, verdict and patch-id", rows and rows[-1][1] == "review:marketplace" and rows[-1][2] == "PASS"
      and rows[-1][3].startswith("patch-id ") and " head " in rows[-1][3], str(rows))
code, out, err = verdict(w.repo, w.log, "check")
check("unchanged branch stands", code == 0 and out.startswith("verdict stands: PASS (patch-id "), f"{code} {out} {err}")

# Main moves on with an unrelated file; the branch is rebased onto it: the verdict stands.
w.advance_main()
before = git(w.repo, "rev-parse", "HEAD")
git(w.repo, "rebase", "-q", "origin/main")
check("rebase moved the head", git(w.repo, "rev-parse", "HEAD") != before)
code, out, err = verdict(w.repo, w.log, "check")
check("after a rebase the verdict stands", code == 0 and "verdict stands" in out, f"{code} {out} {err}")

# The same with a merge of main into the branch.
git(w.repo, "reset", "-q", "--hard", before)
git(w.repo, "merge", "-q", "--no-edit", "origin/main")
code, out, err = verdict(w.repo, w.log, "check")
check("after a merge of main the verdict stands", code == 0 and "verdict stands" in out, f"{code} {out} {err}")

# One changed line on the branch: review again.
commit(w.repo, "feature.txt", "one\nTWO\nthree\n")
code, out, err = verdict(w.repo, w.log, "check")
check("a changed line needs a new review", code == 1 and out.startswith("review again: patch-id changed "), f"{code} {out} {err}")

# A new verdict for the new change stands; the latest row wins.
verdict(w.repo, w.log, "record", "PASS+NOTES")
code, out, err = verdict(w.repo, w.log, "check")
check("PASS+NOTES stands", code == 0 and "verdict stands: PASS+NOTES" in out, f"{code} {out} {err}")

# FAIL on the same change is not a standing pass.
verdict(w.repo, w.log, "record", "FAIL")
code, out, err = verdict(w.repo, w.log, "check")
check("a FAIL verdict needs a new review", code == 1 and "review again" in out and "FAIL" in out, f"{code} {out} {err}")

# Main changes a line two lines from the branch's hunk (inside the diff's usual context): the
# verdict still stands after a rebase and after a merge of main; a changed branch line still does not.
a = World()
git(a.seed, "pull", "-q", "origin", "main")
commit(a.repo, "base.txt", "".join(f"line {i}\n" if i != 12 else "branch 12\n" for i in range(30)))
verdict(a.repo, a.log, "record", "PASS")
commit(a.seed, "base.txt", "".join(f"line {i}\n" if i != 10 else "main 10\n" for i in range(30)))
git(a.seed, "push", "-q", "origin", "main")
git(a.repo, "fetch", "-q", "origin")
before = git(a.repo, "rev-parse", "HEAD")
git(a.repo, "merge", "-q", "--no-edit", "origin/main")
code, out, err = verdict(a.repo, a.log, "check")
check("a nearby main change: merge keeps the verdict", code == 0 and "verdict stands" in out, f"{code} {out} {err}")
git(a.repo, "reset", "-q", "--hard", before)
git(a.repo, "rebase", "-q", "origin/main")
code, out, err = verdict(a.repo, a.log, "check")
check("a nearby main change: rebase keeps the verdict", code == 0 and "verdict stands" in out, f"{code} {out} {err}")
commit(a.repo, "base.txt", "".join(f"line {i}\n" if i not in (10, 12) else ("main 10\n" if i == 10 else "BRANCH 12\n") for i in range(30)))
code, out, err = verdict(a.repo, a.log, "check")
check("a nearby main change: a changed branch line still needs review", code == 1 and "patch-id changed" in out, f"{code} {out} {err}")

# Errors.
code, out, err = verdict(w.repo, w.log, "record", "MAYBE")
check("bad verdict exits 2", code == 2 and "usage" in err, f"{code} {err}")
other = World()
git(other.repo, "reset", "-q", "--hard", "origin/main")
code, out, err = verdict(other.repo, other.log, "record", "PASS")
check("empty diff exits 2", code == 2 and "nothing to review" in err, f"{code} {err}")
code, out, err = verdict(w.repo, w.log, "check", "--base", "origin/nope")
check("unknown base exits 2", code == 2, f"{code} {err}")
plain = tempfile.mkdtemp(prefix="pstack-rails-verdict-plain-")
code, out, err = verdict(plain, w.log, "check")
check("outside a repo exits 2", code == 2, f"{code} {err}")

print(f"{total - failed}/{total} pass")
sys.exit(1 if failed else 0)
