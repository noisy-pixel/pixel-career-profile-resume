---
name: job-tailor
description: This skill should be used whenever a specific job is involved, or a finished resume is wanted from an existing career profile. It applies when someone shares a job posting (pasted, a file or a link) or asks for a resume, cover letter or application answers for a particular role or company, even when phrased as "help me with my resume for this job". Typical requests are "here's a job I want to apply for", "tailor my resume for <company>", "write a cover letter for this role", "am I a fit for this?", "answer these application questions" and "make me a resume from my profile". It drafts from the career profile with honesty and ATS keyword checks, saves what follow-up questions uncover back into the profile, and renders through resume-render. With no profile yet, it starts a short career-interview first.
metadata:
  version: 0.2.1 # x-release-please-version
---

# Job Tailor

Turn the career profile plus one job posting into a tailored resume and cover letter that are true, specific and easy for both people and applicant tracking systems to read.

**Truth comes first.** Every line traces to a claim (C-###) in the profile. A requirement the profile can't support becomes an honest gap, never planted keywords. What the follow-up questions uncover is written back into the profile, so each application makes the next one easier.

## Where things live
- The profile folder (see the career-interview skill) holds `profile.md`, `gaps.md`, `stories.md` and the generated `profile.json`.
- Each application gets its own folder: `<profile>/applications/YYYY-MM-<company>-<role>/`, with:
  - `jd.md`: the posting
  - `analysis.json`: requirements, keywords and evidence
  - `scorecard.md`: the fit summary for the person
  - `resume.json` and `cover-letter.json`: content
  - `answers.md`: short notes and screening answers, when asked for
  - rendered `.html`, `.pdf`, `.docx` and `.txt` files
- Scripts:
  - this skill: `scripts/new_application.py`, `scripts/ats_check.py`, `scripts/verify_claims.py`
  - `../career-interview/scripts/build_profile.py` and `init_profile.py`
  - `../resume-render/scripts/render.py`, with the JSON contract in `../resume-render/references/json-schema.md`

Script paths in this skill are relative to this skill's folder, which is usually not the working directory. Run them with the full path (`python "<this skill's folder>/scripts/verify_claims.py"`); on Windows use `py` if `python` isn't found. The three career-profile skills must stay installed side by side.

## Match the scope to the request
- **"Am I a fit?"**: steps 0–3, then offer to continue.
- **"Answer these questions"** or **"write a short note"**: steps 0–2, then draft `answers.md` and check it by hand as in step 7.
- **No posting** ("make me a resume from my profile", "I need a general resume"): make a general resume. Use profile section 2 (Targets) in place of a posting, run `new_application.py --company general --role "<target role>"`, skip steps 1, 2 and 4, and skip `ats_check.py` in step 7.
- **Otherwise** run the full workflow.

## Workflow

### 0. Preflight (every time)
1. **Check the environment** as career-interview does: does Python run, and where can files be written? A writable project folder on the person's computer counts as lasting storage, so write the application there; never keep it only in the conversation because the default folder is out of the sandbox's reach. Only with no writable folder at all, work in the conversation and hand over the files at the end.
2. Find the profile with `init_profile.py --show`. It looks in the working folder first (the project the chat was started in), then the saved config. If it still isn't found, check the folder the person mentions, then ask.
3. Run `build_profile.py --gaps 5` and read `profile.md` in full. Read sections 14–17 (voice, exclusions, framings, private context) with particular care, because they limit what may be written.
4. Act on the readiness level:
   - **not-started or no profile**: explain in two sentences that a short interview comes first, then switch to the career-interview skill (offer `quick` mode if there's a deadline). Don't tailor from an old resume alone.
   - **thin**: say what's thin. Offer a 10-minute `quick` round on the positions that matter for this job, or proceed knowing the result will be more generic.
   - **usable or strong**: proceed.

### 1. Save the posting
Run `new_application.py --company "…" --role "…" [--jd <file>] [--url <url>]`.
- **Pasted text:** save it first to a `.txt` file and pass it with `--jd`, or replace the placeholder line in `jd.md` with the full posting.
- **URL:** fetch the page with whatever web tool is available. If the page can't be fetched (login walls, as with LinkedIn), ask the person to paste the text.
- **Files the person shares:** a "resume" file may actually be a posting. Check what it is first.

### 2. Analyze the posting
Follow **`references/jd-analysis.md`** to write `analysis.json`:
- job facts;
- requirements, split into must, nice and soft (work style), each with its keywords;
- application instructions, such as "send a short note on…";
- an ATS family guess;
- seniority, and what the role is *really* about.

Then give the person a 4–6 line summary and ask "Does this match what you're going for?"

### 3. Score the fit
For each requirement, find evidence in the profile (claim and position IDs) and rate it:
- `strong`: a direct, specific claim.
- `adjacent`: something close, possibly with unrecorded detail.
- `none`: nothing in the profile.

Write `scorecard.md` and share the gist in plain words, without IDs: the 3 strongest matches, the weak spots, and any true gaps. Be honest about long shots without being discouraging. For voice users, speak only the gist.

### 4. Ask the targeted questions (at most 5)
Ask about the `adjacent` items, and about `none` items where the person might have unrecorded experience:
- "The posting wants experience with serialized, high-value goods. At Corvan you shipped servers. Did you track them by serial number?"

Use the style in `../career-interview/references/conversation-style.md`: one question at a time, with a short reflection first.

After each answer, **write it back to the profile** right away, in the formats in `../career-interview/references/profile-template.md`:
- new claims, tagged by the same rules as career-interview: `confirmed` if stated plainly, `estimate` (with the method in `note:`) if rough, `unsure` if hedged, plus the right scope;
- fixed fields;
- new stories;
- a new source line `SRC-## · interview · job: <application folder> · date · tailoring follow-ups`, added before the first new claim so the claims can cite it.

Unknowns become gaps with `Source: job: <folder>`. Then re-run `build_profile.py` and update the ratings in `analysis.json`.

### 5. Decide the strategy
Choose and briefly state:
- the headline (the target title in the posting's own words, if the profile supports it);
- the theme: `meta.theme` from the newest `applications/*/resume.json`, else `modern`;
- the paper: `a4` if the Identity location is outside the US or Canada, else `letter`;
- the page target: the *Typical resume* column in `../career-interview/references/levels.md` for the profile's `Level:`;
- the section order;
- which positions get full treatment and which get compressed;
- which 3–5 achievements lead.

Follow **`references/bullet-patterns.md`** for selection and wording.

### 6. Draft
Write `resume.json` to the contract in `../resume-render/references/json-schema.md`:
- Every experience bullet carries `claims: [...]`.
- Use the posting's vocabulary wherever the profile backs it ("inbound and outbound flow" for "receiving and shipping").
- Respect each claim's verification and scope tags: estimates take "about" or "roughly", and company results are credited to the company.
- Use approved framings (F-##) word for word. Grammatical person may change; substance may not.
- Use nothing in an exclusion, nothing from section 17, and no word from the person's dislike list.

Write `cover-letter.json` following **`references/cover-letter.md`**, with its claim IDs in `claims`.

If the posting asks for something else, such as a "short note", screening answers or a portfolio link, draft it as `answers.md` in the application folder. It follows the same claim rules.

### 7. Check (never skip)
1. `verify_claims.py <application folder>`. Fix every ERROR. Resolve every WARN: fix it, or confirm the math with the person.
2. `ats_check.py <application folder>`.
   - Patch must-have misses by rewording an existing bullet with phrasing the profile supports.
   - Move key terms higher on the page when they appear only deep in the document.
   - Never plant keywords for `none` requirements. List those honestly for the person.
3. `verify_claims.py` doesn't read `answers.md`. Check it by hand: every number, title and date must be in `profile.md`, estimates keep their hedge, and nothing from exclusions, avoid-lists or section 17 appears.
4. **Done when** verify_claims reports 0 errors, every WARN is fixed or knowingly accepted (say which), and every remaining must-have MISS is either a `none` requirement or has no honest wording. MISS lines are information, not failures; never chase them to zero.

### 8. Render
```
python "<resume-render folder>/scripts/render.py" "<folder>/resume.json"
python "<resume-render folder>/scripts/render.py" "<folder>/cover-letter.json"
```
Check the reported page count against the target. If the resume runs over, follow the fit order in the resume-render skill and ask before cutting anything the person cares about. After any content cut, re-run step 7. Look at the PDF (or HTML) once before handing it over.

### 9. Review with the person
Show the headline, the summary and the lead bullets, and ask "Does this sound like you? Anything you'd never say?" Apply the changes, record new voice preferences in section 14 of the profile, re-run the checks, and render again.

### 10. Hand off
Give the file paths and tell the person which file goes where:
- the DOCX for large ATS portals;
- the PDF for email and smaller employers;
- the TXT for paste-only forms.

Mention the application instructions from the posting (who to email, what to attach, the subject line). Note any open gaps that would strengthen the next application. Don't send anything on the person's behalf.

Suggest starting the next job in a new chat in the same project: everything learned here is already in the profile, so a fresh chat finds it and stays quick.

## Rules that never bend
- **Every number, title, date, tool and result must exist in the profile.** If it doesn't, ask (step 4) or leave it out. Simple arithmetic on profile facts (years of experience, team totals) is allowed if it's exactly right.
- **Unsure and excluded claims are never used.** Sourced claims may be used, but mention which important ones are unconfirmed.
- **Section 17 (Private context) is never used** in any document, answer or cover letter, even indirectly.
- **Never claim a title, certification or scope the profile doesn't support.** Use the approved framings.
- **Keyword matching serves truth.** Match the posting's words only for things the person actually did.
- **The profile is the master record.** New facts go into `profile.md` first and into documents second. Never let a document be the only place a fact lives.
- **Keep personal data local.** Save into the profile folder, never into a code repository, and never upload it anywhere.

## Several postings at once
Analyze all of them first, and point out the shared must-haves and the differences in one short comparison. Ask the follow-up questions once, covering all of them. Then draft and render one application folder per posting.

## Additional resources
- `references/jd-analysis.md`: reading a posting: requirement types, keywords, boilerplate, ATS families, `analysis.json` and `scorecard.md` formats
- `references/bullet-patterns.md`: choosing achievements, bullet shapes, verbs by field, the summary and headline, what to cut
- `references/cover-letter.md`: structure, openings, tone by field, handling gaps honestly, short notes and screening answers
- `scripts/verify_claims.py`, `scripts/ats_check.py`, `scripts/new_application.py`: see each script's `--help`
