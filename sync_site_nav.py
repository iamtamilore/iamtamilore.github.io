#!/usr/bin/env python3
"""Synchronise the canonical site navigation into built HTML.

Generated pages and source-authored pages use the same nav after this runs.
The script only replaces the first utility nav in each selected HTML file and
never changes page content outside that nav block.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from site_nav import (
    EXPERIMENTAL_HTML,
    RECRUITER_HTML,
    recruiter_nav_html,
    secondary_nav_html,
)

ROOT = Path(__file__).resolve().parent
NAV_RE = re.compile(r'<nav class="util"(?: aria-label="[^"]*")?>.*?</nav>', re.DOTALL)


def tracked_html() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", "*.html"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    return [rel for rel in out if (ROOT / rel).is_file()]


def main() -> int:
    changed = []
    for rel in tracked_html():
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        replacement = None
        if rel in EXPERIMENTAL_HTML:
            replacement = secondary_nav_html(rel)
        elif rel in RECRUITER_HTML or rel.startswith("p/") and rel.endswith("/index.html"):
            replacement = recruiter_nav_html(rel)
        if replacement is None:
            continue
        updated, count = NAV_RE.subn(replacement, text, count=1)
        if count and updated != text:
            path.write_text(updated, encoding="utf-8")
            changed.append(rel)
    print(f"navigation synchronised: {len(changed)} files")
    for rel in changed:
        print(rel)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
