#!/usr/bin/env python3
"""Check how well a tailored resume covers the job posting's language.

Usage:
  python ats_check.py <application_dir>
  python ats_check.py --analysis analysis.json --resume resume.json [--jd jd.md]

Reads analysis.json (requirements with keywords, written during job analysis), resume.json and jd.md.
Reports, for each requirement keyword: found exact / found as a variant / missing, and where it appears
(headline, summary, highlights, skills, first role, elsewhere). Keywords for requirements rated "none"
are listed separately as honest gaps: never plant those. Also lists frequent posting phrases the resume
never uses, as ideas to consider. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from doc_text import regions  # noqa: E402

STOP = set("""a an and are as at be by for from has have in into is it its of on or our the their this to was we
were will with you your they them that these those who what when where which while within without per via
can may must should would could about across after all also any each more most other over such than then
there through under up very well work working role team teams job position candidate candidates experience
years year plus strong ability able including include includes new using use used etc day days every own
one two three four five how here not but if so do does done make made get help""".split())
ORDER = ["headline", "summary", "highlights", "skills", "first_role", "experience", "education", "other", "letter"]


def norm(s: str) -> str:
    s = s.lower().replace("&", " and ")
    s = re.sub(r"[-/_]", " ", s)
    s = re.sub(r"[^a-z0-9+#.% ]", " ", s)
    s = re.sub(r"\.(?=\s|$)", " ", s)  # sentence periods, keep "node.js"
    return re.sub(r"\s+", " ", s).strip()


def stem(w: str) -> str:
    """Tiny suffix stripper so hire/hired/hiring and train/training/trainer match."""
    for suf in ("ization", "ations", "ation", "ings", "ing", "ers", "er", "ies", "ied", "es", "ed", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)]
            break
    return w.rstrip("e")


def stems(text: str) -> list[str]:
    return [stem(w) for w in norm(text).split()]


def find(kw: str, texts: list[tuple[str, str]]) -> tuple[str, list[str]]:
    exact_hits, variant_hits = [], []
    pattern = re.compile(rf"(?<![a-z0-9]){re.escape(kw.lower())}(?![a-z0-9])")
    kws = stems(kw)
    for region, text in texts:
        if pattern.search(text.lower()):
            exact_hits.append(region)
            continue
        ts = stems(text)
        n = len(kws)
        if n and any(ts[i:i + n] == kws for i in range(len(ts) - n + 1)):
            variant_hits.append(region)
        elif norm(kw).replace(" ", "") in norm(text).replace(" ", "") and len(kw) > 3:
            variant_hits.append(region)
    if exact_hits:
        return "exact", sorted(set(exact_hits), key=ORDER.index)
    if variant_hits:
        return "variant", sorted(set(variant_hits), key=ORDER.index)
    return "missing", []


def frequent_phrases(jd: str, resume_text: str, top: int = 15, skip: set | None = None) -> list[tuple[str, int]]:
    skip = skip or set()
    words = [w for w in norm(jd).split() if len(w) > 2 and w not in skip and re.search(r"[a-z]", w)]
    grams = Counter()
    for n in (1, 2, 3):
        for i in range(len(words) - n + 1):
            g = words[i:i + n]
            if g[0] in STOP or g[-1] in STOP or all(w in STOP for w in g):
                continue
            grams[" ".join(g)] += 1
    rn = " " + norm(resume_text) + " "
    out = []
    for g, c in grams.most_common(200):
        if c < 2 or f" {g} " in rn:
            continue
        if any(g in o for o, _ in out):
            continue
        out.append((g, c))
        if len(out) >= top:
            break
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("app_dir", nargs="?", help="Application folder holding analysis.json, resume.json, jd.md")
    ap.add_argument("--analysis")
    ap.add_argument("--resume")
    ap.add_argument("--jd")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    base = Path(args.app_dir) if args.app_dir else None
    analysis_p = Path(args.analysis) if args.analysis else (base / "analysis.json" if base else None)
    resume_p = Path(args.resume) if args.resume else (base / "resume.json" if base else None)
    jd_p = Path(args.jd) if args.jd else (base / "jd.md" if base else None)
    if not analysis_p or not resume_p or not analysis_p.exists() or not resume_p.exists():
        print("Need analysis.json and resume.json (pass an application folder or --analysis/--resume).", file=sys.stderr)
        return 1
    analysis = json.loads(analysis_p.read_text(encoding="utf-8"))
    resume = json.loads(resume_p.read_text(encoding="utf-8"))
    texts = regions(resume)
    resume_text = "\n".join(t for _, t in texts)

    rows, gaps = [], []
    must_total = must_hit = 0
    for req in analysis.get("requirements", []):
        kws = req.get("keywords") or []
        if req.get("rating") == "none":
            gaps.append((req.get("id", "?"), req.get("text", ""), kws))
            continue
        for kw in kws:
            status, where = find(kw, texts)
            rows.append((req.get("kind", "must"), req.get("id", "?"), kw, status, where))
            if req.get("kind", "must") == "must":
                must_total += 1
                must_hit += status != "missing"
    for kw in analysis.get("keywords", []) or []:
        status, where = find(kw, texts)
        rows.append(("extra", "-", kw, status, where))

    print(f"ATS keyword check: {resume_p}")
    if must_total:
        print(f"Must-have keyword coverage: {must_hit}/{must_total} ({round(100 * must_hit / must_total)}%)")
    for label in ("must", "nice", "soft", "extra"):
        sub = [r for r in rows if r[0] == label]
        if not sub:
            continue
        print(f"\n[{label}]")
        for _, rid, kw, status, where in sub:
            mark = {"exact": "OK  ", "variant": "~   ", "missing": "MISS"}[status]
            loc = ", ".join(where) if where else ""
            print(f"  {mark} {rid:>4}  {kw}" + (f"  ({loc})" if loc else ""))
    early = {"headline", "summary", "highlights", "skills", "first_role"}
    late_musts = [r for r in rows if r[0] == "must" and r[3] != "missing" and not (set(r[4]) & early)]
    if late_musts:
        print("\nMust-haves found only deep in the document (consider moving them up):")
        for r in late_musts:
            print(f"  - {r[2]}")
    if gaps:
        print("\nRequirements with no profile evidence (do NOT plant these; address honestly or in the cover letter):")
        for rid, text, kws in gaps:
            print(f"  - {rid}: {text}")
    if jd_p and jd_p.exists():
        job = analysis.get("job", {}) or {}
        skip = set(norm(f"{job.get('company', '')} {job.get('company', '').split(' ')[0]}").split())
        ideas = frequent_phrases(jd_p.read_text(encoding="utf-8"), resume_text, skip=skip)
        if ideas:
            print("\nRepeated posting phrases the resume never uses (use only where the profile supports them):")
            print("  " + "; ".join(f"{g} ×{c}" for g, c in ideas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
