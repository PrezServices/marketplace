#!/usr/bin/env python3
"""Tests for scripts/graph: drives the real script as a subprocess. One row per output, flag and problem line
of the script's tables plus the cases that sit on each threshold, then properties over seeded random graphs.
Add a row with every change to the script.

Run: python3 scripts/test_graph.py
"""
import json, os, random, re, subprocess, sys
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
GRAPH = os.path.join(HERE, "graph")

Result = namedtuple("Result", "code out err")


def run_graph(stdin, args=()):
    if not isinstance(stdin, (str, bytes)):
        stdin = json.dumps(stdin)
    done = subprocess.run([GRAPH, *args], input=stdin.encode() if isinstance(stdin, str) else stdin,
                          capture_output=True, timeout=30)
    return Result(done.returncode, done.stdout.decode(), done.stderr.decode())


def ticket(key, kind, *blockers):
    """A blocker is a key, which gets an artifact, or a dict that is the blockedBy entry as it is."""
    return {"key": key, "kind": kind,
            "blockedBy": [b if isinstance(b, dict) else {"key": b, "artifact": "a"} for b in blockers]}


def feature(key, *blockers):
    return ticket(key, "feature", *blockers)


def plan(*tickets):
    return {"tickets": list(tickets)}


def lines(*texts):
    return "".join(text + "\n" for text in texts)


Row = namedtuple("Row", "name stdin exit out err flags args", defaults=(None, None, None, (), ()))
# exit: the code; when None it is 1 if the stdout (out, else flags) has flag lines, else 0. out: the whole stdout
# as lines, or None to check only the flags section named by `flags` (empty: "flags: none"). stdout is always
# empty on exit 2.


def chain_of(count):
    keys = ["A"] + [f"A{i}" for i in range(1, count)]
    return [feature(key, *([keys[i - 1]] if i else [])) for i, key in enumerate(keys)]


def fan(parent_kind, children, parent="A"):
    return plan(ticket(parent, parent_kind), *[feature(f"B{i}", parent) for i in range(children)])


def invalid_json(name, stdin):
    return Row(name, stdin, exit=2, err=["invalid JSON"])


def drawn(name, stdin, *source):
    return Row(name, stdin, exit=0, out=list(source), args=("--mermaid",))


