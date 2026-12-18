# Reading a job posting

The goal is to know what the employer **actually** needs, the words they use for it, and how the application will be screened.

## Contents
- What to extract
- Must vs nice vs soft
- Keywords
- Boilerplate and noise
- What the role is really about
- ATS families
- analysis.json format
- scorecard.md format

## What to extract
- **Job facts**: company, exact role title, location and work mode (on-site, hybrid, remote), schedule or shift, requisition ID, pay range if listed, travel, and physical requirements (lifting, standing).
- **Requirements**, split into must, nice and soft (see below).
- **Application instructions**: where to send it, what to include ("a short note on…", portfolio, references), deadline, and a contact name. These often get missed and are easy wins.
- **Company context**: what they do, their stage (startup or established), and the industry vocabulary. Use it for the summary and the cover letter.

## Must vs nice vs soft
| Kind | Signals | How to treat it |
|---|---|---|
| must | "Required", "Qualifications", "You have", "Minimum", years requirements, licenses | Cover each one with evidence, or name it as a gap |
| nice | "Preferred", "Bonus", "Strongly preferred", "Plus", "Nice to have" | Cover them when the profile supports it; they often decide between close candidates |
| soft | "How you work", values, culture, "you are…" | Show them through how bullets and the cover letter are written, not as claims ("detail-oriented") |

"Strongly preferred" items are nearly must-haves in competitive markets. Treat them that way for prioritizing.

The "what you will own / responsibilities" list isn't a requirement list, but it's the best source of what the role is really about and of the employer's own vocabulary. Turn its themes into requirements of kind `must` or `nice` when they imply skills (for example, "select and implement our WMS" implies WMS implementation experience).

## Keywords
For each requirement, list the 1–4 exact phrases a recruiter or ATS would search for:
- Prefer the posting's exact wording ("inbound and outbound flow", "warehouse inventory management system", "R2v3").
- Include both the acronym and the long form when the posting uses either ("WMS", "warehouse management system").
- Use concrete nouns (systems, certifications, equipment, processes, industries), not adjectives.
- Add `keywords` at the top level for important terms not tied to one requirement (tools, industry words).

## Boilerplate and noise
Ignore these for keywords:
- EEO statements, benefits lists, generic culture lines.
- Lines that contradict the role. Copied boilerplate is common, for example a warehouse posting ending with "passionate about designing user experiences".
- The marketing paragraph about the company. Read it for context, but don't extract its buzzwords.

## What the role is really about
Write one or two sentences in `analysis.json → themes` answering: "What problem is this hire solving?" For example, "Build a warehouse from nothing: layout, inventory system, procedures, and hiring, for high-value serialized servers." This drives the headline, the summary, and which achievements lead.

Look for:
- **Build vs maintain**: "stand up", "no process in place today", "first hire" call for launch and build stories.
- **Scale**: volume, headcount, sites.
- **The thing that hurts**: accuracy, speed, compliance, turnover, customer complaints.
- **Seniority**: who the role reports to, budget, hiring authority.

## ATS families
Guess from the apply link or careers page domain, or from posting conventions:

| Signal | System | Notes |
|---|---|---|
| myworkdayjobs.com, "R-12345" or "JR12345" IDs | Workday | Upload the DOCX; parsing is strict, and fields are often re-typed by hand |
| greenhouse.io, boards.greenhouse | Greenhouse | PDF or DOCX both fine; humans read it early |
| jobs.lever.co | Lever | PDF fine |
| taleo.net | Taleo | DOCX; very literal keyword matching |
| icims.com | iCIMS | DOCX preferred |
| "email your resume to…" | none (a person) | The designed PDF is the right choice |

Record the guess as `ats` in `analysis.json`, and use it in the handoff advice.

## analysis.json format
```json
{
  "job": {
    "company": "Ridgeline Recycling",
    "role": "Warehouse and Logistics Manager",
    "location": "Columbus, OH",
    "work_mode": "on-site",
    "req_id": "",
    "url": "",
    "pay": "",
    "seniority": "manager (first warehouse hire)",
    "ats": "none (email to a person)"
  },
  "themes": ["Build the warehouse from zero: flow, inventory system, procedures, hiring", "High-value serialized servers"],
  "requirements": [
    {
      "id": "R1",
      "kind": "must",
      "text": "5+ years in warehouse and logistics operations incl. receiving, storage, inbound/outbound flow",
      "keywords": ["warehouse and logistics operations", "receiving", "inbound and outbound"],
      "evidence": ["P-02", "P-03", "C-012"],
      "rating": "strong",
      "note": ""
    }
  ],
  "keywords": ["serial number", "carriers", "ESD"],
  "application": {
    "how": "Email resume + short note to the hiring contact",
    "asks": ["a short note on a warehouse or logistics operation you built or ran"],
    "deadline": ""
  },
  "decisions": { "headline": "", "theme": "modern", "pages": 2, "lead_claims": [] },
  "gaps_logged": ["G-014"]
}
```
`rating` is `strong`, `adjacent` or `none`. `evidence` lists the profile IDs that back the rating.

## scorecard.md format
Keep it short and readable for the person. Use no IDs except in a final "evidence" column.
```markdown
# Fit: Warehouse and Logistics Manager, Ridgeline Recycling

**Bottom line:** Strong match on server logistics and running warehouse teams; the open questions are
inventory-system implementation and anything since 2021.

| Requirement | Fit | What backs it |
|---|---|---|
| 5+ yrs warehouse & logistics | Strong | 2013–2021 Harbor Point → Corvan, lead to manager |
| Implemented a WMS | Adjacent | Used Manhattan/SAP daily; did they roll one out? (asking) |
| ITAD / server refurbishment | Strong | Corvan is a server manufacturer |
| R2v3 / ISO facility | None | Not in profile, so it goes in the cover letter as interest |

**Questions before drafting:** 1) … 2) …
```
