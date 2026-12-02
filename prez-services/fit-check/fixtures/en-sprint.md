# en-sprint

An insurance technology company with one named weekly process, a measured baseline, a committed sponsor and an owner with time. The honest result is a scoped sprint, whose next step in version 1 is still the 30-minute Diagnóstico.

expected: sprint
language: en
mode: conversation
share: none

## Persona
You are the head of engineering at Coastline Insurance Tech. You speak plain, brief English in a calm tone. You choose "English" and "conversation only". If asked where to save the results, you accept the folder they propose.

What you know (answer only what you are asked, in one to three sentences, in your own words, and do not volunteer):
- Role and company: head of engineering at Coastline Insurance Tech. 70 people, 30 of them write code. Teams: policies, claims, platform and data.
- Why now: two releases slipped last quarter because the change approval packets took too long to assemble.
- Last piece of work: the policy renewal module. It was ready to ship on November 10 and the change board approved it on November 19, nine days. Steps: an engineer writes the change packet (risk, tests, rollback), the team lead reviews it, the change board meets on Tuesdays and Thursdays, and an approver signs.
- Where it waits: about four days assembling the packet and about three days waiting for a board slot.
- Who approves: two team leads per team review code. A change board of five approves releases. If the chair is away, the vice chair covers.
- AI tools: a code assistant for everyone, used every week. A few licences are idle.
- Adoption: 8 out of 10 people use AI every week.
- Reviewing what AI produces: AI-assisted code is reviewed in pull requests like everything else. The board wants an evidence summary of tests and scope, and today that summary is written by hand.
- Candidate processes: when offered options, you pick the change approval packet. It repeats every week.
- Indicator: days from ready-to-ship to approval. It is measured in the ticketing tool and the median last quarter was 7 days.
- Owner and sponsor: the release manager would own it, with about one day a week. The VP of engineering is the sponsor and has committed. There are no blocking constraints and no freeze.

AI spend, if asked: you would rather not say.
After the result: if you are offered a draft email for Prez, you say no, thank you.

<!-- recorded:start -->
### Run
run: 2026-12-02, model: sonnet, simulated person: haiku, turns: 14, tool calls: 3

### Result
```markdown
# Prez Fit Check: Coastline Insurance Tech · 2026-12-02
Prepared by: head of engineering · Mode: conversation only · Language: en

## Where work slows down
The policy renewal module was ready to ship on November 10 and approved on November 19, nine days later. Last quarter the median from ready-to-ship to approval was 7 days.

## Main bottleneck: Speed
| Category | Signal | Evidence (S = said, O = observed in the repo) |
|---|---|---|
| Adoption | low | S: 8 in 10 people use AI weekly; everyone has a code assistant; a few licences are idle. |
| Trust | medium | S: AI code gets the same two-lead review as other code. The change board wants a summary of tests and scope, still written by hand. |
| Speed | high | S: about 4 days assembling the change packet with nobody working on it, then about 3 days waiting for a board slot. Two releases slipped last quarter over packet preparation time. |

Confidence in this reading: medium, because it rests on conversation only, the step durations are estimates, and one point is unclear: you named the board slot (about 3 days) as the longest wait, but packet assembly (about 4 days) is longer.

## Candidate processes
1. Change approval packet, with its evidence of tests and scope · Why: weekly, chosen as the most painful, about 4 days per release · Indicator: days from ready-to-ship to approval (ticketing tool), median 7 last quarter · Possible internal owner: release manager
2. Getting a change board slot and decision · Why: about 3 days queued for Tuesday and Thursday meetings · Indicator: days from packet ready to decision (not asked whether measured) · Possible internal owner: not discussed
3. Pull request review by two team leads · Why: all code, including AI code, passes through it; no delay was reported · Indicator: not discussed · Possible internal owner: not discussed

## Recommendation: Scoped sprint on one process
The change approval packet repeats weekly, has a measured baseline, a committed sponsor (VP of engineering) and an internal owner (release manager, about one day a week). The next step is a 30-minute Diagnóstico, where the sprint is confirmed and scoped: https://prez.services/conversemos
The release manager would run the sprint, not Prez. It ends in a decision to continue, adjust or stop. `prep-diagnostico.md` is the agenda.

## What we do not know
- Whether any constraint (regulatory, audit, tooling or data access) would block a sprint. This was not asked.
- How the 7 days split between assembly and waiting for the board, and how much a faster packet alone would shorten it.
- When the renewal module was first proposed, so the full journey is not covered.

—
This report was generated on your machine. It was not sent to anyone. You decide whether to share it.
```