CASES = [
    # Output.
    Row("the clean six-ticket plan prints waves, summary and critical path",
        plan({**ticket("A", "scaffold"), "title": "Repo and gates"},
             {"key": "S", "kind": "setup"},
             {**feature("B", {"key": "A", "artifact": "deploy path"}), "title": "Sync"},
             feature("C", "A", "S"), feature("D", "A"),
             ticket("E", "integration", "B", "C", "D")),
        out=["Wave 1: A [scaffold], S [setup]", "Wave 2: B, C, D", "Wave 3: E [integration]",
             "tickets: 6   depth: 3   width: 3", "critical path: A > B > E", "flags: none"]),
    Row("an empty ticket list", plan(),
        out=["tickets: 0   depth: 0   width: 0", "critical path: none", "flags: none"]),
    Row("a missing blockedBy is empty", {"tickets": [{"key": "A", "kind": "feature"}]},
        out=["Wave 1: A", "tickets: 1   depth: 1   width: 1", "critical path: A", "flags: none"]),
    Row("every kind but feature is printed in brackets",
        plan(*[ticket(key, kind) for key, kind in zip(
            "ABCDEFGH", ["setup", "scaffold", "contracts", "core", "spike", "feature", "integration", "docs"])]),
        out=["Wave 1: A [setup], B [scaffold], C [contracts], D [core], E [spike], F, G [integration], H [docs]",
             "tickets: 8   depth: 1   width: 8", "critical path: A", "flags: none"]),
    Row("a ticket is one wave above its latest blocker, not its first",
        plan(feature("A"), feature("B", "A"), feature("C", "B"), feature("D", "A", "C"), feature("E", "A")),
        out=["Wave 1: A", "Wave 2: B, E", "Wave 3: C", "Wave 4: D", "tickets: 5   depth: 4   width: 2",
             "critical path: A > B > C > D", "flags:", "  chain: depth 4 of 5 tickets"]),
    Row("keys sort naturally, PRE-9 before PRE-10, whatever order they arrive in",
        plan(*[feature(key) for key in ["PRE-10", "PRE-9", "PRE-100", "PRE-2"]]),
        out=["Wave 1: PRE-2, PRE-9, PRE-10, PRE-100", "tickets: 4   depth: 1   width: 4",
             "critical path: PRE-2", "flags: none"]),
    Row("the critical path starts at the earliest key that begins a longest chain, then takes the earliest key",
        plan(feature("A"), feature("B", "A"), feature("C"), feature("X", "C"), feature("D", "C"), feature("E", "D"),
             feature("F"), feature("G", "F"), feature("H", "G")),
        out=["Wave 1: A, C, F", "Wave 2: B, D, G, X", "Wave 3: E, H", "tickets: 9   depth: 3   width: 4",
             "critical path: C > D > E", "flags: none"]),
    Row("a tie in the middle of the critical path goes to the natural key order",
        plan(feature("A"), feature("PRE-10", "A"), feature("PRE-9", "A"), feature("Z", "PRE-10", "PRE-9")),
        out=["Wave 1: A", "Wave 2: PRE-9, PRE-10", "Wave 3: Z", "tickets: 4   depth: 3   width: 2",
             "critical path: A > PRE-9 > Z", "flags:", "  chain: depth 3 of 4 tickets"]),
    # Flag: chain.
    Row("chain: four tickets in a line also flags narrow",
        plan(*chain_of(4)),
        out=["Wave 1: A", "Wave 2: A1", "Wave 3: A2", "Wave 4: A3", "tickets: 4   depth: 4   width: 1",
             "critical path: A > A1 > A2 > A3", "flags:", "  chain: depth 4 of 4 tickets", "  narrow: width 1"]),
    Row("chain: a depth of 3 over 5 tickets is more than half",
        plan(feature("A"), feature("B", "A"), feature("C", "A"), feature("D", "B"), feature("E", "C")),
        flags=["chain: depth 3 of 5 tickets"]),
    Row("chain: not flagged for 3 tickets in a line", plan(*chain_of(3))),
    Row("chain: not flagged when the depth is exactly half of the tickets",
        plan(feature("A"), feature("B"), feature("C", "A"), feature("D", "B"))),
    Row("chain: not flagged for a depth of 2 over 5 tickets",
        plan(feature("A"), feature("B"), feature("C"), feature("D", "A"), feature("E", "B"))),
    # Flag: narrow.
    Row("narrow: not flagged at 4 tickets when the width is 2",
        plan(feature("A"), feature("B"), feature("C", "A"), feature("D", "B"))),
    # Flag: fan-out.
    Row("fan-out: a feature blocking 4 tickets", fan("feature", 4), flags=["fan-out: A blocks 4 tickets"]),
    Row("fan-out: an integration blocking 4 tickets", fan("integration", 4), flags=["fan-out: A blocks 4 tickets"]),
    Row("fan-out: not flagged for a feature blocking exactly 3 tickets", fan("feature", 3)),
    *[Row(f"fan-out: not flagged for a {kind} blocking 5 tickets", fan(kind, 5))
      for kind in ["setup", "scaffold", "contracts", "core", "spike"]],
    Row("fan-out: a blocker listed twice by one ticket counts that ticket once",
        plan(feature("A"), feature("B", "A", "A"), feature("C", "A"), feature("D", "A"))),
    Row("fan-out: flags come in natural key order",
        plan(feature("PRE-10"), feature("PRE-9"), *[feature(f"X{i}", "PRE-10", "PRE-9") for i in range(4)]),
        flags=["fan-out: PRE-9 blocks 4 tickets", "fan-out: PRE-10 blocks 4 tickets"]),
    # Flag: docs blocks.
    Row("docs blocks: a docs ticket blocking one ticket", plan(ticket("D", "docs"), feature("F", "D")),
        flags=["docs blocks: D blocks F"]),
    Row("docs blocks: one line per blocked ticket, in natural key order",
        plan(ticket("D", "docs"), feature("PRE-10", "D"), feature("PRE-9", "D")),
        flags=["docs blocks: D blocks PRE-9", "docs blocks: D blocks PRE-10"]),
    Row("docs blocks: not flagged for a docs ticket that blocks nothing", plan(feature("A"), ticket("D", "docs", "A"))),
    # Flag: no artifact.
    Row("no artifact: an entry with no artifact", plan(feature("A"), feature("B", {"key": "A"})),
        flags=["no artifact: B waits on A"]),
    Row("no artifact: an empty artifact", plan(feature("A"), feature("B", {"key": "A", "artifact": ""})),
        flags=["no artifact: B waits on A"]),
    Row("no artifact: a whitespace-only artifact",
        plan(feature("A"), feature("B", {"key": "A", "artifact": " \t "})), flags=["no artifact: B waits on A"]),
    Row("no artifact: a null artifact", plan(feature("A"), feature("B", {"key": "A", "artifact": None})),
        flags=["no artifact: B waits on A"]),
    Row("no artifact: one line per entry, ordered by ticket then blocker",
        plan(feature("A"), feature("B", {"key": "A"}), feature("C", {"key": "B"}, {"key": "A", "artifact": ""})),
        flags=["no artifact: B waits on A", "no artifact: C waits on A", "no artifact: C waits on B"]),
    Row("no artifact: the same blocker listed twice, once without, is one line",
        plan(feature("A"), feature("B", "A", {"key": "A"})), flags=["no artifact: B waits on A"]),
    # Flag: late setup.
    Row("late setup: a setup blocked by a feature", plan(feature("A"), ticket("S", "setup", "A")),
        flags=["late setup: S in wave 2"]),
    Row("late setup: a setup blocked by a scaffold", plan(ticket("A", "scaffold"), ticket("S", "setup", "A")),
        flags=["late setup: S in wave 2"]),
    Row("late setup: a setup blocked by a setup and a feature is still late",
        plan(ticket("S1", "setup"), feature("A"), ticket("S2", "setup", "S1", "A")),
        flags=["late setup: S2 in wave 2"]),
    Row("late setup: names the wave the setup sits in",
        plan(feature("A"), feature("B", "A"), ticket("S", "setup", "B")), flags=["late setup: S in wave 3"]),
    Row("late setup: not flagged for a setup blocked by a setup",
        plan(ticket("S1", "setup"), ticket("S2", "setup", "S1"))),
    # Flags together.
    Row("flags are listed in the table's order",
        plan(feature("A"), ticket("B", "docs", "A"), ticket("C", "setup", "B", "A"), feature("D", "C", "A"),
             feature("E", {"key": "D", "artifact": ""}, "A")),
        flags=["chain: depth 5 of 5 tickets", "narrow: width 1", "fan-out: A blocks 4 tickets",
               "docs blocks: B blocks C", "no artifact: E waits on D", "late setup: C in wave 3"]),
    # Exit 2: a plan that cannot be drawn.
    Row("cycle: two tickets", plan(feature("A", "B"), feature("B", "A")), exit=2, err=["cycle: A > B > A"]),
    Row("cycle: blockers come first, as on the critical path",
        plan(feature("A", "C"), feature("B", "A"), feature("C", "B")), exit=2, err=["cycle: A > B > C > A"]),
    Row("cycle: starts from its smallest key whatever order the tickets arrive in",
        plan(feature("Z", "Y"), feature("Y", "X"), feature("X", "Z")), exit=2, err=["cycle: X > Y > Z > X"]),
    Row("cycle: starts from its smallest key in natural order",
        plan(feature("PRE-10", "PRE-9"), feature("PRE-9", "PRE-10")), exit=2, err=["cycle: PRE-9 > PRE-10 > PRE-9"]),
    Row("cycle: a ticket that blocks itself", plan(feature("A", "A")), exit=2, err=["cycle: A > A"]),
    Row("cycle: tickets around the cycle are not on it",
        plan(feature("A"), feature("B", "A", "C"), feature("C", "B"), feature("D", "C")), exit=2,
        err=["cycle: B > C > B"]),
    Row("cycle: two cycles print one line, from the smaller key",
        plan(feature("D", "C"), feature("C", "D"), feature("B", "A"), feature("A", "B")), exit=2,
        err=["cycle: A > B > A"]),
    Row("unknown key: a blocker that is not a ticket", plan(feature("A", "Q")), exit=2, err=["unknown key: Q"]),
    Row("unknown key: named once however many tickets wait on it", plan(feature("B", "Q"), feature("C", "Q")), exit=2,
        err=["unknown key: Q"]),
    Row("duplicate key", plan(feature("A"), feature("A")), exit=2, err=["duplicate key: A"]),
    Row("duplicate key: named once for three copies", plan(feature("A"), feature("A"), feature("A")), exit=2,
        err=["duplicate key: A"]),
    Row("unknown kind", plan(ticket("A", "epic")), exit=2, err=["unknown kind: epic"]),
    Row("unknown kind: a missing kind", plan({"key": "A"}), exit=2, err=["unknown kind: null"]),
    Row("unknown kind: a kind that is not text", plan({"key": "A", "kind": 5}), exit=2, err=["unknown kind: 5"]),
    Row("duplicates, then kinds, then unknown keys, one line each",
        plan(feature("A", "Q"), feature("A"), ticket("B", "epic")), exit=2,
        err=["duplicate key: A", "unknown kind: epic", "unknown key: Q"]),
    Row("unknown keys are reported instead of a cycle",
        plan(feature("A", "B"), feature("B", "A"), feature("C", "Q")), exit=2, err=["unknown key: Q"]),
    invalid_json("invalid JSON: empty input", ""),
    invalid_json("invalid JSON: not JSON", "not json"),
    invalid_json("invalid JSON: cut off", '{"tickets": ['),
    invalid_json("invalid JSON: bytes that are not text", b"\xff\xfe\x00"),
    invalid_json("invalid JSON: not an object", "[]"),
    invalid_json("invalid JSON: null", "null"),
    invalid_json("invalid JSON: no tickets", "{}"),
    invalid_json("invalid JSON: tickets is not a list", '{"tickets": {}}'),
    invalid_json("invalid JSON: tickets is null", '{"tickets": null}'),
    invalid_json("invalid JSON: a ticket that is not an object", '{"tickets": ["A"]}'),
    invalid_json("invalid JSON: a ticket without a key", '{"tickets": [{"kind": "feature"}]}'),
    invalid_json("invalid JSON: a key that is not a string", '{"tickets": [{"key": 1, "kind": "feature"}]}'),
    invalid_json("invalid JSON: blockedBy is not a list",
                 '{"tickets": [{"key": "A", "kind": "feature", "blockedBy": "B"}]}'),
    invalid_json("invalid JSON: a blocker that is not an object",
                 '{"tickets": [{"key": "A", "kind": "feature", "blockedBy": ["B"]}]}'),
    invalid_json("invalid JSON: a blocker without a key",
                 '{"tickets": [{"key": "A", "kind": "feature", "blockedBy": [{"artifact": "x"}]}]}'),
    invalid_json("invalid JSON: a blocker key that is not a string",
                 '{"tickets": [{"key": "A", "kind": "feature", "blockedBy": [{"key": 2}]}]}'),
    invalid_json("invalid JSON: the shape is checked before the problems in the tickets",
                 '{"tickets": [{"key": "A", "kind": "epic"}, {"key": "A", "kind": "feature"}, {"kind": "feature"}]}'),
    # --mermaid. The first row is the fixture: the whole source of one plan.
    drawn("waves as subgraphs in natural key order, then an arrow per blocker with its artifact",
          plan({**ticket("PRE-1", "scaffold"), "title": "Repo and gates"},
               {"key": "PRE-2", "kind": "setup", "title": "  "},
               {**feature("PRE-10", {"key": "PRE-1", "artifact": "deploy path"}), "title": "Sync"},
               {**feature("PRE-9", {"key": "PRE-1", "artifact": "the port"}, {"key": "PRE-1", "artifact": "its fake"},
                          {"key": "PRE-2", "artifact": ""}), "title": 7},
               ticket("PRE-11", "integration", "PRE-10", {"key": "PRE-9"})),
          'flowchart LR',
          '  subgraph w1["Wave 1"]',
          '    n1["PRE-1 Repo and gates [scaffold]"]',
          '    n2["PRE-2 [setup]"]',
          '  end',
          '  subgraph w2["Wave 2"]',
          '    n3["PRE-9"]',
          '    n4["PRE-10 Sync"]',
          '  end',
          '  subgraph w3["Wave 3"]',
          '    n5["PRE-11 [integration]"]',
          '  end',
          '  n1 -- "the port, its fake" --> n3',
          '  n1 -- "deploy path" --> n4',
          '  n2 --> n3',
          '  n3 --> n5',
          '  n4 -- "a" --> n5'),
    drawn("what breaks a quoted label is escaped, and whitespace runs become one space",
          plan({**feature('A"#1'), "title": "a <b>\n\tc #quot;"},
               feature("B", {"key": 'A"#1', "artifact": '`db` "x" > y\r\nz #1'})),
          'flowchart LR',
          '  subgraph w1["Wave 1"]',
          '    n1["A#quot;#35;1 a #lt;b#gt; c #35;quot;"]',
          '  end',
          '  subgraph w2["Wave 2"]',
          '    n2["B"]',
          '  end',
          '  n1 -- "#96;db#96; #quot;x#quot; #gt; y z #35;1" --> n2'),
    drawn("a key named end is only a label", plan(feature("end"), feature("subgraph", "end")),
          'flowchart LR', '  subgraph w1["Wave 1"]', '    n1["end"]', '  end', '  subgraph w2["Wave 2"]',
          '    n2["subgraph"]', '  end', '  n1 -- "a" --> n2'),
    drawn("a blocker with no artifact is a plain arrow and no flag",
          plan(feature("A"), feature("B", {"key": "A", "artifact": None})),
          'flowchart LR', '  subgraph w1["Wave 1"]', '    n1["A"]', '  end', '  subgraph w2["Wave 2"]',
          '    n2["B"]', '  end', '  n1 --> n2'),
    drawn("an empty plan is one node, not a bare header", plan(), 'flowchart LR', '  n0["No open tickets"]'),
    Row("mermaid: an unreadable plan", "not json", exit=2, err=["invalid JSON"], args=("--mermaid",)),
    Row("mermaid: a cycle", plan(feature("A", "B"), feature("B", "A")), exit=2, err=["cycle: A > B > A"],
        args=("--mermaid",)),
    Row("an unknown argument", plan(), exit=2, err=["graph: bad arguments: --waves (takes none, or --mermaid)"],
        args=("--waves",)),
    Row("a second argument", plan(), exit=2,
        err=["graph: bad arguments: --mermaid x (takes none, or --mermaid)"], args=("--mermaid", "x")),
]


