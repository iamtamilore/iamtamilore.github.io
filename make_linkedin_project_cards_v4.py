#!/usr/bin/env python3
"""Render three verified LinkedIn Project banners with local Pillow only.

The v4 renderer keeps every text run and every card container inside explicit
pixel bounds. It also rejects any overlap between text runs and accent bars.
It makes no network or model call, so it costs $0.00.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets" / "img" / "linkedin_projects_v4"
FRAMES = OUT / "frames"

W, H = 1200, 627
OUTER_MARGIN = 96
CANVAS_BOUNDS = (0, 0, W, H)
BG = "#0f0e0c"
SURFACE = "#1a1816"
SURFACE_2 = "#252320"
BORDER = "#3a3530"
ORANGE = "#e87a3d"
WHITE = "#e8e4de"
MUTED = "#b8b3ab"
FAINT = "#8a857e"
GREEN = "#4caf50"
RED = "#ef5350"

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


class LayoutError(ValueError):
    """Raised when a text run or container would be clipped."""


@dataclass(frozen=True)
class Box:
    left: int
    top: int
    right: int
    bottom: int

    @property
    def width(self) -> int:
        return self.right - self.left

    @property
    def height(self) -> int:
        return self.bottom - self.top

    def contains(self, other: Box) -> bool:
        return (
            other.left >= self.left
            and other.top >= self.top
            and other.right <= self.right
            and other.bottom <= self.bottom
        )

    def inset(self, amount: int) -> "Box":
        return Box(
            self.left + amount,
            self.top + amount,
            self.right - amount,
            self.bottom - amount,
        )


CANVAS = Box(0, 0, W, H)


def rects_intersect(a: Box, b: Box) -> bool:
    """Return True when two rectangles share positive area."""
    return a.left < b.right and b.left < a.right and a.top < b.bottom and b.top < a.bottom


class Renderer:
    def __init__(self) -> None:
        self.image = Image.new("RGB", (W, H), BG)
        self.draw = ImageDraw.Draw(self.image)
        self.text_runs: list[tuple[str, Box, Box]] = []
        self.containers: list[tuple[str, Box]] = []
        self.accent_bars: list[tuple[str, Box]] = []

    def container(self, name: str, box: tuple[int, int, int, int]) -> Box:
        result = Box(*box)
        if result.left < 0 or result.top < 0 or result.right > W or result.bottom > H:
            raise LayoutError(f"container {name!r} clips the outer canvas: {result}")
        self.containers.append((name, result))
        return result

    def rectangle(
        self,
        name: str,
        box: tuple[int, int, int, int],
        *,
        fill: str | None = None,
        outline: str | None = None,
        width: int = 1,
    ) -> Box:
        result = self.container(name, box)
        self.draw.rectangle(box, fill=fill, outline=outline, width=width)
        return result

    def accent_bar(self, name: str, box: tuple[int, int, int, int], *, fill: str) -> Box:
        result = self.rectangle(name, box, fill=fill)
        self.accent_bars.append((name, result))
        return result

    def assert_no_element_overlaps(self) -> None:
        elements = [(f"text {index}: {value!r}", box) for index, (value, box, _) in enumerate(self.text_runs)]
        elements.extend((f"accent bar {index}: {name!r}", box) for index, (name, box) in enumerate(self.accent_bars))
        for left_index, (left_name, left_box) in enumerate(elements):
            for right_index, (right_name, right_box) in enumerate(elements[left_index + 1 :], left_index + 1):
                assert not rects_intersect(left_box, right_box), (
                    f"elements overlap: {left_name} {left_box} and {right_name} {right_box}"
                )

    def line(
        self,
        name: str,
        points: tuple[int, int, int, int],
        *,
        fill: str,
        width: int = 1,
    ) -> None:
        x1, y1, x2, y2 = points
        bounds = Box(min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
        if not CANVAS.contains(bounds):
            raise LayoutError(f"line {name!r} clips the outer canvas: {bounds}")
        self.draw.line(points, fill=fill, width=width)

    def font(self, size: int, *, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
        if mono:
            path = MONO_BOLD if bold else MONO
        else:
            path = SANS_BOLD if bold else SANS
        return ImageFont.truetype(path, size)

    def text(
        self,
        value: str,
        xy: tuple[int, int],
        size: int,
        *,
        bounds: Box,
        color: str = WHITE,
        bold: bool = False,
        mono: bool = False,
        anchor: str | None = None,
    ) -> Box:
        chosen = self.font(size, bold=bold, mono=mono)
        pixel = self.draw.textbbox(xy, value, font=chosen, anchor=anchor)
        run = Box(int(pixel[0]), int(pixel[1]), int(pixel[2]), int(pixel[3]))
        if not CANVAS.contains(run):
            raise LayoutError(f"text {value!r} clips the outer canvas: {run}")
        if run.left < OUTER_MARGIN or run.right > W - OUTER_MARGIN:
            raise LayoutError(f"text {value!r} violates the {OUTER_MARGIN}px outer safe margin: {run}")
        if not bounds.contains(run):
            raise LayoutError(f"text {value!r} clips its container {bounds}: {run}")
        self.text_runs.append((value, run, bounds))
        self.draw.text(xy, value, font=chosen, fill=color, anchor=anchor)
        return run

    def wrap(self, value: str, max_width: int, size: int, *, bold: bool = False) -> list[str]:
        chosen = self.font(size, bold=bold)
        lines: list[str] = []
        current = ""
        for word in value.split():
            candidate = word if not current else f"{current} {word}"
            if self.draw.textbbox((0, 0), candidate, font=chosen)[2] <= max_width or not current:
                current = candidate
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def fit(self, value: str, max_width: int, size: int, *, bold: bool = False, mono: bool = False) -> int:
        while size > 10:
            candidate = self.font(size, bold=bold, mono=mono)
            if self.draw.textbbox((0, 0), value, font=candidate)[2] <= max_width:
                break
            size -= 1
        return size


def header(r: Renderer, eyebrow: str, title: str) -> None:
    r.text(eyebrow.upper(), (OUTER_MARGIN, 40), 14, bounds=Box(96, 20, 1104, 76), color=FAINT, bold=True, mono=True)
    title_size = r.fit(title, 1008, 36, bold=True)
    r.text(title, (OUTER_MARGIN, 66), title_size, bounds=Box(96, 60, 1104, 120), color=WHITE, bold=True)


def footer(r: Renderer, label: str) -> None:
    r.line("footer rule", (96, 575, 1104, 575), fill=BORDER, width=1)
    size = r.fit(label, 1008, 13, mono=True)
    r.text(label, (96, 589), size, bounds=Box(96, 580, 1104, 620), color=FAINT, mono=True)


def save(r: Renderer, name: str) -> Path:
    r.assert_no_element_overlaps()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    r.image.save(path, "PNG", optimize=True)
    print(f"wrote {path} {W}x{H}; text_runs={len(r.text_runs)} containers={len(r.containers)}")
    return path


def mini_frame(path: Path, width: int, height: int) -> Image.Image:
    """Crop an uncaptioned source frame to a clean centred 9:16 region."""
    image = Image.open(path).convert("RGB")
    crop_height = min(image.height, int(image.width * height / width))
    crop_width = min(image.width, int(crop_height * width / height))
    left = (image.width - crop_width) // 2
    top = (image.height - crop_height) // 2
    return image.crop((left, top, left + crop_width, top + crop_height)).resize(
        (width, height), Image.Resampling.LANCZOS
    )


def pipeline_card() -> Path:
    r = Renderer()
    header(r, "Published short-form system", "Video pipeline")

    r.text("88", (96, 126), 76, bounds=Box(96, 118, 500, 218), color=ORANGE, bold=True, mono=True)
    r.text("PUBLISHED VIDEOS", (96, 214), 15, bounds=Box(96, 208, 500, 244), color=MUTED, bold=True, mono=True)
    r.text("Four channel ledgers", (96, 260), 21, bounds=Box(96, 250, 500, 292), color=WHITE, bold=True)
    r.text("Canonical published-video loader", (96, 296), 15, bounds=Box(96, 288, 500, 324), color=FAINT)

    panel = r.rectangle("published frames panel", (540, 120, 1104, 404), fill=SURFACE, outline=BORDER, width=1)
    frame_specs = [
        ("zenpai.jpg", "Zenpai"),
        ("forgotten_fronts.jpg", "Forgotten Fronts"),
        ("proof_tested.jpg", "Proof Tested"),
    ]
    frame_w, frame_h = 150, 267
    frame_lefts = [570, 747, 924]
    for (poster, label), x in zip(frame_specs, frame_lefts):
        frame_box = r.container(f"{label} mini-frame", (x, 132, x + frame_w, 132 + frame_h))
        poster_path = FRAMES / poster
        if not poster_path.is_file():
            raise LayoutError(f"missing poster {poster_path}")
        r.image.paste(mini_frame(poster_path, frame_w, frame_h), (x, 132))
        r.rectangle(f"{label} frame border", (x, 132, x + frame_w, 132 + frame_h), outline=BORDER, width=1)
        label_size = r.fit(label, frame_w, 13, bold=True, mono=True)
        r.text(label, (x + frame_w / 2, 414), label_size, bounds=Box(x, 402, x + frame_w, 430), color=WHITE, bold=True, mono=True, anchor="mm")

    steps = ["SOURCE", "SELECT", "GATE", "RENDER"]
    x = 96
    for index, step in enumerate(steps):
        box = r.rectangle(f"{step} stage", (x, 452, x + 210, 506), fill=SURFACE_2, outline=ORANGE if step == "GATE" else BORDER, width=2)
        r.text(step, (x + 105, 479), 14, bounds=box.inset(12), color=ORANGE if step == "GATE" else WHITE, bold=True, mono=True, anchor="mm")
        if index < len(steps) - 1:
            r.text(">", (x + 224, 479), 15, bounds=Box(x + 210, 452, x + 240, 506), color=FAINT, mono=True, anchor="mm")
        x += 238

    footer(r, "Four canonical channel ledgers; one provenance gate before render")
    return save(r, "linkedin-project-pipeline-v4.png")


def gateway_card() -> Path:
    r = Renderer()
    header(r, "Model routing with controls", "LLM gateway")

    r.text("83,241", (96, 126), 63, bounds=Box(96, 118, 520, 210), color=ORANGE, bold=True, mono=True)
    r.text("MODEL CALLS LOGGED", (96, 208), 15, bounds=Box(96, 202, 520, 238), color=MUTED, bold=True, mono=True)
    r.text("Append-only SQLite ledger", (96, 258), 21, bounds=Box(96, 248, 520, 292), color=WHITE, bold=True)
    r.text("One gateway, four enforced controls", (96, 296), 15, bounds=Box(96, 288, 520, 324), color=FAINT)

    panel = r.rectangle("gateway control panel", (540, 120, 1104, 430), fill=SURFACE, outline=BORDER, width=1)
    nodes = [
        ("ROUTER", "choose model"),
        ("CACHE", "reuse result"),
        ("SPEND CEILING", "stop overrun"),
        ("SQLITE LEDGER", "append only"),
    ]
    y = 138
    for index, (head, sub) in enumerate(nodes):
        node = r.rectangle(f"{head} control", (600, y, 1044, y + 48), fill=SURFACE_2, outline=BORDER, width=1)
        r.accent_bar(f"{head} status", (600, y, 606, y + 48), fill=ORANGE if index in (0, 3) else GREEN)
        text_bounds = Box(node.left + 20, node.top + 4, node.right - 20, node.bottom - 4)
        r.text(head, (620, y + 8), 14, bounds=text_bounds, color=WHITE, bold=True, mono=True)
        r.text(sub, (620, y + 27), 12, bounds=text_bounds, color=FAINT)
        y += 58

    fourth_box_bottom = y - 58 + 48
    label_run = r.text("CONTROL PATH, NOT A MODEL", (564, 390), 13, bounds=panel.inset(24), color=ORANGE, bold=True, mono=True)
    assert label_run.top - fourth_box_bottom >= 20, (
        f"gateway label needs 20px clearance below SQLITE LEDGER: {label_run.top - fourth_box_bottom}px"
    )
    footer(r, "Verified ledger snapshot: 83,241 call rows")
    return save(r, "linkedin-project-gateway-v4.png")


def termsguard_card() -> Path:
    r = Renderer()
    header(r, "Privacy-policy review", "TermsGuard AI")

    r.text("87%", (96, 126), 76, bounds=Box(96, 118, 500, 218), color=ORANGE, bold=True, mono=True)
    r.text("F1 SCORE", (96, 214), 15, bounds=Box(96, 208, 500, 244), color=MUTED, bold=True, mono=True)
    r.text("102 hand-labelled clauses", (96, 260), 20, bounds=Box(96, 250, 500, 292), color=WHITE, bold=True)
    r.text("52 fair / 50 unfair", (96, 296), 15, bounds=Box(96, 288, 500, 324), color=FAINT)

    panel = r.rectangle("flagged clauses panel", (540, 120, 1104, 420), fill=SURFACE, outline=BORDER, width=1)
    r.rectangle("flagged clauses header", (540, 120, 1104, 166), fill=SURFACE_2)
    r.text("FLAGGED CLAUSES  1", (564, 144), 13, bounds=panel.inset(24), color=ORANGE, bold=True, mono=True)

    clause = r.rectangle("flagged clause card", (564, 186, 1080, 282), fill=SURFACE_2, outline=BORDER, width=1)
    r.accent_bar("risk marker", (564, 186, 570, 282), fill=RED)
    clause_lines = r.wrap("We sell your personal data to third parties.", clause.width - 48, 16)
    y = 210
    for line in clause_lines:
        r.text(line, (588, y), 16, bounds=clause.inset(24), color=WHITE)
        y += 24

    r.text("HIGH RISK", (564, 298), 12, bounds=panel.inset(24), color=RED, bold=True, mono=True)
    r.text("MODEL CHECKED", (720, 298), 12, bounds=panel.inset(24), color=GREEN, bold=True, mono=True)
    r.line("context rule", (564, 326, 1080, 326), fill=BORDER, width=1)
    r.text("GROUNDED CONTEXT", (564, 338), 12, bounds=panel.inset(24), color=FAINT, bold=True, mono=True)
    r.text("Article 7  Consent to processing", (564, 362), 13, bounds=panel.inset(24), color=MUTED)
    r.text("Article 22  Automated decisions", (564, 382), 13, bounds=panel.inset(24), color=MUTED)

    r.text("77%", (96, 470), 31, bounds=Box(96, 462, 180, 516), color=ORANGE, bold=True, mono=True)
    r.text("hallucination cut", (188, 475), 14, bounds=Box(180, 464, 500, 508), color=MUTED, bold=True, mono=True)
    r.text("RAG grounding vs standalone LLM", (96, 522), 13, bounds=Box(96, 512, 520, 552), color=FAINT)
    footer(r, "Submitted evaluation: 87% F1, 77% hallucination cut; 102 references verified")
    return save(r, "linkedin-project-termsguard-v4.png")


if __name__ == "__main__":
    for output in (pipeline_card(), gateway_card(), termsguard_card()):
        print(output)
