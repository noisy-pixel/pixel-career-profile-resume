# Profile file formats

The profile folder holds three hand-editable Markdown files: `profile.md`, `gaps.md` and `stories.md`.
`scripts/build_profile.py` parses them into `profile.json`, which is always generated and never edited by hand.
The parser is forgiving, but it only understands the line shapes below. Follow them exactly when writing.

Separator: ` · ` (space, middle dot, space). ` | ` is also accepted.
Dates: `YYYY-MM` when the month is known, `YYYY` otherwise. Use `present` for current roles. Ranges use ` to `.

## Contents
- profile.md: frontmatter, sections, positions, claims, framings, exclusions, sources
- gaps.md: gap entries
- stories.md: story entries
- ID rules

---

## profile.md

### Frontmatter
```
---
profile_version: 1
name: Jordan Alvarez
created: 2026-12-17
updated: 2026-12-17
---
```
Update `updated:` on every write.

### Sections
Sections are `## N. Title`, and the numbers and titles stay fixed, as in `assets/profile.md`. A section can hold:
- `- Key: Value` field lines (as in Identity, Targets and Logistics). Leave the value empty when it's unknown, and log a gap for it if it matters.
- Plain bullets (`- text`) and paragraphs.
- Claims (see below), anywhere a fact is worth quoting on a resume.

### Positions (section 4)
Newest first. One `###` block per title. A promotion at the same company is a separate block with the same company name; the renderer groups them.

```
### P-01 · Warehouse & Logistics Manager · Ridgeline Recycling · 2021-08 to present
- Location: Mesa, AZ
- Type: Full-time
- Company: Distributor of e-bikes and scooters, about 40 employees
- Reports to: Operations Director
- Team: 6 direct reports (2 leads, 4 associates); up to 15 temps at peak
- Scope: 60,000 sq ft warehouse; about 300 outbound orders a day
- Tools & equipment: NetSuite, ShipStation, RF scanners, sit-down and reach forklifts
- Verification: confirmed

In Jordan's words: "I came in when the warehouse was a mess after the move. My job was getting it to run without the owner standing over it."

#### Claims
- C-001 [confirmed, personal, accuracy] Cut mis-picks from about 2% to under 0.5% by adding scan-to-verify at pack-out. — src: SRC-03
- C-002 [estimate, team, throughput] Shipped about 300 orders a day across two shifts. — src: SRC-03 — note: Jordan's estimate from memory of daily pick lists
- C-003 [sourced, personal, safety] Ran weekly safety walks; zero lost-time incidents in 2021. — src: SRC-01
```

Header: `### P-NN · Title · Company · Start to End`. All four parts are required; use `?` for an unknown date and log a gap for it.

Common fields: Location, Type, Company, Reports to, Team, Scope, Tools & equipment, Verification, Why left. Any other `Key: Value` field is kept too.

A free paragraph after the fields records the user's own words. Keep their phrasing.

### Claims
One line each:
```
- C-### [tags] Statement. — src: SRC-01, SRC-02 — note: free text
```
- **Tags** are comma-separated, in any order. The parser recognizes:
  - verification (exactly one): `confirmed` (the user said it in conversation), `sourced` (it comes from a document and hasn't been confirmed yet), `estimate` (the user's own honest estimate, so phrase it with "about" or "roughly"), `unsure` (don't use it until it's confirmed), `excluded` (the user said never to use it)
  - scope (exactly one): `personal` (the user did it), `team` (the team or shift the user ran or was part of), `company` (company-level results the user contributed to; never present these as personal)
  - any other tag is a topic label used for matching job descriptions: `safety`, `inventory`, `sales`, `cost`, `leadership`, `software`, and so on
  - the special topic `duty` marks a responsibility rather than a result (usually imported from an old resume). Deep dives try to turn duty claims into results.
- **Trailing parts**, each introduced by ` — ` (an em dash with spaces):
  - `src:` names the sources.
  - `note:` holds caveats, such as how a number was estimated or what it does NOT mean.
- Statements use plain past tense and the user's vocabulary. Each holds exactly one fact or result. Keep the number in the statement itself.
- Claims not tied to a position (side projects, community work, licenses) go in the matching section under a `#### Claims` line, or as bare claim lines.

### Framings (section 16)
```
- F-01 · use: "led daily safety huddles for second shift" · avoid: "safety manager" · why: never held the formal title
```
`use:` is the approved wording. It may change grammatical person but never substance. `avoid:` lists wording that must not appear (several values separated by ` / `).

### Exclusions (section 15)
```
- X-01 · Do not mention the 2017 gap or the reason for it. · avoid: "laid off" / "terminated"
- X-02 · Do not use the 30% cost-savings number until the period is confirmed.
```
`avoid:` is optional. When present, `verify_claims.py` searches output documents for those phrases.

### Sources (section 18)
```
- SRC-01 · resume · sources/Jordan Alvarez 2018 Resume - Warehouse Mgr.docx · 2026-12-17 · Oldest resume; titles differ from LinkedIn
- SRC-03 · interview · session 2026-12-17 · 2026-12-17 · First intake session
```
Fields: ID · kind (resume, interview, linkedin, review, certificate, website, other) · location · date captured · notes.

---

## gaps.md

```
### G-004 · high · Team size at Ridgeline
- Ask: On your busiest week at Ridgeline, how many people were you scheduling?
- Why: Headcount is the clearest proof of management scope for a manager posting.
- Links: P-01
- Status: cant-recall
- Memory jog: Old schedules or timesheets, a text to the former shift lead, LinkedIn connections from that time
- Source: import of SRC-01
- Log: 2026-12-17 asked; somewhere around 10, maybe more at peak. Will check old schedules.
```
Header: `### G-### · priority · short title`. Priorities: `blocker` (no resume can be made without it), `high`, `normal`, `low`.

Statuses:
- `open`: not asked yet.
- `asked`: asked, waiting on an answer.
- `cant-recall`: the user doesn't remember and has a memory jog to try.
- `deferred`: the user wants to come back to it later.
- `answered`: the answer has been written into profile.md. Note where in the log.
- `wont-share`: the user declined, so it isn't asked again.

`Log:` lines append; never delete them. Keep answered gaps; build_profile counts them.

---

## stories.md

```
### S-01 · Fixing pack-out errors after the move
- Position: P-01
- Claims: C-001, C-004
- Situation: After the warehouse move, customers were getting wrong items, and returns were eating the margin.
- Action: Jordan mapped where errors started, added scan-to-verify at pack-out, and retrained both shifts in a week.
- Result: Mis-picks fell from about 2% to under 0.5% within two months.
- Good for: accuracy, process improvement, training, "tell me about a problem you fixed"
```

---

## ID rules
- Never reuse or renumber an ID. Deleted items leave a hole; that's fine.
- The next ID is the highest existing number + 1. `build_profile.py --next-ids` prints them.
- Widths: P-01, C-001, F-01, X-01, SRC-01, G-001, S-01.
