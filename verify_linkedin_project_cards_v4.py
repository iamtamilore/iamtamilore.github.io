#!/usr/bin/env python3
"""Verify the v4 LinkedIn Project banners with local OCR and pixel checks."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets" / "img" / "linkedin_projects_v4"
EXPECTED = {
    "linkedin-project-pipeline-v4.png": [
        "88", "PUBLISHED VIDEOS", "Zenpai", "Forgotten Fronts", "Proof Tested",
        "SOURCE", "SELECT", "GATE", "RENDER",
    ],
    "linkedin-project-gateway-v4.png": [
        "83,241", "MODEL CALLS LOGGED", "ROUTER", "CACHE", "SPEND CEILING",
        "SQLITE LEDGER", "append only", "CONTROL PATH, NOT A MODEL",
        "Verified ledger snapshot: 83,241 call rows",
    ],
    "linkedin-project-termsguard-v4.png": [
        "87%", "F1 SCORE", "102 hand-labelled clauses",
        "We sell your personal data to third parties.",
        "HIGH RISK", "MODEL CHECKED", "77%",
    ],
}


def ocr(path: Path) -> str:
    proc = subprocess.run(
        ["tesseract", str(path), "stdout", "--psm", "11"],
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    )
    return proc.stdout


def main() -> None:
    rows = []
    for name, required in EXPECTED.items():
        path = OUT / name
        assert path.is_file(), f"missing {path}"
        with Image.open(path) as image:
            assert image.size == (1200, 627), (name, image.size)
            assert image.format == "PNG", (name, image.format)
            pixels = image.convert("RGB")
            # The generator asserts every text bbox against the outer canvas and
            # its inner card. Independently require an untouched 96px left strip.
            background = pixels.getpixel((0, 0))
            left_colors = pixels.crop((0, 0, 96, 627)).getcolors(maxcolors=10_000_000)
            assert all(count == 627 * 96 for count, colour in left_colors if colour == background)
        text = ocr(path)
        for label in required:
            assert label in text, (name, label, text)
        if name.endswith("pipeline-v4.png"):
            for forbidden in ("BORN WITHA", "BORN WITH A", "NASA'S", "88 published videos"):
                assert forbidden not in text, (name, forbidden, text)
        if name.endswith("termsguard-v4.png"):
            assert text.count("Submitted evaluation") == 1, (name, text)
        rows.append({
            "file": name,
            "size": [1200, 627],
            "format": "PNG",
            "ocr_required": required,
            "status": "PASS",
        })
    report = {"status": "PASS", "generator_assertions": "text runs, containers, and pairwise text/accent non-intersection", "cards": rows}
    (OUT / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
