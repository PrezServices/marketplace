---
name: create-project
description: >-
  Plan a body of work of three or more tickets as a graph cut for parallel
  work: find the seams, decide which foundations earn their own ticket, cut
  features vertically, record what each blocker waits for, check the graph
  with a script, draw the system and the waves on a Claude Whiteboard, then
  file every ticket through `create-task`. Use when asked to plan, break down,
  scope or file a project, an epic, a programme or a feature too big for one
  ticket, to add tickets to a project planned this way, or to re-plan one
  after a wave lands. For one ticket use `pstack-rails:create-task`. For a
  roadmap of external deadlines use `company-ops:create-roadmap`.
---

# Planning a project

A ticket waits only on what it needs. Tickets cut in the order someone
thought of them come out as a chain, and a chain is built by one agent at a
time however many are free. This skill cuts the work so that most tickets can
start as soon as a small first wave lands, and leaves a picture in the
tracker of what can start today.

One rule decides every cut: **slice horizontally only what is shared, and
vertically everything else.**

**Tracker.** Read the **Tracker** section of `.pstack-rails/config.md`. When
its adapter is `none` (or missing), this workspace works without tickets: say
so in one line and stop. Otherwise read the adapter it names in
`${CLAUDE_PLUGIN_ROOT}/trackers/`. Every read, create, link and update below
goes through it.

## Input

$ARGUMENTS: a brief, a roadmap or whiteboard link, or the key of a container
to re-plan. A brief may be the one `vet-project` writes (it opens with
"# Brief:"). With the key of a container that is already planned, start at
step 11.

## 1. Say what the project is

Write the problem and the outcome in three to five sentences, after reading
the repos the work covers on current `main` (`git -C <repo> pull` first).
This opens the project description. With no brief, the question below comes
before the reading.

**With a `vet-project` brief**, take the problem and the outcome from its
Problem and Narrowest wedge, keep its Premises and Kill line for step 10,
and ask none of what it already answers.

**With no such brief**, ask once, as the whole of your first reply, and wait
for the answer before reading or planning anything: "Before I plan this:
what is the evidence that it is worth building now, and what result would
make you stop? I can run `/pstack-rails:vet-project` first if you want to
test that." Then go on, whatever the answer says: no answer is too thin to
plan from. An answer with content goes into the opening sentences. When the
person asks for the check, follow
`${CLAUDE_PLUGIN_ROOT}/skills/vet-project/SKILL.md` and come back with its
brief. Never start that skill unasked, and do not ask this question on a
re-plan.

**Explorers.** Once that question is answered (when it applies) and the
repos are pulled, and before drafting the plan, send explorers for the facts
the tickets depend on.

- Split the work by repo or area, one explorer each, at most 3, all started
  in one message. With more than 3, group them so that 3 cover all. With
  one, start one.
- Each is an `Explore` agent on the model of the `how explorer` line in the
  project's `.claude/rules/pstack-models.md` (`sonnet` when the line is
  missing), always at `effort: high`, whatever that line says. Its brief says
  not to edit files.
- It returns the existing helpers, contracts, rates and limits, each with a
  path and line. What it looked for and did not find is listed as not found,
  never guessed.

