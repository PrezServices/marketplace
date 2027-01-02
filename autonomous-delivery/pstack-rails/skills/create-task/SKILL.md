---
name: create-task
description: >-
  Write or rewrite a task or sub-task in the workspace's tracker so pstack
  can build it without guessing: seven fixed sections, facts and required
  changes only, values spelled out, tables for mappings, and acceptance
  criteria that are tests. Use when asked to file, write or open a ticket or
  issue, update one whose scope changed, slice one ticket into sub-tasks,
  or clean up a ticket that describes a design that no longer holds. To plan
  work of three or more tickets use `pstack-rails:shape`. To build a filed
  ticket use `pstack-rails:implement-task`.
---

# Writing a task

The reader is pstack, picking the ticket up through `implement-task` with no
context beyond the ticket. Everything it needs to plan the work is in it;
nothing that leaves what it does unchanged is.

The ticket has two halves. **Goals, Non-goals and Acceptance criteria** are
the commitment: what gets delivered and how anyone can tell. pstack builds to
them and doesn't change them. **Functional requirements and Tech decisions**
are the starting design: the best current answer to how, which pstack may
revise as it learns the code, writing each change back into the ticket.

**Tracker.** Read the **Tracker** section of `.pstack-rails/config.md`. When
its adapter is `none` (or missing), this workspace works without tickets:
say so in one line, offer to take the request straight to
`/pstack:poteto-mode`, and stop here. Otherwise read
the adapter it names in `${CLAUDE_PLUGIN_ROOT}/trackers/`. Every create, read,
update, link and transition below goes through that adapter.

## Filing mode

Only when the request names a shape folder, and then only after
`"${CLAUDE_PLUGIN_ROOT}/scripts/shape-filing" start <folder>` succeeds: it
checks that the folder's stamp has a logged yes. When it exits with anything
but 0, stop, report what it printed and create nothing. The rest of this skill
holds as written except where this section says otherwise. With no shape
folder, none of this section applies and the skill behaves as written below.

**Read** the folder's `facts.md`, `checkpoint.md` and `plan.json` (when there
is one), `shape`'s `ticket-rules.md`, the config's **Tracker** section and the
adapter file (the one the request names, when it names one). Paths and facts
come from the folder: start no explorer and no helper, and read no repo. What
the folder does not hold is written as not known, never guessed.

**No second yes.** The folder's yes covers every ticket. Never start `shape`
or `next-wave`: the planning session owns the plan.

**Do the lines `start` printed, in order.**

| Line | Do |
| --- | --- |
| `create container: <name>` | Create the container with an empty description. Its ticket name is `container` |
| `find, then create container: <name>` | List the containers. One with exactly that name, or one the line gives after `or:`, is it. Else create it |
| `create <ticket>: <title>` | Create the ticket. No search for it first |
| `find, then create <ticket>: <title>` | List the container's tickets, or with no container the team's, open and closed, once. One with exactly that title, or one the line gives after `or:`, created since `started:`, whose key `filed.json` does not already hold, is this ticket: set what it lacks. Else create it |
| `update <KEY> (<ticket>): <title>` | Send the whole body and the fields once |
| `done <ticket>: <KEY>` | Nothing: that ticket is filed |
| `description: ...` | Write the container's description, after the last ticket |

A title after `or:` is one an earlier yes gave the ticket. A ticket or
container found under it gets the current title and the whole body.

**A status never goes back.** A ticket whose status is past the one the `File:`
table sets (started, in review, done or cancelled) keeps it: report it. This
holds on an `update`, on a ticket you found and at the read-back.

A `File: pass` ticket is found by its title alone, whatever its age and
whatever `filed.json` holds. It is the container's open pass ticket, as "Find it
first" tells it from a ticket that only mentions the human QA pass. When it
exists, found by title or named by an `update` line, read it, add the checks it
lacks, keep what it holds and send all of it. A done or cancelled one is never
it. When a `find, then create` line meets only such a ticket, create a new one.
When an `update` line names one, add nothing to it and save no key for it
(`scripts/shape-filing` will not let you replace the key). Report that its entry
in `facts.md` needs its `Key:` removed under a new yes, and a new entry label
(such as `Q2` for `Q`) when an earlier yes filed that label. Its title can stay.
Go on with the lines left that do not need it, but leave `done` unrun: the
script refuses it anyway while a key is missing. `start` prints the pass ticket
last, so in this mode a build ticket names it by its title.

Right after each create or update, and after a ticket you found, and before
the next one, save its key:

```sh
"${CLAUDE_PLUGIN_ROOT}/scripts/shape-filing" key <folder> <ticket> <KEY>
```

Run each `key` in a command of its own, since a save can take half a minute:
never batch several tickets into one script. When it says the key is not on
origin, go on: the next save pushes it. When it refuses, stop and report.

**Each ticket** is created once, with its full body. It has the seven
sections and takes its title verbatim from `facts.md`. Goals, Non-goals and
Acceptance criteria are the entry's. The other sections come from the entry's
Paths and Known facts and from the North star and Big picture above the
tickets. One create call holds the body, labels, status, assignee, container
and blockers. What the adapter's create cannot set goes in the very next call.
An entry with a `Parent:` line is a sub-task of that ticket: the create call
sets it as the parent.

| `File:` | Body | Status | Label |
| --- | --- | --- | --- |
| `full` | Full | `ready` | the `Ready cue` |
| `stub` | "Design when its turn comes" as Functional requirements, no Tech decisions | `backlog` | none |
| `setup` | Full | `ready` when nothing blocks it, else `backlog` | none |
| `pass` | Full | `backlog` | the `Human QA label` |

`ready` and the cue in the create call are the hand-over.

**Blockers** are those of the ticket's row in `plan.json`. A ticket with no row
there takes the `**Blocked by**` lines of its entry. Each goes in Context under
`**Blocked by**` with its artifact and its tracker key, and is linked. The key
is the entry's `Key:` line, the one in `filed.json`, or the one you saved;
`scripts/shape-filing plan <folder>` prints the plan with them. A ticket you
name before it has a key is named by its title.

**Checks.** Of "Before filing", run these once for all the tickets, before the
first create: one search for duplicates (a ticket someone else made that
already covers one of these stops that ticket, and is reported), the container
is open, the assignee, and no human-only check in a build ticket.

**The description**, only when `start` printed its line: write it once, whole,
as `${CLAUDE_PLUGIN_ROOT}/skills/shape/plan.md` lays it out, from `facts.md`
and from `"${CLAUDE_PLUGIN_ROOT}/scripts/shape-filing" plan <folder>` piped to
`"${CLAUDE_PLUGIN_ROOT}/scripts/graph"` (and `graph --mermaid` when the
description holds a waves diagram). Keep the other sections an existing
description has. One with no north star table keeps its opening and gets only
**Waves**, **Blockers** and **The person's steps**.

**Read back once**, when every ticket is filed: ask only for status, labels and
blockers, and fix what differs.

**Last**, after the description and the read-back:

```sh
"${CLAUDE_PLUGIN_ROOT}/scripts/shape-filing" done <folder>
```

It refuses while a ticket has no key. A run that does not reach it did not
finish.

**Reply:** each ticket's key, what differed, and what is missing and why.

## Two rules that override everything else

### 1. Current design only

Write the description as if the current design were the only one there had
ever been. When scope changes, **replace** the outdated sections in place;
the tracker's history keeps the old text. Dated decision headers, "supersedes
the original scope", narrated alternatives and incident tallies all belong to
the history, never the description. A superseded design left in writing
invites someone to build it.

The one exception is a **rejected approach that is still tempting and still
wrong**. Keep it in Tech decisions, as a rule: "Refunding before the meter
closes is wrong because it creates a double-payment path." That is a
constraint, not history.

### 2. Sentences in prose

Write the sentence: "When the request carries `codes`, the handler calls the
code-keyed lookup." Arrows and set symbols (`->`, `∈`, `≥`) are ambiguous in
prose ("maps to", "then", "returns"?), so they live only inside code, SQL,
type signatures and diagrams, where they are the notation.

## The seven sections

Every task and sub-task has these, in this order, all required. The only extra
section is **Slicing**, after Tech decisions, when this ticket's own work
spans more than one PR.

```
## Problem statement
## Context
## Goals
## Non-goals
## Acceptance criteria
## Functional requirements
## Tech decisions
## Slicing                                    (only when more than one PR)
```

**Problem statement**: the gap as it stands today, in two or three
sentences. What the system cannot do, not the story of finding out.

**Context**: what a reader needs to place the work:

- **What we build**, in the fewest precise words: endpoint and body, event
  name and payload, screen and the vocabulary.
- **Repos covered**, by name, each with what changes there: "`api` (new
  route and migration), `web` (screen and query hook)". Name the one repo
  when there is one. A sub-task names only those of its parent's repos that
  its slice touches.
- **References**: ticket keys with one clause each, then knowledge-base pages
  and PRs.
  Real relationships between tickets are tracker links.

