#!/usr/bin/env python3
"""Tests for scripts/contracts-match: drives the real script in a throwaway repo with a
test-tiers.json, one case per output and the glob rules. Add a case with every change.

Run: python3 scripts/test_contracts_match.py
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "contracts-match")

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


def repo(tiers, changed):
    """A repo whose main has one file and whose branch changes `changed` (a list of paths).
    `tiers` is written to test-tiers.json on main: a dict, a string for raw content, or None for no file."""
    root = os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-contracts-"))
    git(root, "init", "-q", "-b", "main")
    with open(os.path.join(root, "README.md"), "w") as handle:
        handle.write("x\n")
    if tiers is not None:
        with open(os.path.join(root, "test-tiers.json"), "w") as handle:
            handle.write(tiers if isinstance(tiers, str) else json.dumps(tiers))
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "main")
    git(root, "checkout", "-q", "-b", "feat")
    for path in changed:
        os.makedirs(os.path.dirname(os.path.join(root, path)) or root, exist_ok=True)
        with open(os.path.join(root, path), "w") as handle:
            handle.write("changed\n")
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "feat")
    return root


def run(root, *args):
    done = subprocess.run([sys.executable, SCRIPT, "--base", "main", *args], cwd=root, env=ENV, capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr


root = repo({"contracts": ["api/**", "schema/*.sql"]}, ["api/v1/orders.ts", "docs/x.md"])
code, out, err = run(root)
check("match is blast-radius", code == 0 and out.startswith("review: blast-radius\n"), f"{code} {out} {err}")
check("match lists the file with its glob", "api/v1/orders.ts  (matches api/**)" in out and "docs/x.md" not in out, out)

root = repo({"contracts": ["api/**"]}, ["docs/x.md", "src/app.ts"])
code, out, err = run(root)
check("no match is normal", code == 0 and out.strip() == "review: normal (no contract path touched)", f"{code} {out} {err}")

root = repo(None, ["api/v1/orders.ts"])
code, out, err = run(root)
check("no test-tiers.json is normal", code == 0 and out.strip() == "review: normal (no contracts list in test-tiers.json)", f"{code} {out} {err}")

root = repo({"unit": ["x"]}, ["api/v1/orders.ts"])
code, out, err = run(root)
check("file without contracts is normal", code == 0 and out.strip() == "review: normal (no contracts list in test-tiers.json)", f"{code} {out} {err}")

# Glob rules.
CASES = [
    ("** crosses folders", "src/**/*.ts", "src/a/b/c/d.ts", True),
    ("**/ matches no folder", "src/**/*.ts", "src/d.ts", True),
    ("leading **/", "**/openapi.yaml", "openapi.yaml", True),
    ("leading **/ nested", "**/openapi.yaml", "services/x/openapi.yaml", True),
    ("* stays in the folder", "schema/*.sql", "schema/v1/a.sql", False),
    ("* matches inside a name", "schema/*.sql", "schema/a.sql", True),
    ("? is one character", "a/?.ts", "a/b.ts", True),
    ("? is not a slash", "a?b.ts", "a/b.ts", False),
    ("? needs a character", "a/?.ts", "a/.ts", False),
    ("a folder glob covers its files", "api/", "api/x/y.ts", True),
    ("dots are literal", "a.b", "axb", False),
    ("no partial matches", "api/*.ts", "api/a.tsx", False),
    ("exact path", "package.json", "package.json", True),
    ("exact path elsewhere is no match", "package.json", "web/package.json", False),
]
for name, glob, path, want in CASES:
    root = repo({"contracts": [glob]}, [path])
    code, out, err = run(root)
    got = out.startswith("review: blast-radius")
    check(f"glob {name}", code == 0 and got == want, f"{glob!r} vs {path!r}: {out} {err}")

# Errors.
root = repo("{not json", ["a.ts"])
code, out, err = run(root)
check("bad json exits 2", code == 2 and "test-tiers.json" in err, f"{code} {err}")
root = repo({"contracts": "api/**"}, ["a.ts"])
code, out, err = run(root)
check("contracts not a list exits 2", code == 2, f"{code} {err}")
root = repo({"contracts": ["a/**"]}, ["a/b.ts"])
code, out, err = subprocess.run([sys.executable, SCRIPT, "--base", "nope"], cwd=root, env=ENV, capture_output=True, text=True).returncode, "", ""
check("unknown base exits 2", code == 2)
plain = tempfile.mkdtemp(prefix="pstack-rails-contracts-plain-")
code, out, err = run(plain)
check("outside a repo exits 2", code == 2, f"{code} {err}")

print(f"{total - failed}/{total} pass")
sys.exit(1 if failed else 0)