The facts go in the draft, and later in each ticket's Tech decisions. Open
the cited line before a fact goes into a ticket (`create-task`, "Verify
before asserting"). Explorers run once per project draft.

## 2. List the seams

A seam is a place where two parts meet: an API contract, a port, a table, an
event, a tool registry, a UI shell, a file format. For each seam write its
two sides and what crosses it. Seams are where parallel work joins up later,
so each one gets an owner in step 4.

## 3. Decide the foundations

Walk the six kinds. Each is a candidate for its own ticket, nothing more.

| Kind | Example | Ticket `kind` |
| --- | --- | --- |
| Scaffold | repo, local verify command and pre-push gate, a deploy from empty | `scaffold` |
| Infrastructure | DNS, a queue, a bucket, credentials, a console app | `setup` when only a person can do it, else `scaffold` |
| Database schema | tables several features read or write | `contracts`, only when the data shape is decided |
| Abstractions | ports with in-memory fakes and contract tests, a tool registry, a UI shell | `contracts` |
| Test harness | fixtures, seeded data, test identities, a leak or security suite | `contracts` |
| Verified core | a proved rule set other parts call | `core` |

A candidate gets its own ticket only when all three hold:

1. Two or more tickets consume it.
2. It can be proven on its own, with no feature built.
3. It is a bottleneck by nature: a long lead time, a wait on a person, or a
   file many tickets would edit.

A candidate that fails any of the three stays inside the first feature that
needs it. One ticket per layer rebuilds the chain one level down.

When the data shape isn't decided, there is no schema ticket: each feature
owns its tables in its own timestamp-named migration.

## 4. Cut the tickets

| `kind` | What it is | May block many tickets |
| --- | --- | --- |
| `setup` | Work only a person can do: a console, a credential, a decision | yes |
| `scaffold` | Repo, verify command and pre-push gate, deploy path | yes |
| `contracts` | The seams: schema, ports with fakes, registry, shell, fixtures | yes |
| `core` | Shared logic proven on its own | yes |
| `spike` | A question answered by a prototype | yes |
| `feature` | One behaviour a user can see | no |
| `integration` | Fakes swapped for real parts, the end-to-end check, stage QA | no |
| `docs` | Recipes, guides, `AGENTS.md` | never blocks anything |

- **Features are vertical.** One per behaviour a user can see, each built
  against the seams and their fakes, each provable alone.
- **Every seam has one owner**, a `contracts` ticket or the first feature
  that needs it. The owner ships the fake with the seam, so the other side
  starts as soon as the owner lands.
- **Each ticket owns paths.** Write them in the ticket's Tech decisions; the
  rest of the project's paths go in its **Do not touch**. Two tickets in the
  same wave never own the same path. A file many tickets would edit (a route
  table, a migration journal, a registry) is split to one file per ticket by
  the `contracts` ticket.
- **A scaffold ticket sets up local verification, not CI.** Its Tech decisions
  name the repo's verify command (suite, lint, typecheck and any formal or
  mutation check) and `.githooks/pre-push` with `.githooks/install`, which
  refuse a push of a commit that has not passed it. Its workflows only deploy,
  migrate or release: no verification workflow, no PR check job, no
  `schedule` trigger. Its acceptance criterion is behaviour: a commit that
  fails the verify command cannot be pushed.
- **A person's work is its own `setup` ticket**, never a step inside a build
  ticket. Only the tickets that need what it produces wait for it. That is
  work, not a check: a `setup` ticket such as provisioning a credential stays
  its own ticket, whatever the rule below says.
- **A build ticket carries only checks a session can run.** Its acceptance
  criteria and QA cover only what a coding session can verify on its own.
  Every check only a person can do goes in the project's one **human QA pass**
  ticket, never in a build ticket. Sort each check with this table:

| Needs | Human-only | A session can run it |
| --- | --- | --- |
| A test account a session holds a token or cookie for (`kf-*` style) | no | yes |
| Tests, scripts, a local database, a dev deploy, read-only production checks | no | yes |
| A sign-in that hits Google phone verification or any second factor on a person's device | yes | no |
| A real host app with a connector (claude.ai, Cursor, ChatGPT) | yes | no |
| A real phone, a real payment, a real card or bank | yes | no |
| A step in an owner's console (Google Workspace admin, a registrar, a bank) | yes | no |
| Anything not listed | ask: can a session run it today with what it holds? If not, human-only | |

- **The riskiest thing nobody has proven is a `spike`**. It waits for
  nothing but a `setup` ticket whose credential it cannot run without.
- **Titles say what the ticket delivers.** "Name 1, Name 2, Name 3" is a
  chain written down: cut again.

## 5. Write the graph

One JSON plan, kept in the session's scratch folder until the tickets exist:

```json
{"tickets": [
  {"key": "A", "title": "Repo and gates", "kind": "scaffold", "blockedBy": []},
  {"key": "B", "title": "Sync", "kind": "feature",
   "blockedBy": [{"key": "A", "artifact": "deploy path"}]}
]}
```