def check(row):
    result = run_graph(row.stdin, row.args)
    flagged = row.out[-1] != "flags: none" if row.out is not None else bool(row.flags)
    wanted_exit = row.exit if row.exit is not None else int(flagged)
    problems = []
    if result.code != wanted_exit:
        problems.append(f"exit {result.code}, want {wanted_exit}")
    if row.out is not None:
        wanted_out = lines(*row.out)
    elif wanted_exit == 2:
        wanted_out = ""
    else:
        tail = ["flags:", *[f"  {flag}" for flag in row.flags]] if row.flags else ["flags: none"]
        if result.out.splitlines()[-len(tail):] != tail or not result.out.endswith("\n"):
            problems.append(f"flags {result.out.splitlines()[-len(tail):]}, want {tail}")
        wanted_out = result.out
    if result.out != wanted_out:
        problems.append(f"stdout {result.out!r}, want {wanted_out!r}")
    if result.err != lines(*(row.err or [])):
        problems.append(f"stderr {result.err!r}, want {lines(*(row.err or []))!r}")
    return problems


# Random graphs. Keys are PRE-n, T-n and ZED-n, so a test can order them without the script's rule. The tickets
# are generated in dependency order (a ticket is blocked only by earlier ones, so there is no cycle) under keys in
# no particular order, then handed to the script in another random order.
PREFIXES = ["PRE", "T", "ZED"]
KIND_POOL = ["setup", "scaffold", "contracts", "core", "spike", "integration", "docs"] + ["feature"] * 5
ARTIFACTS = ["a"] * 5 + ["", "  ", None]
GRAPHS, CYCLIC_GRAPHS = 300, 100


