# The gap ledger

`gaps.md` is the to-do list that makes the interview non-linear. Every unknown that matters goes here, with enough context that a later session, or job-tailor, can ask about it cold.

## When to create a gap
Create one as soon as any of these come up:
- **Missing number** on an achievement ("cut errors", but by how much?).
- **Missing or fuzzy date**: a start or end month, or the year a certification was earned.
- **Unclear scope**: whether it was the person, their team, or the whole company.
- **Conflict between sources**: two resumes disagree on dates or titles, or a resume disagrees with what was said. Put both values in `Ask:`.
- **"I'll check" or "I don't remember"**: status `cant-recall`, with a memory jog.
- **A thread raised but not explored**: "we also moved buildings that year…".
- **Unexplained break in the timeline** of 3 months or more.
- **Empty but relevant section**: for example, licenses for a driver, or tools for a technician.
- **A requirement in a job posting the profile can't speak to** (job-tailor creates these with source `job: <application folder>`).

Don't create a gap for something that doesn't matter for the person's targets. Three good gaps beat twenty trivial ones.

## Writing a gap
```
### G-007 · high · Inventory accuracy at Corvan
- Ask: When you ran the Corvan warehouse, do you remember your cycle count or inventory accuracy, even roughly?
- Why: Accuracy is one of the first numbers warehouse hiring managers look for.
- Links: P-02
- Status: open
- Memory jog: Monthly KPI reports, audit results, emails to head office
- Source: deep-dive 2026-12-17
```
- `Ask:` is phrased exactly as it would be asked aloud, in plain words.
- `Why:` says why it matters for **this person's targets**. It helps decide priority and helps the person see the point.
- `Links:` points to the position or claim IDs it relates to.
- `Memory jog:` gives specific places or people where the answer might be found. See `quantify-and-recall.md`.

## Priorities
| Priority | Meaning | Examples |
|---|---|---|
| blocker | No decent resume without it | Contact details missing; no dates for the most recent job; current job missing entirely |
| high | Strongly changes how competitive the resume is | Team size for a manager target; one number per recent role; a key certification's status |
| normal | Improves the profile | Older-role details; extra tools; secondary achievements |
| low | Nice to have | Volunteer work, hobbies, very old roles |

Re-prioritize when targets change. A forklift certification is `low` for an office role and `high` for a warehouse role.

## Status lifecycle
```
open ──asked──► asked ──answer──► answered
   │               ├─"don't remember"─► cant-recall ──(later, after memory jog)──► answered / wont-share
   │               └─"later"──────────► deferred
   └─"rather not say"─────────────────► wont-share
```
- Add a dated `Log:` line at every change, for example `- Log: 2026-12-17 asked; thinks 10-15 at peak, will check schedules`.
- Partial answers count. Record the partial value as an `estimate` claim and keep the gap in `cant-recall` if the person wants to firm it up.
- `wont-share` is final. Never ask again; the tailor works around it.
- Never delete gaps. Answered ones show what has been covered.

## Choosing the next gap
When the live thread is done:
1. A gap linked to the position or topic currently being discussed, so the person stays in the same memory context.
2. `blocker`, then `high`, then `normal`, then `low`.
3. Within a priority, prefer `open` over `cant-recall` (unless the person has since checked) over `deferred`.
4. Never ask the same gap twice in one session. If the person stalls, change status and move on.

## Closing a gap
1. Write the answer into profile.md (a claim, a field or a date fix). Remove the old conflicting value, or mark it in a `note:`.
2. Set `Status: answered` and add `- Log: YYYY-MM-DD answered → C-014` (or wherever the answer went).
3. If the answer reveals a new unknown, open a new gap rather than reusing the old one.

## Telling the person about gaps
- During the interview, mention a gap in a few words ("I'll make a note to come back to that").
- At the end of a session, name the top 3 open gaps with their memory jogs, in plain words, never IDs.
- Never present the gap list as a backlog of failures. Frame it as "things that will make the resume stronger".
