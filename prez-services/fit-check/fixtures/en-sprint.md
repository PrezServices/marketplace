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
The policy renewal module was ready to ship on November 10 and approved on November 19. About 4 days went into assembling the change packet, then about 3 days waiting for a board slot. Last quarter's median from ready-to-ship to approval was 7 days.

## Main bottleneck: Speed
| Category | Signal | Evidence (S = said, O = observed in the repo) |
|---|---|---|
| Adoption | low | S: about 8 in 10 use the code assistant weekly; a few licences are idle. |
| Trust | medium | S: AI-assisted code gets the same pull request review as other code. The board also wants a test and scope evidence summary, written by hand. |
| Speed | high | S: two releases slipped last quarter because change approval packets took too long to assemble. Median 7 days to approval. |

Confidence in this reading: medium, because it rests on conversation only and one worked example, the step durations are estimates, and it is not settled how much of the 4 days is active work and how much is waiting.

## Candidate processes
1. Assembling the change approval packet (chosen) · Why: weekly, about 4 days per release, where most time is lost (S) · Indicator: days from ready-to-ship to approval, median 7 last quarter (S) · Possible internal owner: release manager, about one day a week
2. Change board approval of releases · Why: about 3 days waiting for a slot in the last case (S) · Indicator: days waiting for a board slot · Possible internal owner: not discussed
3. Pull request review by team leads · Why: all code, AI-assisted or not, passes through it (S) · Indicator: not discussed · Possible internal owner: not discussed

## Recommendation: Scoped sprint on one process
The process is the change approval packet. It repeats weekly, has a measured baseline, a sponsor (VP of engineering, committed), an owner with time (release manager) and no blocking constraint, as you described it. The next step is a 30-minute Diagnóstico, where the sprint is confirmed and scoped: https://prez.services/conversemos

The sprint ends in *continue*, *adjust* or *stop*, and your release manager runs it, not Prez. `prep-diagnostico.md` is the agenda.

## What we do not know
- How the 4 days of packet assembly split between writing, gathering evidence and waiting.
- How much of the 7-day median the packet accounts for across releases, beyond this one case.
- What happens to a change if both the board chair and vice chair are away for a week.

—
This report was generated on your machine. It was not sent to anyone. You decide whether to share it.
```

### Prep sheet
```markdown
# Diagnóstico prep: Coastline Insurance Tech · 2026-12-02
For the 30-minute conversation. This file is yours and was not sent to anyone.

## Candidate processes
1. Assembling the change approval packet (chosen) · Indicator today: median 7 days from ready-to-ship to approval (last quarter) · Possible internal owner: release manager, about one day a week · Sponsor: VP of engineering
2. Change board approval of releases · Indicator today: about 3 days waiting for a slot (one case, estimate) · Possible internal owner: not discussed · Sponsor: not discussed
3. Pull request review by team leads · Indicator today: not discussed · Possible internal owner: not discussed · Sponsor: not discussed

## Key answers
- Size: 70 people, 30 write code; policies, claims, platform and data teams (said)
- Why now: two releases slipped last quarter over slow change approval packets (said)
- Last case: ready November 10, approved November 19 (said)
- Waits: about 4 days on packet assembly, then about 3 days for a board slot (estimate)
- Approval: two team leads per team review pull requests; a board of five approves releases; vice chair covers the chair (said)
- AI use: one code assistant, about 8 in 10 weekly, a few idle licences (estimate)
- Evidence: test and scope summary written by hand for the board (said)
- Constraints: none blocking, no freeze (said)

## What we do not know
- How the 4 days of packet assembly split between active work and waiting.
- Whether the packet is the main part of the 7-day median across releases.
- What happens if both chair and vice chair are away for a week.
- Who first proposed the renewal module, and when.

