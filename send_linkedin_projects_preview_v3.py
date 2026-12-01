#!/usr/bin/env python3
"""Send exactly one LinkedIn Projects v3 preview email with three PNG cards."""
from pathlib import Path

from scripts.career_jobs.linkedin_365 import send_email

ROOT = Path("/home/newtazer/site-build")
OUT = ROOT / "assets" / "img" / "linkedin_projects_v3"
ATTACHMENTS = [
    OUT / "linkedin-project-pipeline-v3.png",
    OUT / "linkedin-project-gateway-v3.png",
    OUT / "linkedin-project-termsguard-v3.png",
]

BODY = """LinkedIn Projects preview

Three corrected single-attachment cards are attached for approval:
1. Multi-channel short-form video pipeline
2. Multi-model LLM gateway and MCP agent layer
3. TermsGuard AI

Each card is a 1200x627 PNG. The generator enforces explicit pixel bounds for
every text run and container. The TermsGuard sentence is fully visible inside
its clause card with at least 24px inner padding. The pipeline card uses three
clean 9:16 artwork crops instead of slicing burned-in subtitles.

These are staging assets only. I have not edited the live LinkedIn profile or
Projects section. Reply APPROVE to authorise the next LinkedIn edit step.

Verified readings used:
- 88 published videos from the canonical four-channel published-video loader
- Verified gateway snapshot: 83,241 model calls logged
- TermsGuard: 102 hand-labelled clauses, 87% F1, and 77% hallucination cut
  from the submitted evaluation

Google Drive bridge:
gdrive:agent_bridge/context/project_thumbnails/v3/
"""

if __name__ == "__main__":
    missing = [str(path) for path in ATTACHMENTS if not path.is_file()]
    if missing:
        raise SystemExit(f"missing attachments: {missing}")
    result = send_email(
        "[LINKEDIN PROJECTS PREVIEW]",
        BODY,
        attachments=ATTACHMENTS,
    )
    print(result)
