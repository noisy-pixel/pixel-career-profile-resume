#!/usr/bin/env python3
"""Extract plain text from resumes and other career documents.

Usage:
  python extract_text.py FILE [FILE ...]               # print text to stdout
  python extract_text.py FILE ... --out-dir DIR        # also write DIR/<name>.txt for each file

Supports .docx (including headers, footers, tables and text boxes), .pdf (pypdf, pdfminer.six or the
pdftotext command, whichever is available), .txt, .md, .rtf (basic) and .html. Standard library only
for everything except PDF. Exit code 3 means at least one file could not be read; ask the user to paste
the text or save the file as .docx.
"""
from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC_FALLBACK = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"


def _para_text(p: ET.Element) -> str:
    out = []
    for el in p.iter():
        if el.tag == W + "t" and el.text:
            out.append(el.text)
        elif el.tag == W + "tab":
            out.append("\t")
        elif el.tag in (W + "br", W + "cr"):
            out.append("\n")
    return "".join(out)


def _walk_body(node: ET.Element, lines: list) -> None:
    for child in node:
        if child.tag == MC_FALLBACK:
            continue  # duplicate content for old Word versions
        if child.tag == W + "p":
            text = _para_text_skip_fallback(child)
            is_list = child.find(f"{W}pPr/{W}numPr") is not None
            if text.strip():
                lines.append(("- " if is_list else "") + text.rstrip())
            elif lines and lines[-1] != "":
                lines.append("")
        elif child.tag == W + "tbl":
            for row in child.iter(W + "tr"):
                cells = []
                for cell in row.findall(W + "tc"):
                    cell_lines: list = []
                    _walk_body(cell, cell_lines)
                    cells.append(" ".join(x for x in cell_lines if x.strip()))
                if any(c.strip() for c in cells):
                    lines.append(" | ".join(c for c in cells if c.strip()))
        else:
            _walk_body(child, lines)


def _para_text_skip_fallback(p: ET.Element) -> str:
    # Text boxes nest whole paragraphs inside a run; collect them separately to keep reading order sane.
    for fb in list(p.iter(MC_FALLBACK)):
        fb.clear()
    nested = [n for n in p.iter(W + "txbxContent")]
    if nested:
        parts = []
        for box in nested:
            box_lines: list = []
            _walk_body(box, box_lines)
            parts.append("\n".join(x for x in box_lines if x.strip()))
            box.clear()
        own = _para_text(p)
        return "\n".join([own.strip(), *parts]).strip()
    return _para_text(p)


def read_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        chunks: list = []

        def add_part(pattern: str, label: str) -> None:
            seen = set()
            for name in sorted(n for n in names if re.match(pattern, n)):
                part_lines: list = []
                _walk_body(ET.fromstring(z.read(name)), part_lines)
                body = "\n".join(part_lines).strip()
                if body and body not in seen:  # first-page and default headers often repeat
                    seen.add(body)
                    chunks.append(f"[{label}]\n{body}")

        add_part(r"word/header\d*\.xml$", "header")
        lines: list = []
        _walk_body(ET.fromstring(z.read("word/document.xml")), lines)
        chunks.append("\n".join(lines).strip())
        add_part(r"word/footer\d*\.xml$", "footer")
    text = "\n\n".join(chunks)
    text = re.sub(r"[ \t]*\t[ \t]*", "\t", text)          # collapse tab runs used for alignment
    text = re.sub(r"\t{2,}", "\t", text)
    text = re.sub(r"(?m)^(- )?\t+", r"\1", text)           # leading alignment tabs
    text = re.sub(r" {3,}", "  ", text)
    return re.sub(r"\n{3,}", "\n\n", text)


def read_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader  # type: ignore

        return "\n\n".join((page.extract_text() or "") for page in PdfReader(str(path)).pages)
    except ImportError:
        pass
    try:
        from pdfminer.high_level import extract_text  # type: ignore

        return extract_text(str(path))
    except ImportError:
        pass
    exe = shutil.which("pdftotext")
    if exe:
        res = subprocess.run([exe, "-layout", str(path), "-"], capture_output=True, text=True, encoding="utf-8")
        if res.returncode == 0:
            return res.stdout
    raise RuntimeError(
        "No PDF text reader is available (pypdf, pdfminer.six or pdftotext). "
        "Try `pip install pypdf`, or ask the user to paste the text or send a .docx."
    )


def read_rtf(path: Path) -> str:
    raw = path.read_text(encoding="latin-1", errors="ignore")
    raw = re.sub(r"\\par[d]?", "\n", raw)
    raw = re.sub(r"\{\\\*[^{}]*\}", "", raw)
    raw = re.sub(r"\\'[0-9a-f]{2}", "", raw)
    raw = re.sub(r"\\[a-zA-Z]+-?\d* ?", "", raw)
    return re.sub(r"[{}]", "", raw).strip()


def read_html(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", "", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h\d|tr)>", "\n", raw)
    raw = re.sub(r"(?i)<li[^>]*>", "- ", raw)
    raw = re.sub(r"<[^>]+>", "", raw)
    return re.sub(r"\n\s*\n+", "\n\n", html.unescape(raw)).strip()


def extract(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".docx":
        return read_docx(path)
    if ext == ".pdf":
        return read_pdf(path)
    if ext in (".txt", ".md", ".markdown"):
        return path.read_text(encoding="utf-8", errors="replace")
    if ext == ".rtf":
        return read_rtf(path)
    if ext in (".html", ".htm"):
        return read_html(path)
    if ext in (".doc", ".pages", ".odt"):
        raise RuntimeError(f"{ext} files are not supported. Ask the user to save as .docx or PDF, or paste the text.")
    raise RuntimeError(f"Unknown file type {ext}.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out-dir", help="Also write <name>.txt files here")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    failed = False
    for f in args.files:
        path = Path(f).expanduser()
        print(f"===== {path.name} =====")
        try:
            text = extract(path)
        except Exception as exc:  # noqa: BLE001 - report every failure plainly
            failed = True
            print(f"[could not read: {exc}]\n")
            continue
        print(text.strip() + "\n")
        if args.out_dir:
            out = Path(args.out_dir).expanduser()
            out.mkdir(parents=True, exist_ok=True)
            (out / (path.stem + ".txt")).write_text(text, encoding="utf-8")
    return 3 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
