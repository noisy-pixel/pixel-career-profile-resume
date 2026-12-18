"""Shared helpers: pull text out of resume.json / cover-letter.json by location."""
from __future__ import annotations

import re


def plain(text) -> str:
    return re.sub(r"\*\*(.+?)\*\*", r"\1", str(text or ""))


def regions(doc: dict) -> list[tuple[str, str]]:
    """Return (region, text) pairs in reading order. Regions: headline, summary, highlights,
    skills, first_role, experience, education, other, letter."""
    out: list[tuple[str, str]] = []
    basics = doc.get("basics", {}) or {}
    if basics.get("headline"):
        out.append(("headline", plain(basics["headline"])))
    if doc.get("doctype") == "cover-letter" or "paragraphs" in doc:
        if doc.get("subject"):
            out.append(("letter", plain(doc["subject"])))
        for p in doc.get("paragraphs", []):
            out.append(("letter", plain(p)))
        return out
    if doc.get("summary"):
        out.append(("summary", plain(doc["summary"])))
    first_role_done = False
    for sec in doc.get("sections", []) or []:
        t = sec.get("type", "text")
        if sec.get("heading"):
            out.append(("heading", plain(sec["heading"])))
        if t == "highlights":
            for i in sec.get("items", []):
                out.append(("highlights", plain(f"{i.get('label', '')}: {i.get('text', '')}")))
        elif t == "experience":
            for item in sec.get("items", []):
                if item.get("blurb"):
                    out.append(("experience", plain(item["blurb"])))
                roles = item.get("roles") or [item]
                for r in roles:
                    region = "experience" if first_role_done else "first_role"
                    out.append((region, plain(r.get("title", ""))))
                    for b in r.get("bullets") or []:
                        text = b if isinstance(b, str) else f"{b.get('lead', '')}: {b.get('text', '')}"
                        out.append((region, plain(text)))
                    first_role_done = True
        elif t == "skills":
            for g in sec.get("groups", []):
                out.append(("skills", plain(f"{g.get('label', '')}: {', '.join(g.get('items', []))}")))
        elif t in ("education", "certifications"):
            for e in sec.get("items", []):
                out.append(("education", plain(" ".join(str(e.get(k, "")) for k in ("title", "org", "detail")))))
        elif t == "list":
            for x in sec.get("items", []):
                out.append(("other", plain(x)))
        else:
            out.append(("other", plain(sec.get("text", ""))))
    return out


def bullets_with_claims(doc: dict):
    """Yield (location, text, claim_ids) for every traceable unit of content."""
    if doc.get("doctype") == "cover-letter" or "paragraphs" in doc:
        claims = doc.get("claims") or []
        for i, p in enumerate(doc.get("paragraphs", []), 1):
            yield f"paragraph {i}", plain(p), claims
        return
    for sec in doc.get("sections", []) or []:
        if sec.get("type") != "experience":
            continue
        for item in sec.get("items", []):
            for r in item.get("roles") or [item]:
                for n, b in enumerate(r.get("bullets") or [], 1):
                    if isinstance(b, str):
                        yield f"{item.get('org', '?')} / {r.get('title', '?')} bullet {n}", plain(b), []
                    else:
                        text = f"{b.get('lead', '')}: {b.get('text', '')}" if b.get("lead") else b.get("text", "")
                        yield f"{item.get('org', '?')} / {r.get('title', '?')} bullet {n}", plain(text), b.get("claims") or []