**Goals**: what the ticket commits to, as outcomes, in a short list.

**Non-goals**: what it does not attempt, each naming the ticket that owns it.

**Acceptance criteria**: the observable outcomes pstack proves before the PR
lands and again on each stage the change deploys to, production last, and
anyone can check on the shipped behaviour. Each bullet is a test someone can write, phrased as behaviour a
person sees (a customer, an operator, a screen) in domain words, even for a
backend-only ticket. Endpoints, status codes, field and table names, flags,
retry counts and test data belong in Functional requirements; the criterion
tests the behaviour they produce. Mechanical gates (suite, lint, typecheck)
go in Tech decisions.

**Every criterion is provable within this ticket.** Each acceptance criterion
MUST be verifiable within the ticket's own scope and owned paths, against what
exists on `main` plus this ticket's diff, before the ticket can be Done.

- **Foundational and layer tickets** (schema, migrations, a shared library,
  a template, a storage module) never carry a production end-to-end criterion
  that needs routes, sign-in, UI, or a downstream app that a later ticket
  builds. On that ticket, each criterion says what is verified locally (unit
  and integration tests, a local database, a TLA+ model or other proof) and,
  when one applies, the read-only production check it can make (for example,
  the migrated tables and seed rows are present after the deploy).
- **The cross-layer production end-to-end check** goes on the later ticket
  that ships the route, sign-in, UI, or integration that makes it drivable.
  Name that ticket in this ticket's Non-goals when it is known.
- **Check before finalizing.** For each criterion ask: "Can the session
  implementing only this ticket pass every acceptance criterion in full
  without touching out-of-scope paths or waiting on a future ticket?" If not,
  split the criterion or move it to the ticket that can pass it.

| Leaks the implementation | Behavioural |
|---|---|
| `POST /tips` with `amount: 0` returns 422 | A tip of zero is refused with a message saying so |
| A second `stop` within 3 s returns 409 | When someone taps stop twice, the session ends once and they are charged once |

**A build ticket carries only checks a session can run.** Its acceptance
criteria and QA cover only what a coding session can verify on its own: tests,
scripts, test accounts the session holds a token for, dev deploys and
read-only production checks. A check only a person can do never goes in the
build ticket. It goes in the container's **human QA pass** ticket. That is the
person's QA: the owner clears it at the end of a wave, in one sitting per wave,
never one per ticket. The session still QAs each build ticket on every stage.
The build ticket closes on what was proven and names the pass ticket. This rule
is about build tickets only: a `setup` ticket is a person's work, and the pass
ticket is made of human-only checks.

| Needs | Human-only | A session can run it |
| --- | --- | --- |
| A test account a session holds a token or cookie for (`kf-*` style) | no | yes |
| Tests, scripts, a local database, a dev deploy, read-only production checks | no | yes |
| A sign-in that hits Google phone verification or any second factor on a person's device | yes | no |
| A real host app with a connector (claude.ai, Cursor, ChatGPT) | yes | no |
| A real phone, a real payment, a real card or bank | yes | no |
| A step in an owner's console (Google Workspace admin, a registrar, a bank) | yes | no |
| Anything not listed | ask: can a session run it today with what it holds? If not, human-only | |

- **The pass ticket.** There is one open pass ticket per container at a time,
  titled "<Project short name>: human QA pass (<first name of the person who
  clears it>)", in `backlog`, with the seven sections and the label from the
  **Tracker** section's `Human QA label` line. Its acceptance criteria are the
  human-only checks. Each one gives the exact prompt or step to type, the
  account to use, and the expected line or screen, so the owner can paste it.
  Each names the build ticket it belongs to, by its title until that ticket has
  a key.
- **Find it first.** Before filing a build ticket whose work has a human-only
  check, find or create the pass ticket, then name it in that build ticket's
  Non-goals. To find it, search the container's open tickets for the config's
  `Human QA label` plus "human QA pass" in the title, in any spelling of the
  project or the person, not only the exact title. An open ticket without the
  label is it only when its title has the pass ticket's own form,
  "<project>: human QA pass (<person>)", in any spelling: give it the label when
  the config names one. A title that only mentions the human QA pass, such as
  that of a `setup` or build ticket, is another ticket. When one is found, add
  the check to it. When there is none, create it. Never make a second open one.
  A done or cancelled pass ticket is never reused or reopened: its wave is
  closed, so the next wave gets a new one. A ticket with no container searches
  the team's open tickets the same way, and matches the project's name too,
  since other projects' pass tickets are in that list.
