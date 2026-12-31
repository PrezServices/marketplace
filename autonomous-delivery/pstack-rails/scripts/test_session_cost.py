#!/usr/bin/env python3
"""Tests for scripts/session-cost: drives the real script as a subprocess on made-up transcripts, with a temporary
home folder and workspace. Every expected amount is worked out here from PRICES, a copy of the script's table, never
from the script. Add a case with every change to the script.

Run: python3 scripts/test_session_cost.py
"""
import datetime, json, os, subprocess, sys, tempfile, traceback
from collections import namedtuple
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
SESSION_COST = os.path.join(HERE, "session-cost")
README = os.path.join(os.path.dirname(HERE), "README.md")
SESSION = "11111111-2222-3333-4444-555555555555"
OTHER = "99999999-2222-3333-4444-555555555555"
HEADER = "date\tsession\tproject\tplaybook\tlevel\tmodels\tusd\ttarget"
MTOK = 1_000_000
AT = "2026-12-31T10:00:00.000Z"
LEDGER_ARGS = ("--append", "--project", "rails", "--playbook", "feature", "--level", "Level 4", "--target", "12.50")

# USD per million tokens: input, 5m cache write, 1h cache write, cache read, output.
PRICES = {
    "claude-fable-5-2": "8 10 16 0.20 40", "claude-mythos-5-2": "8 10 16 0.20 40",
    "claude-fable-5-1": "10 12.50 20 0.25 50", "claude-mythos-5-1": "10 12.50 20 0.25 50",
    "claude-fable-5": "10 12.50 20 1 50", "claude-mythos-5": "10 12.50 20 1 50",
    "claude-opus-5-6": "4 5 8 0.20 20", "claude-opus-5-5": "4 5 8 0.20 20",
    "claude-opus-5": "5 6.25 10 0.50 25", "claude-opus-4-8": "5 6.25 10 0.50 25",
    "claude-opus-4-7": "5 6.25 10 0.50 25", "claude-opus-4-6": "5 6.25 10 0.50 25",
    "claude-opus-4-5": "5 6.25 10 0.50 25",
    "claude-opus-4-1": "15 18.75 30 1.50 75", "claude-opus-4": "15 18.75 30 1.50 75",
    "claude-sonnet-5-6": "2 2.50 4 0.10 10", "claude-sonnet-5-5": "2 2.50 4 0.10 10",
    "claude-sonnet-5": "2 2.50 4 0.20 10",
    "claude-sonnet-4-6": "3 3.75 6 0.30 15", "claude-sonnet-4-5": "3 3.75 6 0.30 15",
    "claude-sonnet-4": "3 3.75 6 0.30 15",
    "claude-haiku-5-5": "0.10 0.125 0.20 0.01 0.50",
    "claude-haiku-4-5": "1 1.25 2 0.10 5",
}
HAIKU_LONG = "0.50 0.625 1 0.05 2.50"
FAST = ("claude-fable-5-2", "claude-mythos-5-2", "claude-opus-5-6", "claude-opus-5-5", "claude-opus-5")

Result = namedtuple("Result", "code out err")


def usage(input=0, w5=0, w1=0, read=0, output=0, **extra):
    return {"input_tokens": input, "cache_creation_input_tokens": w5 + w1, "cache_read_input_tokens": read,
            "output_tokens": output,
            "cache_creation": {"ephemeral_5m_input_tokens": w5, "ephemeral_1h_input_tokens": w1}, **extra}


def said(ident, model="claude-opus-5-6", at=AT, counts=None, **tokens):
    row = {"type": "assistant", "uuid": f"u-{ident}", "timestamp": at,
           "message": {"id": ident, "model": model, "usage": usage(**tokens) if counts is None else counts}}
    if at is None:
        del row["timestamp"]
    return row


def entry(kind="message", model=None, **tokens):
    """One entry of `usage.iterations`."""
    named = {} if model is None else {"model": model}
    return {"type": kind, **named, **usage(**tokens)}


def ended_in_refusal(row):
    row["message"]["stop_reason"] = "refusal"
    return row


def compacted(uuid, at=AT, subtype="compact_boundary"):
    return {"type": "system", "subtype": subtype, "uuid": uuid, "timestamp": at}


def text_of(rows):
    return "".join(json.dumps(row) + "\n" for row in rows)