`key` is a short label until the ticket has a tracker key.

A blocker goes in only with its **artifact**: the thing from that ticket this
one cannot start without, such as "the `Store` port and its fake" or "the
bot's token". "Comes first", "same area" and "builds on" are not artifacts.
When you cannot name one, there is no blocker. A blocker in another container
counts and is written the same way, with that ticket in the plan.

## 6. Check it

```sh
"${CLAUDE_PLUGIN_ROOT}/scripts/graph" < plan.json
```

It prints the waves, the depth (waves), the width (the largest wave), the
critical path and the flags.

| Exit | Meaning | Do |
| --- | --- | --- |
| 0 | No flags | Go on |
| 1 | Flags | Re-cut to clear each one. A flag that stands is shown to the user in step 8 with its reason |
| 2 | A cycle, an unknown or duplicate key, an unknown kind, or JSON that is not a plan | Fix the plan |

| Flag | Usual re-cut |
| --- | --- |
| `chain` | Find the seam between two neighbours on the critical path, give it an owner with a fake, and let both build against it |
| `narrow` | The same: nothing can run side by side |
| `fan-out` | Move what the others wait for out of that feature into a `contracts` or `core` ticket |
| `docs blocks` | Remove the blocker. What the build needs from the docs ticket is a contract: put it in a `contracts` ticket |
| `no artifact` | Name the artifact, or remove the blocker |
| `late setup` | Remove the blocker, so the person can start on day one |

Never clear a flag by merging tickets to change the count, or by relabelling
a `feature` as a foundation.

## 7. Plan the person's time

List every step only the user can do: each `setup` ticket, each decision, and
the human QA pass at the end of each wave. A `setup` ticket waits only on
another `setup` ticket, so the person's work starts today.

QA is one human QA pass per wave, cleared in one sitting at the end of the
wave, never one QA run per ticket. Every human-only check of the wave's
tickets (step 4) is already in the project's pass ticket, so a wave of five
tickets ends in one sitting, not five. When a wave's checks are more than the
user takes in one sitting, ask how many they take, split the checks into
batches of that size, and say so in the plan.

Tickets in wave 3 or later that depend on a `spike` are filed as **stubs**:
Problem statement, Context, Goals, Non-goals and Acceptance criteria, with
"Design after <KEY> lands" as the whole of Functional requirements. They are
completed in step 11.

## 7b. Attack the draft

First write the draft out: next to the JSON plan, each ticket's goals,
acceptance criteria, owned paths, and blockers with their artifacts. Full
bodies wait for step 9.

Then read `<pstack>/skills/interrogate/SKILL.md` (`<pstack>` is the path the
session orders give; the Skill tool refuses this skill) and follow it on the
draft, with the models and efforts of the `interrogate reviewers` line in the
project's `.claude/rules/pstack-models.md`. Where it differs from this step,
this step wins:

- Reviewers are `general-purpose` agents. Each prompt names the absolute path
  of that `SKILL.md`, or this plugin's hook refuses the spawn.
- The draft is not a repo change. Each reviewer keeps its notes in its own
  scratch folder, not a git worktree, and edits nothing in the repos.
- Each gets the draft, the project's intent, the explorer facts and the
  output of `scripts/graph`.
- Its brief, in place of that skill's, asks for a table of findings of four
  kinds:

| Kind | What it is |
| --- | --- |
| Missing seam | Two tickets meet at a contract, table, event or file that no ticket owns |
| Hidden dependency | A ticket needs something another ticket produces, and no blocker says so |
| Uncheckable criterion | An acceptance criterion an agent can't check within that ticket's own scope |
| Ticket likely to grow | A ticket whose goals, paths or criteria point to more than one small PR |

The brief also has each finding quote the draft line it attacks and give
evidence from the current repos or `scripts/graph`: a file and line, or a
command and its output. That evidence stands in for the failing run that
skill asks for, and a finding without it is dropped. Fix each of the others
in the draft, or reject it with a one-line reason. After a fix that changes
the graph, run `scripts/graph` again.

