#!/usr/bin/env python3
"""Send exactly one LinkedIn Featured v4 preview email with three PNG cards."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.career_jobs.linkedin_365 import send_email

ROOT = Path("/home/newtazer/site-build")
OUT = ROOT / "assets" / "img" / "linkedin_featured_v4"
LEDGER = Path.home() / ".local/state/reply-upload-bus/outbound_messages.jsonl"
SUBJECT = "[LINKEDIN FEATURED PREVIEW] v4"
ATTACHMENTS = [
    OUT / "linkedin-featured-portfolio-v4.png",
    OUT / "linkedin-featured-cv-v4.png",
    OUT / "linkedin-featured-github-v4.png",
]

BODY = """LinkedIn Featured v4 preview

Three new Featured cards are attached for approval:
1. Portfolio, linked to https://iamtamilore.github.io/
2. Curriculum Vitae PDF, linked to Alabi_Taiwo_CV.pdf
3. GitHub, linked to https://github.com/iamtamilore

The existing fourth Featured card remains the approved pipeline v4 card:
linkedin-project-pipeline-v4.png, showing 88 published videos.

Every new card is 1200x627 and uses the approved v4 palette, typography, and
surface treatment. The generator enforces strict x=120..1080 banner bounds.
It also applies assert not boxes_overlap across every pairwise text run, line,
and drawable box, plus a text and line cross-overlap check.

Verified readings used:
- Portfolio: 37 systems, from the generated work inventory, dated 29 November 2026
- Video Pipeline: 88 published videos
- LLM Gateway: 83,241 logged calls
- TermsGuard AI: 87% F1 and -77% hallucination
- GitHub: 12 public repositories, verified from the public GitHub repository
  listing on 1 December 2026

Google Drive bridge:
gdrive:agent_bridge/context/project_thumbnails/v4/

These are staging assets only. I have not edited the live LinkedIn Featured or
Projects sections. Reply APPROVE to authorise one Playwright session that
updates Featured and Projects together.

Spend for this preview: $0.00
"""


def subject_already_sent() -> bool:
    if not LEDGER.is_file():
        return False
    for line in LEDGER.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if record.get("subject") == SUBJECT:
            return True
    return False


if __name__ == "__main__":
    missing = [str(path) for path in ATTACHMENTS if not path.is_file()]
    if missing:
        raise SystemExit(f"missing attachments: {missing}")
    if subject_already_sent():
        raise SystemExit(f"refusing duplicate email: {SUBJECT}")
    result = send_email(SUBJECT, BODY, attachments=ATTACHMENTS)
    print(result)
