#!/usr/bin/env python3
"""Generate sitemap.xml from the approved public route inventory.

The route set is explicit because publication is an editorial decision. A
tracked HTML file is not automatically public: `/404.html` is a fallback and
`/jobs/` remains blocked by robots.txt and excluded from the sitemap.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = "https://iamtamilore.github.io"
EXCLUDED_HTML = {"404.html", "jobs/index.html"}
EXTRA_URLS = ["/Alabi_Taiwo_CV.pdf"]


def route_for(rel: str) -> str:
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def public_routes() -> list[str]:
    tracked = subprocess.run(
        ["git", "ls-files", "*.html"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    routes = [
        route_for(rel)
        for rel in tracked
        if rel not in EXCLUDED_HTML and (ROOT / rel).is_file()
    ]
    routes.extend(EXTRA_URLS)
    return sorted(set(routes), key=lambda route: (route != "/", route))


def main() -> int:
    routes = public_routes()
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    lines.extend(f"  <url><loc>{BASE}{route}</loc></url>" for route in routes)
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote sitemap.xml with {len(routes)} public URLs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
