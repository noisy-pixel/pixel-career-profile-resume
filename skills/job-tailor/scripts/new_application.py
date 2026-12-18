#!/usr/bin/env python3
"""Create a folder for one job application inside the profile and save the job posting there.

Usage:
  python new_application.py --company "Ridgeline Recycling" --role "Warehouse and Logistics Manager" [--jd FILE] [--profile DIR]

Creates <profile>/applications/YYYY-MM-<company>-<role>/ with jd.md (text of the posting when --jd is
given; .docx/.pdf/.html/.txt are read with career-interview's extract_text.py). Prints the folder path as
JSON. If the folder already exists it is reused and nothing is overwritten.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "career-interview" / "scripts"))
from build_profile import locate_profile  # noqa: E402


def slug(text: str, limit: int = 40) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:limit].rstrip("-")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--company", required=True)
    ap.add_argument("--role", required=True)
    ap.add_argument("--jd", help="File holding the job posting (.txt, .md, .docx, .pdf, .html)")
    ap.add_argument("--url", help="Where the posting was found")
    ap.add_argument("--profile", help="Profile folder")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    profile = locate_profile(args.profile)
    if not (profile / "profile.md").exists():
        print(json.dumps({"error": f"No profile at {profile}. Build one with the career-interview skill first."}))
        return 1
    folder = profile / "applications" / f"{dt.date.today():%Y-%m}-{slug(args.company, 24)}-{slug(args.role)}"
    folder.mkdir(parents=True, exist_ok=True)
    jd_path = folder / "jd.md"
    status = "kept existing jd.md"
    if not jd_path.exists():
        body = ""
        if args.jd:
            from extract_text import extract  # noqa: E402

            body = extract(Path(args.jd).expanduser()).strip()
        header = [f"# {args.role} — {args.company}", "", f"- Saved: {dt.date.today().isoformat()}"]
        if args.url:
            header.append(f"- URL: {args.url}")
        if args.jd:
            header.append(f"- Source file: {Path(args.jd).name}")
        jd_path.write_text("\n".join(header) + "\n\n---\n\n" + (body or "_(paste the posting here)_") + "\n",
                           encoding="utf-8")
        status = "wrote jd.md" + ("" if body else " (empty: paste the posting text into it)")
    print(json.dumps({"application_dir": str(folder), "jd": str(jd_path), "status": status}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
