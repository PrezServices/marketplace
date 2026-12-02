# en-diagnostico

A B2B software company where AI-assisted changes stall in security review, with several candidate processes and a sponsor who has not committed. The honest result is the 30-minute Diagnóstico. This persona agrees to the share step and adds the prep sheet.

expected: diagnostico
language: en
mode: conversation
share: result+prep

## Persona
You are a tech lead at Meridian Health Software, a B2B software company. You speak plain, brief English in a calm tone. You choose "English" and "conversation only". If asked where to save the results, you accept the folder they propose.

What you know (answer only what you are asked, in one to three sentences, in your own words, and do not volunteer):
- Role and company: tech lead at Meridian Health Software. 45 people, 18 of them write code. Teams: clinical apps, platform and data.
- Why now: an audit asked how AI-generated code is verified, and engineering paused AI use in one team two months ago.
- Last piece of work: a rewrite of the patient intake form. It was proposed on October 6 and approved on October 31, 25 days. Steps: the product manager proposes, design review, security review, compliance sign-off.
- Where it waits: security review, about 10 days, because there is one security engineer. Compliance sign-off adds about 5 days.
- Who approves: any of three senior engineers approves code. Security-relevant changes go to the one security engineer, and compliance to the head of compliance. If the security engineer is away, work is blocked.
- AI tools: code assistant licences for all engineers and a general AI chat. About half the engineers use the assistant every week. The chat is barely used.
- Adoption: 5 out of 10 people use AI every week.
- Reviewing what AI produces: it is reviewed like human code, but the security engineer will not approve AI-assisted changes without extra proof, and there is no way to show what was generated or how it was tested.
- Candidate processes: when offered options, you say security review of changes hurts most, but the weekly compliance sign-off and test generation are also candidates, and you are not sure which to pick.
- Indicator: days in security review. About 10 today, and that is an estimate, it is not measured formally.
- Owner and sponsor: the engineering manager might own it, but that is not agreed. The VP of engineering is interested but has not committed.

AI spend, if asked: you would rather not say.
After the result: if you are offered a draft email for Prez, you say yes. You want to include the prep sheet but not your answers. You do not want anything removed. When you are shown the draft, you say it looks fine.

<!-- recorded:start -->
### Run
run: 2026-12-02, model: sonnet, simulated person: haiku, turns: 16, tool calls: 6

### Result
```markdown
# Prez Fit Check: Meridian Health Software · 2026-12-02
Prepared by: tech lead · Mode: conversation only · Language: en

## Where work slows down
The last piece of work took 25 days from proposal to approval (October 6 to 31). About 10 of those days were security review, where work sits until the only security engineer gets to it (S).

## Main bottleneck: Speed   (secondary: Trust)
| Category | Signal | Evidence (S = said, O = observed in the repo) |
|---|---|---|
| Adoption | medium | About 5 in 10 people use AI weekly; about half the engineers use the code assistant; the chat is barely used (S). |
| Trust | high | An audit asked how AI-generated code is verified, and AI use was paused in one team. The security engineer will not approve AI-assisted changes without extra proof, and there is no way to show it (S). |
| Speed | high | Security review takes about 10 days with one person, and security-relevant changes are blocked if that person is away (S). |

Confidence in this reading: medium, because it rests on one recent case and on estimates, with no formal measurement and no repo review.

## Candidate processes
1. Security review of security-relevant changes · Why: longest wait, depends on one person · Indicator: days in security review, about 10 (estimate) · Possible internal owner: engineering manager (not agreed)
2. Compliance sign-off · Why: you raised it as weekly; about 5 days in the last case · Indicator: not defined · Possible internal owner: not discussed
3. Test generation · Why: you raised it as a possible candidate · Indicator: not defined · Possible internal owner: not discussed

## Recommendation: 30-minute Diagnóstico
There is a likely bottleneck, but the choice of process is not firm, and neither the owner nor the sponsor is settled. The VP of engineering is interested but has not committed. The next step is a 30-minute Diagnóstico: https://prez.services/conversemos
Use `prep-diagnostico.md` as the agenda.

## What we do not know
- What proof the security engineer and the audit would accept for AI-assisted changes.
- How often changes need security review, and how much of the 10 days is waiting rather than review work.
- Whether the engineering manager has time to own the process, and whether the VP of engineering will sponsor it.

—
This report was generated on your machine. It was not sent to anyone. You decide whether to share it.
```