def order(key):
    prefix, number = key.split("-")
    return prefix, int(number)


def random_blocker(rng, key):
    artifact = rng.choice(ARTIFACTS)
    return {"key": key} if artifact is None else {"key": key, "artifact": artifact}


def random_tickets(rng):
    count = rng.randint(0, 25)
    keys = [f"{rng.choice(PREFIXES)}-{number}" for number in rng.sample(range(1, 100), count)]
    density, in_a_line = rng.choice([0.0, 0.05, 0.15, 0.3, 0.6]), rng.random() < 0.15
    tickets = [{"key": key, "kind": rng.choice(KIND_POOL),
                "blockedBy": [random_blocker(rng, keys[j]) for j in range(i)
                              if rng.random() < density or (in_a_line and j == i - 1)]}
               for i, key in enumerate(keys)]
    rng.shuffle(tickets)
    return tickets


def with_a_cycle(rng, tickets):
    """Adds one back edge: a ticket becomes blocked by a ticket that already depends on it."""
    by_key = {t["key"]: t for t in tickets}
    if rng.random() < 0.1:
        victim = rng.choice(tickets)
        victim["blockedBy"].append({"key": victim["key"], "artifact": "a"})
        return tickets
    waiting = rng.choice([t for t in tickets if t["blockedBy"]])
    below = waiting
    for _ in range(rng.randint(1, 4)):
        if not below["blockedBy"]:
            break
        below = by_key[rng.choice(below["blockedBy"])["key"]]
    below["blockedBy"].append({"key": waiting["key"], "artifact": "a"})
    return tickets