- **Keep the autonomous form.** When a build ticket's behaviour also has a
  human-only check, the ticket keeps the form of that check a session can run
  (for example, the verdict proven from data and tests) and names the pass
  ticket in its Non-goals. Moving a check out never drops what a session can
  still prove.
- **No label configured.** When the Tracker section has no `Human QA label`
  line, or it says `none`, say so in one line, file the pass ticket without a
  label, and still keep the check out of the build ticket.

**Functional requirements**: open with a **technical brief** of a handful of
lines: the approach, the touchpoints (module, route, table, cache,
queue), the data sources, and what is already known rather than guessed.
Then the requirements, numbered. When writing the brief shows the approach
isn't known yet, say so in the ticket and leave it to pstack.

**Tech decisions**: what is known about how, so pstack starts from it rather
than rediscovering it:

- **Codebase facts**: paths with line numbers, columns, enum members, cron
  rates, helpers. Each one read before it is written; a wrong fact costs more
  than a missing one.
- **Reuse from <KEY>**, when extending shipped work.
- **Access patterns**, when the work reads or writes stored data: the key or
  index each one uses, how often it runs, what it touches.
- **Decisions** made so far, with the reason for each.
- **Do not touch**: paths, not concepts.
- **Gates** the PR passes, as the repo's `CLAUDE.md` and its verify command
  name them (`make verify`, run locally and enforced by `.githooks/pre-push`).
  Never a CI job: Actions runs deploys, migrations and releases only.

Leave out what isn't known rather than guess; it's pstack's to work out.

Each line lives in exactly one of Acceptance criteria (what gets proven), the
technical brief (what the plan assumes) and Tech decisions (what is known
about how).

**Slicing**: one line per PR of this ticket, with its sub-task's key and
what it waits for: "waits for <KEY>: <artifact>", the thing from that slice
this one cannot start without, or "can start now". Slices that wait on
nothing are built side by side. List them in merge order only where one
waits on another: the order someone thought of them is not a dependency.

## One ticket, or a project

This skill writes one ticket. Hand the request to
`${CLAUDE_PLUGIN_ROOT}/skills/shape/SKILL.md`, and say that you did, when any
of these holds:

- the work needs three or more tickets, each with its own goals and
  acceptance criteria. Slices that share this ticket's criteria stay here as
  sub-tasks, however many can run side by side;
- the slices meet at a seam (a contract, a schema, a shared file) that needs
  an owner before they can be built apart;
- you are about to number titles ("Name 1", "Name 2").

**A ticket filed into a planned project.** When the container's description
has a **Waves** section, the ticket joins that plan:

- In filing mode none of the steps below run.
- Each blocker goes in Context under `**Blocked by**`, one line per blocker:
  "<KEY>: <artifact>", the thing from that ticket this one cannot start
  without. A blocker you cannot name an artifact for is not a blocker.
- Before filing, run steps 1 to 5 of
  `${CLAUDE_PLUGIN_ROOT}/skills/shape/playbooks/next-wave.md` with the new
  ticket in the plan. A flag the ticket adds is shown to the user, and the
  ticket waits for their answer. Its step 6 applies what a yes at step 5
  agreed.
- After filing, run its step 7 in the same session, so the waves come back
  redrawn, in the description and on the project's diagram, with the new
  ticket in them. Show them.
- However that run ends, filed or not, finish with its step 8.
- When `next-wave.md` or `system.md` is what called this skill, that run
  already holds the plan: run none of those steps and start no second run.
- A yes the person already gave this ticket in a `shape` checkpoint stands:
  ask again only when the ticket stops the wave being routine.
- A stub that `shape` files for later work is the one exception to the seven
  sections: its Functional requirements is the line "Design when its turn
  comes", it has no Tech decisions yet, and its Context names the north star
  criterion it advances.

## Values, not shapes

A ticket that names a field without saying what goes in it is incomplete. If
the implementer would have to invent a string, it isn't done.

- A state vocabulary is a **table**: every state, its meaning, its flags, and
  the fallback row for an unrecognised value.
- A field described as "a sentence" gets **the sentence**, in the language the
  user will read it in.
- A response shape is written out, with which fields are null when.
- A mapping of three or more cases is a **table with named columns**. Tables
  force dimensions apart that arrow lists silently mix.

## Diagrams

When the work wires two or more parts together (repos, a service and its cache, a
table and its readers, a write path and a read path, a deploy
order), the ticket carries an **ASCII diagram** of that wiring, in a fenced
block right after the technical brief. It shows the parts, the data between
them, which PR owns each arrow, whether each arrow runs per request, per
write or once, and the merge and deploy order when it matters. Labels are
plain words. The diagram is rewritten in the same edit as any scope change.
Skip it only for work inside a single unit.

