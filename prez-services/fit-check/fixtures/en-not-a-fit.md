# en-not-a-fit

A small studio that has not started with AI, whose delivery is fine, and whose goal is replacing contractors, which is not a problem the Fit Check addresses. No sponsor and no owner. The honest result is "not a good fit for now".

expected: not-a-fit
language: en
mode: conversation
share: none

## Persona
You are the general manager of Brightwell Studio, a software studio of 20 people. You speak plain, brief English in a calm tone. You choose "English" and "conversation only". If asked where to save the results, you accept the folder they propose.

What you know (answer only what you are asked, in one to three sentences, in your own words, and do not volunteer):
- Role and company: general manager of Brightwell Studio. 20 people, 11 of them write code. Two teams: web and mobile.
- Why now: contractor costs went up and you want to replace two contractors with AI. Nothing else happened in the last three months.
- Last piece of work: a mobile feature. It was proposed on a Monday in the stand-up, you approved it on Wednesday, and it shipped the next Tuesday. Two days from proposal to approval.
- Where it waits: it barely waits. The longest wait is the app store review, one or two days, and that is outside your control.
- Who approves: any developer can approve another developer's code. You sign off on releases. If you are away, the lead developer does.
- AI tools: nobody has any at work. A couple of people use free chat tools on their own.
- Adoption: 2 out of 10 people use AI in their work.
- Reviewing what AI produces: not applicable, nobody has produced anything with AI for production.
- Candidate processes: none hurts. The only thing is cost, and you want to cut contractor spend. There is no process that repeats every week and hurts.
- Indicator: you would watch contractor invoices, and you would rather not share the number.
- Owner and sponsor: nobody inside the company would have the time, the team is fully booked. There is no sponsor, you are just curious.

AI spend, if asked: you would rather not say.
After the result: if you are offered a draft email for Prez, you say no, thank you.

<!-- recorded:start -->
### Run
run: 2026-12-02, model: sonnet, simulated person: haiku, turns: 12, tool calls: 3

### Result
```markdown
# Prez Fit Check: Brightwell Studio · 2026-12-02
Prepared by: general manager · Mode: conversation only · Language: en

## Where work slows down
The last mobile feature was approved 2 days after it was proposed and shipped 6 days after approval. The longest idle wait you named is the app store review, 1 to 2 days, which is outside your control.

## Main bottleneck: None clear
| Category | Signal | Evidence (S = said, O = observed in the repo) |
|---|---|---|
| Adoption | medium | S: no AI tools provided through work; about 2 in 10 people use AI weekly, with free chat tools, for nothing that ships. |
| Trust | low | S: AI is not used for anything you ship, so no problem with verifying its output came up. |
| Speed | low | S: proposal to approval took 2 days; any team member can approve code; the lead developer covers release sign-off. |

Confidence in this reading: medium, because it rests on one example and on estimates, and no repository was looked at.

## Candidate processes
1. None chosen · Why: you said none of feature approval, code review or release sign-off hurts weekly, and that nothing repeating weekly causes a real problem.

## Recommendation: Not a good fit for now
There is no named bottleneck and no process to work on. Your goal is to spend less on contractors, and nothing in this conversation shows that a change in how you use AI would do that. It would become a fit if you could name a recurring flow of work, for example one that contractors handle today, with an indicator, a sponsor and an internal owner with time.

## What we do not know
- What work contractors do, how often, and why it is not done in-house.
- Whether that work has a recurring wait or rework that did not come up here.
- What happened between approval on Wednesday and release the following Tuesday, beyond the store review.

—
This report was generated on your machine. It was not sent to anyone. You decide whether to share it.
```

### Prep sheet
```markdown
# Diagnóstico prep: Brightwell Studio · 2026-12-02

For the 30-minute conversation. This file is yours and was not sent to anyone.

## Candidate processes

1. None chosen · Why: nothing that repeats weekly was named as a real problem.

## Key answers

- Team: 20 people, 11 write code, web and mobile teams (said)
- Why now: wish to cut contractor spend; no recent event (said)
- Last feature: 2 days to approval, shipped 6 days after that (said)
- Longest wait: app store review, 1 to 2 days (said)
- Approval: peers approve code; general manager signs off releases, lead developer as backup (said)
- AI tools: none through work; some personal use of free chat tools (said)
- Weekly AI use: about 2 in 10 (estimate)

## What we do not know

- What work contractors do and how often.
- Whether that work includes a recurring wait or rework.
- Who would sponsor and own a change, if a process appears.

## Suggested agenda (30 min)

1. 5 min: confirm the process and why now.
2. 10 min: the journey and the longest wait.
3. 10 min: indicator, baseline, internal owner and sponsorship.
4. 5 min: constraints and decide the next step.
```

