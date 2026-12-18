#!/usr/bin/env python3
"""Parse profile.md + gaps.md + stories.md into profile.json and print a health report.

Usage:
  python build_profile.py [--profile DIR]            # write profile.json, print the health report
  python build_profile.py --gaps 5                    # also list the 5 most important open gaps
  python build_profile.py --next-ids                  # print the next free ID of every kind
  python build_profile.py --quiet                     # write profile.json, print only problems

The folder is found from --profile, else the working folder (or a "Career Profile" folder in it) when it
holds a profile, else ~/.career-profile/config.json, else ~/Documents/Career Profile.
The format is documented in ../references/profile-template.md. Standard library only.
Exit code: 0 ok, 1 profile missing, 2 parse problems were found (profile.json is still written).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

CONFIG_PATH = Path(os.environ.get("CAREER_PROFILE_CONFIG", Path.home() / ".career-profile" / "config.json"))
DEFAULT_DIR = Path.home() / "Documents" / "Career Profile"

SEP = re.compile(r"\s+[·|]\s+")
TRAIL = re.compile(r"\s+(?:—|--)\s+")
SECTION_RE = re.compile(r"^##\s+(\d+)\.\s+(.+?)\s*$")
H3_RE = re.compile(r"^###\s+(.+?)\s*$")
H4_RE = re.compile(r"^####\s+(.+?)\s*$")
POS_RE = re.compile(r"^(P-\d+)\s*[·|]\s*(.+)$")
CLAIM_RE = re.compile(r"^\s*[-*]\s+(C-\d+)\s+\[([^\]]*)\]\s+(.+?)\s*$")
ID_LINE_RE = re.compile(r"^\s*[-*]\s+((?:F|X|SRC)-\d+)\s*[·|:]\s*(.+?)\s*$")
FIELD_RE = re.compile(r"^\s*[-*]\s+([A-Za-z][A-Za-z /&'()-]{0,40}?):\s*(.*?)\s*$")
BULLET_RE = re.compile(r"^\s*[-*]\s+(.+?)\s*$")
GAP_RE = re.compile(r"^(G-\d+)\s*[·|]\s*(\w[\w-]*)\s*[·|]\s*(.+)$")
STORY_RE = re.compile(r"^(S-\d+)\s*[·|]\s*(.+)$")
NUMBER_RE = re.compile(r"(?<![A-Za-z])[$£€]?\d[\d,]*(?:\.\d+)?\s*(?:%|k|K|M|million|thousand|x|X)?")
PLACEHOLDER_RE = re.compile(r"^_\(.*\)_$")

VERIFICATION = {"confirmed", "sourced", "estimate", "unsure", "excluded"}
SCOPE = {"personal", "team", "company"}
GAP_PRIORITIES = ["blocker", "high", "normal", "low"]
GAP_STATUSES = {"open", "asked", "cant-recall", "deferred", "answered", "wont-share"}
GAP_ACTIVE = {"open", "asked", "cant-recall", "deferred"}
USABLE = {"confirmed", "sourced", "estimate"}


def is_profile_dir(folder: Path) -> bool:
    """True when the folder holds a career-profile profile.md (not just any file of that name)."""
    try:
        head = (folder / "profile.md").read_text(encoding="utf-8", errors="ignore")[:400]
    except OSError:
        return False
    return "profile_version:" in head


def workspace_profile(start: Path | None = None) -> Path | None:
    """A profile in the folder the agent is working in: the project folder itself, or a
    "Career Profile" folder inside it. Sandboxed apps (Codex, Cowork projects) can often
    write only there, and every new chat in the project starts in it."""
    cwd = (start or Path.cwd()).resolve()
    for cand in (cwd, cwd / "Career Profile"):
        if is_profile_dir(cand):
            return cand
    return None


def find_profile(arg: str | None) -> tuple[Path, str]:
    """Return (folder, how it was found): --profile, the working folder, the saved config, or the default."""
    if arg:
        return Path(arg).expanduser().resolve(), "argument"
    ws = workspace_profile()
    if ws:
        return ws, "working folder"
    try:
        cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        if cfg.get("profile_dir"):
            return Path(cfg["profile_dir"]), "saved config"
    except (OSError, ValueError):
        pass
    return DEFAULT_DIR, "default"


def locate_profile(arg: str | None) -> Path:
    return find_profile(arg)[0]


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def split_frontmatter(text: str) -> tuple[dict, str]:
    meta: dict = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            for line in text[3:end].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            text = text[end + 4:]
    return meta, text


def parse_dates(raw: str) -> tuple[str, str]:
    parts = re.split(r"\s+(?:to|–|—|-)\s+", raw.strip(), maxsplit=1)
    start = parts[0].strip() if parts else ""
    end = parts[1].strip() if len(parts) > 1 else ""
    return start, end


def parse_trailing(text: str) -> tuple[str, dict]:
    parts = TRAIL.split(text)
    extra: dict = {}
    head = parts[0].strip()
    for part in parts[1:]:
        if ":" in part:
            k, v = part.split(":", 1)
            extra[k.strip().lower()] = v.strip()
        else:
            head += " — " + part
    return head, extra


def parse_kv_parts(raw: str) -> dict:
    """Parse 'use: "x" · avoid: "y" / "z" · why: ...' into a dict."""
    out: dict = {}
    for chunk in SEP.split(raw):
        if ":" in chunk:
            k, v = chunk.split(":", 1)
            out[k.strip().lower()] = v.strip()
        else:
            out.setdefault("text", chunk.strip())
    return out


def quoted_list(value: str) -> list[str]:
    if not value:
        return []
    found = re.findall(r'"([^"]+)"', value)
    if found:
        return found
    return [v.strip() for v in value.split(" / ") if v.strip()]


def parse_claim(match: re.Match, position: str | None, section: str, warnings: list) -> dict:
    cid, tag_text, rest = match.groups()
    tags = [t.strip().lower() for t in tag_text.split(",") if t.strip()]
    verification = [t for t in tags if t in VERIFICATION]
    scope = [t for t in tags if t in SCOPE]
    topics = [t for t in tags if t not in VERIFICATION and t not in SCOPE]
    statement, extra = parse_trailing(rest)
    if len(verification) != 1:
        warnings.append(f"{cid}: needs exactly one verification tag ({', '.join(sorted(VERIFICATION))})")
    if len(scope) != 1:
        warnings.append(f"{cid}: needs exactly one scope tag (personal, team, company)")
    sources = [s.strip() for s in re.split(r"[,;]", extra.get("src", "")) if s.strip()]
    return {
        "id": cid,
        "statement": statement,
        "verification": verification[0] if verification else "unsure",
        "scope": scope[0] if scope else "personal",
        "topics": topics,
        "sources": sources,
        "note": extra.get("note", ""),
        "position": position,
        "section": section,
        "numbers": [n.strip() for n in NUMBER_RE.findall(statement) if re.search(r"\d", n)],
    }


def parse_profile(text: str, warnings: list) -> dict:
    meta, body = split_frontmatter(text)
    sections: dict = {}
    positions: list = []
    claims: list = []
    framings: list = []
    exclusions: list = []
    sources: list = []

    current_sec = None
    current_pos = None
    for lineno, line in enumerate(body.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith(">"):
            continue
        m = SECTION_RE.match(line)
        if m:
            num, title = m.groups()
            slug = slugify(title)
            current_sec = {"number": int(num), "title": title, "fields": {}, "items": [], "text": [], "subsections": [],
                           "ids": []}
            sections[slug] = current_sec
            current_pos = None
            continue
        if current_sec is None:
            continue
        m = H3_RE.match(line)
        if m and not line.startswith("####"):
            heading = m.group(1)
            pm = POS_RE.match(heading)
            if pm:
                pid, rest = pm.groups()
                parts = SEP.split(rest)
                title = parts[0] if parts else ""
                company = parts[1] if len(parts) > 1 else ""
                start, end = parse_dates(parts[2]) if len(parts) > 2 else ("", "")
                if len(parts) < 3:
                    warnings.append(f"{pid}: header should be 'P-NN · Title · Company · Start to End' (line {lineno})")
                current_pos = {"id": pid, "title": title, "company": company, "start": start, "end": end,
                               "fields": {}, "narrative": [], "claims": [], "section": slugify(current_sec["title"])}
                positions.append(current_pos)
            else:
                current_pos = None
                current_sec["subsections"].append({"title": heading, "items": [], "text": []})
            continue
        if H4_RE.match(line):
            continue  # "#### Claims" and similar are cosmetic

        sec_slug = slugify(current_sec["title"])
        m = CLAIM_RE.match(line)
        if m:
            claim = parse_claim(m, current_pos["id"] if current_pos else None, sec_slug, warnings)
            claims.append(claim)
            current_sec["ids"].append(claim["id"])
            if current_pos:
                current_pos["claims"].append(claim["id"])
            continue
        m = ID_LINE_RE.match(line)
        if m:
            iid, rest = m.groups()
            current_sec["ids"].append(iid)
            kv = parse_kv_parts(rest)
            if iid.startswith("F-"):
                framings.append({"id": iid, "use": (quoted_list(kv.get("use", "")) or [kv.get("use", "")])[0],
                                 "avoid": quoted_list(kv.get("avoid", "")), "why": kv.get("why", ""), "raw": rest})
            elif iid.startswith("X-"):
                exclusions.append({"id": iid, "text": kv.get("text", rest), "avoid": quoted_list(kv.get("avoid", "")),
                                   "raw": rest})
            else:
                parts = SEP.split(rest)
                sources.append({"id": iid, "kind": parts[0] if parts else "",
                                "location": parts[1] if len(parts) > 1 else "",
                                "date": parts[2] if len(parts) > 2 else "",
                                "notes": " · ".join(parts[3:]) if len(parts) > 3 else ""})
            continue
        m = FIELD_RE.match(line)
        if m:
            key, value = m.groups()
            target = current_pos["fields"] if current_pos else current_sec["fields"]
            target[key.strip()] = value.strip()
            continue
        m = BULLET_RE.match(line)
        if m:
            item = m.group(1)
            if current_pos:
                current_pos["narrative"].append(item)
            elif current_sec["subsections"]:
                current_sec["subsections"][-1]["items"].append(item)
            else:
                current_sec["items"].append(item)
            continue
        if line.startswith("#"):
            continue
        stripped = line.strip()
        if PLACEHOLDER_RE.match(stripped):
            continue
        if current_pos:
            current_pos["narrative"].append(stripped)
        elif current_sec["subsections"]:
            current_sec["subsections"][-1]["text"].append(stripped)
        else:
            current_sec["text"].append(stripped)

    for pos in positions:
        pos["narrative"] = "\n".join(pos["narrative"])
    for sec in sections.values():
        sec["text"] = "\n".join(sec["text"])
        for sub in sec["subsections"]:
            sub["text"] = "\n".join(sub["text"])

    def sec(name_fragment: str) -> dict:
        for slug, s in sections.items():
            if name_fragment in slug:
                return s
        return {"fields": {}, "items": [], "text": "", "subsections": []}

    return {
        "meta": meta,
        "identity": sec("identity")["fields"],
        "targets": sec("target")["fields"],
        "summary": sec("summary")["text"],
        "positions": positions,
        "claims": claims,
        "framings": framings,
        "exclusions": exclusions,
        "sources": sources,
        "sections": sections,
    }


def parse_blocks(text: str, header_re: re.Pattern) -> list[tuple[re.Match, dict, list]]:
    """Split a gaps/stories file into (header match, fields, log lines) blocks."""
    blocks = []
    current = None
    for line in text.splitlines():
        m = H3_RE.match(line)
        if m and not line.startswith("####"):
            hm = header_re.match(m.group(1))
            current = (hm, {}, []) if hm else None
            if current:
                blocks.append(current)
            continue
        if current is None:
            continue
        fm = FIELD_RE.match(line)
        if fm:
            key, value = fm.group(1).strip().lower(), fm.group(2).strip()
            if key == "log":
                current[2].append(value)
            else:
                current[1][key] = value
        elif line.strip().startswith(("-", "*")) and current[2]:
            current[2].append(BULLET_RE.match(line).group(1))
    return blocks


def parse_gaps(text: str, warnings: list) -> list:
    gaps = []
    for hm, fields, log in parse_blocks(text, GAP_RE):
        gid, priority, title = hm.groups()
        priority = priority.lower()
        status = fields.get("status", "open").split()[0].lower() if fields.get("status") else "open"
        if priority not in GAP_PRIORITIES:
            warnings.append(f"{gid}: unknown priority '{priority}' (use {', '.join(GAP_PRIORITIES)})")
        if status not in GAP_STATUSES:
            warnings.append(f"{gid}: unknown status '{status}' (use {', '.join(sorted(GAP_STATUSES))})")
        gaps.append({
            "id": gid, "priority": priority, "title": title.strip(), "status": status,
            "ask": fields.get("ask", ""), "why": fields.get("why", ""),
            "links": [x.strip() for x in re.split(r"[,;]", fields.get("links", "")) if x.strip()],
            "memory_jog": fields.get("memory jog", ""), "source": fields.get("source", ""), "log": log,
        })
    return gaps


def parse_stories(text: str) -> list:
    stories = []
    for hm, fields, _ in parse_blocks(text, STORY_RE):
        sid, title = hm.groups()
        stories.append({
            "id": sid, "title": title.strip(), "position": fields.get("position", ""),
            "claims": [x.strip() for x in re.split(r"[,;]", fields.get("claims", "")) if x.strip()],
            "situation": fields.get("situation", ""), "action": fields.get("action", ""),
            "result": fields.get("result", ""), "good_for": fields.get("good for", ""),
        })
    return stories


def next_ids(data: dict) -> dict:
    def nxt(prefix: str, ids: list, width: int) -> str:
        nums = [int(i.split("-")[1]) for i in ids if re.match(rf"^{prefix}-\d+$", i)]
        return f"{prefix}-{(max(nums) + 1 if nums else 1):0{width}d}"

    return {
        "position": nxt("P", [p["id"] for p in data["positions"]], 2),
        "claim": nxt("C", [c["id"] for c in data["claims"]], 3),
        "framing": nxt("F", [f["id"] for f in data["framings"]], 2),
        "exclusion": nxt("X", [x["id"] for x in data["exclusions"]], 2),
        "source": nxt("SRC", [s["id"] for s in data["sources"]], 2),
        "gap": nxt("G", [g["id"] for g in data["gaps"]], 3),
        "story": nxt("S", [s["id"] for s in data["stories"]], 2),
    }


def health(data: dict, warnings: list) -> dict:
    claims = data["claims"]
    claim_ids = {c["id"] for c in claims}
    source_ids = {s["id"] for s in data["sources"]}
    pos_ids = {p["id"] for p in data["positions"]}

    # Integrity checks
    for kind, items in (("claim", claims), ("position", data["positions"]), ("gap", data["gaps"]),
                        ("story", data["stories"]), ("source", data["sources"])):
        dupes = [i for i, n in Counter(x["id"] for x in items).items() if n > 1]
        for d in dupes:
            warnings.append(f"duplicate {kind} ID {d}")
    for c in claims:
        for s in c["sources"]:
            if s not in source_ids:
                warnings.append(f"{c['id']}: source {s} is not listed in section 18")
    for s in data["stories"]:
        for cid in s["claims"]:
            if cid not in claim_ids:
                warnings.append(f"{s['id']}: claim {cid} does not exist")
    for g in data["gaps"]:
        for link in g["links"]:
            if link not in pos_ids | claim_ids and not link.startswith(("§", "section")):
                warnings.append(f"{g['id']}: link {link} does not match a position or claim")

    identity = data["identity"]
    missing_identity = [k for k in ("Name", "Location", "Phone", "Email") if not identity.get(k)]
    targets_missing = [k for k in ("Target roles", "Field", "Level") if not data["targets"].get(k)]
    empty_sections = [s["title"] for s in data["sections"].values()
                      if not (s["fields"] and any(s["fields"].values())) and not s["items"] and not s["text"]
                      and not s["subsections"] and not s["ids"] and s["title"] not in ("Positions",)]
    per_pos = []
    for p in data["positions"]:
        pcs = [c for c in claims if c["position"] == p["id"]]
        usable = [c for c in pcs if c["verification"] in USABLE]
        per_pos.append({
            "id": p["id"], "title": p["title"], "company": p["company"], "dates": f"{p['start']} to {p['end']}",
            "claims": len(pcs), "usable_claims": len(usable),
            "quantified": sum(1 for c in usable if c["numbers"]),
            "thin": len(usable) < 3,
        })
    verification = Counter(c["verification"] for c in claims)
    scope = Counter(c["scope"] for c in claims)
    active = [g for g in data["gaps"] if g["status"] in GAP_ACTIVE]
    active.sort(key=lambda g: (GAP_PRIORITIES.index(g["priority"]) if g["priority"] in GAP_PRIORITIES else 9, g["id"]))
    by_priority = Counter(g["priority"] for g in active)
    by_status = Counter(g["status"] for g in data["gaps"])
    blockers = [g["id"] for g in active if g["priority"] == "blocker"]

    recent = per_pos[:2]
    if not data["positions"] and not claims:
        readiness = "not-started"
    elif missing_identity[:1] == ["Name"] or not data["positions"] or blockers:
        readiness = "thin"
    elif all(not p["thin"] for p in recent) and sum(p["quantified"] for p in recent) >= 2:
        readiness = "strong" if verification.get("confirmed", 0) >= max(5, len(claims) // 2) else "usable"
    else:
        readiness = "usable" if sum(p["usable_claims"] for p in recent) >= 3 else "thin"

    return {
        "readiness": readiness,
        "missing_identity": missing_identity,
        "targets_missing": targets_missing,
        "summary_written": bool(data["summary"].strip()),
        "empty_sections": empty_sections,
        "positions": per_pos,
        "claims_total": len(claims),
        "claims_by_verification": dict(verification),
        "claims_by_scope": dict(scope),
        "gaps_by_status": dict(by_status),
        "active_gaps_by_priority": dict(by_priority),
        "blockers": blockers,
        "stories": len(data["stories"]),
        "framings": len(data["framings"]),
        "exclusions": len(data["exclusions"]),
    }


def render_report(data: dict, top_gaps: int) -> str:
    h = data["health"]
    lines = [f"Profile: {data['profile_dir']}", f"Readiness: {h['readiness'].upper()}"]
    if h["missing_identity"]:
        lines.append(f"Missing identity: {', '.join(h['missing_identity'])}")
    if h["targets_missing"]:
        lines.append(f"Missing targets: {', '.join(h['targets_missing'])}")
    if not h["summary_written"]:
        lines.append("Summary: not written yet")
    lines.append(f"Claims: {h['claims_total']} " + str(h["claims_by_verification"]) + " scope " + str(h["claims_by_scope"]))
    lines.append("Positions:")
    for p in h["positions"]:
        flag = "  <- thin" if p["thin"] else ""
        lines.append(f"  {p['id']} {p['title']} @ {p['company']} ({p['dates']}): "
                     f"{p['usable_claims']} usable claims, {p['quantified']} with numbers{flag}")
    if h["empty_sections"]:
        lines.append(f"Empty sections: {', '.join(h['empty_sections'])}")
    lines.append(f"Stories: {h['stories']}  Framings: {h['framings']}  Exclusions: {h['exclusions']}")
    lines.append(f"Gaps by status: {h['gaps_by_status']}  Active by priority: {h['active_gaps_by_priority']}")
    if h["blockers"]:
        lines.append(f"BLOCKERS: {', '.join(h['blockers'])}")
    if top_gaps:
        active = [g for g in data["gaps"] if g["status"] in GAP_ACTIVE]
        active.sort(key=lambda g: (GAP_PRIORITIES.index(g["priority"]) if g["priority"] in GAP_PRIORITIES else 9,
                                   g["status"] == "deferred", g["id"]))
        lines.append(f"Top {min(top_gaps, len(active))} open gaps:")
        for g in active[:top_gaps]:
            lines.append(f"  {g['id']} [{g['priority']}/{g['status']}] {g['title']} :: {g['ask']}")
    lines.append(f"Next IDs: {data['next_ids']}")
    if data["warnings"]:
        lines.append("Problems to fix:")
        lines.extend(f"  - {w}" for w in data["warnings"])
    return "\n".join(lines)


def build(folder: Path) -> dict:
    warnings: list = []
    profile_text = (folder / "profile.md").read_text(encoding="utf-8")
    data = parse_profile(profile_text, warnings)
    gaps_path, stories_path = folder / "gaps.md", folder / "stories.md"
    data["gaps"] = parse_gaps(gaps_path.read_text(encoding="utf-8"), warnings) if gaps_path.exists() else []
    data["stories"] = parse_stories(stories_path.read_text(encoding="utf-8")) if stories_path.exists() else []
    data["profile_dir"] = str(folder)
    data["schema"] = "career-profile/1"
    data["generated"] = dt.datetime.now().isoformat(timespec="seconds")
    data["next_ids"] = next_ids(data)
    data["health"] = health(data, warnings)
    data["warnings"] = warnings
    return data


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", help="Profile folder")
    ap.add_argument("--gaps", type=int, default=5, help="How many top open gaps to list (default 5)")
    ap.add_argument("--next-ids", action="store_true", help="Print only the next free IDs")
    ap.add_argument("--quiet", action="store_true", help="Print only problems")
    ap.add_argument("--stdout", action="store_true", help="Print profile.json to stdout instead of writing it")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    folder = locate_profile(args.profile)
    if not (folder / "profile.md").is_file():
        print(f"No profile.md in {folder}. Run init_profile.py first, or pass --profile.", file=sys.stderr)
        return 1
    data = build(folder)
    if args.stdout:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0
    (folder / "profile.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.next_ids:
        print(json.dumps(data["next_ids"], indent=2))
    elif args.quiet:
        for w in data["warnings"]:
            print(f"- {w}")
    else:
        print(render_report(data, args.gaps))
    return 2 if data["warnings"] else 0


if __name__ == "__main__":
    sys.exit(main())
