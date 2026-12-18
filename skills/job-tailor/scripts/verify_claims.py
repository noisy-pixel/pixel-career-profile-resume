#!/usr/bin/env python3
"""Honesty check: every fact in a tailored resume or cover letter must trace back to the profile.

Usage:
  python verify_claims.py <application_dir>            # checks resume.json and cover-letter.json there
  python verify_claims.py --doc resume.json [--doc cover-letter.json] [--profile DIR]

Uses <profile>/profile.json (run build_profile.py first). Reports:
  ERROR  claim IDs that don't exist, are tagged unsure/excluded, or sit in Private context (section 17)
  ERROR  wording that an approved framing or an exclusion says to avoid
  WARN   numbers that appear nowhere in the profile (possible invention)
  WARN   bullets with no claim IDs (untraceable), titles/companies/years that don't match a position
  WARN   estimate-based claims written without hedging ("about", "roughly", "more than"...)
  WARN   words the person said don't sound like them
  NOTE   sourced (unconfirmed) and company-scope claims in use, to double-check wording
Exit code 1 when there are errors. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "career-interview" / "scripts"))
from doc_text import bullets_with_claims, plain, regions  # noqa: E402
from build_profile import locate_profile  # noqa: E402

NUM_RE = re.compile(r"(?<![\w.])[$£€]?\d[\d,]*(?:\.\d+)?(?:\s?%|\+|[kKM]\b)?")
HEDGES = re.compile(r"\b(about|approximately|approx\.?|roughly|around|nearly|almost|more than|over|up to|at least|"
                    r"estimated|some|close to|~)\b|\+|~", re.I)


def number_keys(text: str) -> set[str]:
    keys = set()
    for m in NUM_RE.finditer(text):
        raw = m.group(0)
        digits = re.sub(r"[^\d.]", "", raw).strip(".")
        if not digits:
            continue
        is_pct = "%" in raw
        try:
            val = float(digits)
        except ValueError:
            continue
        if not is_pct and val.is_integer() and 1950 <= val <= 2100:
            continue  # years are checked separately against positions
        if not is_pct and val < 2:
            continue  # "1 shift", "one" style trivia
        keys.add(("%" if is_pct else "") + (str(int(val)) if val.is_integer() else str(val)))
    return keys


PRIVATE_SECTION = 17  # "Private context": never backing for anything in a document


def profile_corpus(p: dict) -> str:
    private = {slug for slug, sec in p.get("sections", {}).items() if sec.get("number") == PRIVATE_SECTION}
    parts = [p.get("summary", "")]
    parts += [json.dumps(p.get("identity", {})), json.dumps(p.get("targets", {}))]
    for pos in p.get("positions", []):
        parts += [pos.get("title", ""), pos.get("company", ""), json.dumps(pos.get("fields", {})), pos.get("narrative", "")]
    for c in p.get("claims", []):
        if c.get("verification") not in ("excluded",) and c.get("section") not in private:
            parts += [c.get("statement", ""), c.get("note", "")]
    for slug, sec in p.get("sections", {}).items():
        if slug in private:
            continue
        parts += [json.dumps(sec.get("fields", {})), " ".join(sec.get("items", [])), sec.get("text", "")]
        for sub in sec.get("subsections", []):
            parts += [" ".join(sub.get("items", [])), sub.get("text", "")]
    for s in p.get("stories", []):
        parts += [s.get("situation", ""), s.get("action", ""), s.get("result", "")]
    return "\n".join(parts)


def tokens(s: str) -> set[str]:
    stop = {"the", "and", "of", "inc", "llc", "corp", "corporation", "co", "company", "ltd", "l.p.", "lp", "group"}
    return {t for t in re.findall(r"[a-z0-9]+", s.lower()) if t not in stop}


def overlap(a: str, b: str) -> float:
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / min(len(ta), len(tb))


def title_score(a: str, b: str) -> float:
    """Order-aware title similarity: exact > same words > partial overlap."""
    na, nb = " ".join(re.findall(r"[a-z0-9]+", a.lower())), " ".join(re.findall(r"[a-z0-9]+", b.lower()))
    if na == nb:
        return 2.0
    if na in nb or nb in na:
        return 1.5
    return overlap(a, b)


def years(s: str) -> set[str]:
    return set(re.findall(r"(?:19|20)\d\d", s or ""))


def check(doc: dict, name: str, prof: dict) -> tuple[list, list, list]:
    errors, warns, notes = [], [], []
    claims = {c["id"]: c for c in prof.get("claims", [])}
    corpus_numbers = number_keys(profile_corpus(prof))
    full_text = "\n".join(t for _, t in regions(doc))
    low = full_text.lower()

    # 1. claim references
    used: dict[str, list[str]] = {}
    for where, text, ids in bullets_with_claims(doc):
        if not ids and text.strip():
            warns.append(f"{name}: {where} has no claim IDs (untraceable): \"{text[:70]}\"")
        for cid in ids:
            c = claims.get(cid)
            if not c:
                errors.append(f"{name}: {where} cites {cid}, which does not exist in the profile")
                continue
            used.setdefault(cid, []).append(where)
            v = c.get("verification")
            if (prof.get("sections", {}).get(c.get("section"), {}) or {}).get("number") == PRIVATE_SECTION:
                errors.append(f"{name}: {where} uses {cid}, which is in Private context (section 17) and may never be used")
            elif v in ("unsure", "excluded"):
                errors.append(f"{name}: {where} uses {cid}, tagged '{v}': \"{c['statement'][:70]}\"")
            elif v == "estimate" and c.get("numbers") and not HEDGES.search(text):
                warns.append(f"{name}: {where} uses estimate {cid} without hedging (about/roughly/more than)")
            elif v == "sourced":
                notes.append(f"{name}: {cid} is from a document and not yet confirmed by the person")
            if c.get("scope") == "company":
                notes.append(f"{name}: {cid} is a company-level result; make sure the wording does not claim it personally")

    # 1b. contact details must come from the profile's Identity section
    basics = doc.get("basics", {}) or {}
    identity = {k.lower(): (v or "").strip() for k, v in (prof.get("identity", {}) or {}).items()}
    for key in ("name", "location", "phone", "email"):
        val = str(basics.get(key, "") or "").strip()
        if not val:
            continue
        known = identity.get(key, "")
        if not known:
            warns.append(f"{name}: {key} '{val}' is not in the profile (Identity section is empty for it); confirm and record it first")
        elif re.sub(r"\W", "", val.lower()) != re.sub(r"\W", "", known.lower()) and key != "location":
            warns.append(f"{name}: {key} '{val}' differs from the profile's '{known}'")
        elif key == "location" and not (tokens(val) & tokens(known)):
            warns.append(f"{name}: location '{val}' differs from the profile's '{known}'")

    # 2. numbers that the profile never mentions
    contact = " ".join(str(basics.get(k, "")) for k in ("phone", "email", "location"))
    contact_nums = number_keys(contact)
    for key in sorted(number_keys(full_text) - corpus_numbers - contact_nums):
        shown = key.lstrip("%") + ("%" if key.startswith("%") else "")
        warns.append(f"{name}: the number {shown} does not appear in the profile. Fine only if it is simple math on "
                     "profile facts (a sum, a span of years); otherwise remove it")

    # 3. framings and exclusions
    for f in prof.get("framings", []):
        for phrase in f.get("avoid", []):
            if phrase and phrase.lower() in low:
                errors.append(f"{name}: uses \"{phrase}\", which framing {f['id']} says to avoid (use: \"{f.get('use')}\")")
    for x in prof.get("exclusions", []):
        for phrase in x.get("avoid", []):
            if phrase and phrase.lower() in low:
                errors.append(f"{name}: uses \"{phrase}\", excluded by {x['id']}: {x.get('text')}")
    voice = {}
    for sec in prof.get("sections", {}).values():
        if "voice" in sec.get("title", "").lower():
            voice = sec.get("fields", {})
    dislikes = [w.strip().lower() for w in re.split(r"[,;]", voice.get("Words that do not sound like me", "")) if w.strip()]
    for w in dislikes:
        if re.search(rf"\b{re.escape(w)}", low):
            warns.append(f"{name}: uses \"{w}\", which the person said does not sound like them")

    # 4. experience entries must match real positions
    positions = prof.get("positions", [])
    for sec in doc.get("sections", []) or []:
        if sec.get("type") != "experience":
            continue
        for item in sec.get("items", []):
            org = item.get("org", "")
            for r in item.get("roles") or [item]:
                title = r.get("title", "")
                doc_years = years(f"{r.get('start', '')} {r.get('end', '')} {r.get('dates', '')}")
                cands = []
                for p in positions:
                    if overlap(p.get("company", ""), org + " " + plain(item.get("blurb", ""))) < 0.6:
                        continue
                    ts = title_score(p.get("title", ""), title)
                    if ts < 0.6:
                        continue
                    prof_years = years(f"{p.get('start', '')} {p.get('end', '')}")
                    year_ok = not doc_years or not prof_years or doc_years <= prof_years
                    cands.append((ts + (0.5 if year_ok else 0), year_ok, p))
                if not cands:
                    warns.append(f"{name}: '{title}' at '{org}' does not match any profile position (title or company differs)")
                    continue
                _, year_ok, p = max(cands, key=lambda c: c[0])
                if not year_ok:
                    warns.append(f"{name}: '{title}' at '{org}' shows years {sorted(doc_years)} but {p['id']} says "
                                 f"{p.get('start')} to {p.get('end')}")
    # collapse per-claim notes into one line per kind
    sourced = sorted({n.split(": ")[1].split()[0] for n in notes if "not yet confirmed" in n})
    company = sorted({n.split(": ")[1].split()[0] for n in notes if "company-level" in n})
    notes = []
    if sourced:
        notes.append(f"{name}: unconfirmed (sourced) claims in use: {', '.join(sourced)}. Confirm the important ones with the person")
    if company:
        notes.append(f"{name}: company-level results in use: {', '.join(company)}. Wording must not claim them personally")
    return errors, warns, notes


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("app_dir", nargs="?")
    ap.add_argument("--doc", action="append", default=[])
    ap.add_argument("--profile", help="Profile folder (holds profile.json)")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    docs = [Path(d) for d in args.doc]
    if args.app_dir:
        base = Path(args.app_dir)
        docs += [p for p in (base / "resume.json", base / "cover-letter.json") if p.exists()]
    if not docs:
        print("Nothing to check: pass an application folder or --doc files.", file=sys.stderr)
        return 1
    profile_dir = Path(args.profile) if args.profile else (
        Path(args.app_dir).resolve().parent.parent if args.app_dir else locate_profile(None))
    pj = profile_dir / "profile.json"
    if not pj.exists():
        print(f"No profile.json in {profile_dir}. Run build_profile.py first.", file=sys.stderr)
        return 1
    prof = json.loads(pj.read_text(encoding="utf-8"))

    all_e = all_w = 0
    for d in docs:
        doc = json.loads(d.read_text(encoding="utf-8"))
        if "doctype" not in doc:
            doc["doctype"] = "cover-letter" if "paragraphs" in doc else "resume"
        errors, warns, notes = check(doc, d.name, prof)
        all_e += len(errors)
        all_w += len(warns)
        for label, items in (("ERROR", errors), ("WARN ", warns), ("NOTE ", notes)):
            for i in items:
                print(f"{label} {i}")
    print(f"\n{all_e} error(s), {all_w} warning(s).", "Fix every error before sending." if all_e else "")
    return 1 if all_e else 0


if __name__ == "__main__":
    sys.exit(main())
