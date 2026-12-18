#!/usr/bin/env python3
"""Create (or locate) a career profile folder and remember where it lives.

Usage:
  python init_profile.py --name "Jordan Alvarez" [--path "~/Documents/Career Profile"]
  python init_profile.py --show          # print the configured folder and what it holds

The folder gets profile.md, gaps.md, stories.md (from ../assets), plus sources/ and applications/.
Existing files are never overwritten. The chosen path is saved to ~/.career-profile/config.json
so every skill can find the profile later. Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

# CAREER_PROFILE_CONFIG overrides the config location (used by tests).
CONFIG_PATH = Path(os.environ.get("CAREER_PROFILE_CONFIG", Path.home() / ".career-profile" / "config.json"))
DEFAULT_DIR = Path.home() / "Documents" / "Career Profile"
ASSETS = Path(__file__).resolve().parent.parent / "assets"
FILES = ("profile.md", "gaps.md", "stories.md")


def load_config() -> dict:
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_config(cfg: dict) -> None:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def find_git_root(path: Path) -> Path | None:
    for p in [path, *path.parents]:
        if (p / ".git").exists():
            return p
    return None


def describe(folder: Path) -> dict:
    return {
        "profile_dir": str(folder),
        "exists": folder.is_dir(),
        "files": {name: (folder / name).is_file() for name in FILES},
        "sources": sorted(p.name for p in (folder / "sources").glob("*")) if (folder / "sources").is_dir() else [],
        "applications": sorted(p.name for p in (folder / "applications").glob("*") if p.is_dir())
        if (folder / "applications").is_dir() else [],
        "config": str(CONFIG_PATH),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--path", help="Profile folder (default: configured folder, else ~/Documents/Career Profile)")
    ap.add_argument("--name", help="The person's name, used in file headers")
    ap.add_argument("--show", action="store_true", help="Only print the configured folder and its contents")
    args = ap.parse_args()

    cfg = load_config()
    if args.show:
        folder = Path(args.path).expanduser() if args.path else Path(cfg.get("profile_dir", DEFAULT_DIR))
        print(json.dumps(describe(folder), indent=2))
        return 0

    folder = Path(args.path).expanduser() if args.path else Path(cfg.get("profile_dir", DEFAULT_DIR))
    folder = folder.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "sources").mkdir(exist_ok=True)
    (folder / "applications").mkdir(exist_ok=True)

    name = args.name or "Your Name"
    today = dt.date.today().isoformat()
    created, kept = [], []
    for fname in FILES:
        target = folder / fname
        if target.exists():
            kept.append(fname)
            continue
        text = (ASSETS / fname).read_text(encoding="utf-8")
        target.write_text(text.replace("{{NAME}}", name).replace("{{DATE}}", today), encoding="utf-8")
        created.append(fname)

    cfg["profile_dir"] = str(folder)
    cfg.setdefault("history", [])
    if str(folder) not in cfg["history"]:
        cfg["history"].append(str(folder))
    save_config(cfg)

    out = describe(folder)
    out["created"] = created
    out["kept_existing"] = kept
    git_root = find_git_root(folder)
    if git_root:
        out["warning"] = (
            f"This folder is inside a git repository ({git_root}). Personal data can leak if it is "
            "committed or pushed. Suggest a folder outside any repository."
        )
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
