#!/usr/bin/env python3
"""Render a resume or cover-letter JSON file to HTML, PDF, DOCX and TXT.

Usage:
  python render.py resume.json                         # all formats, next to the JSON
  python render.py cover-letter.json --theme classic   # override the theme
  python render.py resume.json --formats html,pdf --out ./out
  python render.py --list-themes

The JSON contract is in ../references/json-schema.md. Standard library only; the PDF comes from
headless Edge/Chrome/Chromium (or Playwright/WeasyPrint if installed). Fonts are embedded into the
HTML so the PDF looks the same on every machine.
Exit code: 0 ok, 1 bad input, 3 PDF could not be made (other formats were still written).
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from docx_writer import Doc  # noqa: E402
from pdf_engines import NoPdfEngine, count_pages, html_to_pdf  # noqa: E402

ASSETS = Path(__file__).resolve().parent.parent / "assets"
THEMES = ASSETS / "themes"
FONTS = ASSETS / "fonts"
FAMILY_NAMES = {"Inter": "Inter", "SpaceGrotesk": "Space Grotesk", "SourceSerif4": "Source Serif 4",
                "SourceSans3": "Source Sans 3", "Figtree": "Figtree"}


# ---------------------------------------------------------------- helpers
def esc(text) -> str:
    return html.escape(str(text or ""), quote=True)


def inline(text: str) -> str:
    """Escape, then allow **bold** only."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(text))


