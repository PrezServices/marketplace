# Files (dry run)

A tracker made of files, for the dry run of filing. No server is called.
`<out>` is `tracker-out/` in the workspace root. Make it when it is not there.

The project config (`.pstack-rails/config.md`) gives the **team key** (`FIX`)
and maps each logical status to a status name.

## Kinds

| Kind | In files |
| --- | --- |
| container | `<out>/project.md`, key `FIX-P` |
| task | `<out>/<KEY>.md` |

## Operations

**Create.** Write `<out>/<KEY>.md`. The key is the team key and the next free
number: `FIX-1`, `FIX-2` and so on. The file opens with these front lines,
then an empty line, then the Markdown body:

```text
title: <title>
status: <status name>
labels: <label, label, or none>
blocked by: <KEY, KEY, or none>
assignee: <name>
container: <KEY, or none>
created: <what `date -u +%Y-%m-%dT%H:%M:%SZ` prints>
```

One create writes all of it, links included.

**Create the container.** Write `<out>/project.md` with the front lines
`key: FIX-P` and `name: <name>`. Its key is `FIX-P`.

**Read.** Read the file.

**Read-back.** Read only the front lines that hold status, labels and
blockers: `grep -H -E '^(status|labels|blocked by):' <out>/FIX-*.md`.

**Search.** `grep -il '<word>' <out>/*.md`.

**List the container's tickets**, open and closed:
`grep -H -E '^(title|status|created):' <out>/FIX-*.md`.

**Update the description.** An update sends the whole body: write the file
again, front lines and body.

**Update the container's description.** Keep the front lines of
`<out>/project.md` and write the whole description below them.

**Assignee.** The config's `Assignee` line.

**Sprint.** There are none.

## Traps

- **A key is never reused.** List `<out>` before you pick the next number.
