#!/usr/bin/env python3
"""Verify LinkedIn Featured v4 cards with render assertions, OCR, and pixel checks."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from PIL import Image

import make_linkedin_featured_cards_v4 as renderer

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets" / "img" / "linkedin_featured_v4"
EXPECTED = {
    "linkedin-featured-portfolio-v4.png": [
        "PUBLIC ENGINEERING INDEX",
        "Portfolio",
        "37",
        "VERIFIED SYSTEMS",
        "Every metric measured & dated",
        "Video Pipeline",
        "88 published videos",
        "LLM Gateway",
        "83,241 logged calls",
        "87% F1 / -77% hallucination",
        "measured systems",
    ],
    "linkedin-featured-cv-v4.png": [
        "CURRICULUM VITAE",
        "PDF",
        "Taiwo Alabi",
        "Backend & AI Systems",
        "2-page engineering CV",
        "Verified metrics & limits",
        "MSc",
        "NCI Dublin",
        "Quality Analyst",
        "Turing (Gemini)",
        "Product & Data Intern",
        "Huawei (10 mos)",
        "Engineering Toolkit",
        "Python",
        "FastAPI",
        "RAG",
        "SQLite",
        "Linux",
    ],
    "linkedin-featured-github-v4.png": [
        "OPEN SOURCE",
        "GitHub",
        "12",
        "PUBLIC REPOSITORIES",
        "TermsGuard AI",
        "GDPR RAG Verifier",
        "Browser Orchestrator",
        "Playwright",
        "Clinical Retrieval",
        "LangGraph + pgvector",
        "Portfolio & Deterministic Gates",
    ],
}


def ocr(path: Path) -> str:
    proc = subprocess.run(
        ["tesseract", str(path), "stdout", "--psm", "11"],
        check=True,
        capture_output=True,
        text=True,
    )
    return proc.stdout


def color_count(image: Image.Image, rgb: tuple[int, int, int]) -> int:
    return sum(1 for pixel in image.convert("RGB").get_flattened_data() if pixel == rgb)


def main() -> None:
    # Rendering each card executes the strict x=120..1080 bounds and the
    # assert-not-boxes_overlap gates for every text run, line, and drawable box.
    renderer.portfolio_card()
    renderer.cv_card()
    renderer.github_card()

    rows = []
    for name, required in EXPECTED.items():
        path = OUT / name
        assert path.is_file(), f"missing {path}"
        with Image.open(path) as image:
            assert image.size == (1200, 627), (name, image.size)
            assert image.format == "PNG", (name, image.format)
            background = image.getpixel((0, 0))
            assert background == (15, 14, 12), (name, background)
            orange = color_count(image.convert("RGB"), (232, 122, 61))
            assert orange > 1000, (name, orange)
            text = ocr(path)
            normalized = re.sub(r"\bAl\b", "AI", text).replace("Fl", "F1")
            missing = [value for value in required if value not in normalized]
            assert not missing, (name, missing, text)
            rows.append(
                {
                    "file": name,
                    "size": list(image.size),
                    "format": image.format,
                    "orange_pixels": orange,
                    "ocr_required": required,
                    "status": "PASS",
                }
            )

    report = {
        "status": "PASS",
        "generator_assertions": (
            "strict x=120..1080 bounds; assert not boxes_overlap across pairwise "
            "text runs, lines, and drawable boxes; text/line cross-overlap"
        ),
        "cards": rows,
    }
    report_path = OUT / "verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(report_path)


if __name__ == "__main__":
    main()
