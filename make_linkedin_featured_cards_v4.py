#!/usr/bin/env python3
"""Render three LinkedIn Featured cards in the approved v4 visual system.

Uses local Pillow only, with strict x=120..1080 banner bounds and pairwise
non-overlap gates for text runs, lines, and drawable boxes.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets" / "img" / "linkedin_featured_v4"

W, H = 1200, 627
SAFE_LEFT = 120
SAFE_RIGHT = 1080
BANNER_BOUNDS = (SAFE_LEFT, 0, SAFE_RIGHT, H)

BG = "#0f0e0c"
SURFACE = "#1a1816"
SURFACE_2 = "#252320"
BORDER = "#3a3530"
ORANGE = "#e87a3d"
WHITE = "#e8e4de"
MUTED = "#b8b3ab"
FAINT = "#8a857e"

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


class LayoutError(ValueError):
    """Raised when a featured element clips or overlaps."""


@dataclass(frozen=True)
class Box:
    left: int
    top: int
    right: int
    bottom: int

    def contains(self, other: "Box") -> bool:
        return (
            other.left >= self.left
            and other.top >= self.top
            and other.right <= self.right
            and other.bottom <= self.bottom
        )


def boxes_overlap(a: Box, b: Box) -> bool:
    """Return True when two boxes share positive area."""
    return a.left < b.right and b.left < a.right and a.top < b.bottom and b.top < a.bottom


class Renderer:
    def __init__(self) -> None:
        self.image = Image.new("RGB", (W, H), BG)
        self.draw = ImageDraw.Draw(self.image)
        self.text_runs: list[tuple[str, Box]] = []
        self.lines: list[tuple[str, Box]] = []
        self.boxes: list[tuple[str, Box]] = []

    def font(self, size: int, *, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
        if mono:
            path = MONO_BOLD if bold else MONO
        else:
            path = SANS_BOLD if bold else SANS
        return ImageFont.truetype(path, size)

    def check_box(self, name: str, box: Box) -> Box:
        if box.left < SAFE_LEFT or box.right > SAFE_RIGHT or box.top < 0 or box.bottom > H:
            raise LayoutError(f"{name!r} violates banner bounds x={SAFE_LEFT}..{SAFE_RIGHT}: {box}")
        return box

    def rectangle(self, name: str, box: tuple[int, int, int, int], *, fill: str | None = None, outline: str | None = None, width: int = 1) -> Box:
        result = self.check_box(name, Box(*box))
        self.draw.rectangle(box, fill=fill, outline=outline, width=width)
        self.boxes.append((name, result))
        return result

    def line(self, name: str, points: tuple[int, int, int, int], *, fill: str, width: int = 1) -> Box:
        x1, y1, x2, y2 = points
        bounds = self.check_box(name, Box(min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)))
        self.draw.line(points, fill=fill, width=width)
        self.lines.append((name, bounds))
        return bounds

    def text(self, value: str, xy: tuple[int, int], size: int, *, color: str = WHITE, bold: bool = False, mono: bool = False, anchor: str | None = None) -> Box:
        chosen = self.font(size, bold=bold, mono=mono)
        pixel = self.draw.textbbox(xy, value, font=chosen, anchor=anchor)
        run = self.check_box(f"text {value!r}", Box(int(pixel[0]), int(pixel[1]), int(pixel[2]), int(pixel[3])))
        self.text_runs.append((value, run))
        self.draw.text(xy, value, font=chosen, fill=color, anchor=anchor)
        return run

    def fit(self, value: str, max_width: int, size: int, *, bold: bool = False, mono: bool = False) -> int:
        while size > 10:
            candidate = self.font(size, bold=bold, mono=mono)
            if self.draw.textbbox((0, 0), value, font=candidate)[2] <= max_width:
                break
            size -= 1
        return size

    def assert_no_pairwise_overlap(self, kind: str, elements: list[tuple[str, Box]]) -> None:
        for left_index, (left_name, left_box) in enumerate(elements):
            for right_index, (right_name, right_box) in enumerate(elements[left_index + 1 :], left_index + 1):
                assert not boxes_overlap(left_box, right_box), (
                    f"{kind} overlap: {left_name} {left_box} and {right_name} {right_box}"
                )

    def assert_no_overlaps(self) -> None:
        self.assert_no_pairwise_overlap("text run", self.text_runs)
        self.assert_no_pairwise_overlap("line", self.lines)
        self.assert_no_pairwise_overlap("box", self.boxes)
        for text_name, text_box in self.text_runs:
            for line_name, line_box in self.lines:
                assert not boxes_overlap(text_box, line_box), (
                    f"text/line overlap: {text_name} {text_box} and {line_name} {line_box}"
                )


def left_header(r: Renderer, eyebrow: str, title: str) -> None:
    r.text(eyebrow, (SAFE_LEFT, 38), 14, color=FAINT, bold=True, mono=True)
    title_size = r.fit(title, 410, 38, bold=True)
    r.text(title, (SAFE_LEFT, 70), title_size, color=WHITE, bold=True)


def right_panel(r: Renderer, rows: list[tuple[str, str]]) -> None:
    r.rectangle("credential panel", (600, 120, SAFE_RIGHT, 500), fill=SURFACE, outline=BORDER, width=1)
    row_tops = [142, 222, 302, 382]
    separators = [205, 285, 365]
    for index, ((title, detail), top) in enumerate(zip(rows, row_tops), start=1):
        title_size = r.fit(title, 420, 18, bold=True)
        r.text(title, (620, top), title_size, color=WHITE, bold=True)
        detail_size = r.fit(detail, 430, 16, mono=True)
        r.text(detail, (620, top + 32), detail_size, color=MUTED, mono=True)
        if index <= len(separators):
            r.line(f"row separator {index}", (620, separators[index - 1], 1060, separators[index - 1]), fill=BORDER, width=1)


def footer(r: Renderer, label: str) -> None:
    r.line("footer rule", (SAFE_LEFT, 575, SAFE_RIGHT, 575), fill=BORDER, width=1)
    size = r.fit(label, 960, 13, mono=True)
    r.text(label, (SAFE_LEFT, 589), size, color=FAINT, mono=True)


def save(r: Renderer, name: str) -> Path:
    r.assert_no_overlaps()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    r.image.save(path, "PNG", optimize=True)
    print(f"wrote {path} {W}x{H}; text_runs={len(r.text_runs)} lines={len(r.lines)} boxes={len(r.boxes)}")
    return path


def portfolio_card() -> Path:
    r = Renderer()
    left_header(r, "PUBLIC ENGINEERING INDEX", "Portfolio")
    r.text("37", (SAFE_LEFT, 138), 92, color=ORANGE, bold=True, mono=True)
    r.text("VERIFIED SYSTEMS", (SAFE_LEFT, 240), 15, color=MUTED, bold=True, mono=True)
    r.text("Every metric measured & dated", (SAFE_LEFT, 278), 19, color=WHITE, bold=True)
    r.text("iamtamilore.github.io", (SAFE_LEFT, 316), 14, color=FAINT, mono=True)
    right_panel(r, [
        ("Video Pipeline", "88 published videos"),
        ("LLM Gateway", "83,241 logged calls"),
        ("TermsGuard AI", "87% F1 / -77% hallucination"),
        ("Clinical RAG & Browser Orchestrator", "measured systems"),
    ])
    footer(r, "iamtamilore.github.io")
    return save(r, "linkedin-featured-portfolio-v4.png")


def cv_card() -> Path:
    r = Renderer()
    left_header(r, "CURRICULUM VITAE · PDF", "Taiwo Alabi")
    r.text("Backend & AI Systems", (SAFE_LEFT, 138), 27, color=ORANGE, bold=True)
    r.text("2-page engineering CV", (SAFE_LEFT, 196), 19, color=WHITE, bold=True)
    r.text("Verified metrics & limits", (SAFE_LEFT, 232), 16, color=MUTED)
    right_panel(r, [
        ("MSc Artificial Intelligence", "NCI Dublin"),
        ("AI Quality Analyst", "Turing (Gemini)"),
        ("Product & Data Intern", "Huawei (10 mos)"),
        ("Engineering Toolkit", "Python · FastAPI · RAG · SQLite · Linux"),
    ])
    footer(r, "iamtamilore.github.io/Alabi_Taiwo_CV.pdf")
    return save(r, "linkedin-featured-cv-v4.png")


def github_card() -> Path:
    r = Renderer()
    left_header(r, "OPEN SOURCE", "GitHub")
    r.text("12", (SAFE_LEFT, 138), 92, color=ORANGE, bold=True, mono=True)
    r.text("PUBLIC REPOSITORIES", (SAFE_LEFT, 240), 15, color=MUTED, bold=True, mono=True)
    r.text("github.com/iamtamilore", (SAFE_LEFT, 278), 16, color=WHITE, bold=True, mono=True)
    right_panel(r, [
        ("TermsGuard AI", "GDPR RAG Verifier"),
        ("Browser Orchestrator", "Playwright"),
        ("Clinical Retrieval", "LangGraph + pgvector"),
        ("Portfolio & Deterministic Gates", "public repositories"),
    ])
    footer(r, "github.com/iamtamilore")
    return save(r, "linkedin-featured-github-v4.png")


if __name__ == "__main__":
    for path in (portfolio_card(), cv_card(), github_card()):
        print(path)