Output = namedtuple("Output", "waves tickets depth width path flags")


def parse(out):
    """The script's stdout as an Output, or None when it does not have the documented shape. Each wave is a
    list of (key, label), the label None when the key has none."""
    rows = out.splitlines()
    found = []
    while rows and rows[0].startswith("Wave "):
        head, _, rest = rows.pop(0).partition(": ")
        if head != f"Wave {len(found) + 1}":
            return None
        found.append([])
        for item in rest.split(", "):
            match = re.fullmatch(r"(\S+)(?: \[(\w+)\])?", item)
            if not match:
                return None
            found[-1].append(match.groups())
    summary = re.fullmatch(r"tickets: (\d+)   depth: (\d+)   width: (\d+)", rows.pop(0) if rows else "")
    if not summary or len(rows) < 2 or not rows[0].startswith("critical path: "):
        return None
    path = rows.pop(0)[len("critical path: "):]
    path = [] if path == "none" else path.split(" > ")
    if rows == ["flags: none"]:
        flags = []
    elif len(rows) > 1 and rows[0] == "flags:" and all(flag.startswith("  ") for flag in rows[1:]):
        flags = [flag.strip() for flag in rows[1:]]
    else:
        return None
    return Output(found, *map(int, summary.groups()), path, flags)


def wave_of(output):
    return {key: number for number, wave in enumerate(output.waves, 1) for key, _ in wave}


