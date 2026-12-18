#!/usr/bin/env python3
"""Regenerate the theme screenshots in docs/images/themes/ from the invented samples in docs/samples/.

Usage:
  python tools/make_screenshots.py              # every sample, every theme
  python tools/make_screenshots.py --keep out   # also keep the rendered PDFs in ./out to look at

Maintainer tool only (the skills never call it). Needs pypdfium2 and Pillow
(pip install pypdfium2 pillow) on top of what render.py needs. Rendering happens in a temp
folder, so no PDFs, DOCX or HTML end up in the repo; only the compressed PNGs do.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RENDER = ROOT / "skills" / "resume-render" / "scripts" / "render.py"
SAMPLES = ROOT / "docs" / "samples"
IMAGES = ROOT / "docs" / "images" / "themes"
THEMES = ["modern", "classic", "compact"]
DOCS = {"resume.json": "resume", "cover-letter.json": "cover-letter"}
SCALE = 1.5     # 72 dpi * 1.5 = 108 dpi: a Letter page is 918 x 1188 px, sharp when opened full size
COLORS = 96     # palette PNG; text stays crisp and each page is roughly 60-120 KB


def render_pdf(src: Path, theme: str, out: Path) -> Path:
    res = subprocess.run([sys.executable, "-I", str(RENDER), str(src), "--theme", theme,
                          "--formats", "pdf", "--out", str(out)], capture_output=True, text=True)
    pdfs = list(out.glob("*.pdf"))
    if res.returncode != 0 or not pdfs:
        raise SystemExit(f"render failed for {src} ({theme}): {res.stderr or res.stdout}")
    return pdfs[0]


def save_pages(pdf_path: Path, stem: str) -> list[Path]:
    written = []
    pdf = pdfium.PdfDocument(str(pdf_path))
    for i, page in enumerate(pdf):
        img = page.render(scale=SCALE).to_pil().convert("RGB")
        img = img.quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        path = IMAGES / f"{stem}-p{i + 1}.png"
        img.save(path, optimize=True)
        written.append(path)
    pdf.close()
    return written


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--keep", help="Also copy the rendered PDFs into this folder")
    args = ap.parse_args()

    IMAGES.mkdir(parents=True, exist_ok=True)
    for old in IMAGES.glob("*.png"):
        old.unlink()
    total = 0
    with tempfile.TemporaryDirectory(prefix="cp-shots-") as tmp:
        for person in sorted(p for p in SAMPLES.iterdir() if p.is_dir()):
            for theme in THEMES:
                for fname, kind in DOCS.items():
                    src = person / fname
                    if not src.exists():
                        continue
                    out = Path(tmp) / person.name / theme / kind
                    pdf = render_pdf(src, theme, out)
                    pages = save_pages(pdf, f"{theme}-{person.name}-{kind}")
                    size = sum(p.stat().st_size for p in pages)
                    total += size
                    print(f"{theme:8} {person.name:24} {kind:13} {len(pages)} page(s)  {size // 1024} KB")
                    if args.keep:
                        dest = Path(args.keep) / person.name / theme
                        dest.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(pdf, dest / pdf.name)
    print(f"Total: {total // 1024} KB in {IMAGES.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
