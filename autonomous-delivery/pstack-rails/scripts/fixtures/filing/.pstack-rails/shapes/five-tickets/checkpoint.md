Levels 0 to 3: copy a school's class roster into our store every 15 minutes, and file the five tickets that build it.

The idea: a school's class roster lives in its records system, and our tools
read a copy that someone uploads by hand. The service `roster-sync` copies the
changes by itself. Playbook `system`, modifier `internal`.

North star: a roster change reaches our store within 30 minutes (C1), and an
operator can tell in a minute whether the last run worked (C2).

| Ticket | Commits to |
| --- | --- |
| A | One record type, one store port with a fake |
| B | Every page of the source is read, within its rate limit |
| C | A batch applied twice changes nothing the second time |
| D | A run every 15 minutes that says how it ended |
| E | A status page with the last run and no student data |

### Diagram: context

```mermaid
flowchart LR
  records[School records system] --> sync[roster-sync]
  sync --> tools[Our tools]
  operator[Operator] --> sync
```

### Diagram: container

```mermaid
flowchart LR
  source[Records API] -->|1 pages| reader[Reader B]
  reader -->|2 batches| apply[Apply C]
  apply -->|3 records| store[(Store A)]
  timer[Every 15 minutes D] --> reader
  store -->|later 4| status[Status page E]
```

### Diagram: sequence

```mermaid
sequenceDiagram
  participant T as Timer
  participant S as roster-sync
  participant R as Records API
  participant D as Store
  T->>S: start a run
  S->>R: ask for a page after the cursor
  R-->>S: records and the next cursor
  S->>D: apply the batch and move the cursor
  S->>D: save how the run ended
```

Principles applied: none applied
Ready checklist: no file
Open questions: none
Spent so far: at least $1.10 of a $5 target
