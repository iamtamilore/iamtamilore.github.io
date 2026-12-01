#!/usr/bin/env python3
"""Send exactly one LinkedIn Projects v4 preview email with three PNG cards."""
from pathlib import Path

from scripts.career_jobs.linkedin_365 import send_email

ROOT = Path("/home/newtazer/site-build")
OUT = ROOT / "assets" / "img" / "linkedin_projects_v4"
ATTACHMENTS = [
    OUT / "linkedin-project-pipeline-v4.png",
    OUT / "linkedin-project-gateway-v4.png",
    OUT / "linkedin-project-termsguard-v4.png",
]

BODY = """LinkedIn Projects v4 preview

Three corrected single-attachment cards are attached for approval:
1. Multi-channel short-form video pipeline
2. Multi-model LLM gateway and MCP agent layer
3. TermsGuard AI

Each card is a 1200x627 PNG. The generator enforces explicit pixel bounds for
every text run and container, plus a pairwise non-intersection check across all
text runs and accent bars. The Gateway label now has 32px vertical clearance
below the SQLITE LEDGER box. The TermsGuard sentence remains fully visible
inside its clause card with at least 24px inner padding. The pipeline card uses
three uncaptioned source-frame crops instead of sliced burned-in subtitles.

READ-ONLY LINKEDIN PROJECTS CHECK

I opened the pencil edit modal for Multi-channel short-form video pipeline.
It currently has two media items, which explains the two-tile split:

Media 1 title: Multi-channel short-form video pipeline
Media 1 description: Eight build stages in a fixed order, then two gates that
can refuse the episode before it reaches a channel. 68 videos published across
three YouTube channels.

Media 2 title: Multi-channel short-form video pipeline
Media 2 description: 68 videos published across three YouTube channels, read
from each channel's Shorts listing on 24 November 2026. Eight build stages in
a fixed order, then two gates.

The Associated with dropdown contains these exact options:
1. Please select
2. AI Systems Engineer (own systems and media channels), currently selected and
   publicly displayed as Self-employed
3. AI Quality Analyst, Google Gemini evaluation programme at Turing
4. Data Analyst Intern, then Data Specialist
5. Student at National College of Ireland, Master of Science, Artificial
   Intelligence
6. Student at Afe Babalola University, Bachelor of Science, Computer Science

National College of Ireland is selectable in place of the current Self-employed
association. I dismissed the modal without changing any field and did not click
Save. No live LinkedIn change has been made.

Reply APPROVE to authorise the next LinkedIn edit step.

Verified readings used:
- 88 published videos from the canonical four-channel published-video loader
- Verified gateway snapshot: 83,241 model calls logged
- TermsGuard: 102 hand-labelled clauses, 87% F1, and 77% hallucination cut
  from the submitted evaluation

Google Drive bridge:
gdrive:agent_bridge/context/project_thumbnails/v4/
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