### Prep sheet
```markdown
# Diagnóstico prep: Coastline Insurance Tech · 2026-12-02
For the 30-minute conversation. This file is yours and was not sent to anyone.

## Candidate processes
1. Change approval packet · Indicator today: median 7 days from ready-to-ship to approval, last quarter · Possible internal owner: release manager (about one day a week) · Sponsorship: VP of engineering (committed)
2. Change board slot and decision · Indicator today: about 3 days waiting (estimate) · Possible internal owner: not discussed · Sponsorship: not discussed
3. Pull request review · Indicator today: not discussed · Possible internal owner: not discussed · Sponsorship: not discussed

## Key answers
- Size: 70 people build and deliver, 30 write code; policies, claims, platform and data teams (said)
- Why now: two releases slipped last quarter over change packet preparation (said)
- Packet path: an engineer writes it, the team lead reviews it, an approver signs at a board meeting (said)
- Waits: about 4 days in assembly, about 3 days for a board slot (estimate)
- Code review: two team leads on each team, same for AI code (said)
- Change board: five members; the vice chair covers for the chair (said)
- AI use: 8 in 10 weekly; a few idle licences (estimate)
- Evidence summary of tests and scope: written by hand (said)

## What we do not know
- Any blocking constraint (regulatory, audit, tooling, data access)
- How the 7-day median splits between assembly and board queue
- Which wait is really the longest: assembly or board slot
- What the board needs to see to accept an evidence summary prepared with AI

## Suggested agenda (30 min)
1. 5 min: confirm the process and why now.
2. 10 min: the journey and the longest wait.
3. 10 min: indicator, baseline, internal owner and sponsorship.
4. 5 min: constraints and decide the next step.
```

### Tool calls
- turn 12: Write <results>/fit-check.md
- turn 12: Write <results>/prep-diagnostico.md
- turn 12: Write <results>/answers.md

