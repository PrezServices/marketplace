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
run: 2026-12-02, model: sonnet, simulated person: haiku, turns: 14, tool calls: 3

### Result
```markdown
# Prez Fit Check: Brightwell Studio · 2026-12-02
Prepared by: general manager · Mode: conversation only · Language: en

## Where work slows down
The last mobile feature was proposed on a Monday, approved on Wednesday and shipped the following Tuesday. The longest idle wait you named is app store review, 1–2 days, which you cannot control.

## Main bottleneck: None clear
| Category | Signal | Evidence (S = said, O = observed in the repo) |
|---|---|---|
| Adoption | medium | S: no AI tools or company licences; about 2 in 10 use AI weekly, and a couple use free chat tools on their own. |
| Trust | low | S: nothing made with AI has been produced for production, so there is no review process for it. |
| Speed | low | S: approval of the last feature went from Monday to Wednesday; any developer can review code; the lead developer covers release sign-off. |

Confidence in this reading: medium, because it rests on your account and one recent example, with no measurements and no repository review.

## Candidate processes
None chosen · Why: you said none of these repeats every week and hurts, and that there is no such process.
1. Code review between developers · Why: offered from your account · Indicator: not discussed · Possible internal owner: none identified
2. Release sign-off · Why: offered from your account · Indicator: not discussed · Possible internal owner: none identified
3. Preparing and submitting mobile releases to the app store · Why: offered from your account · Indicator: not discussed · Possible internal owner: none identified

## Recommendation: Not a good fit for now
There is no clear bottleneck, no process you want to improve, no sponsor and nobody with time to own a pilot. Your question about replacing two contractors with AI is a headcount decision, which Prez does not address, and this reading does not tell you whether AI could do their work. It could become a fit if a recurring process starts to hurt, with a sponsor and an internal owner who has time.

## What we do not know
- Whether the last feature is typical of how long work takes.
- What work the two contractors do, which was not discussed.
- Whether security or legal matters would block AI use.

—
This report was generated on your machine. It was not sent to anyone. You decide whether to share it.
```

