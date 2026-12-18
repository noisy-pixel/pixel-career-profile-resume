---
name: resume-render
description: This skill should be used to turn resume or cover-letter content into finished files, or to restyle files that already exist. Typical requests are "make a PDF of my resume", "render my resume", "change the resume theme", "try the classic look", "make it fit on one page", "I need a Word version", "give me a plain text version to paste" and "change the accent color". It renders a resume.json or cover-letter.json into a designed HTML page and PDF (modern, classic or compact theme, Letter or A4), an ATS-safe DOCX, and a plain-text version. The job-tailor skill calls it after drafting. It runs locally with Python's standard library and the Edge, Chrome or Chromium browser already on the machine.
metadata:
  version: 0.2.0 # x-release-please-version
---

# Resume Render

Render structured resume and cover-letter content into polished files. Content always comes as JSON, never as hand-written HTML. Themes then apply a consistent, print-ready design, and the same content produces every format.

## Contract
The exact JSON shape for both document types is in **`references/json-schema.md`**. Read it before writing or editing a JSON file. In short:
- `doctype` is `resume` or `cover-letter`.
- `meta` sets the theme, paper size, accent color, file name stem and page target.
- `basics` holds the name, headline and contact details.
- A resume has `summary` plus a `sections` array (highlights, experience, skills, education, certifications, list, text).
- A cover letter has `date`, `recipient`, `subject`, `salutation`, `paragraphs`, `closing` and `signature`.
- Only `**bold**` is allowed as inline markup.

If there's no resume.json yet, don't build one from an old resume file: that skips the profile and its honesty checks. Use the job-tailor skill instead, for a posting or a general resume from the profile.

## Render
```
python scripts/render.py <path>/resume.json                    # html, pdf, docx, txt next to the JSON
python scripts/render.py <path>/cover-letter.json
python scripts/render.py resume.json --theme classic --paper a4 --accent "#2b4c7e"
python scripts/render.py resume.json --formats pdf,docx
python scripts/render.py --list-themes
```
Script paths in this skill are relative to this skill's folder, which is usually not the working directory. Run them with the full path (`python "<this skill's folder>/scripts/render.py" …`); on Windows use `py` if `python` isn't found.

The script prints a JSON report: the files written, the PDF engine used, the page count, and warnings (for example, more pages than `meta.max_pages`). Always tell the person the page count and where the files are.

Exit code 3 means the PDF could not be made, but the HTML, DOCX and TXT were still written. Relay the printed fallback: open the HTML in Chrome or Edge, press Ctrl+P (Cmd+P on a Mac), choose Save as PDF, Margins Default, and turn Headers and footers off.

## Themes
| Theme | Look | Good for |
|---|---|---|
| `modern` (default) | Tinted masthead card, cobalt accent, strength cards, experience timeline with date pills, skill chips | Operations, logistics, business, tech: most people |
| `classic` | Centered serif masthead, navy, hairline rules, one "Label: text" row per strength and skill group | Conservative fields: finance, government, healthcare, legal, senior leadership |
| `compact` | Plain and efficient: geometric display name, deep teal accent, rule-line headings, label column for strengths and skills | Long careers or lots of detail that has to fit 1–2 pages; anyone who wants a quieter look |

- The accent can be changed with `meta.accent` or `--accent`. Keep it dark (contrast of at least 4.5:1 against white).
- Paper: `letter` for the US and Canada, `a4` for everywhere else.
- Cover letters use the same theme as the resume, with a matching letterhead.
- Each theme is one design for any length. Long resumes flow onto more pages: headings stay with what follows, bullets and entries are never split, and pages 2 and up carry "Name · Page 2 of 3" in the bottom margin.
- Section headings, strength labels and skill-group labels are always rendered in Title Case.

## Which file to use where
- **PDF**: emailing a recruiter or hiring manager, attaching to "upload resume" fields when the employer is small or the portal previews documents, printing for interviews.
- **DOCX**: large applicant tracking systems (Workday, Taleo, iCIMS, SuccessFactors), anywhere that asks for Word, and anyone who wants to edit in Word. It is single-column, uses real heading and list styles, and has no tables, text boxes or headers.
- **TXT**: application forms that only accept pasted text. A cover letter's TXT has no letterhead, so it can be pasted into a form or an email body as is.
- **HTML**: the editable source of the design. Open it in a browser to preview, and re-render from the JSON after changing content.

Every theme keeps one top-to-bottom reading order, so PDF text reads in the same order as the page. The DOCX is still the safest upload for large ATS portals.

## Fitting the page
After each render, compare the page count to the target: `meta.max_pages` if set, otherwise the *Typical resume* column in `../career-interview/references/levels.md` for the profile's level. Never leave a few lines spilling onto an extra page.

To fit, change content before design:
1. Remove weak bullets in older roles.
2. Collapse old roles to a title line.
3. Shorten the summary.
4. Cut highlight rows down to three.
5. Drop sections the job doesn't need.
6. Only then switch to `compact`.

Ask before removing anything the person cares about. Don't shrink fonts or margins by editing the theme CSS for a single document.

If the JSON sits in an `applications/` folder, re-run job-tailor's `verify_claims.py` and `ats_check.py` after any content change, because cuts can drop must-have keywords and edits can break claim traces.

## Checking the result
After rendering a new design or theme change, or when asked to check:
- Open the PDF or HTML and look at it: masthead, spacing, no orphaned headings at page bottoms, dates aligned.
- If a PDF text check is possible, make sure the section headings come out as whole words (EXPERIENCE, not E X P E R I E N C E). The themes keep letter-spacing low for this reason; keep it that way in any customization.
- Read the TXT version once. It shows the content as an ATS sees it.

## Additional resources
- `references/json-schema.md`: full JSON contract with examples
- `assets/themes/`: `base.css` (shared structure) plus one CSS file per theme. Each theme declares its fonts in a header comment.
- `assets/fonts/`: bundled OFL fonts (see `FONTS-LICENSE.md`), embedded into HTML at render time
- `scripts/render.py`: renderer (HTML, DOCX, TXT; calls `pdf_engines.py`)
- `scripts/pdf_engines.py`: finds Edge, Chrome or Chromium and prints to PDF headless (falling back to Playwright, then WeasyPrint); counts pages
- `scripts/docx_writer.py`: standard-library DOCX writer
