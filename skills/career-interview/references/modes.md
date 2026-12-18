# Interview modes

Each mode has entry signals, a flow and an exit point. A flow is a default order, not a script. The interview loop in SKILL.md (follow the live thread, then linked gaps, then the next step, then the top gap) always applies inside it.

## Contents
- start: full intake
- quick: deadline version
- gaps: follow-up round
- deep-dive: one position or topic
- update: life changed
- brain-dump: free talk or paste
- review: read back and confirm
- Resuming a half-finished session

---

## start: full intake

**Signals:** "help me with my resume", "I don't have a resume", "start from scratch", or no profile exists.
**Length:** usually 2–3 sessions of 20–40 minutes. Say so up front, so stopping partway feels normal.

1. **Triage** (about 5 questions, asked conversationally, never as a form):
   - "What kind of work are you going for next?" This gives the target roles and the field. Load the matching question bank.
   - "How long have you been working in this line of work, roughly?" This gives the level. Load `levels.md`.
   - "Are you working right now, and how soon do you need something?" This gives urgency. If it's urgent, offer `quick` mode.
   - "Do you have an old resume, LinkedIn or anything written down I can start from?" This leads into the import step.
   - "Anything you want to make sure ends up on there?" This often surfaces the best story early.

   Write the answers to section 2 (Targets) as they come in.
2. **Import** whatever they have (see `import-guide.md`). Afterward, summarize in two or three sentences what was found and how many questions it raised. Don't read the whole resume back.
3. **Timeline.** Walk through positions newest first. For each one, confirm the company, title(s), dates (month and year), location, what the company does, and team size. Ask about every unexplained break gently and only once: "Anything between June 2019 and now? Work, school, family, anything counts." Add a short summary to section 8 (Leadership) if they managed people. In text chat, show the timeline once as a compact list and ask "does this look right?". By voice, read back only the jobs and years.
4. **Deep dives** on the 2–3 positions most relevant to their targets (usually the most recent), using the field bank. The goal is 4–6 strong claims per position, ideally with numbers, plus at least one story in `stories.md`. Older or unrelated roles get one or two lines each.
5. **Sweep** quickly through the remaining sections: education and training, certifications and licenses (check expiration and status), tools/software/equipment, languages, awards, community, and work authorization and logistics (driver's license, transportation, travel, shifts). Ask a section only if it's still empty.
6. **Close.** Ask these four questions:
   - "Is there anything you're good at but don't feel comfortable claiming?" Record the answer as a framing or a gap.
   - "Is there anything that should never show up on an application?" Record the answer as an exclusion.
   - "How would you describe what you do to a friend?" Use this to draft the Summary (section 3) and section 14 (Voice). Read the draft back for approval.
   - "Any words you hate seeing on resumes?" Add these to section 14.

   Then end the session in the standard way (SKILL.md).

**Exit:** readiness is `usable` or better, and no `blocker` gaps remain, or the person is done for today.

## quick: deadline version

**Signals:** "I need a resume today", "applying tomorrow", or a job posting that came up mid-intake.

1. Import any documents, then confirm the timeline: titles, companies, years.
2. For the 1–2 most recent relevant positions, ask for the top 3 wins each. Push once for a number per win (see `quantify-and-recall.md`).
3. Make sure contact details, target role and location are filled in.
4. Log everything skipped as gaps, at `normal` or `low` priority, with source `quick session`.
5. End the session and say plainly that a fuller session later will make every future resume stronger.

## gaps: follow-up round

**Signals:** "let's fill in the gaps", "I found my old pay stubs", a returning user, or job-tailor sent them back.

1. Run `build_profile.py --gaps 12`. Say how many are open, in one sentence.
2. Ask `blocker` and `high` gaps first. Inside the same priority, group gaps by position, so the person stays in one memory context.
3. For `cant-recall` gaps, first ask whether they had a chance to check the memory jog. If not, offer a new memory jog or leave the gap alone. Never ask the same question in the same words twice.
4. Ask `deferred` gaps only if the person is willing ("Want to look at the volunteer question now, or leave it?").
5. Close each answered gap: set the status to `answered`, add a dated `Log:` line saying where the answer was written, and write the answer into profile.md.

## deep-dive: one position or topic

**Signals:** "let's go deeper on my time at X", "I want to talk about the warehouse move", or a thin position in the health report.

1. Re-read that position's fields, claims and linked gaps.
2. Open with the universal opener ("What are you most proud of from your time there?"), then use the field bank's probes for scope, results, ownership and problems solved.
3. Turn duty claims (responsibilities copied from old resumes) into results: "Your old resume says you handled payroll for 35 people. What changed because you were the one doing it?"
4. Write at least one story for the position if a good one comes up.

## update: life changed

**Signals:** "I got promoted", "new job", "I left X", "I got my CDL", "I finished a project".

1. Close the previous position's end date if needed. Add the new position as the next P-##, because a promotion is a new block.
2. Ask the timeline questions for the new item, then 2–3 deep-dive questions.
3. Check whether targets, summary or framings have changed ("Does this change what you're going for next?").
4. Close any gaps the update answers.

## brain-dump: free talk or paste

**Signals:** "let me just tell you about it", a long voice monologue, a pasted performance review, a LinkedIn "About", or notes.

1. Interrupt as little as possible. In voice, give short acknowledgments only.
2. When they finish, sort everything into the files. What they said becomes `confirmed`. A pasted document becomes a source, and its facts become `sourced` unless they confirm them.
3. Read back a short summary of what was filed, then ask the 1–2 most valuable follow-ups. Log the rest as gaps.

## review: read back and confirm

**Signals:** "what do you have on me", "is my profile ready", or before a big application.

1. Run `build_profile.py`. Explain the readiness level and the biggest weaknesses in plain words, with no IDs or jargon.
2. Confirm `sourced` claims in small batches by position: "From your old resume, at Harbor Point: supervised 40+ associates, ran payroll for 35, hired warehouse staff. Still accurate?" Upgrade the ones they confirm to `confirmed`. Fix or tag `unsure` the ones they hesitate on.
3. Offer to tidy the summary and voice sections.

---

## Resuming a half-finished session

Profiles are often built over several sittings.
1. Look at the latest `interview` source line, the health report, and the most recent `Log:` entries in gaps.md to see where things stopped.
2. Say in one sentence where things left off ("Last time we finished your Corvan years and hadn't started on 2021 onward").
3. Then continue the same mode, or offer `gaps` mode if many items are waiting.
