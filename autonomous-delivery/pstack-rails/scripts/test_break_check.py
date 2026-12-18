#!/usr/bin/env python3
"""Tests for scripts/break-check: drives the real script on a throwaway module and test
command. The file must come back byte-identical in every outcome. Add a case with every
change to the script.

Run: python3 scripts/test_break_check.py
"""
import os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "break-check")
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "hooks"))
from _decisions import HEADER, read_rows

SOURCE = b"def add(a, b):\r\n    return a + b  # caf\xc3\xa9\r\n"
GOOD_TEST = ["python3", "-c", "import calc; assert calc.add(1, 2) == 3, 'add is broken'"]
HOLLOW_TEST = ["python3", "-c", "import calc"]

failed = 0
total = 0


def check(name, ok, detail=""):
    global failed, total
    total += 1
    if not ok:
        failed += 1
        print(f"FAIL: {name} {detail}")


def world():
    folder = os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-break-"))
    with open(os.path.join(folder, "calc.py"), "wb") as handle:
        handle.write(SOURCE)
    log = os.path.join(folder, "decisions.tsv")
    with open(log, "w") as handle:
        handle.write(HEADER + "\n")
    return folder, log


def source(folder):
    with open(os.path.join(folder, "calc.py"), "rb") as handle:
        return handle.read()


def breakit(folder, log, label, test, find="a + b", replace="a - b", extra=(), timeout=60):
    args = [sys.executable, SCRIPT, "--unit", label, "--file", "calc.py", "--find", find, "--replace", replace,
            "--log", log, *extra, "--", *test]
    return subprocess.run(args, cwd=folder, capture_output=True, text=True, timeout=timeout)


# Caught: the test fails with the behaviour broken.
folder, log = world()
done = breakit(folder, log, "add", GOOD_TEST)
check("caught exits 0", done.returncode == 0, f"{done.returncode} {done.stdout} {done.stderr}")
check("caught says so and shows the output", done.stdout.startswith("caught: ") and "add is broken" in done.stdout, done.stdout)
check("caught restores the file byte for byte", source(folder) == SOURCE)
rows = read_rows(log)
check("caught logs a row", rows and rows[-1]["unit"] == "break-check:add" and rows[-1]["decision"] == "caught", str(rows))

# Hollow: the test still passes with the behaviour broken.
folder, log = world()
done = breakit(folder, log, "add", HOLLOW_TEST)
check("hollow exits 1", done.returncode == 1, f"{done.returncode} {done.stdout} {done.stderr}")
check("hollow says rewrite or drop", done.stdout.startswith("hollow: ") and "rewrite or drop this test" in done.stdout, done.stdout)
check("hollow restores the file byte for byte", source(folder) == SOURCE)
check("hollow logs a row", read_rows(log)[-1]["decision"] == "hollow", str(read_rows(log)))

# The test command sees the broken file.
folder, log = world()
seen = os.path.join(folder, "seen.txt")
breakit(folder, log, "add", ["python3", "-c", f"open({seen!r}, 'wb').write(open('calc.py', 'rb').read())"])
with open(seen, "rb") as handle:
    check("the command ran against the broken file", handle.read() == SOURCE.replace(b"a + b", b"a - b"))

# Output is cut to the last 15 lines.
folder, log = world()
noisy = ["python3", "-c", "print('\\n'.join(f'line {i}' for i in range(100))); raise SystemExit(1)"]
done = breakit(folder, log, "noise", noisy)
lines = done.stdout.splitlines()
check("only the last 15 lines are shown", len(lines) == 16 and lines[-1] == "line 99" and lines[1] == "line 85", str(lines[:3]))

# Restored when the test command kills the break-check itself (SIGTERM), and the broken file was in place.
folder, log = world()
killer = ["sh", "-c", "grep -q 'a - b' calc.py && kill -TERM $PPID; sleep 5"]
started = time.time()
done = breakit(folder, log, "term", killer)
check("SIGTERM: file restored", source(folder) == SOURCE, repr(source(folder)))
check("SIGTERM: the run ended and the child was killed", done.returncode != 0 and time.time() - started < 4.5, f"{done.returncode} {time.time() - started}")
check("SIGTERM: nothing logged", not read_rows(log))

# Restored on a timeout, and the child is killed.
folder, log = world()
started = time.time()
done = breakit(folder, log, "slow", ["sh", "-c", "grep -q 'a - b' calc.py && sleep 30"], extra=("--timeout", "1"))
check("timeout exits 2", done.returncode == 2 and "did not finish" in done.stderr, f"{done.returncode} {done.stderr}")
check("timeout restores the file", source(folder) == SOURCE)
check("timeout kills the command", time.time() - started < 10, str(time.time() - started))
check("timeout logs nothing", not read_rows(log))

# The fourth try for a label is refused; other labels are not.
folder, log = world()
for _ in range(3):
    breakit(folder, log, "add", GOOD_TEST)
done = breakit(folder, log, "add", GOOD_TEST)
check("4th try refused with exit 3", done.returncode == 3 and "refused" in done.stderr, f"{done.returncode} {done.stderr}")
check("4th try leaves the file alone and logs nothing", source(folder) == SOURCE and len(read_rows(log)) == 3)
done = breakit(folder, log, "other", GOOD_TEST)
check("another label still runs", done.returncode == 0, f"{done.returncode} {done.stderr}")

# --find must match exactly once, and then the file is untouched.
folder, log = world()
done = breakit(folder, log, "amb", GOOD_TEST, find="a")
check("ambiguous find exits 2", done.returncode == 2 and "exactly once" in done.stderr, f"{done.returncode} {done.stderr}")
check("ambiguous find leaves the file alone", source(folder) == SOURCE)
done = breakit(folder, log, "amb", GOOD_TEST, find="not in the file")
check("missing find exits 2", done.returncode == 2 and "0 times" in done.stderr, f"{done.returncode} {done.stderr}")
check("missing find leaves the file alone and logs nothing", source(folder) == SOURCE and not read_rows(log))

# Usage and log errors.
folder, log = world()
done = subprocess.run([sys.executable, SCRIPT, "--unit", "x", "--file", "calc.py"], cwd=folder, capture_output=True, text=True)
check("usage error exits 2", done.returncode == 2 and "usage" in done.stderr)
bare = os.path.realpath(tempfile.mkdtemp(prefix="pstack-rails-break-nolog-"))
os.makedirs(os.path.join(bare, ".pstack-rails"))
with open(os.path.join(bare, "calc.py"), "wb") as handle:
    handle.write(SOURCE)
done = subprocess.run([sys.executable, SCRIPT, "--unit", "x", "--file", "calc.py", "--find", "a + b", "--replace", "a - b", "--",
                       *GOOD_TEST], cwd=bare, capture_output=True, text=True)
check("no log exits 2 and the file is untouched", done.returncode == 2 and source(bare) == SOURCE, f"{done.returncode} {done.stderr}")

print(f"{total - failed}/{total} pass")
sys.exit(1 if failed else 0)