def blockers_of(tickets):
    return {t["key"]: [entry["key"] for entry in t["blockedBy"]] for t in tickets}


def blocks_of(tickets):
    blockers = blockers_of(tickets)
    return {key: sorted((t for t in blockers if key in blockers[t]), key=order) for key in blockers}


def earliest_longest_chain(tickets, output):
    """Every chain of blockers that climbs one wave per step and reaches the last wave, the earliest by key."""
    blocks, wave, found = blocks_of(tickets), wave_of(output), []

    def climb(chain):
        if len(chain) == output.depth:
            found.append(chain)
        for blocked in blocks[chain[-1]]:
            if wave[blocked] == wave[chain[-1]] + 1 and len(chain) < output.depth:
                climb(chain + [blocked])

    for key in blocks:
        if wave[key] == 1:
            climb([key])
    return min(found, key=lambda chain: [order(key) for key in chain], default=[])


def expected_flags(tickets, output):
    kind = {t["key"]: t["kind"] for t in tickets}
    blockers, blocks, wave = blockers_of(tickets), blocks_of(tickets), wave_of(output)
    entries = {t["key"]: t["blockedBy"] for t in tickets}
    keys, count = sorted(kind, key=order), len(tickets)
    found = []
    if count >= 4 and 2 * output.depth > count:
        found.append(f"chain: depth {output.depth} of {count} tickets")
    if count >= 4 and output.width == 1:
        found.append("narrow: width 1")
    found += [f"fan-out: {k} blocks {len(blocks[k])} tickets" for k in keys
              if kind[k] in ("feature", "integration") and len(blocks[k]) > 3]
    found += [f"docs blocks: {k} blocks {b}" for k in keys if kind[k] == "docs" for b in blocks[k]]
    found += [f"no artifact: {k} waits on {e['key']}"
              for k in keys for e in sorted(entries[k], key=lambda e: order(e["key"]))
              if not (e.get("artifact") or "").strip()]
    found += [f"late setup: {k} in wave {wave[k]}" for k in keys
              if kind[k] == "setup" and any(kind[b] != "setup" for b in blockers[k])]
    return found