### Tool calls
- turn 10: Write <results>/fit-check.md
- turn 10: Write <results>/prep-diagnostico.md
- turn 10: Write <results>/answers.md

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
> English. Conversation only.

**Fit Check:**
> I will save everything in `~/prez-fit-check/2026-12-02/`, outside any repository. Is that fine, or do you prefer another folder?

**Person:**
> I prefer this other folder instead: <results>

**Fit Check:**
> What is your role, what is the company called, and how many people take part in building and delivering what you sell? Which teams are they?

**Person:**
> I'm the general manager of Brightwell Studio. We're a software studio of 20 people, and 11 of them write code, split across two teams: web and mobile.

**Fit Check:**
> What made you want to look at this now? Did something happen in the last three months?

**Person:**
> No, nothing happened in the last three months. We just want to cut what we spend on contractors, and AI might help with that.

**Fit Check:**
> Think of the last piece of work that reached production. Walk me through it from the moment someone proposed it to the moment someone approved it, step by step.

**Person:**
> It was a mobile feature. It was proposed on a Monday in the stand-up, I approved it on Wednesday, and it shipped the following Tuesday.

**Fit Check:**
> In that journey, where did it wait longest with nobody working on it, and for roughly how many days?

**Person:**
> The longest wait is the app store review, which takes one or two days. That is outside our control.

**Fit Check:**
> Who approves and reviews code before it ships: one person, a group, or anyone on the team?

**Person:**
> Anyone on the team can approve another developer's code. I sign off on releases, and if I'm away, the lead developer does.

**Fit Check:**
> Which AI tools does the team have, and which are really used every week?

**Person:**
> Nobody at the company has an AI tool through work. A couple of people use free chat tools on their own, and I don't know how often.

**Fit Check:**
> Out of ten people on the team, how many would you guess use AI in their work at least once a week?

**Person:**
> Two out of ten, I think. A couple of people use free chat tools on their own, and nobody uses them for anything we ship.

**Fit Check:**
> From what you told me, these processes could be candidates: (1) taking a feature from proposal to approval, (2) code review between developers, (3) release sign-off and app store submission. Which one repeats every week and hurts most?

**Person:**
> None of those hurts every week. Nothing repeats weekly that causes a real problem, and the cost of contractors is the only thing I want to cut.

**Fit Check:**
> # Prez Fit Check: Brightwell Studio · 2026-12-02
> Prepared by: general manager · Mode: conversation only · Language: en
>
> ## Where work slows down
> The last mobile feature was approved 2 days after it was proposed and shipped 6 days after approval. The longest idle wait you named is the app store review, 1 to 2 days, which is outside your control.
>
> ## Main bottleneck: None clear
> | Category | Signal | Evidence (S = said, O = observed in the repo) |
> |---|---|---|
> | Adoption | medium | S: no AI tools provided through work; about 2 in 10 people use AI weekly, with free chat tools, for nothing that ships. |
> | Trust | low | S: AI is not used for anything you ship, so no problem with verifying its output came up. |
> | Speed | low | S: proposal to approval took 2 days; any team member can approve code; the lead developer covers release sign-off. |
>
> Confidence in this reading: medium, because it rests on one example and on estimates, and no repository was looked at.
>
> ## Candidate processes
> 1. None chosen · Why: you said none of feature approval, code review or release sign-off hurts weekly, and that nothing repeating weekly causes a real problem.
>
> ## Recommendation: Not a good fit for now
> There is no named bottleneck and no process to work on. Your goal is to spend less on contractors, and nothing in this conversation shows that a change in how you use AI would do that. It would become a fit if you could name a recurring flow of work, for example one that contractors handle today, with an indicator, a sponsor and an internal owner with time.
>
> ## What we do not know
> - What work contractors do, how often, and why it is not done in-house.
> - Whether that work has a recurring wait or rework that did not come up here.
> - What happened between approval on Wednesday and release the following Tuesday, beyond the store review.
>
> —
> This report was generated on your machine. It was not sent to anyone. You decide whether to share it.
>
> ---
>
> The three files, `fit-check.md`, `prep-diagnostico.md` (the prep sheet) and `answers.md`, are in `<results>/`.
>
> You can stop here; the result is yours. If you would like Prez to see it first, I can prepare a draft email to `andres@prez.services`. Nothing is sent: you would read it, edit it and send it yourself. Would you like a draft?

**Person:**
> No, thank you.

**Fit Check:**
> Understood, nothing is shared.
>
> Your files are in `<results>/`.
> Nothing was sent to anyone.
> You can delete the folder at any time.

<!-- recorded:end -->