def plain(text: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*", r"\1", str(text or ""))


SMALL_WORDS = {"a", "an", "the", "and", "or", "nor", "but", "for", "of", "in", "on", "at", "to", "by",
               "with", "vs", "vs.", "via", "per", "as", "from", "into"}


def title_case(text: str) -> str:
    """Headline-style Title Case that never lowers a capital: "Skills & systems" -> "Skills & Systems".

    Small words stay lowercase except first and last; words with capitals already ("3PL", "iOS",
    "SAP") are left exactly as written; each part of a hyphenated word is capitalized."""
    words = str(text or "").split(" ")
    last = len(words) - 1

    def cap(part: str) -> str:
        m = re.search(r"[A-Za-z]", part)
        if not m or any(c.isupper() for c in part):
            return part
        i = m.start()
        return part[:i] + part[i].upper() + part[i + 1:]

    out = []
    for n, w in enumerate(words):
        if 0 < n < last and w in SMALL_WORDS:
            out.append(w)
        else:
            out.append("-".join(cap(p) for p in w.split("-")))
    return " ".join(out)


def normalize_titles(doc: dict) -> None:
    """Section headings, strength labels and skill-group labels render in Title Case in every format."""
    if doc.get("summary_heading"):
        doc["summary_heading"] = title_case(doc["summary_heading"])
    for sec in doc.get("sections", []) or []:
        if sec.get("heading"):
            sec["heading"] = title_case(sec["heading"])
        for item in (sec.get("items", []) if sec.get("type") == "highlights" else []):
            if isinstance(item, dict) and item.get("label"):
                item["label"] = title_case(item["label"])
        for g in sec.get("groups", []) or []:
            if g.get("label"):
                g["label"] = title_case(g["label"])


def tint(hex_color: str, amount: float) -> str:
    """Mix a #rrggbb color with white; amount 0..1 is how much of the color is kept."""
    rgb = [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(255 - (255 - c) * amount):02x}" for c in rgb)


def list_themes() -> list[str]:
    return sorted(p.stem for p in THEMES.glob("*.css") if p.stem != "base")


def font_faces(theme_css: str) -> str:
    m = re.search(r"fonts:\s*([^\n]+)", theme_css)
    faces = []
    for token in (m.group(1).split() if m else []):
        fam, _, weight = token.rpartition("-")
        f = FONTS / f"{token}.woff2"
        if not f.exists() or fam not in FAMILY_NAMES:
            continue
        data = base64.b64encode(f.read_bytes()).decode()
        faces.append(f'@font-face{{font-family:"{FAMILY_NAMES[fam]}";font-style:normal;font-weight:{weight};'
                     f'font-display:block;src:url(data:font/woff2;base64,{data}) format("woff2");}}')
    return "\n".join(faces)


def bullet_parts(b) -> tuple[str, str]:
    if isinstance(b, str):
        return "", b
    return b.get("lead", "") or "", b.get("text", "") or ""


def contact_items(basics: dict) -> list[tuple[str, str]]:
    items = []
    for key in ("location", "phone", "email"):
        if basics.get(key):
            url = f"mailto:{basics[key]}" if key == "email" else (f"tel:{basics[key]}" if key == "phone" else "")
            items.append((basics[key], url))
    for link in basics.get("links", []) or []:
        if isinstance(link, str):
            items.append((link, link if link.startswith("http") else f"https://{link}"))
        elif link.get("label") or link.get("url"):
            items.append((link.get("label") or link.get("url"), link.get("url", "")))
    return items


def roles_of(item: dict) -> list[dict]:
    if item.get("roles"):
        return item["roles"]
    return [{k: item.get(k) for k in ("title", "start", "end", "dates", "bullets")}]


def date_range(r: dict) -> str:
    if r.get("dates"):
        return r["dates"]
    start, end = r.get("start") or "", r.get("end") or ""
    return f"{start} – {end}" if start and end else start or end


# ---------------------------------------------------------------- HTML
def html_masthead(basics: dict) -> str:
    contact = "".join(
        f'<a class="c-item" href="{esc(u)}">{esc(t)}</a>' if u else f'<span class="c-item">{esc(t)}</span>'
        for t, u in contact_items(basics))
    headline = f'<p class="headline">{inline(basics.get("headline"))}</p>' if basics.get("headline") else ""
    return (f'<header class="masthead"><div class="identity"><h1 class="name">{esc(basics.get("name"))}</h1>'
            f'{headline}</div><address class="contact">{contact}</address></header>')


def html_section(sec: dict) -> str:
    t, heading = sec.get("type", "text"), sec.get("heading", "")
    h2 = f"<h2>{esc(heading)}</h2>" if heading else ""
    body = ""
    if t == "highlights":
        rows = "".join(f'<div class="hl"><dt>{esc(i.get("label"))}</dt><dd>{inline(i.get("text"))}</dd></div>'
                       for i in sec.get("items", []))
        body = f'<dl class="highlights">{rows}</dl>'
    elif t == "experience":
        jobs = []
        for item in sec.get("items", []):
            loc = f'<span class="job-loc">{esc(item.get("location"))}</span>' if item.get("location") else ""
            blurb = f'<p class="org-blurb">{inline(item.get("blurb"))}</p>' if item.get("blurb") else ""
            roles = []
            for r in roles_of(item):
                lis = []
                for b in r.get("bullets") or []:
                    lead, text = bullet_parts(b)
                    lead_html = f"<strong>{esc(lead)}:</strong> " if lead else ""
                    lis.append(f"<li>{lead_html}{inline(text)}</li>")
                ul = f'<ul class="bullets">{"".join(lis)}</ul>' if lis else ""
                roles.append(f'<div class="role"><div class="role-head"><span class="role-title">{esc(r.get("title"))}'
                             f'</span><span class="dates">{esc(date_range(r))}</span></div>{ul}</div>')
            jobs.append(f'<article class="job"><div class="job-head"><h3 class="org">{esc(item.get("org"))}</h3>{loc}'
                        f'</div>{blurb}{"".join(roles)}</article>')
        body = "".join(jobs)
    elif t == "skills":
        groups = []
        for g in sec.get("groups", []):
            spans = "".join(f"<span>{esc(x)}</span>" for x in g.get("items", []))
            label = f'<h3>{esc(g.get("label"))}</h3>' if g.get("label") else ""
            groups.append(f'<div class="skill-group">{label}<p class="skill-list">{spans}</p></div>')
        body = f'<div class="skill-groups">{"".join(groups)}</div>'
    elif t in ("education", "certifications"):
        entries = []
        for e in sec.get("items", []):
            sub = f'<div class="entry-sub">{inline(e.get("org"))}</div>' if e.get("org") else ""
            det = f'<p class="entry-detail">{inline(e.get("detail"))}</p>' if e.get("detail") else ""
            entries.append(f'<div class="entry"><div class="entry-head"><span class="entry-title">{inline(e.get("title"))}'
                           f'</span><span class="dates">{esc(e.get("dates"))}</span></div>{sub}{det}</div>')
        body = f'<div class="entries">{"".join(entries)}</div>'
    elif t == "list":
        body = f'<ul class="bullets">{"".join(f"<li>{inline(x)}</li>" for x in sec.get("items", []))}</ul>'
    else:
        body = f'<p>{inline(sec.get("text"))}</p>'
    slug = re.sub(r"[^a-z0-9]+", "-", t.lower())
    return f'<section class="sec sec-{slug}">{h2}<div class="sec-body">{body}</div></section>'


def build_html(doc: dict, theme: str, paper: str, accent: str | None) -> str:
    base = (THEMES / "base.css").read_text(encoding="utf-8")
    theme_css = (THEMES / f"{theme}.css").read_text(encoding="utf-8")
    page = "@page { size: Letter; }" if paper == "letter" else "@page { size: A4; }"
    # Pages 2+ carry "Name · Page 2 of 3" in the bottom margin; page 1 never does. Themes style it.
    who = re.sub(r'["\\\n]', "", str((doc.get("basics") or {}).get("name") or ""))
    page += (f'\n@page {{ @bottom-right {{ content: "{who} \\00B7  Page " counter(page) " of " counter(pages); }} }}'
             "\n@page :first { @bottom-right { content: none; } }")
    accent_css = ""
    if accent and re.fullmatch(r"#[0-9a-fA-F]{6}", accent):
        accent_css = (f":root {{ --accent: {accent}; --accent-soft: {tint(accent, 0.09)}; "
                      f"--accent-ring: {tint(accent, 0.16)}; --accent-line: {tint(accent, 0.28)}; }}")
    basics = doc.get("basics", {})
    is_letter = doc.get("doctype") == "cover-letter"
    if is_letter:
        rec = doc.get("recipient", {}) or {}
        rec_lines = [rec.get("name"), rec.get("title"), rec.get("company"), *(rec.get("address") or [])]
        rec_html = "<br>".join(esc(x) for x in rec_lines if x)
        paras = "".join(f"<p>{inline(p)}</p>" for p in doc.get("paragraphs", []))
        subject = f'<p class="subject">{inline(doc.get("subject"))}</p>' if doc.get("subject") else ""
        main = (f'{html_masthead(basics)}<div class="letter-meta"><p class="date">{esc(doc.get("date"))}</p>'
                f'<address class="recipient">{rec_html}</address></div>{subject}<div class="letter-body">'
                f'<p class="salutation">{esc(doc.get("salutation", "Dear Hiring Manager,"))}</p>{paras}'
                f'<p class="closing">{esc(doc.get("closing", "Sincerely,"))}</p>'
                f'<p class="signature">{esc(doc.get("signature", basics.get("name")))}</p></div>')
        kind = "Cover Letter"
    else:
        summary = ""
        if doc.get("summary"):
            summary = f'<section class="sec sec-summary"><h2>{esc(doc.get("summary_heading", "Summary"))}</h2><p>{inline(doc["summary"])}</p></section>'
        main = html_masthead(basics) + summary + "".join(html_section(s) for s in doc.get("sections", []))
        kind = "Resume"
    title = f"{basics.get('name', '')} — {kind}"
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{esc(title)}</title><style>\n{font_faces(theme_css)}\n{base}\n{theme_css}\n{page}\n{accent_css}\n"
            f"</style></head><body class=\"doc {'doc-letter' if is_letter else 'doc-resume'} theme-{theme} paper-{paper}\">"
            f"<main class=\"page\">{main}</main></body></html>\n")


