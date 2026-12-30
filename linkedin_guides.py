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
<style>
.linkedin-guide .episode-video {{
  max-width: min(320px, 86vw);
  aspect-ratio: 9 / 16;
  margin: 1.25rem auto;
  border-radius: 12px;
  overflow: hidden;
  object-fit: contain;
  display: block;
  width: 100%;
}}
.linkedin-guide .episode-video video {{
  width: 100%;
  height: 100%;
  display: block;
  object-fit: contain;
}}
.linkedin-guide .watch-strip {{
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-3);
  align-items: center;
  margin: var(--space-5) 0;
}}
.linkedin-guide .pipeline-strip {{
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin: var(--space-5) 0;
  font: var(--text-xs)/1.4 ui-monospace, "Cascadia Code", "Source Code Pro", monospace;
}}
.linkedin-guide .pipeline-strip span {{
  border: 1px solid var(--border);
  padding: var(--space-2);
  border-radius: 6px;
}}
.linkedin-guide .pipeline-strip .gate {{
  border-color: var(--accent);
  color: var(--accent);
}}
@media (max-width: 640px) {{
  .linkedin-guide .topbar {{ padding-bottom: 0; }}
  .linkedin-guide .wrap {{ padding-top: 0; }}
  .linkedin-guide .rule {{ margin-top: 0; }}
}}
</style>
<link rel="canonical" href="https://iamtamilore.github.io{path}">
</head>
<body class="linkedin-guide">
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
<script src="/assets/js/portfolio_beacon.js" defer></script>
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
<figure class="episode-video">
  <video controls poster="{OBANAI_POSTER}" preload="metadata">
    <source src="{OBANAI_VIDEO}" type="video/mp4">
    Your browser cannot play the published episode.
  </video>
  <figcaption>OBANAI, a different episode built by the same production system.</figcaption>
</figure>
<div class="watch-strip">
  <a class="cta cta-ghost" href="https://www.youtube.com/shorts/{OBANAI_VIDEO_ID}" target="_blank" rel="noopener">Watch on YouTube</a>
</div>
<section>
  <h2>What you just watched</h2>
  <ul>
    <li>The episode looked finished.</li>
    <li>Most planned moments had no approved image.</li>
    <li>One frame showed the wrong character.</li>
  </ul>
</section>
<section>
  <h2>The build path</h2>
  <div class="pipeline-strip" aria-label="Eight-stage build pipeline">
    <span>SOURCE</span><span>PREFILTER</span><span>ROTCHECK</span><span>PREFILTER</span><span>SELECT</span><span>CROP</span><span class="gate">VERIFY</span><span>BUILD</span>
  </div>
  <p>Coverage checks stop a build when a planned moment has no approved image. Provenance checks stop it when a frame comes from the wrong source.</p>
</section>
<section>
  <h2>Published proof</h2>
  <p>The Obanai episode was built by the same production system. Watch the episode and follow the build guide.</p>
  <p><a class="cta" href="{OBANAI_VIDEO}">Play the episode</a></p>
</section>
""",
    )
    day003 = PAGE.format(
        title="Day 003: catch drifted campaign images before publishing",
        description="A plain-English guide to the automated image quality gate, its measured results, and its current limit.",
        path="/linkedin/day-003/",
        eyebrow="DAY 003 / 365",
        lede="AI image generators can drift on a brand's colours and details. I built a gate that checks for that drift before an image is published.",
        content="""
<section>
  <h2>The problem</h2>
  <p>Generated images can quietly change a brand's colours and details from one shot to the next. The result can look finished while failing the campaign's visual rules.</p>
</section>
<section>
  <h2>The gate</h2>
  <p>The gate uses frozen ResNet50 Siamese features. Its decision threshold was tuned on validation data only, then the gate was tested on 90 sealed pairs.</p>
</section>
<section>
  <h2>Measured result</h2>
  <div class="anchor">
    <div class="anchor-num">82%</div>
    <div class="anchor-label">of bad outputs caught, with zero false alarms</div>
  </div>
  <div class="pipeline-strip" aria-label="Quality gate comparison">
    <span class="gate">SIAMESE GATE · F1 0.90 · RECALL 0.82</span>
    <span>PIXEL DIFF · F1 0.59 · RECALL 0.42</span>
    <span>KNN BASELINE · F1 0.26</span>
  </div>
  <p>The test used 90 sealed pairs. McNemar's test against pixel difference returned p = 0.19, so 90 pairs cannot rule out luck.</p>
</section>
<section>
  <h2>Current limit</h2>
  <p>The sample is too small to settle the statistical advantage. The next step is a larger sealed test set, with the same validation-only tuning rule.</p>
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
    <li><a href="/linkedin/day-003/">Day 003: catch drifted campaign images before publishing</a></li>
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
        ROOT / "linkedin/day-003/index.html": day003,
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
        "day_003": {
            "guide_revision": hashlib.sha256(day003.encode("utf-8")).hexdigest(),
            "fact_id": "linkedin.story.image_qa",
        },
        "series_revision": hashlib.sha256(index.encode("utf-8")).hexdigest(),
    }
    (ROOT / "linkedin/guide-manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return {str(path): hashlib.sha256(content.encode("utf-8")).hexdigest() for path, content in outputs.items()}


if __name__ == "__main__":
    print(json.dumps(build(), indent=2, sort_keys=True))
