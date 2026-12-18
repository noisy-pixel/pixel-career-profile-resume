# Cover letters, short notes and screening answers

A cover letter does what a resume can't: it connects the person's story to **this** employer's problem, in the person's own voice. Keep it to 250–380 words, three or four paragraphs, and one page.

## Structure
1. **Opening (2–3 sentences)**: the role, plus the single most relevant proof or connection. Never "I am writing to apply for…" or "My name is…". Some ways in:
   - *Problem match*: "You're standing up a warehouse for retired server fleets. I spent six years shipping servers for Corvan Electronics, the people who build them."
   - *Result first*: "When I took over second shift at Northline, it was where good people went to quit. Four years later it's the shift people ask to move to."
   - *Genuine connection*: a referral (name them only with permission), using the product, or the industry.
2. **Evidence (1–2 paragraphs)**: two or three achievements that answer the posting's main themes. Tell them as small stories (situation, what they did, result), drawn from `stories.md` and the claims. Use numbers exactly as the profile has them.
3. **The fit, and honest gaps (optional, 2–3 sentences)**: why this role and this company. Address one significant gap honestly if it helps: "I haven't worked in an R2v3-certified facility, but I've built the procedures and audit trails that certification asks for, and I'm glad to lead that work."
4. **Close (1–2 sentences)**: a concrete, confident next step. No begging, no "I look forward to hearing from you at your earliest convenience."

## Voice and tone by field
- **Ops, logistics and trades**: plain, direct, concrete. Short sentences. Talk about trucks, floors, shifts and numbers, not "synergies".
- **Business and sales**: warmer and more energetic, results-forward, with some personality.
- **Tech**: specific and technical. Name the systems and problems.
- **Conservative fields**: more formal, the full salutation, no contractions.

Always check profile section 14 (voice) and the person's dislike list. Read the draft once as if it were the person talking, and cut anything they wouldn't say.

## Salutation and recipient
- Use a name when the posting or the person provides one ("Dear Priya,"). Otherwise use "Dear Hiring Team," or "Dear <Company> Hiring Team,". Never "To whom it may concern".
- `recipient` in the JSON: name, title and company when known, plus city and state. Leave out the street unless the person has it.

## Rules
- The same truth rules as the resume: every fact traces to claims (list them in `claims`), and estimates keep their hedges.
- Don't repeat the resume bullet by bullet. Choose and tell.
- Don't mention salary, reasons for leaving, or personal circumstances unless the person asks and the profile allows it.
- The TXT render has no letterhead. It's what gets pasted into "cover letter" text boxes and email bodies.

## Short notes ("send a short note on…")
Some postings ask for a specific short piece, for example "a short note on a warehouse or logistics operation you built or ran". Treat it as a mini case study, written to `answers.md` in the application folder:
- 120–250 words unless a length is given;
- structure: the operation and its scale, what was broken or missing, what they built or changed (2–3 specifics), the result with numbers, and one line on what they'd do the same way at this company;
- build it from one story in `stories.md`, plus its claims;
- this can also be the body of the application email. Offer a subject line such as "Warehouse and Logistics Manager — Jordan Alvarez".

## Screening questions
For application-form questions ("Why do you want to work here?", "Describe your experience with X", "Years of experience with Y?"):
- answer each in `answers.md` under the question as a heading;
- keep within any character limit, and say how long each answer is;
- give exact numbers from the profile for "years of" questions, rounded down;
- for yes/no eligibility questions (authorization, license, shift availability), use section 13. If it's empty, ask; never guess.
