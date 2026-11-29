"""Canonical navigation for the site portfolio.

`DESIGN.md` is the visual authority. This module keeps the route grammar in
one place so the recruiter spine and the secondary instrument family do not
drift into separate markup on every page.
"""
from __future__ import annotations

from pathlib import Path

RECRUITER_NAV = [
    ("index", "/"),
    ("work", "/work/"),
    ("cases", "/case-studies/"),
    ("process", "/process/"),
    ("gallery", "/gallery/"),
    ("cv", "/cv/"),
    ("skim", "/skim/"),
    ("how", "/how/"),
    ("logs", "/provenance/"),
    ("tools", "/tools/"),
    ("episodes", "/products/"),
    ("channels", "/channels/"),
    ("corpus", "/corpus/"),
]

SECONDARY_NAV = [
    ("portfolio", "/"),
    ("work", "/work/"),
    ("rater", "/rater/"),
    ("atoms", "/atoms/"),
    ("oap", "/oap/"),
    ("bank", "/bank/"),
    ("jobs", "/jobs/"),
]

EXPERIMENTAL_HTML = {
    "atoms/index.html",
    "bank/index.html",
    "bank-pwa/index.html",
    "oap/index.html",
    "rater/index.html",
}

RECRUITER_HTML = {
    "index.html",
    "cv/index.html",
    "work/index.html",
    "case-studies/index.html",
    "process/index.html",
    "gallery/index.html",
    "skim/index.html",
    "how/index.html",
    "provenance/index.html",
    "tools/index.html",
    "products/index.html",
    "channels/index.html",
    "corpus/index.html",
    "jobs/index.html",
    "404.html",
}


def route_for(rel: str) -> str:
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def nav_html(items: list[tuple[str, str]], current: str, label: str = "Site") -> str:
    links = []
    for text, href in items:
        active = ' aria-current="page"' if href == current else ""
        links.append(f'  <a href="{href}"{active}>{text}</a>')
    return '<nav class="util" aria-label="' + label + '">\n' + "\n".join(links) + "\n</nav>"


def recruiter_nav_html(rel: str) -> str:
    return nav_html(RECRUITER_NAV, route_for(rel), "Site")


def secondary_nav_html(rel: str) -> str:
    return nav_html(SECONDARY_NAV, route_for(rel), "Instruments")
