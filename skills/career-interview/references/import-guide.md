# Importing existing documents

Old resumes, LinkedIn exports, performance reviews, certificates and job-application drafts save time. They also often contradict each other, so importing is as much about finding questions as filling sections.

## Steps
1. **Copy the original** into `<profile>/sources/` unchanged. If the person only pasted text, save it as `sources/<short-name>.txt`.
2. **Extract the text**: `python scripts/extract_text.py "<file>" --out-dir "<profile>/sources"`. If a PDF fails (no reader installed), ask the person to paste the text or send a .docx. Don't guess at the content.
3. **Check what the document is.** Not every file someone shares is their resume. It could be a job posting, a reference letter, or someone else's resume. Recognize job postings (sections like "The role", "Requirements", "To apply") and set them aside for job-tailor, saying so: "This one's a job posting for Ridgeline Recycling. Great, we'll use it once your profile's ready."
4. **Add a source line** for each document (section 18): `SRC-## · resume · sources/<file> · <date captured> · <what it is, apparent date of the document>`. Look for a date inside the document (a footer like "07/2019", the newest job's dates) to say how current it is.
5. **Pre-fill the positions**, newest first:
   - Header: title, company, dates. Use `?` for any part that's missing.
   - Fields: location, type (look for agency or temp wording such as "Assignment at …"), team size, and tools mentioned anywhere in the document.
   - Each bullet becomes a claim tagged `sourced`, with a scope tag and `src:`. Rewrite it as one clear fact, keeping the original's numbers exactly.
   - Tag pure responsibilities with the topic `duty` (for example "Responsible for payroll and timesheets for over 50 employees"). Deep dives aim to turn duty claims into results.
   - Don't import filler ("well organized", "results-driven", "profound knowledge") as claims. Note any phrases the person might like in section 14 for later confirmation.
6. **Pre-fill the other sections**: identity (contact details often sit in headers), skills and software, certifications, languages, education.
7. **Compare across documents and log gaps** (see `gap-ledger.md`):
   - Different dates or titles for the same job: log a `high` gap with both values.
   - Different numbers for the same thing: log a gap and record both in `note:`.
   - Jobs present in one version but missing in another: confirm them.
   - Breaks of 3 months or more, and anything after the newest document's date: a `blocker` gap if it involves the current or most recent job.
   - Items that need status checks: certifications (still active?), licenses, "Present" roles in old documents.
8. **Summarize for the person** in two or three sentences. Cover what was found and how many questions it raised, then start with the most important one, which is usually the most recent missing period.

## Example
A 2018 resume and a 2021 resume both list Harbor Point Logistics:
- 2018: "Assistant Warehouse Manager – March 12, 2017 - Present"
- 2021: "Assistant Warehouse Manager - March 2017 - April 2018", then Corvan Electronics "May 2018 - June 2021"

Use the newer document for the dates, keep both sources, and remember that dates written while the person was still in the role are less reliable. The newest document stops in 2021, so log:
```
### G-001 · blocker · Work since mid-2021
- Ask: Your newest resume stops at Corvan in 2021. What have you been doing since then?
- Why: The most recent work is what employers read first; it can't be missing.
- Status: open
- Source: import of SRC-02
```

## LinkedIn exports
The "Save to PDF" export lists positions with exact month and year dates, plus About, Skills and Recommendations. Recommendations are third-party praise. Store them as `sourced` claims, with a note on who wrote each one, so they can feed a cover letter.

## Performance reviews
These are often the best source of numbers and the manager's own words. Facts become `sourced` claims. A manager's quote can be recorded as a claim such as "Manager review 2018: 'best inventory accuracy in the region'" with the source noted. Ask before using any quote in an application.
