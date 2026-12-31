# System

**You own the north star and the cut, not the tickets' designs.** This
playbook writes no code, opens no branch and builds nothing. It ends when the
tickets that can start now carry the ready cue.

Use it when the idea needs several parts that must work together. Read
`../levels.md` and `../ticket-rules.md` first, and the workspace's principles
file. It takes the person's yes at every level, one level at a time, unless
they asked for one checkpoint for the whole system.

**Target:** about 5 USD for levels 0 to 2, then 1 to 2 USD per build-ready
ticket, and about 3 USD for a design review, reviews included.

| First line | Diagrams | Reviewers | plan.json |
| --- | --- | --- | --- |
| `Level 0:` | `context` | 1 | no |
| `Level 1:` | `container`, `sequence` | 1 | no |
| `Level 2:` | `container` | 2 | yes |
| `Level 3:` | none required | 1 | yes |
| `Level 4:` | none required | 1 | yes |
| `Levels 0 to 3:` | `context`, `container`, `sequence` | 2 | yes |

## Each checkpoint

Every level ends in one, by `../levels.md`, "Showing a checkpoint":
`facts.md` as the level stands (`../filing.md`), the review by this table's
reviewers, `scripts/session-cost --append` (`--playbook system`, the level as
`--level`, such as `"Level 2"`), `scripts/checkpoint check`,
`scripts/shape-save`, the reply, and `scripts/checkpoint log`, then
`scripts/shape-save`, on the answer. `--target` is 5 through level 2, plus 2
for each build-ready ticket at level 3 and 3 for a design review.

The `context` diagram of level 0 shows the project as one block, who uses it
and what it talks to.

## Level 1: the big picture

1. Read the repos the work covers on current `main`. Send explorers once, at
   most 3, for one thing: what exists today and what does not. Their facts
   are reused at every later level.
2. Write the **north star**: the problem and the outcome in three to five
   sentences, then the table of what must hold.

   | # | Criterion | Measure | Baseline | Target | Guardrail | Proven by |
   | --- | --- | --- | --- | --- | --- | --- |

   The guardrail is what must not get worse while the target is chased. A
   criterion with no measure is rewritten until it has one. Only the person
   changes this table.
3. Write the **big picture** as text: each part with one line on what it
   does and whether it exists, what flows between the parts, and what is
   outside the project.
4. Draw two Mermaid diagrams from that text: `container`, a block per part
   and an arrow per flow, existing parts marked, at most twelve blocks; and
   `sequence`, the main case through those parts.
5. Checkpoint `Level 1:`. Ask what the person would change in the picture,
   and each question whose answer would change the cut.

## Level 2: the cut

1. **List the unknowns that could sink it.** Each one becomes a Question
   (`question.md`) and runs before anything that depends on it. A part that
   waits on an open Question is not cut yet: it stays one line.
2. **Cut the thin slice**: one case through every real part, end to end.
   - Thin in behaviour, never in quality. One path, one case, no recovery,
     no options. Same gates, same formal-check orders as any ticket.
   - Throwaway code lives only in a Question's spike and never merges.
   - Only the contracts the slice crosses are decided now. Each has one
     owner, who ships its fake with it.
   - Write what the slice leaves out on purpose. That list is the start of
     the later items.
3. **Write each later item as one line**: the outcome, the north star
   criterion it advances, and what it waits for, named as an artifact. An
   item that advances no criterion is dropped or raised as a question.
4. **List the person's steps**: each `setup` ticket, each decision, and the
   one human QA pass, by `create-task`'s rules.
