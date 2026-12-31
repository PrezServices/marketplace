---
name: shape
description: >-
  Take an idea to build-ready tickets the person agreed to, with one yes for
  small work and a yes per level for a system: restate the idea, pick the
  playbook for what it must produce next (a technical answer, evidence of
  demand, one change, or a system of parts), then follow that playbook down
  to tickets that carry the ready cue. Use when asked to shape, plan, scope,
  break down or vet an idea, a project, an epic or a feature, to add work to
  a shaped project, or to re-plan one after a ticket lands. It writes no
  code. To write one ticket whose content is already decided use
  `pstack-rails:create-task`. To build a ticket use
  `pstack-rails:implement-task`.
---

# Shaping an idea

**You own getting the idea to tickets the person agreed to, not building
them.** This skill and its playbooks write no code, open no branch and no
PR. Asked to build, point to `pstack-rails:implement-task` and stop.

**How many times the person says yes.** Small work takes one yes: the
`question`, `experiment` and `change` playbooks, and a routine `next-wave`.
A `system` goes down one level at a time, with a yes at each level before
anything below it is worked on, unless the person asked for one checkpoint for
the whole system. `levels.md` defines the levels, the checkpoints and how one
is shown, who answers them and the spending alarm. Read it first.

**Tracker.** Read the **Tracker** section of `.pstack-rails/config.md`: the
adapter, the `Ready cue`, the `One yes` line, the `Approver` lines and the
`Planning alarm`. When the adapter is `none` or missing, say so in one line
and stop. A missing `Ready cue` is handled under "Handing over", and the
other missing lines have their defaults in `levels.md`.

**Principles.** Read `.pstack-rails/principles.md` before proposing
anything. In each checkpoint name the principles that changed a choice, by
ID. When none applied, say so. When the file is missing, go on without it.

**Ready checklist.** `.pstack-rails/ready-checklist.md` lists what makes a
ticket ready. Hold each commitment to it. A checkpoint's `Ready checklist:`
line names each row that does not hold and why, or says `every row holds`, or
`no file` when the workspace has none.

## Scripts

The plugin folder is `${CLAUDE_PLUGIN_ROOT}`. Run these from the workspace
root. The other files of this skill name them by their short names.

```sh
"${CLAUDE_PLUGIN_ROOT}/scripts/checkpoint" hash <folder>
"${CLAUDE_PLUGIN_ROOT}/scripts/checkpoint" check <folder>
"${CLAUDE_PLUGIN_ROOT}/scripts/checkpoint" log <folder> --project <name> --link <url> --answer <yes|no|changes> --reason <text>
"${CLAUDE_PLUGIN_ROOT}/scripts/session-cost"
"${CLAUDE_PLUGIN_ROOT}/scripts/session-cost" --since <time>
"${CLAUDE_PLUGIN_ROOT}/scripts/session-cost" --append --project <name> --playbook <name> --level <text> --target <usd>
"${CLAUDE_PLUGIN_ROOT}/scripts/graph" < <folder>/plan.json
"${CLAUDE_PLUGIN_ROOT}/scripts/graph" --mermaid < <folder>/plan.json
"${CLAUDE_PLUGIN_ROOT}/scripts/shape-check" < <folder>/plan.json
```

## Input

$ARGUMENTS: an idea in a sentence or more, a link, a brief, or the key of a
shaped project. With a project key, go to `playbooks/next-wave.md`.

## Level 0: the idea

1. **Restate the idea in two sentences**: what changes, and for whom.
2. **Pick the playbook** by what the idea must produce next.

   | Playbook | The idea needs | It produces |
   | --- | --- | --- |
   | `question` | A technical answer before anything can be designed | One spike ticket and a verdict |
   | `experiment` | Evidence that someone wants it | One ticket that builds the test, and a dated check of the kill line in the human QA pass |
   | `change` | One known change to something that exists | One ticket |
   | `system` | Several parts that must work together | A north star, a thin slice and stubs |
   | `next-wave` | A shaped project to be kept true | Reassessed stubs and the next tickets |

   A `change` that turns out to need three or more tickets moves to
   `system`. A `system` whose riskiest part is unproven starts with a
   `question`. An idea that fits none gets one line saying why and a
   question to the person, never a forced fit.
3. **Pick the modifier** from `modifiers.md`: `client`, `internal` or
   `product bet`. It adds its questions to the ones below.
4. **Run the cheapest check that could prove the idea wrong**, when one
   takes minutes: search the repos and the tracker, open and closed, for
   work that already does this, and look up what can be looked up. Report
   each hit with its path or key, and "nothing found" too.
5. **Ask one question at a time.** One question per message, with its
   recommended answer, and wait for the reply before the next: an answer
   often changes what is worth asking. Ask only what would change the
   playbook or what it produces, at most five in all, and stop as soon as
   nothing left would. A fact about the code is the session's to find,
   never the person's. An answer is not a yes.
6. **Go on by playbook.** Open `playbooks/<playbook>.md` and copy its steps
   into the task list.
   - `question`, `experiment`, `change`: no checkpoint here. The two
     sentences, the playbook, the modifier and what the check found open
     the playbook's own checkpoint, and that one yes covers all of it.
   - `system`: show the `Level 0:` checkpoint now (`levels.md`, "Showing a
     checkpoint", with `system.md`'s table): those four things and a
     `context` diagram. Go on after the yes. When the person asked for one
     checkpoint for the whole system, skip it and follow "One checkpoint for
     all levels" in `system.md`.

No explorer runs before the first yes, except on the way to that one
checkpoint for the whole system.

## Rules for every ticket

Each playbook writes its tickets by `ticket-rules.md`. Read it before
drafting a commitment, not after.

## Handing over

**Hand over** is one step with two parts, done together in one tracker
update: move the ticket to the status the config maps to `ready` (such as
Todo), and add the config's `Ready cue` label (such as `ready-for-dev`).
Read the ticket back and check that both are there. A ticket with only one
of the two is not handed over. When the config has no `Ready cue`, or it
says `none`, move the status alone and say so in one line.

Hand over only a ticket that `create-task` wrote in full and whose
commitment has the person's yes. Never a stub: it stays in `backlog` with no
cue.

A `setup` ticket and the human QA pass ticket are a person's work: never hand
one over and never give it the cue. A `setup` ticket may still move to the
`ready` status when the person can start it.

Before every checkpoint from level 2 down, run `scripts/graph` and
`scripts/shape-check` on the plan, and include what they print. `plan.md` says
what the plan holds and what each flag means. A playbook that ends in one
ticket has no plan and runs neither.

## Anti-patterns

- Work below a level that has no yes, in a `system`, when the person did not
  ask for one checkpoint for the whole system
- A second yes asked for in small work
- Two questions in one message at level 0
- A video nobody asked for
- A full ticket for work that cannot start yet
- A ticket or stub that advances no north star criterion
- Anything but one diagram of each required kind, none beyond them
- A playbook step that builds, branches or opens a PR
- The ready cue on a stub, or without the move to `ready`
- A question to the person that reading the code would answer
