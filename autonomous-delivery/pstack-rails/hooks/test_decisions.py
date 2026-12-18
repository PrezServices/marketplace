#!/usr/bin/env python3
"""Tests for hooks/_decisions.py and scripts/decide: the log lookup, row reading and
appending, and the CLI. Add a case with every change to either.

Run: python3 hooks/test_decisions.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DECIDE = os.path.join(os.path.dirname(HERE), "scripts", "decide")
sys.path.insert(0, HERE)
import _decisions as d

failed = 0
total = 0


def check(name, ok, detail=""):
    global failed, total
    total += 1
    if not ok:
        failed += 1
        print(f"FAIL: {name} {detail}")


def tmp():
    return os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-decisions-"))


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as handle:
        handle.write(text)


# find_log: decisions.tsv beats .pstack/decisions.tsv in the same folder, parents are searched,
# the walk stops after the workspace root.
base = tmp()
deep = os.path.join(base, "a", "b", "c")
os.makedirs(deep)
ws = os.path.join(base, "ws")
os.makedirs(os.path.join(ws, ".pstack-rails"))
os.makedirs(os.path.join(ws, "x", "y"))
check("find_log stops at the workspace root", d.find_log(os.path.join(ws, "x", "y")) is None)
write(os.path.join(ws, "x", "decisions.tsv"), d.HEADER + "\n")
check("find_log walks up", d.find_log(os.path.join(ws, "x", "y")) == os.path.join(ws, "x", "decisions.tsv"))
write(os.path.join(ws, "x", "y", ".pstack", "decisions.tsv"), d.HEADER + "\n")
check("find_log .pstack", d.find_log(os.path.join(ws, "x", "y")) == os.path.join(ws, "x", "y", ".pstack", "decisions.tsv"))
write(os.path.join(ws, "x", "y", "decisions.tsv"), d.HEADER + "\n")
check("find_log prefers decisions.tsv", d.find_log(os.path.join(ws, "x", "y")) == os.path.join(ws, "x", "y", "decisions.tsv"))

# append_row / read_rows
log = os.path.join(tmp(), "sub", "decisions.tsv")
d.append_row(log, "u1", "done\tit\nnow", "abc123 test ok", "u2")
d.append_row(log, "u2", "done", "ev", "")
rows = d.read_rows(log)
check("header written once", open(log).read().count(d.HEADER) == 1)
check("two rows", len(rows) == 2, str(rows))
check("fields cleaned", rows[0]["decision"] == "done it now", str(rows[0]))
check("columns", rows[0]["unit"] == "u1" and rows[0]["evidence"] == "abc123 test ok" and rows[0]["next"] == "u2")
check("time parses", d.parse_time(rows[0]["time"]) is not None)
check("bad time", d.parse_time("yesterday") is None)

# an existing log without a trailing newline keeps its rows apart
nolf = os.path.join(tmp(), "decisions.tsv")
write(nolf, d.HEADER + "\n2026-01-01T00:00:00Z\tsetup\tok\te\tn")
d.append_row(nolf, "u", "r", "e", "n")
check("no trailing newline", [r["unit"] for r in d.read_rows(nolf)] == ["setup", "u"])

# CLI
cli = tmp()
write(os.path.join(cli, "decisions.tsv"), d.HEADER + "\n")
out = subprocess.run([DECIDE, "unit1", "done", "sha ok", "unit2"], cwd=cli, capture_output=True, text=True)
check("decide exit 0", out.returncode == 0, out.stderr)
check("decide wrote", [r["unit"] for r in d.read_rows(os.path.join(cli, "decisions.tsv"))] == ["unit1"])
explicit = os.path.join(tmp(), "other.tsv")
out = subprocess.run([DECIDE, "u", "d", "e", "n", "--log", explicit], cwd=cli, capture_output=True, text=True)
check("decide --log creates", out.returncode == 0 and len(d.read_rows(explicit)) == 1, out.stderr)
bare = os.path.join(tmp(), "ws2")
os.makedirs(os.path.join(bare, ".pstack-rails"))
out = subprocess.run([DECIDE, "u", "d", "e", "n"], cwd=bare, capture_output=True, text=True)
check("decide without log exits 2 and says where", out.returncode == 2 and "decisions.tsv" in out.stderr, out.stderr)
out = subprocess.run([DECIDE, "only", "three", "args"], cwd=cli, capture_output=True, text=True)
check("decide usage", out.returncode == 2 and "usage" in out.stderr)

print(f"{total - failed}/{total} pass")
sys.exit(1 if failed else 0)