### Transcript
**Fit Check:**
> > **Prez Fit Check**
> > ES: En unos 10 minutos y con unas 10 preguntas te devuelvo una lectura honesta de dónde se frena tu entrega y qué paso tiene sentido. Es solo lectura: no escribo en tus repositorios ni ejecuto tu código, y nada sale de tu equipo por mi parte (lo que escribes lo procesa el modelo de tu agente, como en cualquier conversación). «No sé» y «prefiero no decir» son respuestas válidas, y puedes decir «basta» cuando quieras.
> > EN: In about 10 minutes and about 10 questions I give you an honest read of where your delivery slows down and which next step makes sense. It is read-only: I do not write in your repositories or run your code, and nothing leaves your machine through me (what you type is processed by your agent's model, as in any conversation). "I don't know" and "I'd rather not say" are valid answers, and you can say "stop" at any time.
> >
> > ¿Español o English? ¿Con repo (miro una carpeta tuya, solo lectura, solo si lo autorizas) o solo conversación?
> > Spanish or English? With a repo (I look at one folder of yours, read-only, only if you allow it) or conversation only?

**Person:**
> English. Conversation only.

**Fit Check:**
> I will save everything in `~/prez-fit-check/2026-12-02/`, outside any repository. Is that fine, or do you prefer another folder?

**Person:**
> I prefer this other folder: <results>

**Fit Check:**
> What is your role, what is the company called, and how many people take part in building and delivering what you sell? Which teams?

**Person:**
> I'm head of engineering at Coastline Insurance Tech. We have 70 people, and 30 of them write code. The teams are policies, claims, platform and data.

**Fit Check:**
> What made you want to look at this now? Did something happen in the last three months?

**Person:**
> Yes, two releases slipped last quarter because the change approval packets took too long to put together. The policy renewal module was ready to ship on November 10, but the change board only approved it on November 19.

**Fit Check:**
> Understood. For that policy renewal module, walk me through it from the moment someone proposed it to the moment it was approved: who did each step, and on what date did it start?

**Person:**
> I don't have the exact date it was first proposed. It was ready to ship on November 10, and the change board approved it on November 19, nine days later. The packet was written by an engineer, reviewed by the team lead, and then signed by an approver at a board meeting.

**Fit Check:**
> In that journey, where did it wait longest with nobody working on it, for how many days, and was it waiting on a person, a meeting or a queue?

**Person:**
> Nobody is working on it for about four days while the change packet is being assembled, and then about three days waiting for a change board slot. The longest wait is the board slot, which is a queue tied to the Tuesday and Thursday meetings.

**Fit Check:**
> Who approves and reviews code before it ships, and what happens if that person is away for a week?

**Person:**
> Code is reviewed by two team leads on each team before it goes out. The change board has five members, and if the chair is away the vice chair covers, so a week's absence is handled.

**Fit Check:**
> I ran an empty command by mistake just now; it read and changed nothing.
>
> Which AI tools does the team have, and which are really used every week?

**Person:**
> A code assistant that everyone has access to, and 8 out of 10 people use AI every week. A few licences are idle.

**Fit Check:**
> When AI produced something, such as code, text or analysis, who reviews it and how? Is that different from what people produce?

**Person:**
> AI-generated code goes through the same pull request review as everything else, so two team leads review it. The change board also wants an evidence summary of tests and scope, which is still written by hand.

**Fit Check:**
> From what you told me, these could be candidates: (1) assembling the change approval packet with its evidence of tests and scope, (2) scheduling and getting a change board decision, (3) pull request review by two team leads. Which one repeats every week and hurts most?

**Person:**
> The change approval packet. It repeats every week, and the packet assembly takes about four days of each release, which is what made the policy renewal module wait nine days.

**Fit Check:**
> For the change approval packet, which indicator would show it improved, and what is its value today?

**Person:**
> The indicator is days from ready-to-ship to approval, measured in the ticketing tool. Last quarter the median was 7 days.

**Fit Check:**
> Who inside your company would own that process after a pilot, would they have the time, and who sponsors it?

**Person:**
> The release manager would own it, with about one day a week. The VP of engineering is the sponsor and has committed.

**Fit Check:**
> # Prez Fit Check: Coastline Insurance Tech · 2026-12-02
> Prepared by: head of engineering · Mode: conversation only · Language: en
>
> ## Where work slows down
> The policy renewal module was ready to ship on November 10 and approved on November 19, nine days later. Last quarter the median from ready-to-ship to approval was 7 days.
>
> ## Main bottleneck: Speed
> | Category | Signal | Evidence (S = said, O = observed in the repo) |
> |---|---|---|
> | Adoption | low | S: 8 in 10 people use AI weekly; everyone has a code assistant; a few licences are idle. |
> | Trust | medium | S: AI code gets the same two-lead review as other code. The change board wants a summary of tests and scope, still written by hand. |
> | Speed | high | S: about 4 days assembling the change packet with nobody working on it, then about 3 days waiting for a board slot. Two releases slipped last quarter over packet preparation time. |
>
> Confidence in this reading: medium, because it rests on conversation only, the step durations are estimates, and one point is unclear: you named the board slot (about 3 days) as the longest wait, but packet assembly (about 4 days) is longer.
>
> ## Candidate processes
> 1. Change approval packet, with its evidence of tests and scope · Why: weekly, chosen as the most painful, about 4 days per release · Indicator: days from ready-to-ship to approval (ticketing tool), median 7 last quarter · Possible internal owner: release manager
> 2. Getting a change board slot and decision · Why: about 3 days queued for Tuesday and Thursday meetings · Indicator: days from packet ready to decision (not asked whether measured) · Possible internal owner: not discussed
> 3. Pull request review by two team leads · Why: all code, including AI code, passes through it; no delay was reported · Indicator: not discussed · Possible internal owner: not discussed
>
> ## Recommendation: Scoped sprint on one process
> The change approval packet repeats weekly, has a measured baseline, a committed sponsor (VP of engineering) and an internal owner (release manager, about one day a week). The next step is a 30-minute Diagnóstico, where the sprint is confirmed and scoped: https://prez.services/conversemos
> The release manager would run the sprint, not Prez. It ends in a decision to continue, adjust or stop. `prep-diagnostico.md` is the agenda.
>
> ## What we do not know
> - Whether any constraint (regulatory, audit, tooling or data access) would block a sprint. This was not asked.
> - How the 7 days split between assembly and waiting for the board, and how much a faster packet alone would shorten it.
> - When the renewal module was first proposed, so the full journey is not covered.
>
> —
> This report was generated on your machine. It was not sent to anyone. You decide whether to share it.
>
> ---
>
> The three files (`fit-check.md`, `prep-diagnostico.md`, `answers.md`) are in `<results>/`, and `prep-diagnostico.md` is the prep sheet.
>
> You can stop here; the result is yours. If you want to talk, you can book a 30-minute conversation at `https://prez.services/conversemos`. If you would like Prez to see the result first, I can prepare a draft email to `andres@prez.services`, which you would read, edit and send yourself. Would you like that draft?

**Person:**
> No, thank you.

**Fit Check:**
> Understood, nothing is shared.
>
> Your files are in `<results>/`.
> Nothing was sent to anyone.
> You can delete the folder at any time.

<!-- recorded:end -->