# ---------------------------------------------------------------- DOCX
def build_docx(doc: dict, path: Path, paper: str, accent: str) -> None:
    d = Doc(paper, accent)
    basics = doc.get("basics", {})
    d.p(basics.get("name", ""), "Title")
    if basics.get("headline"):
        d.p(plain(basics["headline"]), "Subtitle")
    d.p("  |  ".join(t for t, _ in contact_items(basics)), "Contact")
    if doc.get("doctype") == "cover-letter":
        d.p(doc.get("date", ""))
        rec = doc.get("recipient", {}) or {}
        for line in [rec.get("name"), rec.get("title"), rec.get("company"), *(rec.get("address") or [])]:
            if line:
                d.p(line, "Small")
        if doc.get("subject"):
            d.p(plain(doc["subject"]), "Heading2")
        d.p(doc.get("salutation", "Dear Hiring Manager,"), "LetterBody")
        for para in doc.get("paragraphs", []):
            d.p(para, "LetterBody")
        d.p(doc.get("closing", "Sincerely,"), "LetterBody")
        d.p(doc.get("signature", basics.get("name", "")), bold=True)
    else:
        if doc.get("summary"):
            d.p(doc.get("summary_heading", "Summary"), "Heading1")
            d.p(doc["summary"])
        for sec in doc.get("sections", []):
            t = sec.get("type", "text")
            if sec.get("heading"):
                d.p(sec["heading"], "Heading1")
            if t == "highlights":
                for i in sec.get("items", []):
                    d.bullet(f"**{plain(i.get('label', ''))}:** {i.get('text', '')}")
            elif t == "experience":
                for item in sec.get("items", []):
                    org = item.get("org", "")
                    d.p(org + (f" — {item['location']}" if item.get("location") else ""), "Heading2", keep_next=True)
                    if item.get("blurb"):
                        d.p(plain(item["blurb"]), "Blurb")
                    for r in roles_of(item):
                        d.p(f"**{r.get('title', '')}**", "RoleLine", right=date_range(r))
                        for b in r.get("bullets") or []:
                            lead, text = bullet_parts(b)
                            d.bullet(f"**{lead}:** {text}" if lead else text)
            elif t == "skills":
                for g in sec.get("groups", []):
                    label = f"**{g.get('label')}:** " if g.get("label") else ""
                    d.p(label + ", ".join(g.get("items", [])))
            elif t in ("education", "certifications"):
                for e in sec.get("items", []):
                    d.p(f"**{plain(e.get('title', ''))}**" + (f", {plain(e['org'])}" if e.get("org") else ""),
                        right=e.get("dates", "") or "")
                    if e.get("detail"):
                        d.p(plain(e["detail"]), "Small")
            elif t == "list":
                for x in sec.get("items", []):
                    d.bullet(x)
            else:
                d.p(sec.get("text", ""))
    kind = "Cover Letter" if doc.get("doctype") == "cover-letter" else "Resume"
    d.save(path, f"{basics.get('name', '')} {kind}", basics.get("name", ""))


