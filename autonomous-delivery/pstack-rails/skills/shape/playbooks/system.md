# System

**You own the north star and the cut, not the tickets' designs.** This
playbook writes no code, opens no branch and builds nothing. It ends when the
tickets that can start now carry the ready cue.

Use it when the idea needs several parts that must work together. Read
`../levels.md` and `../ticket-rules.md` first, and the workspace's principles
file. It takes the person's yes at every level, one level at a time.

**Target:** about 5 USD for levels 0 to 2, then 1 to 2 USD per build-ready
ticket, and about 3 USD for a design review.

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
4. Draw the diagram from that text: a block per part, an arrow per flow,
   existing parts marked. At most twelve blocks. It is a Claude Whiteboard
   when the session can make one, else ASCII in a fenced block in the big
   picture text. The project has this one diagram (`../levels.md`, rule 4).
5. Checkpoint. Ask what the person would change in the picture, and each
   question whose answer would change the cut.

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
5. Write the plan as `../plan.md` shows, and run `scripts/graph` and
   `scripts/shape-check` on it. A flag for a missing artifact, a late setup
   or a blocking docs ticket is fixed.
   `chain`, `narrow` and `fan-out` are reported and not re-cut: the slice is
   allowed to be a chain. Parallel work is taken where it is free and is
   never a reason to cut differently.
6. **One review of the cut**, by pstack's `interrogate` with the models of
   the `interrogate reviewers` line. Reviewers look for a missing seam, a
   hidden dependency, a slice that skips a real part, and an item that
   advances no criterion. They are `general-purpose` agents, and each prompt
   names the absolute path of that skill's `SKILL.md`, or the spawn is
   refused. The human QA pass ticket is not reviewed. It runs once, and
   again only when the cut changes.
7. Checkpoint: the level 1 diagram with the slice highlighted and the later
   items numbered in order, the one-line list, the person's steps, and each
   finding with what was done about it.

On the yes, create the project (the adapter's container), or reuse the open
one named. Write its description: north star, big picture text, links, the
cut and the person's steps, laid out as `../plan.md` shows. Then file each
later item as a **stub** through `create-task`: Problem statement, Context
(with its criterion and its `**Blocked by**` list), Goals, Non-goals and
Acceptance criteria, with "Design when its turn comes" as its Functional
requirements. A stub has no ready cue. It is there for order and guidance,
and is reassessed when its turn comes.

When tickets get tracker keys, here and at level 3, replace the short labels
in the plan, the description and the diagram. The description's **Waves**
takes the output of a last run of `scripts/graph`.

## Level 3: the wave

1. The wave is every item whose blockers are done. For the first wave that
   is the thin slice, or the Questions before it.
2. For each ticket of the wave write the commitment on one page: Goals,
   Non-goals, Acceptance criteria and the criterion it advances. Check each
   one against `../ticket-rules.md`: one repo, business logic in the service
   and only a thin layer over MCP, criteria the builder can check inside the
   ticket, human checks in the one QA pass, no GitHub Actions checks or
   crons.
3. Offer a design review for a ticket that meets a trigger below.
4. Checkpoint.
5. On the yes, write each ticket in full through `create-task`, as that
   skill stands. Hand over each build ticket and Question (`../SKILL.md`,
   "Handing over"): the `ready` status and the ready cue in the same step
   (such as Todo and `ready-for-dev`). "implement <KEY>" builds it. A `setup`
   ticket is not handed over.

Later waves run `next-wave.md`, which takes one yes while they are routine.

## Level 4: design review (optional)

It opens when the person asks, for any ticket or part, or when the playbook
offers it and the person accepts. Offer it for:

- new infrastructure, or anything that adds a running cost;
- a contract that several tickets or another repo will depend on;
- a choice that is hard to undo: a data model, a provider, a public interface;
- anything the standing orders send to formal checks;
- a design the review of the cut disagreed on.

Run pstack's `architect` for that part. Show the components, the contracts,
what is deployed where, what it costs to run, and a table of the
alternatives rejected. While it is open, that ticket's design waits for the
yes. A declined offer costs nothing and the ticket goes on.

**Reply:** the level reached, the links, what waits on the person, and what
was spent against the target.
