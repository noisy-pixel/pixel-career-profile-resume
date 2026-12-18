#!/usr/bin/env python3
"""Create (or locate) a career profile folder and remember where it lives.

Usage:
  python init_profile.py --show                                   # where is the profile? can we write here?
  python init_profile.py --name "Jordan Alvarez" --path "<folder>"   # create it (existing files are kept)
  python init_profile.py --name "Jordan Alvarez"                    # create it where --show pointed

Where the profile is looked for, in order: --path; the working folder (or a "Career Profile"
folder inside it) when it already holds a profile; the folder saved in ~/.career-profile/config.json;
~/Documents/Career Profile.

Desktop agents that run inside a project (Codex, Claude Cowork projects) can often write only to
that project folder, and every new chat there starts in it. So when the working folder is writable
and meant for this, pass it (or "<it>/Career Profile") as --path: later chats then find the profile
without any config. Saving the config is best effort; a sandbox that blocks the home folder doesn't
stop anything.

The folder gets profile.md, gaps.md, stories.md (from ../assets), plus sources/ and applications/.
Existing files are never overwritten. Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_profile import CONFIG_PATH, find_profile  # noqa: E402

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FILES = ("profile.md", "gaps.md", "stories.md")


def load_config() -> dict:
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_config(cfg: dict) -> bool:
    try:
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        return True
    except OSError:
        return False


def writable(folder: Path) -> bool:
    """Can files be created in this existing folder? (Sandboxes often allow only the project folder.)"""
    try:
        with tempfile.NamedTemporaryFile(dir=folder, prefix=".career-profile-write-test-"):
            pass
        return True
    except OSError:
        return False


def find_git_root(path: Path) -> Path | None:
    for p in [path, *path.parents]:
        if (p / ".git").exists():
            return p
    return None


def describe(folder: Path, found_by: str) -> dict:
    cwd = Path.cwd().resolve()
    return {
        "profile_dir": str(folder),
        "found_by": found_by,
        "exists": folder.is_dir(),
        "files": {name: (folder / name).is_file() for name in FILES},
        "sources": sorted(p.name for p in (folder / "sources").glob("*")) if (folder / "sources").is_dir() else [],
        "applications": sorted(p.name for p in (folder / "applications").glob("*") if p.is_dir())
        if (folder / "applications").is_dir() else [],
        "working_folder": str(cwd),
        "working_folder_writable": writable(cwd),
        "config": str(CONFIG_PATH),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--path", help="Profile folder (default: see the lookup order above)")
    ap.add_argument("--name", help="The person's name, used in file headers")
    ap.add_argument("--show", action="store_true", help="Only report where the profile is and what it holds")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    folder, found_by = find_profile(args.path)
    if args.show:
        print(json.dumps(describe(folder, found_by), indent=2))
        return 0

    folder = folder.resolve()
    try:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "sources").mkdir(exist_ok=True)
        (folder / "applications").mkdir(exist_ok=True)
    except OSError as exc:
        print(json.dumps({"error": f"Cannot create {folder}: {exc}. Pass --path with a folder this "
                                   "session can write to, such as the project folder."}, indent=2))
        return 1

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

    cfg = load_config()
    cfg["profile_dir"] = str(folder)
    cfg.setdefault("history", [])
    if str(folder) not in cfg["history"]:
        cfg["history"].append(str(folder))
    config_saved = save_config(cfg)

    out = describe(folder, "argument" if args.path else found_by)
    out["created"] = created
    out["kept_existing"] = kept
    out["config_saved"] = config_saved
    if not config_saved:
        out["note"] = ("Couldn't save ~/.career-profile/config.json (sandboxed home folder). That's fine when "
                       "the profile is in the project folder: new chats there find it automatically.")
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