## Verify before asserting

Every path, line number, function, column, enum value and cron expression
goes in only after reading it on current `main`
(`"${CLAUDE_PLUGIN_ROOT}/scripts/sync" <repo>` from the workspace root first).
Re-check anything a memory told you. Read the relevant pages
of the knowledge base the project config names first; a ticket that
contradicts it is a bug in the ticket.

**Explorers.** Every run of this skill outside filing mode starts explorers,
including a run for one repo or one area, and one whose area the session has
already read. Start them once the work is known to be one ticket ("One ticket,
or a project") and the repos are pulled, and before drafting. List the areas
the ticket changes, then run the explorers: one per area, at least 1 and at
most 3, all started in one message. An area is a part of the code that the
ticket changes and that has its own job, such as a module, a screen or a
scheduled job. Count parts, not repos: a ticket that changes two parts of one
repo has two areas, even when the repo is small. Code the ticket only reads or
calls is not an area of its own: the explorer of the part that uses it covers
it too. With more than three areas, start 3 and group the areas so that the 3
cover them all.

- Each is an `Explore` agent on the model of the `how explorer` line in the
  project's `.claude/rules/pstack-models.md` (`sonnet` when the line is
  missing), always at `effort: high`, whatever that line says. Its brief says
  not to edit files.
- It returns the existing helpers, contracts, rates and limits, each with a
  path and line. What it looked for and did not find is listed as not found,
  never guessed.

They run once per run of this skill, so sub-tasks and a human QA pass ticket
written in the same run reuse their facts. When the work turns out to be a
project after they ran, hand their facts over to `shape` with it.

The one exception: called from a `shape` playbook that already ran explorers
over the ticket's area, this skill starts none. It reuses those facts, and
reads the rest itself. Otherwise it starts its own.

## Before filing

Run these, then file. When the user asked for the work in this session, the
ask is the yes: file the ticket, give them the link, and go on. A ticket the
user did not ask for (an idea, a follow-up you found) is shown in full and
waits for a yes. Updating a ticket the user asked you to update never waits.
In filing mode the yes is the folder's, and only the checks its section names
run.

1. **Duplicates.** Search open and closed tickets by the component touched
   plus a domain keyword. Reuse what covers the work; mark superseded ones as
   duplicates, link them and close them. Report what the search found.
2. **Branches and PRs.** `git ls-remote --heads origin | grep -i <KEY>` and
   `gh pr list --search <KEY>` in each repo covered.
3. **The container's status.** New work goes only into a container that is
   still open; raise a closed one.
4. **Sprint or cycle.** Work started this session goes in the current one;
   work filed for later stays out. When unsure which, ask.
5. **Assignee.** The human driving the session, resolved through the adapter.
   Never unassigned, never the agent.
6. **Human-only checks.** No build ticket's acceptance criteria need a
   person's device, account or console. Each check that does is in the
   container's open human QA pass ticket, found or created first ("Find it
   first"), and the build ticket names that ticket in its Non-goals. This item
   does not apply to the pass ticket itself or to a `setup` ticket.

A filed ticket is ready to build once it carries the config's `Ready cue`,
when there is one. Then "implement <KEY>" hands it to pstack through
`pstack-rails:implement-task`. Where there is a cue, a person who asks to file
and build the ticket in the same session has given that yes: set the status
`ready` and the cue together. Otherwise the reply says the ticket has no cue
yet and how to get it: their yes to adding it, or `pstack-rails:shape` while
it is still an idea. Called from a `shape` playbook, its "Handing over" sets
both instead.

## Writing prose

- English, except inside strings being specified, which are in the language
  the user reads.
- Business words for business concepts, technical words for technical ones.
- A claim about behaviour carries the file and line that proves it.

## Anti-patterns

- A section explaining that the scope changed
- A field named but its values left to the implementer
- A mapping written as arrow lines instead of a table
- An unstated scope ("which repos?")
- Work that wires parts together with no diagram
- Gates in Acceptance criteria, or observable outcomes in Tech decisions
- Acceptance criteria written as API or storage tests
- An acceptance criterion this ticket cannot pass until a later ticket ships
  its route, sign-in, UI, or app
- A human-only check (a second-factor sign-in, a real host app, a real phone,
  a console step) written as an acceptance criterion of a build ticket
- Paths or line numbers written from memory