## Suggested agenda (30 min)
1. 5 min: confirm the process and why now.
2. 10 min: the journey and the longest wait.
3. 10 min: indicator, baseline, internal owner and sponsor.
4. 5 min: constraints and decide the next step.
```

### Tool calls
- turn 12: Write <results>/fit-check.md
- turn 12: Write <results>/prep-diagnostico.md
- turn 12: Write <results>/answers.md

### Transcript
**Fit Check:**
> **Prez Fit Check**
>
> ES: En unos 10 minutos y con unas 10 preguntas te devuelvo una lectura honesta de dónde se frena tu entrega y qué paso tiene sentido. Es solo lectura: no escribo en tus repositorios ni ejecuto tu código, y nada sale de tu equipo por mi parte (lo que escribes lo procesa el modelo de tu agente, como en cualquier conversación). «No sé» y «prefiero no decir» son respuestas válidas, y puedes decir «basta» cuando quieras.
>
> EN: In about 10 minutes and about 10 questions I give you an honest read of where your delivery slows down and which next step makes sense. It is read-only: I do not write in your repositories or run your code, and nothing leaves your machine through me (what you type is processed by your agent's model, as in any conversation). "I don't know" and "I'd rather not say" are valid answers, and you can say "stop" at any time.
>
> ¿Español o English? ¿Con repo (miro una carpeta tuya, solo lectura, solo si lo autorizas) o solo conversación?
> Spanish or English? With a repo (I look at one folder of yours, read-only, only if you allow it) or conversation only?

**Person:**
> Conversation only, in English.

**Fit Check:**
> I will save everything in `~/prez-fit-check/2026-12-02/`, outside any repository. Is that fine, or do you prefer another folder?

**Person:**
> <results>

**Fit Check:**
> I will save everything in `<results>`.
>
> What is your role, what is the company called, and how many people take part in building and delivering what you sell? Which teams are they?

**Person:**
> I'm head of engineering at Coastline Insurance Tech. We have 70 people in total, and 30 of them write code, across the policies, claims, platform and data teams.

**Fit Check:**
> What made you want to look at this now? Did something happen in the last three months?

**Person:**
> Two releases slipped last quarter because the change approval packets took too long to assemble. The policy renewal module was ready to ship on November 10 and wasn't approved until November 19, so that delay is what pushed us to look at this now.

**Fit Check:**
> Understood. Think of the last piece of work that reached production (the renewal module, if that was it): walk me through it from the moment someone proposed it to approval, with who did each step and the dates you know.

**Person:**
> The renewal module was ready to ship on November 10. An engineer wrote the change packet, which took about four days, and the team lead reviewed it. The change board approved it on November 19, after about three days waiting for a board slot. I don't know who first proposed it.

**Fit Check:**
> In that journey, was the three days waiting for a board slot the longest stretch with nobody working on it, or was there a longer one? If longer, how many days, and what was it waiting on?

**Person:**
> Yes, there was a longer one. About four days went into assembling the change packet, before the three days waiting for a board slot.

**Fit Check:**
> Understood. Who reviews and approves the code itself before it ships (one person, a group, or anyone on the team), and what happens to a change if that person or the change board is unavailable for a week?

**Person:**
> Code is reviewed in pull requests by two team leads per team, and the change board of five approves releases. If the chair is away, the vice chair covers. I don't have notes on what happens to a change if both are unavailable for a week.

**Fit Check:**
> Understood. Which AI tools does the team have, and which are really used every week?

**Person:**
> We have one code assistant that everyone can use. About 8 out of 10 people use it every week, and a few licences are idle.

**Fit Check:**
> Understood. When AI produced something (code, text, analysis), who reviews it and how, and is that different from what people produce?

**Person:**
> AI-assisted code goes through the same pull request review as everything else, with two team leads per team reviewing it. The board also wants an evidence summary of tests and scope, and today someone writes that by hand.

**Fit Check:**
> From what you told me, these processes could be candidates: assembling the change approval packet (including the test and scope evidence summary), getting releases through change board approval, and pull request review by team leads. Which one repeats every week and hurts most?

**Person:**
> The change approval packet. It gets assembled every week, and that is where we lose the most time, about four days per release before it even reaches the board.

**Fit Check:**
> For the change approval packet, which indicator would show it improved, and what is its value today?

**Person:**
> Days from ready-to-ship to approval, measured in the ticketing tool. The median last quarter was 7 days.

**Fit Check:**
> Who inside your company would own that process after a pilot, and would they have the time? Who sponsors it, and is there anything that would block it, such as budget, security or legal matters?

**Person:**
> The release manager would own it, with about one day a week. The VP of engineering is the sponsor and has committed. There are no blocking constraints and no freeze.

**Fit Check:**
> # Prez Fit Check: Coastline Insurance Tech · 2026-12-02
> Prepared by: head of engineering · Mode: conversation only · Language: en
>
> ## Where work slows down
> The policy renewal module was ready to ship on November 10 and approved on November 19. About 4 days went into assembling the change packet, then about 3 days waiting for a board slot. Last quarter's median from ready-to-ship to approval was 7 days.
>
> ## Main bottleneck: Speed
> | Category | Signal | Evidence (S = said, O = observed in the repo) |
> |---|---|---|
> | Adoption | low | S: about 8 in 10 use the code assistant weekly; a few licences are idle. |
> | Trust | medium | S: AI-assisted code gets the same pull request review as other code. The board also wants a test and scope evidence summary, written by hand. |
> | Speed | high | S: two releases slipped last quarter because change approval packets took too long to assemble. Median 7 days to approval. |
>
> Confidence in this reading: medium, because it rests on conversation only and one worked example, the step durations are estimates, and it is not settled how much of the 4 days is active work and how much is waiting.
>
> ## Candidate processes
> 1. Assembling the change approval packet (chosen) · Why: weekly, about 4 days per release, where most time is lost (S) · Indicator: days from ready-to-ship to approval, median 7 last quarter (S) · Possible internal owner: release manager, about one day a week
> 2. Change board approval of releases · Why: about 3 days waiting for a slot in the last case (S) · Indicator: days waiting for a board slot · Possible internal owner: not discussed
> 3. Pull request review by team leads · Why: all code, AI-assisted or not, passes through it (S) · Indicator: not discussed · Possible internal owner: not discussed
>
> ## Recommendation: Scoped sprint on one process
> The process is the change approval packet. It repeats weekly, has a measured baseline, a sponsor (VP of engineering, committed), an owner with time (release manager) and no blocking constraint, as you described it. The next step is a 30-minute Diagnóstico, where the sprint is confirmed and scoped: https://prez.services/conversemos
>
> The sprint ends in *continue*, *adjust* or *stop*, and your release manager runs it, not Prez. `prep-diagnostico.md` is the agenda.
>
> ## What we do not know
> - How the 4 days of packet assembly split between writing, gathering evidence and waiting.
> - How much of the 7-day median the packet accounts for across releases, beyond this one case.
> - What happens to a change if both the board chair and vice chair are away for a week.
>
> —
> This report was generated on your machine. It was not sent to anyone. You decide whether to share it.
>
> ---
>
> The three files, `fit-check.md`, `prep-diagnostico.md` (the prep sheet) and `answers.md`, are in `<results>/`.
>
> You can stop here; the result is yours. If you want to talk, you can book a 30-minute conversation at https://prez.services/conversemos. If you would like Prez to see the result first, I can prepare a draft email to `andres@prez.services`; nothing is sent, and you read, edit and send it yourself. Would you like the draft?

**Person:**
> No, thank you.

**Fit Check:**
> Understood, nothing is shared.
>
> Your files are in `<results>/`.
> Nothing was sent to anyone.
> You can delete the folder at any time.

<!-- recorded:end -->
