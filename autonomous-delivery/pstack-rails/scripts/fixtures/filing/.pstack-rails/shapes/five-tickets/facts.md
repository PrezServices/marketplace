# Facts: five-tickets

Container: new "Roster sync"
Cost row: --project roster-sync --playbook system --level "Levels 0 to 3" --target 5

## North star

A school changes its class roster in its records system, and our tools keep
reading a copy that someone uploads by hand, days late. After this project
`roster-sync` copies the changes by itself and an operator can tell whether it
worked.

| # | Criterion | Measure | Baseline | Target | Guardrail | Proven by |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | A roster change reaches our store | Minutes from the change to the copy | 3 days | 30 minutes | No student appears twice or is lost | Rows of `sync_run` against the source's `updatedAt` |
| C2 | An operator can tell whether the last run worked | Minutes to tell | Not possible | 1 minute | The status page shows no student data | Opening `/status` |

## Big picture

`roster-sync` is one Cloudflare Worker with a D1 database. It exists as a
scaffold that answers `/healthz` only. A timer starts a run every 15 minutes.
The run reads the records API page by page from the saved cursor, applies each
page to the store in one batch, and saves how it ended. `/status` shows the
last run. The records system is outside the project and is only read.

### Diagram: container

```mermaid
flowchart LR
  source[Records API] -->|1 pages| reader[Reader B]
  reader -->|2 batches| apply[Apply C]
  apply -->|3 records| store[(Store A)]
  timer[Every 15 minutes D] --> reader
  store -->|later 4| status[Status page E]
```

## The person's steps

- Put the records API token in the Worker's `RECORDS_TOKEN` secret before D is
  checked in production.

## Tickets

### A: Roster record and store port

File: full
Repo: acme/roster-sync
Criterion: C1

#### Goals

- One record type that every part of the sync uses.
- One store port, with a fake that behaves like the real store, so B to E can
  be built apart.

#### Non-goals

- Reading the records system (ticket "Read the source roster page by page").
- Applying changes (ticket "Apply a batch of roster changes once").
- A status page (ticket "Show the last sync run to an operator").

#### Acceptance criteria

- A student saved and read back has the same id, name, class and state.
- Saving the same student twice leaves one student.
- The fake and the database store give the same answers to the same calls.
- A run that was saved is the one returned as the last run.

#### Paths

- `src/index.ts:8` is the Worker's entry and answers `/healthz` only.
- `src/env.ts:3` declares the bindings: `DB` (D1) and `RECORDS_TOKEN`.
- `migrations/0001_init.sql:1` creates no table yet.
- `package.json:9` runs the tests with `vitest run`; `Makefile:4` is `make verify`.
- New files go in `src/store/`: not found on `main`.

#### Known facts

- The records API gives each student `id` (string, stable), `fullName`
  (string), `classCode` (string, such as `5B`), `status` (`enrolled` or `left`)
  and `updatedAt` (ISO 8601, UTC).

| `state` in our store | Meaning | From source `status` |
| --- | --- | --- |
| `active` | In the class | `enrolled` |
| `left` | No longer at the school | `left` |

- A source `status` that is neither is refused and counted, never stored.
- `RosterRecord` is `{id, fullName, classCode, state, updatedAt}`.
- `RosterStore` is `get(id)`, `apply(records, cursor)`, `cursor()`,
  `saveRun(run)` and `lastRun()`. A student is never deleted.
- `RunResult` is `{startedAt, finishedAt, outcome, read, changed, refused}`, and
  `outcome` is `ok` or `failed`.
- Tables: `student` keyed by `id`, `sync_state` with one row for the cursor,
  and `sync_run` keyed by `startedAt`. `lastRun` reads one row by the key,
  newest first.
- Decided: D1 and no second database, because a school has at most 2,000
  students.
- Gate: `make verify`, run locally and enforced by `.githooks/pre-push`.

### B: Read the source roster page by page

File: full
Repo: acme/roster-sync
Criterion: C1

#### Goals

- Every change since the saved cursor is read, page by page.
- The records system's rate limit is never broken.

#### Non-goals

- Writing to the store (ticket "Apply a batch of roster changes once").
- Deciding when a run starts (ticket "Sync the roster every 15 minutes").

#### Acceptance criteria

- A roster of 450 students is read in three pages, each student once.
- When the records system asks to slow down, the read waits as long as it says
  and then goes on.
- A read that fails three times on one page stops and says which page.

#### Paths

- `src/index.ts:8` is the only entry point today.
- `src/env.ts:3` declares `RECORDS_TOKEN`.
- New files go in `src/source/`: not found on `main`.