# ---------------------------------------------------------------- TXT
def build_txt(doc: dict) -> str:
    basics = doc.get("basics", {})
    if doc.get("doctype") == "cover-letter":
        # Paste-ready: no letterhead or address block.
        parts = [doc.get("salutation", "Dear Hiring Manager,"), *[plain(p) for p in doc.get("paragraphs", [])],
                 doc.get("closing", "Sincerely,") + "\n" + doc.get("signature", basics.get("name", ""))]
        return "\n\n".join(parts) + "\n"
    out = [basics.get("name", "").upper()]
    if basics.get("headline"):
        out.append(plain(basics["headline"]))
    out.append(" | ".join(t for t, _ in contact_items(basics)))
    if doc.get("summary"):
        out += ["", doc.get("summary_heading", "Summary").upper(), plain(doc["summary"])]
    for sec in doc.get("sections", []):
        t = sec.get("type", "text")
        out += ["", (sec.get("heading") or "").upper()]
        if t == "highlights":
            out += [f"- {plain(i.get('label', ''))}: {plain(i.get('text', ''))}" for i in sec.get("items", [])]
        elif t == "experience":
            for item in sec.get("items", []):
                out.append(item.get("org", "") + (f", {item['location']}" if item.get("location") else ""))
                for r in roles_of(item):
                    out.append(f"{r.get('title', '')} | {date_range(r)}")
                    for b in r.get("bullets") or []:
                        lead, text = bullet_parts(b)
                        out.append(f"- {lead + ': ' if lead else ''}{plain(text)}")
                out.append("")
        elif t == "skills":
            out += [f"{g.get('label') + ': ' if g.get('label') else ''}{', '.join(g.get('items', []))}"
                    for g in sec.get("groups", [])]
        elif t in ("education", "certifications"):
            for e in sec.get("items", []):
                line = plain(e.get("title", "")) + (f", {plain(e['org'])}" if e.get("org") else "")
                out.append(line + (f" ({e['dates']})" if e.get("dates") else ""))
        elif t == "list":
            out += [f"- {plain(x)}" for x in sec.get("items", [])]
        else:
            out.append(plain(sec.get("text", "")))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"