def exits_one_or_zero(tickets, result, output):
    return None if result.code in (0, 1) and result.err == "" else f"exit {result.code}, stderr {result.err!r}"


def exits_one_exactly_with_flags(tickets, result, output):
    return None if result.code == (1 if output.flags else 0) else f"exit {result.code} with flags {output.flags}"


def every_ticket_in_one_wave(tickets, result, output):
    shown, given = sorted(key for wave in output.waves for key, _ in wave), sorted(t["key"] for t in tickets)
    return None if shown == given else f"waves hold {shown}, plan has {given}"


def waves_rise_above_blockers(tickets, result, output):
    wave = wave_of(output)
    for key, blockers in blockers_of(tickets).items():
        for blocker in blockers:
            if wave[key] <= wave[blocker]:
                return f"{key} in wave {wave[key]} is not above its blocker {blocker} in wave {wave[blocker]}"
    return None


def waves_are_one_above_the_latest_blocker(tickets, result, output):
    wave = wave_of(output)
    for key, blockers in blockers_of(tickets).items():
        wanted = 1 + max((wave[blocker] for blocker in blockers), default=0)
        if wave[key] != wanted:
            return f"{key} is in wave {wave[key]}, want {wanted}"
    return None


def waves_are_in_natural_key_order(tickets, result, output):
    for number, wave in enumerate(output.waves, 1):
        keys = [key for key, _ in wave]
        if keys != sorted(keys, key=order):
            return f"wave {number} is {keys}"
    return None


def kinds_are_shown_but_feature(tickets, result, output):
    kind = {t["key"]: t["kind"] for t in tickets}
    for wave in output.waves:
        for key, label in wave:
            if label != (None if kind[key] == "feature" else kind[key]):
                return f"{key} is a {kind[key]} but printed with {label}"
    return None


def depth_is_the_critical_path_length(tickets, result, output):
    if output.depth == len(output.waves) == len(output.path):
        return None
    return f"depth {output.depth}, {len(output.waves)} waves, {len(output.path)} on the critical path"


def critical_path_steps_are_blocker_edges(tickets, result, output):
    blockers = blockers_of(tickets)
    for blocker, blocked in zip(output.path, output.path[1:]):
        if blocker not in blockers.get(blocked, []):
            return f"{blocker} does not block {blocked}"
    return None


def critical_path_is_the_earliest_longest_chain(tickets, result, output):
    want = earliest_longest_chain(tickets, output)
    return None if output.path == want else f"critical path {output.path}, want {want}"


def width_is_the_largest_wave(tickets, result, output):
    widest = max((len(wave) for wave in output.waves), default=0)
    if output.width != widest or output.tickets != len(tickets):
        return f"width {output.width} and tickets {output.tickets}, want {widest} and {len(tickets)}"
    return None


def flags_match_a_recount(tickets, result, output):
    want = expected_flags(tickets, output)
    return None if output.flags == want else f"flags {output.flags}, want {want}"


