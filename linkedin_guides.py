"""Build the public LinkedIn 365 series guides.

The pages are deliberately data-driven so the Day 002 card, guide, and packet
can bind to the same published episode and return route.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DAY001_PERMALINK = "https://www.linkedin.com/feed/update/urn:li:activity:7532653047034900480/"
OBANAI_VIDEO_ID = "WrPIViUJGeo"
OBANAI_VIDEO = "/products/channels/zenpai/ep_obanai.mp4"
OBANAI_POSTER = "/products/channels/posters/ep_obanai.jpg"

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Taiwo Alabi</title>
<meta name="description" content="{description}">
<script>document.documentElement.setAttribute("data-theme",localStorage.getItem("tw-theme")||"g5")</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="/assets/css/design-system.css">
<link rel="canonical" href="https://iamtamilore.github.io{path}">
</head>
<body>
<div class="topbar"><a href="/linkedin/">LinkedIn 365</a></div>
<main class="wrap">
  <hr class="rule">
  <p class="eyebrow">LINKEDIN 365 / {eyebrow}</p>
  <h1>{title}</h1>
  <p class="lede">{lede}</p>
{content}
  <div class="endnav">
    <a class="cta cta-ghost" href="/linkedin/">All LinkedIn 365 guides</a>
    <a class="cta cta-ghost" href="/">Portfolio</a>
  </div>
  <footer><div>Taiwo Alabi &middot; <a href="mailto:newalabitaiwo625@gmail.com">newalabitaiwo625@gmail.com</a></div></footer>
</main>
</body>
</html>
"""


def build() -> dict[str, str]:
    day002 = PAGE.format(
        title="Day 002: a missing image must stop the build",
        description="A documented build failure and the rule that now refuses to render incomplete episodes.",
        path="/linkedin/day-002/",
        eyebrow="DAY 002 / 365",
        lede="The episode looked finished, but most planned moments had no approved image. The build continued anyway.",
        content=f"""
<figure>
  <video controls poster="{OBANAI_POSTER}" preload="metadata">
    <source src="{OBANAI_VIDEO}" type="video/mp4">
    Your browser cannot play the published episode. Watch it on YouTube: https://www.youtube.com/shorts/{OBANAI_VIDEO_ID}
  </video>
  <figcaption>OBANAI, a different episode built by the same production system.</figcaption>
</figure>
<section>
  <h2>The failure</h2>
  <p>Only 3 of 16 planned moments had an approved image. The build still reached render. A later content-hash inspection found 16 distinct source images, and one frame showed the wrong character.</p>
</section>
<section>
  <h2>The rule now</h2>
  <p>Missing image -> BUILD REFUSED. The build stops before rendering when any planned moment lacks an approved image.</p>
</section>
<section>
  <h2>Published proof</h2>
  <p>The Obanai episode was built by the same production system. Watch the episode and follow the build guide.</p>
  <p><a class="cta" href="{OBANAI_VIDEO}">Play the episode</a></p>
</section>
""",
    )
    index = PAGE.format(
        title="LinkedIn 365: building the episode pipeline in public",
        description="A series of linked build decisions, failures, and published proof from the short-form episode pipeline.",
        path="/linkedin/",
        eyebrow="365 DAYS / BUILDING IN PUBLIC",
        lede="One engineering decision each day, with the failure, the change, and the evidence.",
        content=f"""
<section>
  <h2>Series guides</h2>
  <ul>
    <li><a href="/linkedin/day-002/">Day 002: a missing image must stop the build</a></li>
  </ul>
</section>
<section>
  <h2>Previous post</h2>
  <p><a href="{DAY001_PERMALINK}">Day 001 on LinkedIn</a></p>
</section>
""",
    )
    outputs = {
        ROOT / "linkedin/day-002/index.html": day002,
        ROOT / "linkedin/index.html": index,
    }
    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    manifest = {
        "day_002": {
            "guide_revision": hashlib.sha256(day002.encode("utf-8")).hexdigest(),
            "episode_video_id": OBANAI_VIDEO_ID,
            "episode_asset": OBANAI_VIDEO,
        },
        "series_revision": hashlib.sha256(index.encode("utf-8")).hexdigest(),
    }
    (ROOT / "linkedin/guide-manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return {str(path): hashlib.sha256(content.encode("utf-8")).hexdigest() for path, content in outputs.items()}


if __name__ == "__main__":
    print(json.dumps(build(), indent=2, sort_keys=True))