**The human QA pass ticket is left alone.** It is the ticket that will carry
the config's `Human QA label`, such as `ready-for-andres`. With no such label,
or `none`, it is the ticket with "human QA pass" in its title. Keep it in the
draft, marked as excluded, so a build ticket that names it in its Non-goals
still makes sense. The brief says its criteria are for a person, and to report
nothing against it under any of the four kinds, "Uncheckable criterion" above
all. Drop any finding still reported against it: leave the ticket as it is,
and don't list the finding under **Critique findings** in step 8.

Every other ticket keeps all four checks. A human-only criterion on a build
ticket is still an "Uncheckable criterion", and moving that check to the pass
ticket is a valid fix. That is the one way the critique adds to the pass
ticket.

The critique runs once per project draft. One re-check is allowed, only when
the fixes added, removed or split a ticket, moved a seam to another owner, or
added or removed a blocker. Never run it a third time. A finding still open
after the re-check is shown to the user in step 8.

## 8. Show the plan

Required for three or more tickets, in this order:

1. The problem and outcome from step 1.
2. **The whiteboard**: one Claude Whiteboard artifact titled "<project>:
   plan", made with the Artifact tool's Whiteboard type and filled by the
   instructions that type returns. Give the user its link. It has two
   sections:
   - **System**: a block per part, an arrow per flow of data, and each seam
     labelled with the ticket that owns it.
   - **Waves**: a column per wave, a block per ticket (key, kind, title),
     and an arrow per blocker labelled with its artifact. `setup` tickets
     are marked as the person's. Which wave a ticket sits in comes from
     `scripts/graph`, never from judgement.
3. **The wave summary**: the output of `scripts/graph`, pasted as printed.
4. One line per ticket: key, kind, title, and "waits for <KEY>: <artifact>"
   for each blocker.
5. The person's steps from step 7.
6. Each flag that stands, with its reason.
7. **Explorer facts**: one line per fact, with its reference.
8. **Critique findings**: each finding, then fixed, rejected and why, or
   still open. With none, "no findings".

When the user asked for the project in this session and no flag stands, the
ask is the yes: go on. A plan with a flag waits for the user's answer on each
one. File nothing before that. An open finding adds no wait of its own.

When the session has no Whiteboard type, draw both sections as ASCII in
fenced blocks, say so, and put them in the project description in step 10.

## 9. File it

Create the container, or reuse the one named. Check it is open.

File each ticket through `${CLAUDE_PLUGIN_ROOT}/skills/create-task/SKILL.md`,
wave by wave, so a blocker has its key before the ticket that waits for it.
On top of that skill's sections:

- **Context** gains a `**Blocked by**` list, one line per blocker:
  "<KEY>: <artifact>". A ticket with no blockers says "**Blocked by:**
  nothing. It can start now."
- **Tech decisions** names the paths the ticket owns, and **Do not touch**
  names the rest of the project's paths, as in step 4.
- **Acceptance criteria stay inside the ticket.** Each acceptance criterion
  MUST be verifiable within that ticket's own scope and owned paths, against
  what exists on `main` plus that ticket's diff, before the ticket can be Done.
  - **Foundational and layer tickets** (`scaffold`, `contracts` and `core`:
    schema, migrations, a shared library, a template, a storage module) never
    carry a production end-to-end criterion that needs routes, sign-in, UI, or
    a downstream app that a later ticket builds. On that ticket, each
    criterion says what is verified locally (unit and integration tests, a
    local database, a TLA+ model or other proof) and, when one applies, the
    read-only production check it can make (for example, the migrated tables
    and seed rows are present after the deploy).
  - **The cross-layer production end-to-end check** goes in the acceptance
    criteria of the later `feature` or `integration` ticket that ships the
    route, sign-in, UI, or integration that makes it drivable, never on the
    foundational ticket. Name that ticket in the foundational ticket's
    Non-goals when it is known.
  - **Check before filing.** For each ticket ask: "Can the session
    implementing only this ticket pass every acceptance criterion in full
    without touching out-of-scope paths or waiting on a future ticket?" If
    not, split the criterion or move it to the ticket that can pass it.