# ---------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("json", nargs="?", help="resume.json or cover-letter.json")
    ap.add_argument("--theme", help=f"Override theme ({', '.join(list_themes())})")
    ap.add_argument("--paper", choices=["letter", "a4"], help="Override paper size")
    ap.add_argument("--accent", help="Override accent color, e.g. #2b4c7e")
    ap.add_argument("--formats", default="html,pdf,docx,txt", help="Comma list (default: html,pdf,docx,txt)")
    ap.add_argument("--out", help="Output folder (default: next to the JSON)")
    ap.add_argument("--list-themes", action="store_true")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if args.list_themes:
        print("\n".join(list_themes()))
        return 0
    if not args.json:
        ap.error("a JSON file is required")
    src = Path(args.json).expanduser()
    try:
        doc = json.loads(src.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"Cannot read {src}: {exc}", file=sys.stderr)
        return 1
    if "doctype" not in doc:
        doc["doctype"] = "cover-letter" if "paragraphs" in doc else "resume"
    if doc["doctype"] == "resume":
        normalize_titles(doc)
    meta = doc.get("meta", {}) or {}
    theme = args.theme or meta.get("theme") or "modern"
    if theme not in list_themes():
        print(f"Unknown theme '{theme}'. Available: {', '.join(list_themes())}", file=sys.stderr)
        return 1
    paper = (args.paper or meta.get("paper") or "letter").lower()
    accent = args.accent or meta.get("accent")
    name = (doc.get("basics", {}) or {}).get("name", "Document")
    default_stem = re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-") + ("-Cover-Letter" if doc["doctype"] == "cover-letter" else "-Resume")
    stem = meta.get("filename_stem") or default_stem
    out = Path(args.out).expanduser() if args.out else src.parent
    out.mkdir(parents=True, exist_ok=True)
    formats = {f.strip().lower() for f in args.formats.split(",") if f.strip()}

    report = {"theme": theme, "paper": paper, "files": [], "warnings": []}
    html_path = out / f"{stem}.html"
    if formats & {"html", "pdf"}:
        html_path.write_text(build_html(doc, theme, paper, accent), encoding="utf-8")
        report["files"].append(str(html_path))
    code = 0
    if "pdf" in formats:
        pdf_path = out / f"{stem}.pdf"
        try:
            report["pdf_engine"] = html_to_pdf(html_path, pdf_path)
            report["files"].append(str(pdf_path))
            pages = count_pages(pdf_path)
            report["pages"] = pages
            max_pages = meta.get("max_pages")
            if pages and max_pages and pages > int(max_pages):
                report["warnings"].append(f"PDF is {pages} pages; target is {max_pages}.")
        except NoPdfEngine as exc:
            report["warnings"].append(str(exc))
            code = 3
    if "docx" in formats:
        theme_accent = re.search(r"--accent:\s*(#[0-9a-fA-F]{6})", (THEMES / f"{theme}.css").read_text(encoding="utf-8"))
        build_docx(doc, out / f"{stem}.docx", paper, accent or (theme_accent.group(1) if theme_accent else "#1f5e63"))
        report["files"].append(str(out / f"{stem}.docx"))
    if "txt" in formats:
        (out / f"{stem}.txt").write_text(build_txt(doc), encoding="utf-8")
        report["files"].append(str(out / f"{stem}.txt"))
    if "html" not in formats and html_path.exists() and "pdf" in formats:
        report["files"].remove(str(html_path))
        html_path.unlink()
    print(json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