5. Write `plan.json` in the shape folder, as `../plan.md` shows, on the
   shape's own branch first (`../levels.md`, "Showing a checkpoint"). Run
   `scripts/graph` and `scripts/shape-check` on it. A flag for a missing
   artifact, a late setup or a blocking docs ticket is fixed. `chain`,
   `narrow` and `fan-out` are reported and not re-cut: the slice is allowed
   to be a chain. Parallel work is taken where it is free and is never a
   reason to cut differently. In `facts.md`, give every ticket of the plan an
   entry as `File: stub` (a person's ticket is `File: setup`), and add the
   human QA pass as `File: pass`. Its `Container:` is `new "<project name>"`,
   or the key of the open one.
6. **The review of the cut** is this checkpoint's review: two reviewers
   (`../levels.md`, "The review").
7. Checkpoint `Level 2:`: the level 1 `container` diagram with the slice
   highlighted and the later items numbered in order, the one-line list, the
   person's steps, and what the review changed where a finding was answered
   `fixed`.

On the yes, file from the folder (`../filing.md`, "Filing the tickets"). The
helper creates the project, or uses the open one, files every ticket of the
cut, the slice included, so that each blocker has a key when it is linked, and
writes the description once: north star, big picture text and its `container`
diagram, the cut and the person's steps, laid out as `../plan.md` shows. A
**stub** is Problem statement, Context (with its criterion and its `**Blocked
by**` list), Goals, Non-goals and Acceptance criteria, with "Design when its
turn comes" as its Functional requirements. A stub has no ready cue. It is
there for order and guidance, and is reassessed when its turn comes.

`plan.json` keeps its short labels after filing. `filed.json` in the folder
holds their keys, and `scripts/shape-filing plan <folder>` prints the plan with
them, for the diagram and for `scripts/graph`, which the description's
**Waves** takes.

## Level 3: the wave

1. The wave is every item whose blockers are done. For the first wave that
   is the thin slice, or the Questions before it.
2. For each ticket of the wave write the commitment on one page: Goals,
   Non-goals, Acceptance criteria and the criterion it advances. Check each
   one against `../ticket-rules.md`: one repo, business logic in the service
   and only a thin layer over MCP, criteria the builder can check inside the
   ticket, human checks in the one QA pass, no GitHub Actions checks or
   crons. Each is a `File: full` entry of `facts.md` with its `Key:`, its
   Paths and its Known facts, but a person's ticket is `File: setup`, and a
   check only a person can do goes in the `File: pass` entry (`../filing.md`).
   Every other entry is `File: none`, and `Container:` is the project's key.
3. Offer a design review for a ticket that meets a trigger below.
4. Checkpoint `Level 3:`.
5. On the yes, file the wave from the folder (`../filing.md`, "Filing the
   tickets"). The helper writes each ticket in full and hands over each build
   ticket and Question (`../SKILL.md`, "Handing over"): the `ready` status and
   the ready cue in the same step (such as Todo and `ready-for-dev`).
   "implement <KEY>" builds it. A `setup` ticket is not handed over.

Later waves run `next-wave.md`, which takes one yes while they are routine.

## Level 4: design review (optional)

It opens when the person asks, for any ticket or part, or when the playbook
offers it and the person accepts. Offer it for:

- new infrastructure, or anything that adds a running cost;
- a contract that several tickets or another repo will depend on;
- a choice that is hard to undo: a data model, a provider, a public interface;
- anything the standing orders send to formal checks;
- a design the review of the cut disagreed on.

Run pstack's `architect` for that part. The `Level 4:` checkpoint shows the
components, the contracts, what is deployed where, what it costs to run, and a
decision table of the alternatives rejected. Work with no plan gets a
`plan.json` holding that one ticket. While it is open, that ticket's design
waits for the yes: its entry is `File: none` in the facts of level 3, and the
`Level 4:` facts make it `File: full`, which that yes files. A declined offer
costs nothing and the ticket goes on.

## One checkpoint for all levels

Only when the person asked for one checkpoint for the whole system
(`../levels.md`, rule 1). Draft levels 0 to 3 without stopping: the idea, the
north star and big picture, the cut and the wave's commitments, with the
`context`, `container` (slice and order marked) and `sequence` diagrams and
`plan.json`. In `facts.md` the wave's tickets are `File: full` and the other
items `stub`, but a person's ticket is `File: setup`, and the wave's human-only
checks go in the `File: pass` entry. Show one `Levels 0 to 3:` checkpoint,
reviewed by two. After that yes, one filing run creates the project, files the
stubs and writes the wave's tickets, as levels 2 and 3 say.

## Last

Before the reply that ends the run, at whatever level it stops, run
`scripts/session-cost --append` once more. After a hand-over or a logged `no`,
then land the shape's files (`../SKILL.md`, "Landing the shape"), as after a
filing run that stopped halfway. Every other way out lands the cost alone (same
section).

**Reply:** the level reached, the links, what waits on the person, and what
was spent against the target.