#### Known facts

- `GET https://records.example.com/v1/students?cursor=<c>&limit=200` returns
  `{students: [...], nextCursor}`. `limit` is at most 200. The last page has
  `nextCursor: null`.
- The first run sends no `cursor`.
- The token goes in `Authorization: Bearer`, from `RECORDS_TOKEN`.
- The limit is 60 requests a minute. Over it the answer is 429 with
  `Retry-After` in seconds.
- A 5xx answer is tried again after 1, 2 and 4 seconds, then the read fails.
- `readRosterPages(cursor)` yields `{records, nextCursor}` and writes nothing.
- The record type comes from ticket A: `RosterRecord`.
- Tests use a fake of the records API in the repo, never the real one.
- Gate: `make verify`, run locally.

### C: Apply a batch of roster changes once

File: full
Repo: acme/roster-sync
Criterion: C1

#### Goals

- A page of changes lands whole or not at all.
- Applying the same page twice changes nothing the second time.

#### Non-goals

- Reading the records system (ticket "Read the source roster page by page").
- Deciding when a run starts (ticket "Sync the roster every 15 minutes").

#### Acceptance criteria

- Applying a page of new students adds each of them once.
- Applying the same page again changes no student and counts no change.
- An older version of a student never replaces a newer one.
- When writing a page fails, neither the students nor the cursor move.

#### Paths

- `migrations/0001_init.sql:1` creates no table yet.
- `src/env.ts:3` declares `DB`.
- New file `src/apply/applyBatch.ts`: not found on `main`.

#### Known facts

- `applyBatch(store, records, nextCursor)` returns `{changed, refused}`.
- A record changes a student only when its `updatedAt` is later than the stored
  one.
- D1's `batch()` runs its statements in one transaction, so the students and the
  cursor move together.
- A page holds at most 200 records.
- The port and its fake come from ticket A: `RosterStore.apply`.
- Retrying a page after a crash is normal, which is why applying is idempotent.
- Gate: `make verify`, run locally.

### D: Sync the roster every 15 minutes

File: full
Repo: acme/roster-sync
Criterion: C1

#### Goals

- A roster change reaches the store within 30 minutes, with nobody doing
  anything.
- Every run leaves a result: how it ended and what it changed.

#### Non-goals

- Showing the result (ticket "Show the last sync run to an operator").
- A schedule in GitHub Actions.

#### Acceptance criteria

- A student moved to another class in the records system is in that class in
  our store after the next run.
- A run that fails part way keeps the pages it applied, and the next run goes on
  from there.
- A run that starts while another is still going does nothing.
- Every run, failed or not, is saved with its counts.

#### Paths

- `wrangler.toml:12` has no `[triggers]` section yet.
- `src/index.ts:8` exports `fetch` only, no `scheduled`.

#### Known facts

- The timer is a Worker cron trigger: `crons = ["*/15 * * * *"]`.
- A run is `readRosterPages` from `store.cursor()`, one `applyBatch` per page,
  then `store.saveRun`.
- Overlap is stopped by a row in `sync_state` that holds the start of the run
  going on. A row older than 10 minutes is taken as left by a dead run.
- A full read of 2,000 students is 10 pages, well under the limit of 60 requests
  a minute.
- It waits for ticket B's `readRosterPages` and ticket C's `applyBatch`.
- Production needs the `RECORDS_TOKEN` secret, a person's step.
- Gate: `make verify`, run locally.

### E: Show the last sync run to an operator

File: full
Repo: acme/roster-sync
Criterion: C2

#### Goals

- An operator can tell in a minute whether the last run worked.

#### Non-goals

- Starting a run by hand.
- Any student data on the page.
- Making the runs happen (ticket "Sync the roster every 15 minutes").

#### Acceptance criteria

- The status page shows when the last run started, whether it worked and how
  many students it read, changed and refused.
- Before the first run, the page says that no run has happened yet.
- A last run that started more than 30 minutes ago is shown as late.
- The page shows no student name, id or class.

#### Paths

- `src/index.ts:8` routes `/healthz`; `/status` is added beside it.
- `src/env.ts:3` declares `DB`.

#### Known facts

- `GET /status` answers JSON:
  `{lastRun: {startedAt, outcome, read, changed, refused} or null, late}`.
- `late` is true when `lastRun` is older than 30 minutes, and false when there
  is no run.
- It reads `RosterStore.lastRun()` and the `RunResult` type, both from ticket A,
  so it can be built on the fake before the runs exist.
- The page is public inside the school's network, with no sign-in, which is why
  it holds counts only.
- Gate: `make verify`, run locally.