PROPERTIES = [
    ("every ticket is in exactly one wave", every_ticket_in_one_wave),
    ("each ticket's wave is above each blocker's wave", waves_rise_above_blockers),
    ("a wave is 1 with no blockers, else one above the latest blocker", waves_are_one_above_the_latest_blocker),
    ("tickets in a wave are in natural key order", waves_are_in_natural_key_order),
    ("a kind is printed in brackets for every kind but feature", kinds_are_shown_but_feature),
    ("depth is the number of waves and the number of tickets on the critical path", depth_is_the_critical_path_length),
    ("each step of the critical path is a real blocker edge", critical_path_steps_are_blocker_edges),
    ("the critical path is the earliest longest chain", critical_path_is_the_earliest_longest_chain),
    ("width is the largest wave and tickets is the count", width_is_the_largest_wave),
    ("the exit is 1 exactly when flag lines are present", exits_one_exactly_with_flags),
    ("the flag lines match a recount from the plan", flags_match_a_recount),
    ("stderr is empty and the exit is 0 or 1", exits_one_or_zero),
]


def check_acyclic_graphs():
    rng = random.Random(210)
    problems = {name: [] for name, _ in PROPERTIES}
    problems["the output has the documented shape"] = []
    seen_flags, seen_exits = set(), set()
    for index in range(GRAPHS):
        tickets = random_tickets(rng)
        result = run_graph(plan(*tickets))
        output = parse(result.out)
        if output is None:
            problems["the output has the documented shape"].append(f"graph {index}: {result.out!r}")
            continue
        seen_exits.add(result.code)
        seen_flags.update(flag.split(":")[0] for flag in output.flags)
        for name, prop in PROPERTIES:
            found = prop(tickets, result, output)
            if found:
                problems[name].append(f"graph {index}: {found}")
                if prop is every_ticket_in_one_wave:
                    break  # the other properties look each ticket up by its wave
    wanted = {"chain", "narrow", "fan-out", "docs blocks", "no artifact", "late setup"}
    covered = wanted <= seen_flags and seen_exits == {0, 1}
    problems["the random graphs reach every flag and both exit codes"] = (
        [] if covered else [f"flags {sorted(seen_flags)}, exits {sorted(seen_exits)}"])
    return problems


def check_cyclic_graphs():
    rng = random.Random(211)
    name = "a plan with a back edge exits 2 with one line naming a real cycle"
    problems = {name: []}
    for index in range(CYCLIC_GRAPHS):
        tickets = random_tickets(rng)
        while not any(t["blockedBy"] for t in tickets):
            tickets = random_tickets(rng)
        tickets = with_a_cycle(rng, tickets)
        result = run_graph(plan(*tickets))
        found = cycle_problem(tickets, result)
        if found:
            problems[name].append(f"graph {index}: {found}")
    return problems


def cycle_problem(tickets, result):
    err = result.err.splitlines()
    if result.code != 2 or result.out != "" or len(err) != 1 or not err[0].startswith("cycle: "):
        return f"exit {result.code}, stdout {result.out!r}, stderr {err}"
    path = err[0][len("cycle: "):].split(" > ")
    blockers = blockers_of(tickets)
    if len(path) < 2 or path[0] != path[-1]:
        return f"{path} does not return to its start"
    if len(set(path[:-1])) != len(path) - 1:
        return f"{path} visits a ticket twice"
    for blocker, blocked in zip(path, path[1:]):
        if blocker not in blockers.get(blocked, []):
            return f"{path}: {blocker} does not block {blocked}"
    if path[0] != min(path[:-1], key=order):
        return f"{path} does not start from its smallest key"
    return None


failed = total = 0
for row in CASES:
    total += 1
    found = check(row)
    if found:
        failed += 1
        print(f"FAIL {row.name}: " + "; ".join(found))
for name, found in {**check_acyclic_graphs(), **check_cyclic_graphs()}.items():
    total += 1
    if found:
        failed += 1
        print(f"FAIL property: {name}: {len(found)} graphs, first " + "; ".join(found[:3]))
print(f"{total - failed}/{total} pass")
sys.exit(1 if failed else 0)
