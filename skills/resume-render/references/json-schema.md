# Document JSON contract

`render.py` turns one JSON file into HTML, PDF, DOCX and TXT. There are two document types: a resume and a cover letter. Write only the fields listed here; unknown fields are ignored. Text is plain. Inside text, `**bold**` is the only markup supported. Never put HTML in the JSON.

## Shared: `meta` and `basics`
```json
{
  "doctype": "resume",
  "meta": {
    "theme": "modern",
    "paper": "letter",
    "accent": "#1f5e63",
    "filename_stem": "Jordan-Alvarez-Ridgeline-Warehouse-Logistics-Manager-Resume",
    "target": { "company": "Ridgeline Recycling", "role": "Warehouse and Logistics Manager" },
    "max_pages": 2
  },
  "basics": {
    "name": "Jordan Alvarez",
    "headline": "Warehouse & Logistics Manager · Server and Electronics Logistics",
    "location": "Columbus, OH",
    "phone": "555-010-0142",
    "email": "name@example.com",
    "links": [ { "label": "linkedin.com/in/example", "url": "https://www.linkedin.com/in/example" } ]
  }
}
```

`doctype` is `resume` or `cover-letter`.

Every `meta` field is optional:
- `theme` is `modern`, `classic` or `compact`.
- `paper` is `letter` (US and Canada) or `a4` (everywhere else).
- `accent` is any hex color and replaces the theme's accent. Keep it dark enough to read: about 4.5:1 contrast against white.
- `filename_stem` sets the output file names. The default is `<Name>-Resume` or `<Name>-Cover-Letter`.
- `max_pages` makes the render report warn when the PDF runs longer.

The contact line is built from `location`, `phone`, `email` and `links`, in that order. Omit a key to leave it out.

## Resume
```json
{
  "doctype": "resume",
  "meta": { "...": "..." },
  "basics": { "...": "..." },
  "summary": "Two to four sentences.",
  "sections": [
    { "type": "highlights", "heading": "Core Strengths",
      "items": [ { "label": "Warehouse Launches", "text": "Stood up receiving, storage and shipping flows..." } ] },

    { "type": "experience", "heading": "Experience",
      "items": [
        { "org": "Corvan Electronics", "location": "Columbus, OH",
          "blurb": "Server manufacturer (data-center hardware); full-service logistics site.",
          "roles": [
            { "title": "Warehouse Manager", "start": "May 2018", "end": "Jun 2021",
              "bullets": [
                { "lead": "Sister-site rollout", "text": "Trained new warehouse teams at two sister sites...", "claims": ["C-014"] },
                "A plain string bullet is fine too."
              ] }
          ] }
      ] },

    { "type": "skills", "heading": "Skills & Systems",
      "groups": [ { "label": "Systems", "items": ["SAP", "Manhattan WMS", "Excel"] } ] },

    { "type": "education", "heading": "Education & Training",
      "items": [ { "title": "Leadership Training", "org": "Harbor Point Logistics", "dates": "2016", "detail": "" } ] },

    { "type": "certifications", "heading": "Certifications",
      "items": [ { "title": "OSHA Forklift Operator", "org": "Employer-issued", "dates": "2018", "detail": "" } ] },

    { "type": "list", "heading": "Languages", "items": ["Spanish (fluent)", "English (fluent)"] },

    { "type": "text", "heading": "Additional", "text": "One paragraph." }
  ]
}
```

Section types:
- **`highlights`**: label and text rows ("Core strengths"). Use 3–5 rows at most.
- **`experience`**: one item per employer.
  - `roles` lists every title held there, newest first. This shows promotions under one company name.
  - A single-role employer still uses `roles` with one entry.
  - `blurb` is an optional one-line description of the company.
  - Each bullet is a string or `{ "lead", "text", "claims" }`. `lead` renders as a bold lead-in.
  - `claims` lists the profile claim IDs the bullet comes from. It is never rendered, and `verify_claims.py` uses it to trace every bullet back to the profile. Always fill it in.
  - Agency or temp roles: use `org` for the agency and put the client in the blurb, for example "Assigned to Harbor Point Logistics".
- **`skills`**: grouped lists of skills.
- **`education`** and **`certifications`**: entries with `title`, `org`, `dates` and `detail`. Every field is optional except `title`.
- **`list`**: plain bullets.
- **`text`**: one paragraph.

Section order is the order of the array. Headings are free text, so use the words the job posting uses where they fit, for example "Warehouse & Logistics Experience".

Section headings, `highlights` labels and `skills` group labels are rendered in Title Case in every format ("Skills & systems" becomes "Skills & Systems"). Small words such as "and", "of" and "to" stay lowercase, and words that already contain a capital ("SAP", "3PL", "iOS") are kept as written. Write them in Title Case anyway, so the JSON reads the same as the output.

A resume can be any length. Every theme handles page breaks the same way: section headings, job headings and role lines stay with the content below them, and bullets, entries and strength cards are never split across pages. Fit is a content decision; see "Fitting the page" in `../SKILL.md`.

Dates are display strings, such as "Jul 2016", "2019" or "Present". Keep the format consistent across the document.

## Cover letter
```json
{
  "doctype": "cover-letter",
  "meta": { "theme": "modern", "filename_stem": "Jordan-Alvarez-Ridgeline-Cover-Letter" },
  "basics": { "...same as resume...": "" },
  "date": "December 17, 2026",
  "recipient": { "name": "Priya", "title": "", "company": "Ridgeline Recycling", "address": ["Columbus, OH"] },
  "subject": "Warehouse and Logistics Manager",
  "salutation": "Dear Priya,",
  "paragraphs": ["...", "...", "..."],
  "closing": "Sincerely,",
  "signature": "Jordan Alvarez",
  "claims": ["C-003", "C-014"]
}
```
The plain-text output of a cover letter has no letterhead and no address block, so it can be pasted into application forms and emails as is.

## Output
`render.py <file.json>` writes `<stem>.html`, `.pdf`, `.docx` and `.txt` next to the JSON, unless `--out` names another folder. It then prints a summary: the files written, which PDF engine was used, and the page count.
