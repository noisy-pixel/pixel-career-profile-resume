#!/usr/bin/env python3
"""Smoke-test every script against the synthetic fixture profile. Run from anywhere:

  python evals/run_checks.py [--keep]

Writes into a temporary folder (or evals/out with --keep). Exit code 1 if any check fails.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "evals" / "fixtures" / "ops-profile"
S = ROOT / "skills"
PY = sys.executable
results: list[tuple[str, bool, str]] = []


def run(args: list[str], env: dict | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([PY, "-I", *map(str, args)], capture_output=True, text=True, encoding="utf-8",
                          env={**os.environ, **(env or {})}, cwd=cwd, timeout=300)


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))


def main() -> int:
    keep = "--keep" in sys.argv
    out = ROOT / "evals" / "out" if keep else Path(tempfile.mkdtemp(prefix="cp-evals-"))
    out.mkdir(parents=True, exist_ok=True)
    profile = out / "profile"
    if profile.exists():
        shutil.rmtree(profile)
    shutil.copytree(FIX, profile)
    env = {"CAREER_PROFILE_CONFIG": str(out / "config.json")}

    # init on a fresh folder, and re-init must not overwrite
    fresh = out / "fresh"
    r = run([S / "career-interview/scripts/init_profile.py", "--name", "Test Person", "--path", fresh], env)
    check("init_profile creates files", r.returncode == 0 and (fresh / "profile.md").exists(), r.stderr)
    r = run([S / "career-interview/scripts/init_profile.py", "--path", fresh], env)
    check("init_profile keeps existing files", '"kept_existing"' in r.stdout and "profile.md" in r.stdout, r.stdout)

    # A project folder (Codex / Cowork): the home-folder config can't be written, and a new chat
    # started in the project must still find the profile there.
    (out / "blocker").write_text("not a folder", encoding="utf-8")
    sandbox = {"CAREER_PROFILE_CONFIG": str(out / "blocker" / "config.json")}
    project = out / "project"
    project.mkdir(exist_ok=True)
    r = run([S / "career-interview/scripts/init_profile.py", "--name", "Test Person", "--path", project], sandbox, cwd=project)
    check("init_profile works when the config can't be saved",
          r.returncode == 0 and '"config_saved": false' in r.stdout and (project / "profile.md").exists(), r.stdout + r.stderr)
    r = run([S / "career-interview/scripts/init_profile.py", "--show"], sandbox, cwd=project)
    check("a new chat in the project finds the profile", '"found_by": "working folder"' in r.stdout, r.stdout)

    r = run([S / "career-interview/scripts/build_profile.py", "--profile", profile])
    data = json.loads((profile / "profile.json").read_text(encoding="utf-8")) if (profile / "profile.json").exists() else {}
    check("build_profile parses fixture", r.returncode == 0 and len(data.get("claims", [])) == 8, r.stdout[-400:])
    check("build_profile health readiness", data.get("health", {}).get("readiness") == "usable")
    check("build_profile framings/exclusions", len(data.get("framings", [])) == 1 and len(data.get("exclusions", [])) == 2)

    r = run([S / "career-interview/scripts/extract_text.py", FIX / "profile.md"])
    check("extract_text reads markdown", r.returncode == 0 and "Marco Delgado" in r.stdout)

    for theme in ("modern", "classic", "compact"):
        r = run([S / "resume-render/scripts/render.py", profile / "resume.json", "--theme", theme, "--out", out / theme])
        rep = json.loads(r.stdout) if r.stdout.strip().startswith("{") else {}
        check(f"render {theme} resume", r.returncode in (0, 3) and (out / theme / "Marco-Delgado-Resume.docx").exists(), r.stderr)
        if r.returncode == 0:
            check(f"render {theme} pdf is 1 page", rep.get("pages") == 1, str(rep.get("pages")))
    r = run([S / "resume-render/scripts/render.py", profile / "cover-letter.json", "--out", out / "modern"])
    check("render cover letter", r.returncode in (0, 3) and (out / "modern" / "Marco-Delgado-Cover-Letter.txt").exists(), r.stderr)

    r = run([S / "job-tailor/scripts/ats_check.py", "--analysis", profile / "analysis.json", "--resume", profile / "resume.json"])
    check("ats_check runs", r.returncode == 0 and "Must-have keyword coverage" in r.stdout, r.stderr)
    check("ats_check keeps 'none' requirements out", "R4: Labor budgeting" in r.stdout)

    r = run([S / "job-tailor/scripts/verify_claims.py", "--doc", profile / "resume.json", "--doc", profile / "cover-letter.json",
             "--profile", profile])
    check("verify_claims passes honest docs", r.returncode == 0, r.stdout[-600:])

    bad = json.loads((profile / "resume.json").read_text(encoding="utf-8"))
    role = bad["sections"][1]["items"][0]["roles"][0]
    role["bullets"] += [{"text": "Six Sigma certified lead who cut labor cost 12%.", "claims": ["C-006"]},
                        {"text": "Drove a 35% productivity gain.", "claims": ["C-999"]}]
    (out / "bad.json").write_text(json.dumps(bad), encoding="utf-8")
    r = run([S / "job-tailor/scripts/verify_claims.py", "--doc", out / "bad.json", "--profile", profile])
    check("verify_claims fails dishonest doc", r.returncode == 1)
    for needle in ("tagged 'unsure'", "C-999", "Six Sigma certified", "35%"):
        check(f"verify_claims flags {needle}", needle in r.stdout)

    # Private context (section 17) is never backing; an open session source line parses cleanly
    priv = out / "private-profile"
    shutil.copytree(profile, priv)
    md = (priv / "profile.md").read_text(encoding="utf-8")
    md = md.replace("## 18. Sources\n",
                    "- C-050 [confirmed, personal] Took 23 weeks of family leave. — src: SRC-03\n\n## 18. Sources\n")
    md = md.rstrip("\n") + "\n- SRC-03 · interview · session 2026-12-17 · 2026-12-17 · in progress\n"
    (priv / "profile.md").write_text(md, encoding="utf-8")
    r = run([S / "career-interview/scripts/build_profile.py", "--profile", priv, "--quiet"])
    check("build_profile accepts an in-progress session source", r.returncode == 0, r.stdout[-400:])
    leak = json.loads((profile / "resume.json").read_text(encoding="utf-8"))
    leak["sections"][1]["items"][0]["roles"][0]["bullets"].append(
        {"text": "Returned from 23 weeks of family leave.", "claims": ["C-050"]})
    (out / "leak.json").write_text(json.dumps(leak), encoding="utf-8")
    r = run([S / "job-tailor/scripts/verify_claims.py", "--doc", out / "leak.json", "--profile", priv])
    check("verify_claims blocks Private context claims", r.returncode == 1 and "Private context" in r.stdout, r.stdout[-600:])
    check("verify_claims ignores Private context numbers", "the number 23 does not appear" in r.stdout, r.stdout[-600:])

    failed = [n for n, ok, _ in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} passed. Output: {out}")
    if not keep:
        shutil.rmtree(out, ignore_errors=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