class Box:
    """A temporary home folder with one project, and a workspace folder."""

    def __enter__(self):
        self.folder = tempfile.TemporaryDirectory()
        root = os.path.realpath(self.folder.name)
        self.home = os.path.join(root, "home")
        self.project = os.path.join(self.home, ".claude", "projects", "-work")
        self.workspace = os.path.join(root, "work")
        self.rails = os.path.join(self.workspace, ".pstack-rails")
        self.ledger = os.path.join(self.rails, "costs.tsv")
        os.makedirs(self.project)
        os.makedirs(self.rails)
        return self

    def __exit__(self, *_):
        self.folder.cleanup()

    def write(self, path, content):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(content if isinstance(content, bytes) else content.encode())
        return path

    def main(self, *rows, raw=None, session=SESSION):
        return self.write(os.path.join(self.project, f"{session}.jsonl"), text_of(rows) if raw is None else raw)

    def helper(self, agent, *rows, under="", session=SESSION):
        return self.write(os.path.join(self.project, session, "subagents", under, f"agent-{agent}.jsonl"),
                          text_of(rows))

    def start(self, *args, cwd=None, **env):
        env = {"PATH": os.environ["PATH"], "HOME": self.home, "TZ": "America/Bogota", **env}
        return subprocess.Popen([SESSION_COST, *args], cwd=cwd or self.workspace, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def run(self, *args, **options):
        process = self.start(*args, **options)
        out, err = process.communicate(timeout=30)
        return Result(process.returncode, out, err)

    def cost(self, *args, **options):
        """Run on the main transcript."""
        return self.run(os.path.join(self.project, f"{SESSION}.jsonl"), *args, **options)

    def rows(self):
        with open(self.ledger, "rb") as handle:
            return handle.read()


def same(got, want, what):
    assert got == want, f"{what} {got!r}, want {want!r}"


def printed(result, *lines):
    same(result, Result(0, "".join(f"{line}\n" for line in lines), ""), "got")


def total(result, usd, compactions="0 compactions"):
    same((result.code, result.err), (0, ""), "exit and stderr")
    want = f"Total: at least ${usd}, {compactions} not counted"
    assert want in result.out.splitlines(), f"stdout {result.out!r} has no line {want!r}"


def refused(result, *reason):
    same((result.code, result.out), (2, ""), "exit and stdout")
    assert result.err.startswith("session-cost: ") and result.err.count("\n") == 1, f"stderr {result.err!r}"
    for part in reason:
        assert part in result.err, f"stderr {result.err!r} lacks {part!r}"


def dollars(rates, tokens):
    return sum(Decimal(rate) * count for rate, count in zip(rates.split(), tokens)) / MTOK


def today():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")


CASES = []


def case(name):
    def add(function):
        CASES.append((name, function))
        return function
    return add


# AC1

def two_models(box):
    first = dict(input=100_000, w5=200_000, w1=300_000, read=400_000)
    parent = said("msg_1", "claude-opus-5-6", output=50_000, **first)
    box.main(said("msg_1", "claude-opus-5-6", output=10_000, **first), parent,
             said("msg_2", "claude-sonnet-5-6", input=500_000, w5=100_000, w1=40_000, read=1_000_000, output=30_000))
    # A forked helper repeats its parent's message, here as it was while still streaming.
    box.helper("a1", said("msg_1", "claude-opus-5-6", output=10_000, **first),
               said("msg_3", "claude-sonnet-5-6", input=20_000, w5=60_000, w1=80_000, read=700_000, output=90_000))


@case("AC1: two models, both cache writes, repeated ids and a helper give the hand-computed total")
def hand_computed():
    opus = (100_000 * 4 + 200_000 * 5 + 300_000 * 8 + 400_000 * Decimal("0.20") + 50_000 * 20) / MTOK
    sonnet = ((500_000 * 2 + 100_000 * Decimal("2.50") + 40_000 * 4 + 1_000_000 * Decimal("0.10") + 30_000 * 10)
              + (20_000 * 2 + 60_000 * Decimal("2.50") + 80_000 * 4 + 700_000 * Decimal("0.10") + 90_000 * 10)) / MTOK
    same((opus, sonnet), (Decimal("4.88"), Decimal("3.29")), "the arithmetic")
    with Box() as box:
        two_models(box)
        printed(box.cost(),
                "claude-opus-5-6: input 100,000, 5m cache write 200,000, 1h cache write 300,000, cache read 400,000,"
                f" output 50,000, ${opus:.2f}",
                "claude-sonnet-5-6: input 520,000, 5m cache write 160,000, 1h cache write 120,000,"
                f" cache read 1,700,000, output 120,000, ${sonnet:.2f}",
                f"Total: at least ${opus + sonnet:.2f}, 0 compactions not counted")


@case("USD is rounded down, so that at least stays true")
def rounded_down():
    with Box() as box:
        box.main(said("m", output=50_499))
        total(box.cost(), "1.00")


@case("messages under a cent each add up before rounding")
def small_messages():
    with Box() as box:
        box.main(*[said(f"m{index}", output=300) for index in range(5)])
        total(box.cost(), "0.03")


# AC2: the price table

# 100 messages, so that every price shows in cents and no two columns weigh the same. The prompt is 100,000.
EACH = (10_000, 20_000, 30_000, 40_000, 1_000_000)


def hundred(box, model, **extra):
    counts = usage(*EACH, **extra)
    box.main(*[said(f"m{index}", model, counts=counts) for index in range(100)])


@case("AC2: every model of the table has these prices")
def every_price():
    for model, rates in PRICES.items():
        with Box() as box:
            hundred(box, model)
            try:
                total(box.cost(), f"{100 * dollars(rates, EACH):.2f}")
            except AssertionError as problem:
                raise AssertionError(f"{model}: {problem}")


@case("fast mode costs twice every price, and only five models have it")
def fast():
    for model, rates in PRICES.items():
        with Box() as box:
            hundred(box, model, speed="fast")
            try:
                if model in FAST:
                    total(box.cost(), f"{200 * dollars(rates, EACH):.2f}")
                else:
                    refused(box.cost(), f"no price for {model} in fast mode")
            except AssertionError as problem:
                raise AssertionError(f"{model}: {problem}")


def haiku(tokens, rates):
    with Box() as box:
        box.main(*[said(f"m{index}", "claude-haiku-5-5", counts=usage(*tokens)) for index in range(100)])
        total(box.cost(), f"{(100 * dollars(rates, tokens)).quantize(Decimal('0.01'), 'ROUND_DOWN')}")


@case("haiku 5.5 at a prompt of 100,000 takes the short prices, each message on its own")
def haiku_short():
    haiku((10_000, 20_000, 30_000, 40_000, 1_000_000), PRICES["claude-haiku-5-5"])


@case("haiku 5.5 at a prompt of 100,001 takes the long prices")
def haiku_long():
    haiku((10_001, 20_000, 30_000, 40_000, 1_000_000), HAIKU_LONG)
    haiku((1, 20_000, 30_000, 50_000, 1_000_000), HAIKU_LONG)


@case("AC2: a model with no price is named, with no total")
def unknown_model():
    with Box() as box:
        box.main(said("a", output=5), said("b", "claude-opus-9", output=5))
        refused(box.cost(), "no price for claude-opus-9 (")


@case("AC2: every model with no price is named, one from a helper too")
def unknown_models():
    with Box() as box:
        box.main(said("a", "gpt-9"))
        box.helper("h", said("b", "claude-opus-9"), said("c", "claude-opus-5-6-preview"))
        refused(box.cost(), "claude-opus-5-6-preview", "claude-opus-9", "gpt-9")


@case("a date at the end of a model id is not part of the model")
def dated_model():
    with Box() as box:
        box.main(said("a", "claude-haiku-4-5-20251001", output=1_000_000), said("b", "claude-haiku-4-5", output=1_000_000))
        printed(box.cost(),
                "claude-haiku-4-5: input 0, 5m cache write 0, 1h cache write 0, cache read 0, output 2,000,000, $10.00",
                "Total: at least $10.00, 0 compactions not counted")


@case("a synthetic message with no tokens is skipped, and one with tokens is an unknown model")
def synthetic():
    with Box() as box:
        box.main(said("a", output=1_000_000), said("b", "<synthetic>"))
        printed(box.cost(),
                "claude-opus-5-6: input 0, 5m cache write 0, 1h cache write 0, cache read 0, output 1,000,000, $20.00",
                "Total: at least $20.00, 0 compactions not counted")
        box.main(said("b", "<synthetic>", read=1))
        refused(box.cost(), "no price for <synthetic>")


# usage.iterations

def model_line(tokens_in, tokens_out, usd, model="claude-opus-5-6"):
    return (f"{model}: input {tokens_in:,}, 5m cache write 0, 1h cache write 0, cache read 0, output {tokens_out:,},"
            f" ${usd}")


@case("an advisor's tokens are priced at the advisor's model")
def advisor():
    executor = dict(input=500_000, output=100_000)
    with Box() as box:
        box.main(said("m", "claude-sonnet-5-6", **executor, iterations=[
            entry(**executor), entry("advisor_message", "claude-opus-5-6-20261101", input=100_000, output=50_000)]))
        printed(box.cost(),
                model_line(100_000, 50_000, "1.40"),
                model_line(500_000, 100_000, "2.00", "claude-sonnet-5-6"),
                "Total: at least $3.40, 0 compactions not counted")


@case("AC2: an advisor with no price is named, with no total")
def unknown_advisor():
    with Box() as box:
        box.main(said("m", output=5, iterations=[entry(output=5), entry("advisor_message", "claude-opus-9", output=5)]))
        refused(box.cost(), "no price for claude-opus-9 (")


@case("a compaction entry, which has no model and no cache fields, is priced at the message's model")
def compaction_entry():
    summary = {"type": "compaction", "input_tokens": 180_000, "output_tokens": 4_000}
    with Box() as box:
        box.main(said("m", "claude-sonnet-5-6", input=23_000, output=1_000,
                      iterations=[summary, entry(input=23_000, output=1_000)]))
        printed(box.cost(),
                model_line(203_000, 5_000, "0.45", "claude-sonnet-5-6"),
                "Total: at least $0.45, 0 compactions not counted")


@case("after a fallback, a declined attempt counts at its own model, and one with no output does not count")
def fallback():
    answer = dict(input=200_000, output=40_000)
    with Box() as box:
        box.main(said("m", "claude-opus-4-8", **answer, iterations=[
            entry(model="claude-fable-5-2", input=1_000_000),
            entry(model="claude-sonnet-5-6", input=100_000, output=10_000),
            entry("fallback_message", "claude-opus-4-8", **answer)]))
        printed(box.cost(),
                model_line(200_000, 40_000, "2.00", "claude-opus-4-8"),
                model_line(100_000, 10_000, "0.30", "claude-sonnet-5-6"),
                "Total: at least $2.30, 0 compactions not counted")


@case("after a fallback, an attempt that names no model is not priced at the model that answered")
def declined_unnamed():
    with Box() as box:
        box.main(said("m", output=50_000, iterations=[
            entry(input=1_000_000, output=100_000), entry("fallback_message", "claude-opus-5-6", output=50_000)]))
        total(box.cost(), "1.00")


@case("with no fallback, an entry with no output counts")
def no_output():
    with Box() as box:
        box.main(said("m", iterations=[entry(input=1_000_000)]))
        total(box.cost(), "4.00")


@case("iterations that are null or empty leave the top level to be priced")
def no_iterations():
    for iterations in (None, []):
        with Box() as box:
            box.main(said("m", output=50_000, iterations=iterations))
            total(box.cost(), "1.00")


@case("haiku 5.5 chooses its prices for each entry on its own")
def haiku_entries():
    half = dict(input=60_000, output=500_000)
    with Box() as box:
        box.main(said("m", "claude-haiku-5-5", input=120_000, output=1_000_000,
                      iterations=[entry(**half), entry(**half)]))
        total(box.cost(), "0.51")
        box.main(said("m", "claude-haiku-5-5", iterations=[entry(input=100_001, output=1_000_000), entry(**half)]))
        usd = dollars(HAIKU_LONG, (100_001, 0, 0, 0, 1_000_000)) + dollars("0.10 0.125 0.20 0.01 0.50",
                                                                           (60_000, 0, 0, 0, 500_000))
        same(f"{usd:.4f}", "2.8060", "the arithmetic")
        total(box.cost(), "2.80")


@case("fast mode doubles the message entries, and no other kind of entry")
def fast_entries():
    with Box() as box:
        box.main(said("m", output=50_000, speed="fast", iterations=[entry(output=50_000)]))
        total(box.cost(), "2.00")
        box.main(said("m", output=50_000, speed="fast", iterations=[
            entry(output=50_000), entry("advisor_message", "claude-opus-5-6", output=50_000)]))
        total(box.cost(), "3.00")


@case("a fast turn that a model with no fast mode answered through fallback is priced")
def fast_fallback():
    answer = dict(input=200_000, output=40_000)
    with Box() as box:
        box.main(said("m", "claude-opus-4-8", **answer, speed="fast", iterations=[
            entry(model="claude-fable-5-2", input=535), entry("fallback_message", "claude-opus-4-8", **answer)]))
        total(box.cost(), "2.00")
        # A server tool gives the model that answered `message` entries of its own, which `speed` does not describe.
        box.main(said("m", "claude-opus-4-8", speed="fast", iterations=[
            entry(model="claude-fable-5-2", input=535), entry(model="claude-opus-4-8", output=40_000),
            entry("fallback_message", "claude-opus-4-8", output=40_000)]))
        total(box.cost(), "2.00")


@case("a refusal with no output counts nothing, from the top level or from iterations")
def refusal_unbilled():
    for extra in ({}, {"iterations": [entry(w1=200_000)]}):
        with Box() as box:
            box.main(ended_in_refusal(said("m", "claude-fable-5-2", w1=200_000, **extra)))
            printed(box.cost(), "Total: at least $0.00, 0 compactions not counted")


@case("a turn that every model declined with no output counts nothing")
def all_declined():
    with Box() as box:
        box.main(ended_in_refusal(said("m", "claude-opus-4-8", w1=200_000, iterations=[
            entry(model="claude-fable-5-2", w1=200_000), entry("fallback_message", "claude-opus-4-8", w1=200_000)])))
        printed(box.cost(), "Total: at least $0.00, 0 compactions not counted")


@case("a refusal with output is priced in full")
def refusal_billed():
    for extra in ({}, {"iterations": [entry(w1=200_000, output=10_000)]}):
        with Box() as box:
            box.main(ended_in_refusal(said("m", "claude-fable-5-2", w1=200_000, output=10_000, **extra)))
            total(box.cost(), "3.60")


# AC3

@case("AC3: --since counts only what came strictly after, in UTC when it names no offset")
def since():
    with Box() as box:
        box.main(said("before", at="2026-12-31T09:59:59.999Z", output=1_000_000),
                 said("equal", at=AT, output=1_000_000),
                 said("after", at="2026-12-31T10:00:00.001Z", output=50_000),
                 said("both", at="2026-12-31T09:00:00Z", output=1),
                 said("both", at="2026-12-31T11:00:00Z", output=100_000))
        total(box.cost(), "43.00")
        for time in ("2026-12-31T10:00:00Z", "2026-12-31T10:00:00", "2026-12-31T11:00:00+01:00"):
            total(box.cost("--since", time), "3.00")
        total(box.cost("--since", "2027-01-01"), "0.00")


@case("--since leaves an unpriced model before it alone")
def since_unknown():
    with Box() as box:
        box.main(said("a", "claude-opus-9", at="2026-12-30T00:00:00Z"), said("b", output=50_000))
        total(box.cost("--since", "2026-12-31"), "1.00")


@case("--since refuses a line it cannot place in time, which counts without it")
def since_without_time():
    with Box() as box:
        box.main(said("a", at=None, output=50_000))
        total(box.cost(), "1.00")
        refused(box.cost("--since", "2026-12-31"), ".jsonl:1: no readable timestamp")


def three_files(box):
    box.main(said("main", output=1_000_000), compacted("c-main"))
    # The fork repeats the main transcript's message and compaction.
    box.helper("a1", said("main", output=1_000_000), compacted("c-main"), said("one", output=50_000))
    box.helper("a2", said("two", output=100_000), compacted("c-two"), under="workflows/wf_1")


@case("AC3: --agent counts one helper, without what it repeats from the main transcript")
def one_agent():
    with Box() as box:
        three_files(box)
        total(box.cost("--agent", "a1"), "1.00")
        total(box.cost("--agent", "a2"), "2.00", "1 compaction")
        total(box.cost("--agent", "a2", "--since", AT), "0.00")


@case("helpers in subfolders count in the total")
def nested_helpers():
    with Box() as box:
        three_files(box)
        total(box.cost(), "23.00", "2 compactions")


@case("--agent refuses an id with no file")
def missing_agent():
    with Box() as box:
        three_files(box)
        refused(box.cost("--agent", "a3"), "no helper a3")
        refused(box.cost("--agent", "../a1"), "--agent is not an agent id")


# AC4

@case("AC4: compactions of every file are counted once each, and a microcompact is none")
def compactions():
    with Box() as box:
        box.main(said("a", output=50_000), compacted("c1", at="2026-12-31T08:00:00Z"), compacted("c2"),
                 compacted("c2"), compacted("m1", subtype="microcompact_boundary"))
        box.helper("h", compacted("c3"))
        printed(box.cost(),
                "claude-opus-5-6: input 0, 5m cache write 0, 1h cache write 0, cache read 0, output 50,000, $1.00",
                "Total: at least $1.00, 3 compactions not counted")
        total(box.cost("--since", "2026-12-31T09:00:00Z"), "1.00", "2 compactions")


@case("AC4: one compaction is singular")
def one_compaction():
    with Box() as box:
        box.main(compacted("c1"))
        printed(box.cost(), "Total: at least $0.00, 1 compaction not counted")


# AC6

@case("AC6: with no path it finds the current session's transcript under the home folder")
def found_in_home():
    with Box() as box:
        box.main(said("a", output=50_000))
        box.main(said("a", output=1_000_000), session=OTHER)
        total(box.run(CLAUDE_CODE_SESSION_ID=SESSION), "1.00")


@case("AC6: CLAUDE_CONFIG_DIR takes the place of ~/.claude")
def found_in_config():
    with Box() as box:
        config = os.path.join(box.home, "conf[1]")
        box.write(os.path.join(config, "projects", "-p", f"{SESSION}.jsonl"), text_of([said("a", output=50_000)]))
        total(box.run(CLAUDE_CODE_SESSION_ID=SESSION, CLAUDE_CONFIG_DIR=config), "1.00")


@case("with no path it refuses no session id, no transcript and several")
def not_found():
    with Box() as box:
        refused(box.run(), "CLAUDE_CODE_SESSION_ID is not set")
        refused(box.run(CLAUDE_CODE_SESSION_ID=SESSION), "no transcript of session")
        first = box.main(said("a"))
        second = box.write(os.path.join(box.home, ".claude", "projects", "-z", f"{SESSION}.jsonl"), text_of([said("a")]))
        refused(box.run(CLAUDE_CODE_SESSION_ID=SESSION), "several transcripts", first, second)


# unreadable input

def bad_counts(**change):
    return {**usage(input=1, output=1), **change}


GOOD = json.dumps(said("a", output=50_000))
UNREADABLE = [
    ("an empty transcript", "", "no JSON rows"),
    ("only a line still being written", GOOD[:20], "no JSON rows"),
    ("a bad line in the middle", f"{GOOD}\n{{oops\n{GOOD}\n", ".jsonl:2: not JSON"),
    ("a bad last line that has its newline", f"{GOOD}\n{{oops\n", ".jsonl:2: not JSON"),
    ("bytes that are not UTF-8", b'{"type": "\xff"}\n', ".jsonl:1: not JSON"),
    ("a message with no id", [{"type": "assistant", "message": {"model": "claude-opus-5-6", "usage": usage()}}],
     "needs a string id"),
    ("a message with no model", [{"type": "assistant", "message": {"id": "a", "usage": usage()}}],
     "needs a string id, a string model"),
    ("a usage that is not an object", [said("a", counts=[1])], "a usage object"),
    ("a negative count", [said("a", counts=bad_counts(input_tokens=-1))], "input_tokens is not a count"),
    ("a boolean count", [said("a", counts=bad_counts(output_tokens=True))], "output_tokens is not a count"),
    ("a count that is text", [said("a", counts=bad_counts(cache_read_input_tokens="5"))],
     "cache_read_input_tokens is not a count"),
    ("a count that is a fraction", [said("a", counts=bad_counts(input_tokens=1.5))], "input_tokens is not a count"),
    ("no output count", [said("a", counts={"input_tokens": 1})], "output_tokens is not a count"),
    ("cache writes with no split",
     [said("a", counts={"input_tokens": 1, "output_tokens": 1, "cache_creation_input_tokens": 7})],
     "no cache_creation splits the 7 cache write tokens"),
    ("a split that does not add up",
     [said("a", counts=bad_counts(cache_creation_input_tokens=7,
                                  cache_creation={"ephemeral_5m_input_tokens": 3, "ephemeral_1h_input_tokens": 3}))],
     "cache_creation adds up to 6, not the 7"),
    ("a split that is not an object", [said("a", counts=bad_counts(cache_creation=7))], "cache_creation is not"),
    ("a bad count in a refusal that is left out", [ended_in_refusal(said("a", input=-1))],
     ".jsonl:1: input_tokens is not a count"),
    ("an absurd count", [said("a", output=10**60)], ".jsonl:1: output_tokens is not a count"),
    ("iterations that are not a list", [said("a", iterations={})], ".jsonl:1: iterations is not a list"),
    ("an iteration that is not an object", [said("a", iterations=[7])], ".jsonl:1: an iteration is not an object"),
    ("an iteration model that is not text", [said("a", iterations=[entry(model=7)])],
     ".jsonl:1: an iteration's model is not a string"),
    ("a bad count in an iteration", [said("a", iterations=[entry(), entry(input=-1)])],
     ".jsonl:1: input_tokens is not a count"),
    ("an iteration whose split does not add up",
     [said("a", iterations=[{**entry(w5=3), "cache_creation_input_tokens": 7}])],
     ".jsonl:1: cache_creation adds up to 3, not the 7"),
    ("an iteration with cache writes and no split",
     [said("a", iterations=[{"input_tokens": 1, "output_tokens": 1, "cache_creation_input_tokens": 7}])],
     ".jsonl:1: no cache_creation splits the 7"),
]


def unreadable(content, reason):
    def check():
        with Box() as box:
            box.main(*content) if isinstance(content, list) else box.main(raw=content)
            refused(box.cost(), reason)
    return check


CASES += [(f"refuses {name}", unreadable(content, reason)) for name, content, reason in UNREADABLE]


@case("a last line still being written is skipped")
def partial_line():
    with Box() as box:
        box.main(raw=f'{GOOD}\n\n[1]\n{{"type": "assistant", "mess')
        total(box.cost(), "1.00")


@case("cache fields that are missing or null count as none")
def null_cache_fields():
    with Box() as box:
        box.main(said("a", counts={"input_tokens": 0, "output_tokens": 50_000, "cache_read_input_tokens": None,
                                   "cache_creation": None}), {"type": "assistant", "message": {"content": []}})
        total(box.cost(), "1.00")


@case("a split with no total is priced by the split")
def split_alone():
    with Box() as box:
        box.main(said("a", counts={"input_tokens": 0, "output_tokens": 0,
                                   "cache_creation": {"ephemeral_1h_input_tokens": 125_000}}))
        total(box.cost(), "1.00")


@case("refuses a path that is missing or a folder, and a bad line in a helper")
def cannot_read():
    with Box() as box:
        refused(box.run(os.path.join(box.project, "nope.jsonl")), "cannot read", "nope.jsonl")
        refused(box.run(box.project), "cannot read")
        box.main(said("a"))
        box.write(os.path.join(box.project, SESSION, "subagents", "agent-h.jsonl"), "{oops\n")
        refused(box.cost(), "agent-h.jsonl:1: not JSON")


# bad arguments

def bad_arguments(args, reason):
    def check():
        with Box() as box:
            box.main(said("a"))
            refused(box.cost(*args), reason)
            assert not os.path.exists(box.ledger), "a ledger was written"
    return check


def with_flag(flag, value):
    args = list(LEDGER_ARGS)
    args[args.index(flag) + 1] = value
    return args


def without_flag(flag):
    at = LEDGER_ARGS.index(flag)
    return LEDGER_ARGS[:at] + LEDGER_ARGS[at + 2:]


BAD_ARGUMENTS = [
    ("help", ("--help",), "bad arguments"),
    ("a second transcript", ("more.jsonl",), "bad arguments"),
    ("a short flag name", ("--sin", "2026-12-31"), "bad arguments"),
    ("--since that is no time", ("--since", "yesterday"), "--since is not an ISO 8601 time: yesterday"),
    ("--agent with --append", (*LEDGER_ARGS, "--agent", "h"), "takes no --agent"),
    *[(f"--append without {flag}", without_flag(flag), f"--append needs {flag}")
      for flag in ("--project", "--playbook", "--level", "--target")],
    *[(f"{flag} without --append", (flag, "1"), f"{flag} needs --append")
      for flag in ("--project", "--playbook", "--level", "--target")],
    *[(f"a blank {flag}", with_flag(flag, " \t "), f"{flag} is blank") for flag in ("--project", "--playbook", "--level")],
    *[(f"--target {value}", with_flag("--target", value), "--target is not a number over 0")
      for value in ("0", "-1", "nan", "inf", "ten")],
]
CASES += [(f"refuses {name}", bad_arguments(args, reason)) for name, args, reason in BAD_ARGUMENTS]


# AC5

@case("AC5: --append creates the ledger with its header and one row, models in name order")
def creates():
    with Box() as box:
        two_models(box)
        before = today()
        result = box.cost(*LEDGER_ARGS)
        total(result, "8.17")
        same(result.out.splitlines()[-1], f"logged {SESSION} in {box.ledger}", "last line")
        row = f"\t{SESSION}\trails\tfeature\tLevel 4\tclaude-opus-5-6,claude-sonnet-5-6\t8.17\t12.50\n"
        assert box.rows() in [f"{HEADER}\n{date}{row}".encode() for date in (before, today())], box.rows()
        same(sorted(os.listdir(box.rails)), ["costs.tsv"], "files left")


def cells(box):
    """Each row after the header, without its date."""
    return [line.split("\t")[1:] for line in box.rows().decode().splitlines()[1:]]


def row_of(session, usd, models="claude-opus-5-6"):
    return [session, "rails", "feature", "Level 4", models, usd, "12.50"]


@case("AC5: a second run for a session replaces its row where it is")
def replaces():
    with Box() as box:
        box.main(said("a", output=50_000))
        other = box.main(said("a", output=100_000), session=OTHER)
        box.cost(*LEDGER_ARGS)
        box.run(other, *LEDGER_ARGS)
        same(cells(box), [row_of(SESSION, "1.00"), row_of(OTHER, "2.00")], "two sessions")
        box.main(said("a", output=50_000), said("b", output=150_000))
        total(box.cost(*LEDGER_ARGS), "4.00")
        same(cells(box), [row_of(SESSION, "4.00"), row_of(OTHER, "2.00")], "after the second run")


@case("AC5: every other row keeps its bytes, and a missing last newline is added")
def keeps_bytes():
    with Box() as box:
        box.main(said("a", output=50_000))
        kept = f"{HEADER}\r\n2026-01-01\tx\t\xff\r\n\nshort\n2026-01-01\t{SESSION}-2\tp".encode("latin-1")
        box.write(box.ledger, kept)
        os.chmod(box.ledger, 0o640)
        box.cost(*LEDGER_ARGS)
        assert box.rows().startswith(kept + b"\n"), box.rows()
        added = box.rows()[len(kept) + 1:]
        assert added.endswith(b"\n") and added.count(b"\n") == 1 and added.split(b"\t")[1] == SESSION.encode(), added
        same(os.stat(box.ledger).st_mode & 0o777, 0o640, "mode")


@case("AC5: a session with two rows is left with one")
def one_row_each():
    with Box() as box:
        box.main(said("a", output=50_000))
        old = f"d\t{SESSION}\told"
        box.write(box.ledger, f"{HEADER}\n{old}\nd\t{OTHER}\tkept\n{old}\n")
        box.cost(*LEDGER_ARGS)
        same(cells(box), [row_of(SESSION, "1.00"), [OTHER, "kept"]], "rows")


@case("AC5: a ledger with another header is left alone and nothing is printed")
def other_header():
    with Box() as box:
        box.main(said("a", output=50_000))
        for old in (b"date\tsession\tusd\n", f"{HEADER}\textra\n".encode(), b"\n"):
            box.write(box.ledger, old)
            refused(box.cost(*LEDGER_ARGS), "costs.tsv has another header")
            same(box.rows(), old, "ledger")
        same(sorted(os.listdir(box.rails)), ["costs.tsv"], "files left")


@case("AC5: an empty ledger gets the header")
def empty_ledger():
    with Box() as box:
        box.main(said("a", output=50_000))
        box.write(box.ledger, b"")
        box.cost(*LEDGER_ARGS)
        assert box.rows().startswith(f"{HEADER}\n".encode()), box.rows()
        same(cells(box), [row_of(SESSION, "1.00")], "rows")


@case("AC5: tabs and newlines in a value become spaces, and the target stays as typed")
def cleaned():
    with Box() as box:
        box.main(said("a", output=50_000))
        box.cost("--append", "--project", "a\tb", "--playbook", "c\nd", "--level", " e\r\nf ", "--target", " 5.000 ")
        same(cells(box), [[SESSION, "a b", "c d", "e  f", "claude-opus-5-6", "1.00", "5.000"]], "rows")


@case("AC5: the ledger is the workspace's, from a folder below it")
def from_below():
    with Box() as box:
        box.main(said("a", output=50_000))
        below = os.path.join(box.workspace, "tickets", "x")
        os.makedirs(below)
        total(box.cost(*LEDGER_ARGS, cwd=below), "1.00")
        same(cells(box), [row_of(SESSION, "1.00")], "rows")


@case("AC5: --append outside a workspace is refused")
def no_workspace():
    with Box() as box:
        box.main(said("a", output=50_000))
        refused(box.cost(*LEDGER_ARGS, cwd=box.home), "no .pstack-rails folder")


@case("AC5: an unpriced model writes no row")
def unpriced_writes_nothing():
    with Box() as box:
        box.main(said("a", "claude-opus-9"))
        refused(box.cost(*LEDGER_ARGS), "claude-opus-9")
        assert not os.path.exists(box.ledger), "a ledger was written"


# The same call with --since after and before --append.
APPEND_SINCE = ((*LEDGER_ARGS, "--since", "2026-12-31"), ("--since", "2026-12-31", *LEDGER_ARGS))
WHOLE_SESSION = "--append records the whole session, so it takes no --since"


def before_and_after(box):
    """A transcript that costs $3.00 in full, and $2.00 since 2026-12-31."""
    box.main(said("a", at="2026-12-30T00:00:00Z", output=50_000), said("b", output=100_000))


@case("AC5: --append with --since is refused, and the saved row keeps the full cost")
def append_since():
    with Box() as box:
        before_and_after(box)
        total(box.cost(*LEDGER_ARGS), "3.00")
        saved = box.rows()
        for args in APPEND_SINCE:
            refused(box.cost(*args), WHOLE_SESSION)
            same(box.rows(), saved, "ledger")


@case("AC5: --append with --since creates no ledger")
def append_since_no_ledger():
    with Box() as box:
        before_and_after(box)
        for args in APPEND_SINCE:
            refused(box.cost(*args), WHOLE_SESSION)
            same(os.listdir(box.rails), [], "files")


@case("AC5: --since alone prints the partial cost and leaves the saved row")
def since_alone():
    with Box() as box:
        before_and_after(box)
        box.cost(*LEDGER_ARGS)
        saved = box.rows()
        total(box.cost("--since", "2026-12-31"), "2.00")
        same(box.rows(), saved, "ledger")


@case("AC5: sessions that append at once each keep their row")
def at_once():
    with Box() as box:
        sessions = [f"s{index:02}" for index in range(16)]
        paths = [box.main(said("a", output=50_000), session=session) for session in sessions]
        processes = [box.start(path, *LEDGER_ARGS) for path in paths]
        for process in processes:
            process.communicate(timeout=60)
        same(sorted(row[0] for row in cells(box)), sessions, "sessions")


# AC7

@case("AC7: the README's test list runs this file")
def listed():
    with open(README, encoding="utf-8") as handle:
        tests = handle.read().split("## Tests")[1]
    assert "\npython3 scripts/test_session_cost.py\n" in tests, "not in the Tests list"


failed = 0
for name, check in CASES:
    try:
        check()
    except AssertionError as problem:
        failed += 1
        print(f"FAIL {name}: {problem}")
    except Exception:
        failed += 1
        print(f"FAIL {name}: {traceback.format_exc()}")
print(f"{len(CASES) - failed}/{len(CASES)} pass")
sys.exit(1 if failed else 0)