### Prep sheet
```markdown
# Diagnóstico prep: Brightwell Studio · 2026-12-02

For the 30-minute conversation. This file is yours and was not sent to anyone.

## Candidate processes

None chosen · Why: none of these repeats every week and hurts, and there is no such process.
1. Code review between developers · Indicator today: not discussed · Possible internal owner: none identified · Sponsor: none
2. Release sign-off · Indicator today: not discussed · Possible internal owner: none identified · Sponsor: none
3. Preparing and submitting mobile releases to the app store · Indicator today: not discussed · Possible internal owner: none identified · Sponsor: none

## Key answers

- Why now: contractor costs rose; interest in whether AI could replace two contractors (said)
- Last feature: proposed Monday, approved Wednesday, shipped the following Tuesday (said)
- Longest wait: app store review, 1–2 days, outside your control (said)
- Approval: developers review each other; general manager signs off releases, lead developer as backup (said)
- AI use: no company tools; about 2 in 10 use AI weekly (estimate)
- AI review: no AI output in production, so no process for it (said)
- Sponsor and owner: no sponsor; team fully booked (said)
- Security or legal blockers: unknown (don't know)

## What we do not know

- Whether the last feature is typical.
- What work the two contractors do.
- Whether security or legal matters would block AI use.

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
> <results>

**Fit Check:**
> Understood, I will save everything in `<results>`.
>
> What is your role, what is the company called, and how many people take part in building and delivering what you sell? Which teams are they?

**Person:**
> I'm the general manager of Brightwell Studio. We're a software studio of 20 people, and 11 of them write code, split into a web team and a mobile team.

**Fit Check:**
> What made you want to look at this now? Did something happen in the last three months?

**Person:**
> Nothing special happened. I just want to see if AI could replace two of our contractors, since their costs have gone up.

**Fit Check:**
> Understood. Think of the last piece of work that reached production: walk me through it from the moment someone proposed it to the moment someone approved it, step by step.

**Person:**
> Monday in the stand-up, someone proposed a mobile feature. I approved it on Wednesday, and it shipped the following Tuesday.

**Fit Check:**
> In that journey, where did it wait longest with nobody working on it, and for roughly how long?

**Person:**
> The longest wait is the app store review, which takes one or two days. We cannot control that part.

**Fit Check:**
> Who reviews and approves code before it ships, and what happens if that person is away for a week?

**Person:**
> Any developer can approve another developer's code. I sign off on releases, and if I'm away, the lead developer does.

**Fit Check:**
> Which AI tools does the team have, and which are really used every week? Are there any paid licences nobody uses?

**Person:**
> We don't have any AI tools at work, so there are no company licences. A couple of people use free chat tools on their own.

**Fit Check:**
> Out of ten people on the team, how many use AI in their work at least once a week? An estimate is fine.

**Person:**
> 2 out of 10 people use AI in their work.

**Fit Check:**
> When AI has produced something, such as code or text, who reviews it and how? Is that different from what people produce?

**Person:**
> Nothing has been produced with AI for production, so there is no review process for it. For what people produce, a developer's code is approved by another developer, and I sign off on releases.

**Fit Check:**
> From what you told me, these processes could be candidates: code review between developers, release sign-off, or preparing and submitting mobile releases to the app store. Which one repeats every week and hurts most?

**Person:**
> None of those repeats every week and hurts. There is no process like that for us.

**Fit Check:**
> Understood. If you did take on an AI pilot, who would sponsor it, who would own it afterwards with time to do so, and is there anything that would block it, such as budget, security or legal matters?

**Person:**
> There is no sponsor, I'm just curious. Nobody here has the time, since the team is fully booked. I don't know about security or legal blockers.

**Fit Check:**
> # Prez Fit Check: Brightwell Studio · 2026-12-02
> Prepared by: general manager · Mode: conversation only · Language: en
>
> ## Where work slows down
> The last mobile feature was proposed on a Monday, approved on Wednesday and shipped the following Tuesday. The longest idle wait you named is app store review, 1–2 days, which you cannot control.
>
> ## Main bottleneck: None clear
> | Category | Signal | Evidence (S = said, O = observed in the repo) |
> |---|---|---|
> | Adoption | medium | S: no AI tools or company licences; about 2 in 10 use AI weekly, and a couple use free chat tools on their own. |
> | Trust | low | S: nothing made with AI has been produced for production, so there is no review process for it. |
> | Speed | low | S: approval of the last feature went from Monday to Wednesday; any developer can review code; the lead developer covers release sign-off. |
>
> Confidence in this reading: medium, because it rests on your account and one recent example, with no measurements and no repository review.
>
> ## Candidate processes
> None chosen · Why: you said none of these repeats every week and hurts, and that there is no such process.
> 1. Code review between developers · Why: offered from your account · Indicator: not discussed · Possible internal owner: none identified
> 2. Release sign-off · Why: offered from your account · Indicator: not discussed · Possible internal owner: none identified
> 3. Preparing and submitting mobile releases to the app store · Why: offered from your account · Indicator: not discussed · Possible internal owner: none identified
>
> ## Recommendation: Not a good fit for now
> There is no clear bottleneck, no process you want to improve, no sponsor and nobody with time to own a pilot. Your question about replacing two contractors with AI is a headcount decision, which Prez does not address, and this reading does not tell you whether AI could do their work. It could become a fit if a recurring process starts to hurt, with a sponsor and an internal owner who has time.
>
> ## What we do not know
> - Whether the last feature is typical of how long work takes.
> - What work the two contractors do, which was not discussed.
> - Whether security or legal matters would block AI use.
>
> —
> This report was generated on your machine. It was not sent to anyone. You decide whether to share it.
>
> ---
>
> The three files are `fit-check.md`, `prep-diagnostico.md` (the prep sheet) and `answers.md`, in `<results>/`.
>
> You can stop here, and the result is yours. If you would like Prez to see it, I can prepare a draft email to `andres@prez.services`; nothing is sent unless you read it and send it yourself. Would you like a draft?

**Person:**
> No, thank you. I don't want a draft email to Prez. The result is fine as it is.

**Fit Check:**
> Understood, nothing is shared.
>
> Your files are in `<results>/`.
> Nothing was sent to anyone.
> You can delete the folder at any time; it is under `/private/tmp`, so copy it elsewhere if you want to keep it.

<!-- recorded:end -->