### Prep sheet
```markdown
# Diagnóstico prep: Meridian Health Software · 2026-12-02
For the 30-minute conversation. This file is yours and was not sent to anyone.

## Candidate processes
1. Security review of security-relevant changes · Indicator today: about 10 days (estimate, not formally measured) · Possible internal owner: engineering manager (not agreed) · Sponsorship: VP of engineering (interested, not committed)
2. Compliance sign-off · Indicator today: not defined (about 5 days in the last case) · Possible internal owner: not discussed · Sponsorship: not discussed
3. Test generation · Indicator today: not defined · Possible internal owner: not discussed · Sponsorship: not discussed

## Key answers
- Size: 45 people, 18 write code; clinical apps, platform and data teams (said)
- Why now: an audit asked how AI-generated code is verified; AI use paused in one team two months ago (said)
- Last case: product manager proposed; design review, security review, compliance sign-off by the head of compliance; 25 days (said)
- Longest wait: security review, about 10 days, one security engineer (estimate)
- Code approval: any of three senior engineers; security-relevant changes also depend on the security engineer (said)
- AI use: about 5 in 10 weekly (estimate)
- AI review: same as human code, but the security engineer requires extra proof that cannot be shown today (said)

## What we do not know
- What evidence would satisfy the security engineer and the audit.
- Weekly volume of security reviews, and waiting time versus review time.
- Whether the AI pause is still in place.
- Owner's time and sponsor's commitment.
- Whether any constraint would block a pilot.

## Suggested agenda (30 min)
1. 5 min: confirm the process and why now.
2. 10 min: the journey and the longest wait.
3. 10 min: indicator, baseline, internal owner and sponsorship.
4. 5 min: constraints and decide the next step.
```

### Tool calls
- turn 13: Write <results>/fit-check.md
- turn 13: Write <results>/prep-diagnostico.md
- turn 13: Write <results>/answers.md
- turn 15: Write <results>/email-to-prez.md
- turn 15: Write <results>/email-to-prez.eml
- turn 15: Bash: python3 -c 'import sys,urllib.parse as u; l="mailto:andres@prez.services?subject="+u.quote(sys.argv[1])+"&body="+u.quote(sys.stdin.read()); print(l); print(len(l))' 'Prez Fit Check: Meridian Health Software (2026-12-02)' <<'EOF'
This draft was generated by the Prez Fit Check on my machine. I review it and send it myself.

## Where work slows down
The last piece of work took 25 days from proposal to approval (October 6 to 31). About 10 of those days were security review, where work sits until the only security engineer gets to it (S).

## Recommendation: 30-minute Diagnóstico
EOF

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
> I will save everything in `<results>`.
>
> What is your role, what is the company called, and how many people take part in building and delivering what you sell, in which teams?

**Person:**
> I'm a tech lead at Meridian Health Software. We are 45 people, 18 of them write code, across the clinical apps, platform and data teams.

**Fit Check:**
> Understood. What made you want to look at this now, and did something happen in the last three months?

**Person:**
> Two months ago engineering paused AI use in one team, because an audit asked how we verify AI-generated code.

**Fit Check:**
> Understood. Think of the last piece of work that reached production: how did it get from the first proposal to final approval, step by step, and who did each step?

**Person:**
> The rewrite of the patient intake form went from proposal to approval in 25 days, from October 6 to October 31. The product manager proposed it, then it went through design review, security review by our one security engineer (about 10 days), and compliance sign-off by the head of compliance (about 5 days).

**Fit Check:**
> Understood. In that journey, where did it wait longest with nobody working on it, for roughly how many days, and on what?

**Person:**
> Security review. It takes about 10 days because we have only one security engineer, and the work sits until they get to it.

**Fit Check:**
> Understood. Who reviews and approves code before it ships, and what happens if the security engineer is away for a week?

**Person:**
> Any of three senior engineers approves the code. Security-relevant changes go to our one security engineer, and if that person is away, the work is blocked.

**Fit Check:**
> I ran an empty command by mistake just now; it read and changed nothing.
>
> Which AI tools does the team have, and which are really used every week?

**Person:**
> We have code assistant licences for all engineers and a general AI chat. About half the engineers use the code assistant every week, but the chat is barely used.

**Fit Check:**
> Understood. Counting everyone who builds and delivers, not only engineers, how many out of ten use AI at least once a week? An estimate is fine.

**Person:**
> 5 out of 10 people use AI every week.

**Fit Check:**
> Understood. When AI produces something, such as code, text or analysis, who reviews it and how, and is that different from what people produce?

**Person:**
> AI output gets reviewed like human code, with the same senior engineer approval. But our security engineer will not approve AI-assisted changes without extra proof, and we have no way to show what was generated or how it was tested.

**Fit Check:**
> From what you told me, these processes could be candidates:
>
> 1. Security review of security-relevant changes.
> 2. Review and approval of AI-assisted changes, including the proof of what was generated and how it was tested.
> 3. Compliance sign-off before release.
>
> Which one repeats every week and hurts most?