- **Human-only checks go to the pass ticket.** No ticket's acceptance
  criteria carry a human-only check (the table in step 4). Each build ticket
  keeps the autonomous form of that check and names the pass ticket in its
  Non-goals. The project has one pass ticket, described by `create-task`
  ("The pass ticket"): search the container by its title first and add the
  checks to it, or create it when missing, with the config's `Human QA label`.
  File it after the build tickets, and update it in a re-plan when a ticket's
  checks change. Its acceptance criteria give, for each check, the exact
  prompt or step to type, the account and the expected line or screen. With no
  `Human QA label` in the config (missing or `none`), say so in one line and
  file it without a label.
- The ticket's own diagram (ASCII, by `create-task`'s rules) shows its part
  of the system and the seams it meets, and Context links the whiteboard.

Then link each blocker with the adapter (`blocks`), and replace the labels
with the tracker keys in the plan and on the whiteboard.

A re-plan of an existing container changes its tickets and blockers only on
the user's yes, shown as a list of each change first.

## 10. Write the project description

The plan lives where anyone opening the project sees it first:

| Adapter | Where |
| --- | --- |
| `linear` | The Project's description |
| `jira` | The Epic's description |
| `github-issues` | The parent issue's body, or the milestone's description |

When the adapter cannot write there, file a ticket titled "<project>: plan"
in the container, put the plan in it, and say so.

```
<problem and outcome>

Plan on a whiteboard: <whiteboard link>

## Premises

1. <statement>

## Kill line

By <YYYY-MM-DD>, if <test> is not true, stop or change direction.

## Waves

<output of scripts/graph, with tracker keys>

## Blockers

| Ticket | Waits for | Artifact |
| --- | --- | --- |

## The person's steps

<each setup ticket, decision and QA batch>
```

**Premises** and **Kill line** are copied from the `vet-project` brief. A
project planned without one has neither section.

Run `scripts/graph` once more with the tracker keys and paste that output.
A wave list typed by hand is wrong by the second edit. Share the whiteboard
with whoever can open the project, or say that the user must.

## 11. Keep it true

Three skills run this step, so nobody has to remember it: `ship-task` when a
ticket of the project reaches `done`, `create-task` when a ticket is filed
into it, and this skill when asked to re-plan. `curate-task` re-tests the
blockers of the one ticket it curates. This step starts no explorers and no
critique.

**Before anything else**, when the project description has a **Kill line**
or **Premises**: if today is after the kill date, or what landed contradicts
a premise, stop and ask the person whether to continue with a new date or a
reworded premise, or to stop the project. Change nothing until they answer,
and change neither section by yourself. A description with neither section
skips this check.

1. Rebuild the JSON plan from the tracker: every open ticket in the
   container, each open ticket outside it that blocks one of them, its kind,
   and its blockers with the artifact from its `**Blocked by**` list. Done
   tickets leave the plan, and so does a blocker that is done.
2. Run `scripts/graph`. Handle its exit as in step 6.
3. Replace the **Waves**, **Blockers** and **The person's steps** sections
   of the project description. They cover open work only. On the same whiteboard, move the tickets to their new waves,
   mark the done ones, and redraw the System section when a seam moved.
   Never start a second whiteboard for the same project.
4. Complete each stub whose spike landed, through `create-task`.
5. Test each remaining blocker against what landed: does the ticket still
   need that artifact? Remove one that fails, on the user's yes.

Done when the open blockers in the tracker, the `**Blocked by**` list of
each open ticket, the project description and the whiteboard say the same
thing. A done ticket keeps its links and its text as history.

## Anti-patterns

- A blocker with no artifact
- A ticket per layer: "schema", then "API", then "UI"
- A docs ticket that anything waits for
- A person's console work buried in a build ticket
- Two tickets in one wave editing the same file
- Waves placed by eye, not from the output of `scripts/graph`
- A second whiteboard for a project that has one
- Every late ticket designed in full before the spike it depends on lands
