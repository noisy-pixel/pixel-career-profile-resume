"""HTML -> PDF with whatever is available on this machine, plus a dependency-free page counter.

Order: Chromium-family browser in headless mode (Edge ships with Windows; Chrome is common on
Mac/Linux) -> Playwright -> WeasyPrint. Set CAREER_PROFILE_BROWSER to force a browser binary.
"""
from __future__ import annotations

import os
import platform
import re
import shutil
import subprocess
import tempfile
import zlib
from pathlib import Path


class NoPdfEngine(RuntimeError):
    pass


def _candidates() -> list[str]:
    env = os.environ.get("CAREER_PROFILE_BROWSER")
    paths: list[str] = [env] if env else []
    system = platform.system()
    if system == "Windows":
        roots = [os.environ.get(k, "") for k in ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA")]
        for root in filter(None, roots):
            paths += [
                os.path.join(root, "Microsoft", "Edge", "Application", "msedge.exe"),
                os.path.join(root, "Google", "Chrome", "Application", "chrome.exe"),
                os.path.join(root, "BraveSoftware", "Brave-Browser", "Application", "brave.exe"),
                os.path.join(root, "Chromium", "Application", "chrome.exe"),
            ]
    elif system == "Darwin":
        for app in ("Google Chrome", "Microsoft Edge", "Chromium", "Brave Browser"):
            for base in ("/Applications", os.path.expanduser("~/Applications")):
                paths.append(f"{base}/{app}.app/Contents/MacOS/{app}")
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
                 "microsoft-edge", "microsoft-edge-stable", "brave-browser", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            paths.append(found)
    return paths


def find_browser() -> str | None:
    for p in _candidates():
        if p and os.path.isfile(p):
            return p
    return None


def _browser_pdf(browser: str, html_path: Path, pdf_path: Path) -> None:
    # The browser resolves a relative --print-to-pdf path against its own folder, not ours.
    pdf_path = pdf_path.resolve()
    with tempfile.TemporaryDirectory(prefix="cp-browser-") as profile:
        # A throwaway profile keeps headless mode from attaching to a browser the user has open.
        cmd = [
            browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
            "--disable-extensions", "--hide-scrollbars", f"--user-data-dir={profile}",
            "--no-pdf-header-footer", "--print-to-pdf-no-header",
            f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri(),
        ]
        if pdf_path.exists():
            pdf_path.unlink()
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if not pdf_path.exists() or pdf_path.stat().st_size == 0:
            raise RuntimeError(f"browser did not write a PDF (exit {res.returncode}): {res.stderr[-400:]}")


def _playwright_pdf(html_path: Path, pdf_path: Path) -> None:
    from playwright.sync_api import sync_playwright  # type: ignore

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(html_path.resolve().as_uri())
        page.pdf(path=str(pdf_path), prefer_css_page_size=True, print_background=True)
        browser.close()


def _weasy_pdf(html_path: Path, pdf_path: Path) -> None:
    from weasyprint import HTML  # type: ignore

    HTML(filename=str(html_path)).write_pdf(str(pdf_path))


def html_to_pdf(html_path: Path, pdf_path: Path) -> str:
    """Render and return the engine name. Raises NoPdfEngine with advice if nothing works."""
    errors = []
    browser = find_browser()
    if browser:
        try:
            _browser_pdf(browser, html_path, pdf_path)
            return f"headless {Path(browser).stem}"
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{Path(browser).name}: {exc}")
    for name, fn in (("playwright", _playwright_pdf), ("weasyprint", _weasy_pdf)):
        try:
            fn(html_path, pdf_path)
            return name
        except ImportError:
            continue
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{name}: {exc}")
    detail = ("; ".join(errors)) if errors else "no Chrome, Edge, Chromium, Playwright or WeasyPrint found"
    raise NoPdfEngine(
        f"Could not make a PDF ({detail}). The HTML file is ready: open it in Chrome or Edge, "
        "press Ctrl+P (Cmd+P on Mac), choose 'Save as PDF', set margins to 'Default' and turn off "
        "'Headers and footers'."
    )


def count_pages(pdf_path: Path) -> int | None:
    """Count pages without third-party libraries (handles plain and compressed object streams)."""
    try:
        data = pdf_path.read_bytes()
    except OSError:
        return None
    pattern = re.compile(rb"/Type\s*/Page(?![a-zA-Z])")
    count = len(pattern.findall(data))
    if count:
        return count
    # Pages may live inside compressed object streams.
    total = 0
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            total += len(pattern.findall(zlib.decompress(m.group(1))))
        except zlib.error:
            continue
    if total:
        return total
    counts = [int(x) for x in re.findall(rb"/Count\s+(\d+)", data)]
    return max(counts) if counts else None