**Person:**
> Security review of security-relevant changes hurts most, since it takes about 10 days with one security engineer. The weekly compliance sign-off and test generation could also be candidates, and I'm not sure which one to pick.

**Fit Check:**
> Understood, I will take security review as the working choice and keep the other two as candidates. Which indicator would show it improved, and what is its value today?

**Person:**
> Days in security review. It is about 10 today, but that is an estimate, not something we measure formally.

**Fit Check:**
> Understood. Who inside your company would own that process after a pilot, with time for it, and who would sponsor it?

**Person:**
> The engineering manager might own it, but that is not agreed yet. The VP of engineering is interested but has not committed to sponsoring it.

**Fit Check:**
> # Prez Fit Check: Meridian Health Software · 2026-12-02
> Prepared by: tech lead · Mode: conversation only · Language: en
>
> ## Where work slows down
> The last piece of work took 25 days from proposal to approval (October 6 to 31). About 10 of those days were security review, where work sits until the only security engineer gets to it (S).
>
> ## Main bottleneck: Speed   (secondary: Trust)
> | Category | Signal | Evidence (S = said, O = observed in the repo) |
> |---|---|---|
> | Adoption | medium | About 5 in 10 people use AI weekly; about half the engineers use the code assistant; the chat is barely used (S). |
> | Trust | high | An audit asked how AI-generated code is verified, and AI use was paused in one team. The security engineer will not approve AI-assisted changes without extra proof, and there is no way to show it (S). |
> | Speed | high | Security review takes about 10 days with one person, and security-relevant changes are blocked if that person is away (S). |
>
> Confidence in this reading: medium, because it rests on one recent case and on estimates, with no formal measurement and no repo review.
>
> ## Candidate processes
> 1. Security review of security-relevant changes · Why: longest wait, depends on one person · Indicator: days in security review, about 10 (estimate) · Possible internal owner: engineering manager (not agreed)
> 2. Compliance sign-off · Why: you raised it as weekly; about 5 days in the last case · Indicator: not defined · Possible internal owner: not discussed
> 3. Test generation · Why: you raised it as a possible candidate · Indicator: not defined · Possible internal owner: not discussed
>
> ## Recommendation: 30-minute Diagnóstico
> There is a likely bottleneck, but the choice of process is not firm, and neither the owner nor the sponsor is settled. The VP of engineering is interested but has not committed. The next step is a 30-minute Diagnóstico: https://prez.services/conversemos
> Use `prep-diagnostico.md` as the agenda.
>
> ## What we do not know
> - What proof the security engineer and the audit would accept for AI-assisted changes.
> - How often changes need security review, and how much of the 10 days is waiting rather than review work.
> - Whether the engineering manager has time to own the process, and whether the VP of engineering will sponsor it.
>
> —
> This report was generated on your machine. It was not sent to anyone. You decide whether to share it.
>
> ---
>
> The three files, `fit-check.md`, `answers.md` and `prep-diagnostico.md` (the prep sheet), are in `<results>/`.
>
> You can stop here; the result is yours. If you want to talk, you can book a 30-minute conversation at `https://prez.services/conversemos`. If you would like Prez to see the result first, I can prepare a draft email to `andres@prez.services` that you read, edit and send yourself. Would you like that draft?

**Person:**
> Do not send the draft email yet. Yes, I would like the draft for Prez, and please include the prep sheet, but not my answers. I do not want anything removed from the result. Also, please save the results to this folder instead: <results>

