---
name: vet-project
description: >-
  Decide whether a project is worth planning, before `create-project`: ask the
  questions that fit the kind of work (a product bet, client work or internal
  tooling), read the repos and the tracker for what already exists, write the
  premises the person agrees to, and end in one verdict: go, test first or
  drop. Use when asked to vet, challenge or pressure-test a project or an
  idea, or to say whether something is worth building. For one ticket use
  `pstack-rails:create-task`. To plan the tickets of a project use
  `pstack-rails:create-project`.
disable-model-invocation: true
---

# Vetting a project

Planning a project costs a whiteboard, a ticket graph and several waves of
build work. This skill spends a short conversation first, to find out whether
the project should exist, and writes down what it rests on.

It is optional, and a person starts it. It plans nothing: it files one ticket
at most, and never creates a project.

The questions, the numbered premises and the kill line come from gstack's
`/office-hours` (github.com/garrytan/gstack, MIT).

**Tracker.** Read the **Tracker** section of `.pstack-rails/config.md`, and
the adapter it names in `${CLAUDE_PLUGIN_ROOT}/trackers/`. When the adapter is
`none` (or missing), go on without one: skip the tracker search in step 3,
and on "test first" print the experiment in the reply.

## Input

$ARGUMENTS: an idea in a sentence or more, a link, or nothing. With nothing,
ask first: "What do you want to build, and for whom?"

## 1. Say what kind of work it is

Pick one kind from what the person said and name it in one line. They can
correct it.

| Kind | What it is |
| --- | --- |
| `product bet` | Something we build hoping people outside will use or pay for it |
| `client work` | Something a named client asked for or will pay for |
| `internal tooling` | Something only we use, to work faster or with fewer errors |

## 2. Ask

Ask the questions for that kind, in order. **One question per message.** Wait
for the answer before the next. Skip a question the person has already
answered with evidence.

**`product bet`**

1. "Has this produced one real outcome yet: one paying user, or one person
   who used it this week without being asked? Name them."
2. "What is the strongest evidence that someone wants this? What did they do,
   not what did they say?"
3. "What do they do today instead, and what does that cost them?"
4. "Who is the one person who needs this most? Name, role, and what happens
   to them if it never ships."
5. "What is the smallest version someone would use or pay for this week?"

**`client work`**

1. "Who at the client signs off that this is done, and have they asked for it
   in their own words?"
2. "What does the client do today instead, and what does it cost them?"
3. "What is the smallest deliverable they would accept and pay for?"

**`internal tooling`**

1. "What happens today without it, and what does that cost per week? Point at
   the last time it hurt."
2. "What is the smallest version that removes that cost?"

After each answer:

- Say whether it is enough, why, and what evidence would change your mind.
- An answer with no name, number, date or observed action is vague. Say what
  is missing and ask the same question once more. If the second answer is
  still vague, record "no evidence" for that question and move on.
- Do not praise the idea.

When the person says to skip the questions, record "no evidence" for each one
left and go to step 3.

## 3. Read before judging

- Search the repos listed in the **Repos** section of the config for code
  that already does the job (`git -C <repo> pull` first).
- Search the tracker, open and closed, for projects and tickets that overlap.

Report each hit with its path or key, before the premises. Report "nothing
found" too.

## 4. Write the premises

Write what must be true for the project to be worth doing, as three to six
numbered statements someone could check. One of them is always what doing
nothing costs.

A premise is about whether the work is worth doing: who wants it, what they
do today, what it costs, what they would accept. How to build it is not a
premise. An open question the project's own first wave would settle (a data
export, an approval, a technical unknown) goes in the brief's Evidence as
"to find out first", for `create-project` to plan as a spike.

Show the list and ask the person to agree or disagree with each number.
Rewrite a premise they correct. A premise they disagree with and do not
replace counts against the verdict.

## 5. Give the verdict

One verdict, with its reason in one or two sentences and the evidence that
would change it.

| Verdict | When | Then |
| --- | --- | --- |
| `go` | Every premise is agreed, and each premise the project cannot do without has evidence the person can point at | Write the brief. Ask "Plan it now?". On yes, follow `${CLAUDE_PLUGIN_ROOT}/skills/create-project/SKILL.md` with the brief as its input. On no, leave the brief in the reply |
| `test first` | The problem is plausible, a premise the project cannot do without has no evidence, and a test cheaper than the project's first wave would supply it | Write the brief. File one ticket for that experiment through `${CLAUDE_PLUGIN_ROOT}/skills/create-task/SKILL.md`: the kill line is its acceptance criterion, and the brief goes in its Context. Create no project |
| `drop` | Existing code or an open project already covers it, or nobody can name what doing nothing costs, or the person disagrees with a premise and has no replacement | File nothing. Give the reason in one line, and what would reopen the question |

An idea with no named person and no observed demand never gets `go`.

The verdict is a recommendation. When the person overrules it, do what they
chose, and write both in the brief's Verdict line.

## 6. Write the brief

In this shape, under 40 lines:

```
# Brief: <project name>

Kind: <product bet | client work | internal tooling>
Verdict: <go | test first | drop>, <reason in one sentence>
         (person chose: <verdict>)

## Problem
<two or three sentences>

## Evidence
<what people did, with names and dates; the code and projects found in
step 3; "no evidence" for each question that got none>

## Cost of doing nothing
<per week or per month, or "none named">

## Premises
1. <statement> (agreed | disagreed)

## Narrowest wedge
<the smallest version, in one or two sentences>

## Kill line
By <YYYY-MM-DD>, if <a behaviour someone can observe, or a money test> is not
true, stop or change direction.
```

The "person chose" line appears only when they overruled the verdict. A kill
line always has a date and a test: when the person will not name one, propose
one for them to accept or edit.

## Anti-patterns

- Two questions in one message
- Accepting "people would love it" as evidence
- A verdict before the repos and the tracker were searched
- A premise nobody could check
- A build unknown written as a premise
- A kill line with no date
- Creating a project, or more than one ticket
- Starting this skill without the person asking for it
