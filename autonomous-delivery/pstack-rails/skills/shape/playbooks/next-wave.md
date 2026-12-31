# Next wave

**You own keeping the plan true, not adding to it.** This playbook writes no
code and opens no branch. It runs when a ticket of a shaped project lands
(`ship-task` calls it), when a ticket is filed into one, and when the person
asks for a re-plan.

It replaces a full re-pass. It starts no explorers of its own.

**Target:** about 2 USD, plus 1 to 2 USD per ticket it completes, the review
included.

| First line | Diagrams | Reviewers | plan.json |
| --- | --- | --- | --- |
| `Next wave:` | `waves` | 1 | yes |

A routine next wave takes **one yes**, at step 5. `../levels.md` says what
routine means.

When this playbook calls `create-task`, that skill's own call to this
playbook is this run. Do not start a second one.

**A project with no north star table** was planned before this skill. It
keeps its plan: the outcome its description opens with stands in for the
north star, and "advances a criterion" below reads "advances that outcome".
Reassess only the tickets whose turn has come, whether they were filed as
stubs or in full, and leave the later ones as they are. Go to `system.md`
level 1 only when the next wave's tickets conflict with the plan:

- one contradicts the outcome, or what has already landed;
- two of them contradict each other, or claim the same paths;
- one cannot start, because the plan never says who builds what it needs.

Then name the conflict to the person, propose the north star and the big
picture from what the description and tickets already say, and change no
ticket before the yes. A missing north star table is not a conflict.

1. **Check the north star against what landed.** When a result contradicts
   a criterion, a premise or a kill line, or a kill date has passed, stop
   and ask the person. Change nothing until they answer. The wave is no
   longer routine.
2. **Rebuild the open plan from the tracker**: every open ticket and stub of
   the project, and its blockers with their artifacts, as `../plan.md`
   shows, in `plan.json` in the project's shape folder, on the shape's own
   branch first (`../levels.md`, "Showing a checkpoint"). Run `scripts/graph`
   and `scripts/shape-check`. A new `plan.json` voids the yes of a filing run
   that stopped, so when `scripts/shape-filing check <folder> --yes` says
   `finished: no`, finish that run first, as `../filing.md` says.
3. **Find the stubs whose turn has come**: those whose blockers are all
   done. Reassess each one against the code that exists now, and give it one
   verdict with a one-line reason:

   | Verdict | When |
   | --- | --- |
   | keep | Its commitment still holds as written |
   | rewrite | What landed changed what it should commit to |
   | split | It now holds more than one small change |
   | merge | Another ticket already covers part of it |
   | cancel | It no longer advances a criterion, or the work is done |

   Test each blocker of the other stubs too: does that ticket still need
   that artifact? A blocker that fails is proposed for removal.
4. **Add a stub only when it advances a north star criterion**, and say
   which one. A follow-up that advances none is told to the person in one
   line, not filed.
5. **The one checkpoint**: the reassessed commitments on one page, each with
   its verdict, checked against `../ticket-rules.md` (logic in the service,
   one repo, criteria the builder can check, human checks in the one QA pass,
   no GitHub Actions checks or crons), and the `waves` diagram: what
   `scripts/graph --mermaid` prints for `plan.json` as you propose it.
   `facts.md` (`../filing.md`) has an entry for each ticket of that plan: one
   to write is `File: full`, or `stub` when its turn has not come, with `Key:`
   when it is in the tracker, but a person's ticket is `File: setup`, and a
   check only a person can do goes in the `File: pass` entry. Every other is
   `File: none`, as is a ticket `create-task` is filing now. Its `Container:`
   is the project's key, and its big picture text is the updated one. Offer a
   design review where `system.md`'s triggers apply. Only a design review the
   person accepts adds a yes. Take `../levels.md`, "Showing a checkpoint": the
   review, `scripts/session-cost --append` (`--playbook next-wave --level "Next
   wave"`, `--target` 2 plus 2 per ticket to complete), `scripts/checkpoint
   check`, `scripts/shape-save`, then the reply. When no ticket's turn has come
   and nothing changes, there is no checkpoint: go to step 7.
6. Log the answer with `scripts/checkpoint log`, then `scripts/shape-save`. On
   the yes, apply each `cancel`, `merge` and removed blocker in the tracker
   (statuses, links and `**Blocked by**` lines), then file the rest from the
   folder (`../filing.md`, "Filing the tickets"). With no ticket to write,
   start no helper. The helper completes each ticket of the wave and hands it
   over (`../SKILL.md`, "Handing over"): the `ready` status and the ready cue
   in the same step (such as Todo and `ready-for-dev`). A person's `setup`
   ticket is not handed over.
7. **The description.** A filing helper that ran from this folder's `plan.json`
   has written it, so this step is done. On every other way here (`create-task`
   after filing one ticket, a change's filing, or nothing to write), rebuild
   the plan from the tracker (step 2) to a temporary file, never to the
   folder's `plan.json`, whose bytes the stamp holds, so that the ticket just
   filed is in it under its tracker key and no short label reaches **Waves**.
   Then **update the big picture text first**, then redraw the description's
   `container` diagram from it, then the project description's cut (its
   `## Waves` section, from `scripts/graph`) and the person's steps. A project
   with no north star table has only its **Waves**, **Blockers** and **The
   person's steps** sections updated.
8. **Last**, on every way out, run `scripts/session-cost --append` with the
   same flags. After a hand-over or a logged `no`, then land the shape's files
   (`../SKILL.md`, "Landing the shape"), as after a filing run that stopped
   halfway. Every other way out lands the cost alone (same section).

Done when the open blockers in the tracker, each open ticket's
`**Blocked by**` list, the project description and the diagram say the same
thing, and every ticket of the wave carries the ready cue, is a person's
`setup` ticket, or waits on a named answer from the person.

**Reply:** what landed, each verdict, what now carries the ready cue, what
waits on the person, and what was spent against the target.