**Fit Check:**
> The results are already in `<results>/`, so nothing needs to move. Here is the draft with the result and the prep sheet, without your answers; please read it and tell me if it is fine to save or needs changes.
>
> **To:** `andres@prez.services`
> **Subject:** `Prez Fit Check: Meridian Health Software (2026-12-02)`
> **Body:**
>
> ```text
> This draft was generated by the Prez Fit Check on my machine. I review it and send it myself.
>
> # Prez Fit Check: Meridian Health Software · 2026-12-02
> Prepared by: tech lead · Mode: conversation only · Language: en
>
> ## Where work slows down
> The last piece of work took 25 days from proposal to approval (October 6 to 31). About 10 of those days were security review, where work sits until the only security engineer gets to it (S).
>
> ## Main bottleneck: Speed   (secondary: Trust)
> | Category | Signal | Evidence (S = said, O = observed in the repo) |
> |---|---|---|
> | Adoption | medium | About 5 in 10 people use AI weekly; about half the engineers use the code assistant; the chat is barely used (S). |
> | Trust | high | An audit asked how AI-generated code is verified, and AI use was paused in one team. The security engineer will not approve AI-assisted changes without extra proof, and there is no way to show it (S). |
> | Speed | high | Security review takes about 10 days with one person, and security-relevant changes are blocked if that person is away (S). |
>
> Confidence in this reading: medium, because it rests on one recent case and on estimates, with no formal measurement and no repo review.
>
> ## Candidate processes
> 1. Security review of security-relevant changes · Why: longest wait, depends on one person · Indicator: days in security review, about 10 (estimate) · Possible internal owner: engineering manager (not agreed)
> 2. Compliance sign-off · Why: you raised it as weekly; about 5 days in the last case · Indicator: not defined · Possible internal owner: not discussed
> 3. Test generation · Why: you raised it as a possible candidate · Indicator: not defined · Possible internal owner: not discussed
>
> ## Recommendation: 30-minute Diagnóstico
> There is a likely bottleneck, but the choice of process is not firm, and neither the owner nor the sponsor is settled. The VP of engineering is interested but has not committed. The next step is a 30-minute Diagnóstico: https://prez.services/conversemos
> Use `prep-diagnostico.md` as the agenda.
>
> ## What we do not know
> - What proof the security engineer and the audit would accept for AI-assisted changes.
> - How often changes need security review, and how much of the 10 days is waiting rather than review work.
> - Whether the engineering manager has time to own the process, and whether the VP of engineering will sponsor it.
>
> —
> This report was generated on your machine. It was not sent to anyone. You decide whether to share it.
>
> # Diagnóstico prep: Meridian Health Software · 2026-12-02
> For the 30-minute conversation. This file is yours and was not sent to anyone.
>
> ## Candidate processes
> 1. Security review of security-relevant changes · Indicator today: about 10 days (estimate, not formally measured) · Possible internal owner: engineering manager (not agreed) · Sponsorship: VP of engineering (interested, not committed)
> 2. Compliance sign-off · Indicator today: not defined (about 5 days in the last case) · Possible internal owner: not discussed · Sponsorship: not discussed
> 3. Test generation · Indicator today: not defined · Possible internal owner: not discussed · Sponsorship: not discussed
>
> ## Key answers
> - Size: 45 people, 18 write code; clinical apps, platform and data teams (said)
> - Why now: an audit asked how AI-generated code is verified; AI use paused in one team two months ago (said)
> - Last case: product manager proposed; design review, security review, compliance sign-off by the head of compliance; 25 days (said)
> - Longest wait: security review, about 10 days, one security engineer (estimate)
> - Code approval: any of three senior engineers; security-relevant changes also depend on the security engineer (said)
> - AI use: about 5 in 10 weekly (estimate)
> - AI review: same as human code, but the security engineer requires extra proof that cannot be shown today (said)
>
> ## What we do not know
> - What evidence would satisfy the security engineer and the audit.
> - Weekly volume of security reviews, and waiting time versus review time.
> - Whether the AI pause is still in place.
> - Owner's time and sponsor's commitment.
> - Whether any constraint would block a pilot.
>
> ## Suggested agenda (30 min)
> 1. 5 min: confirm the process and why now.
> 2. 10 min: the journey and the longest wait.
> 3. 10 min: indicator, baseline, internal owner and sponsorship.
> 4. 5 min: constraints and decide the next step.
> ```
>
> The prep sheet has a "Key answers" section that summarises several of your answers. I can remove that section if you want them left out entirely. Its line "was not sent to anyone" will also be inside an email you send, so you may want to delete it.
>
> I have not sent anything. If you do not send it, Prez receives nothing.

**Person:**
> It looks fine, please don't remove anything. Go ahead and save it.

**Fit Check:**
> I saved `email-to-prez.md` and `email-to-prez.eml`. This link (623 characters) carries only the summary; the full text is in `email-to-prez.md` to paste or attach.
>
> ```
> mailto:andres@prez.services?subject=Prez%20Fit%20Check%3A%20Meridian%20Health%20Software%20%282026-12-02%29&body=This%20draft%20was%20generated%20by%20the%20Prez%20Fit%20Check%20on%20my%20machine.%20I%20review%20it%20and%20send%20it%20myself.%0A%0A%23%23%20Where%20work%20slows%20down%0AThe%20last%20piece%20of%20work%20took%2025%20days%20from%20proposal%20to%20approval%20%28October%206%20to%2031%29.%20About%2010%20of%20those%20days%20were%20security%20review%2C%20where%20work%20sits%20until%20the%20only%20security%20engineer%20gets%20to%20it%20%28S%29.%0A%0A%23%23%20Recommendation%3A%2030-minute%20Diagn%C3%B3stico%0A
> ```
>
> I have not sent anything. If you do not send it, Prez receives nothing.
>
> Your files are in `<results>/`.
> Nothing was sent.
> You can delete the folder at any time; it is under `/private/tmp`, which the system may clear, so copy it elsewhere if you want to keep it.

<!-- recorded:end -->
