#!/usr/bin/env python3
"""Shared tokens, font loading, and drawing primitives for Boardtape social assets."""

from __future__ import annotations

import io
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = ROOT / "public" / "index.html"
FONTS_DIR = ROOT / "public" / "assets" / "fonts"
OUT_DIR = ROOT / "public" / "assets" / "img"

# Exact 16x20 pixel mark rectangles (canonical Boardtape B logomark)
MARK_RECTS: list[tuple[int, int, int, int]] = [
    (0, 0, 12, 1),
    (0, 1, 14, 1),
    (0, 2, 15, 2),
    (0, 4, 5, 2),
    (11, 4, 5, 2),
    (0, 7, 5, 1),
    (10, 7, 5, 1),
    (0, 8, 14, 1),
    (0, 9, 2, 1),
    (12, 9, 2, 1),
    (0, 10, 14, 1),
    (0, 11, 15, 1),
    (0, 12, 5, 1),
    (11, 12, 5, 1),
    (0, 14, 5, 2),
    (11, 14, 5, 2),
    (0, 16, 16, 1),
    (0, 17, 15, 1),
    (0, 18, 3, 1),
    (6, 18, 2, 1),
    (11, 18, 3, 1),
    (0, 19, 13, 1),
]

# Design tokens from DESIGN.md & social graphics
BG_DARK = "#0C0E08"          # Matte Rack Bay
BG_DEEP = "#090B06"          # Deeper header/footer bar on og-card-tape
DOT_DARK = "#191C14"         # Hardware dot plane (YouTube banner)
DOT_SOCIAL = "#161B11"       # Hardware dot plane (social banners / hero)
GUIDE_LINE = "#161912"       # Subtle vertical column guides (YouTube)
GUIDE_SOCIAL = "#171C12"     # Subtle vertical column guides (social)
RACK_RAIL = "#1D2218"        # Horizontal framing rails (YouTube TV area)
BAR_RULE = "#23291D"         # Header/footer divider rule
COBALT = "#154FC3"           # Broadcast Cobalt
COBALT_MID = "#2665E0"       # Mid cobalt waveform (YouTube)
COBALT_BRIGHT = "#4B86F5"    # Core / highlighted cobalt on hardware (YouTube)
COBALT_DIM = "#0D2558"       # Waveform halo / dither (YouTube)
INK = "#12150B"              # Graphite-Olive Ink
WHITE = "#FFFFFF"
SILKSCREEN = "#E4E6DB"       # Hardware Silkscreen Ink
ELEVATED = "#ECEEE4"         # Bright Index Sheet
META_INK = "#A0A398"         # Hardware Metadata Ink
MUTED_INK = "#7B8270"        # Secondary hardware metadata
SUB_INK_DARK = "#9EA496"     # Feature strip ink on dark banners
LED_GREEN = "#6DCD7E"        # Ready LED on Hardware
LED_GREEN_MID = "#34B861"    # VU meter green (YouTube)
LED_GREEN_VU = "#4FD182"     # VU meter green (social banners)
LED_UNLIT = "#242A1F"        # Unlit VU segment (YouTube)
LED_UNLIT_SOCIAL = "#1E2418" # Unlit VU segment (social banners)
AMBER = "#E8A438"            # Peak hold / REC LED
BAY_BORDER = "#2B3224"       # Hardware panel frame
TAPE_BG = "#F7F7F0"          # Writable console label tape strip
TAPE_RULE = "#B8BCA9"        # Tape dashed divider

# Light putty palette (og-card.png)
PUTTY = "#DFE1D4"            # Dot-Matrix Putty
LCD_PANEL = "#C9CDBC"        # Recessed LCD Panel
PUTTY_DOT = "#9FA591"        # Right-panel dot grid on og-card
MUTED_LIGHT = "#53574C"      # Timecode Muted Ink

# Dithered cobalt waveform palette (Bluesky, Reddit, og-card-tape, README hero)
WAVE_HALO = "#0B1F4D"
WAVE_TRACE = "#182545"
WAVE_SHADES = ("#0E2D73", "#154FC3", "#3B7BF2", "#6EA0FF")

TAGLINE = "Bring the show home."


def rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    r, g, b = rgb(hex_color)
    return (r, g, b, alpha)


def load_font_bytes() -> dict[str, bytes]:
    """Convert repo WOFF2 fonts into in-memory TTF/OTF bytes for Pillow."""
    og_raw = TTFont(FONTS_DIR / "OverusedGroteskRoman-VF.woff2")
    og_vf_buf = io.BytesIO()
    og_raw.flavor = None
    og_raw.save(og_vf_buf)

    og_vf_800 = TTFont(FONTS_DIR / "OverusedGroteskRoman-VF.woff2")
    og_bold = instantiateVariableFont(og_vf_800, {"wght": 800})
    og_bold.flavor = None
    og_buf = io.BytesIO()
    og_bold.save(og_buf)

    cm_400 = TTFont(FONTS_DIR / "CommitMono-400-Regular.woff2")
    cm_400.flavor = None
    cm400_buf = io.BytesIO()
    cm_400.save(cm400_buf)

    cm_700 = TTFont(FONTS_DIR / "CommitMono-700-Regular.woff2")
    cm_700.flavor = None
    cm700_buf = io.BytesIO()
    cm_700.save(cm700_buf)

    return {
        "display_vf": og_vf_buf.getvalue(),
        "display_800": og_buf.getvalue(),
        "mono_400": cm400_buf.getvalue(),
        "mono_700": cm700_buf.getvalue(),
    }


def make_font(
    font_bytes: bytes,
    size: int,
    wght: float | None = None,
) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(io.BytesIO(font_bytes), size=size)
    if wght is not None:
        font.set_variation_by_axes([wght])
    return font


def measure_tracked_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    tracking: float,
) -> float:
    if not text:
        return 0.0
    total = 0.0
    for idx, ch in enumerate(text):
        total += draw.textlength(ch, font=font)
        if idx < len(text) - 1:
            total += tracking
    return total


def draw_tracked_text(
    canvas: Image.Image,
    xy: tuple[float, float],
    text: str,
    font_bytes: bytes,
    size: float,
    tracking: float,
    fill: str,
    anchor_y: str = "top",
    align: str = "left",
    supersample: int = 2,
    wght: float | None = None,
) -> tuple[float, float]:
    """Render tracked text crisply via supersampling and return (width, height)."""
    ss_font = make_font(font_bytes, max(1, round(size * supersample)), wght=wght)
    ss_tracking = tracking * supersample
    probe = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
    pd = ImageDraw.Draw(probe)
    ss_w = math.ceil(measure_tracked_text(pd, text, ss_font, ss_tracking)) + 16 * supersample

    ascent, descent = ss_font.getmetrics()
    pad_y = 6 * supersample
    ss_h = ascent + descent + pad_y * 2

    layer = Image.new("RGBA", (ss_w, ss_h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    cursor_x = 8.0 * supersample
    baseline_y = pad_y + ascent
    color = rgba(fill)

    for idx, ch in enumerate(text):
        ld.text((cursor_x, baseline_y), ch, font=ss_font, fill=color, anchor="ls")
        cursor_x += ld.textlength(ch, font=ss_font)
        if idx < len(text) - 1:
            cursor_x += ss_tracking

    out_w = max(1, round(ss_w / supersample))
    out_h = max(1, round(ss_h / supersample))
    rendered = layer.resize((out_w, out_h), resample=Image.Resampling.LANCZOS)

    text_w = (cursor_x - 8.0 * supersample) / supersample
    x, y = xy
    if align == "center":
        paste_x = round(x - text_w / 2.0 - 8.0)
    elif align == "right":
        paste_x = round(x - text_w - 8.0)
    else:
        paste_x = round(x - 8.0)

    if anchor_y == "baseline":
        paste_y = round(y - baseline_y / supersample)
    elif anchor_y == "middle":
        bbox = rendered.getbbox()
        if bbox:
            mid = (bbox[1] + bbox[3]) / 2.0
            paste_y = round(y - mid)
        else:
            paste_y = round(y - out_h / 2.0)
    else:
        bbox = rendered.getbbox()
        top = bbox[1] if bbox else 0
        paste_y = round(y - top)

    canvas.alpha_composite(rendered, (paste_x, paste_y))
    bbox = rendered.getbbox()
    vis_h = (bbox[3] - bbox[1]) if bbox else size
    return (text_w, float(vis_h))


def draw_mark_pil(
    draw: ImageDraw.ImageDraw,
    origin_x: int,
    origin_y: int,
    scale: int,
    fill: tuple[int, ...],
) -> None:
    for x, y, w, h in MARK_RECTS:
        x0 = origin_x + x * scale
        y0 = origin_y + y * scale
        x1 = x0 + w * scale - 1
        y1 = y0 + h * scale - 1
        draw.rectangle([x0, y0, x1, y1], fill=fill)


def parse_cassette_rects() -> list[tuple[float, float, float, float, str]]:
    """Extract positioned shapes from <svg class="cassette-svg"> in public/index.html."""
    html = INDEX_HTML.read_text(encoding="utf-8")
    match = re.search(r'<svg class="cassette-svg".*?</svg>', html, re.S)
    if not match:
        raise RuntimeError("Could not locate cassette-svg in public/index.html")
    root = ET.fromstring(match.group(0))

    rects: list[tuple[float, float, float, float, str]] = []

    def walk(node: ET.Element, tx: float, ty: float, fill: str) -> None:
        tag = node.tag.split("}")[-1]
        cur_fill = node.attrib.get("fill", fill)
        cur_tx, cur_ty = tx, ty
        transform = node.attrib.get("transform", "")
        if transform:
            tm = re.search(r"translate\(\s*([-\d.]+)[,\s]+([-\d.]+)\s*\)", transform)
            if tm:
                cur_tx += float(tm.group(1))
                cur_ty += float(tm.group(2))
        if tag == "rect":
            x = float(node.attrib["x"]) + cur_tx
            y = float(node.attrib["y"]) + cur_ty
            w = float(node.attrib["width"])
            h = float(node.attrib["height"])
            if cur_fill:
                rects.append((x, y, w, h, cur_fill))
        elif tag == "path" and cur_fill:
            # The site draws the cassette as paths made of "Mx yhWvHh-Wz" boxes.
            for x, y, w, h in re.findall(r"M(-?[\d.]+) (-?[\d.]+)h([\d.]+)v([\d.]+)h-[\d.]+z", node.attrib["d"]):
                rects.append((float(x) + cur_tx, float(y) + cur_ty, float(w), float(h), cur_fill))
        elif tag in ("svg", "g"):
            for child in node:
                walk(child, cur_tx, cur_ty, cur_fill)

    walk(root, 0.0, 0.0, "")
    if not rects:
        raise RuntimeError("No rectangles parsed from cassette-svg")
    return rects


def draw_cassette(
    canvas: Image.Image,
    origin_x: int,
    origin_y: int,
    scale: int,
    rects: list[tuple[float, float, float, float, str]],
    fonts: dict[str, bytes],
    draw_label: bool = True,
) -> tuple[int, int]:
    """Draw Boardtape's canonical 180x84 pixel cassette at exact integer scale."""
    draw = ImageDraw.Draw(canvas)
    for x, y, w, h, fill in rects:
        # Skip the footer's light-background dither shadow (y >= 80, #B4B9A6)
        if fill.upper() == "#B4B9A6" or y >= 80:
            continue
        x0 = origin_x + round(x * scale)
        y0 = origin_y + round(y * scale)
        x1 = origin_x + round((x + w) * scale) - 1
        y1 = origin_y + round((y + h) * scale) - 1
        draw.rectangle([x0, y0, x1, y1], fill=rgba(fill))

    if draw_label:
        # Label text inside the white title area (y: 10..20 SVG units => scale * 10..20)
        draw_tracked_text(
            canvas,
            (origin_x + 45 * scale, origin_y + 15.0 * scale),
            "BOARDTAPE",
            fonts["display_800"],
            size=6.2 * scale,
            tracking=0.45 * scale,
            fill=INK,
            anchor_y="middle",
            align="left",
            supersample=4,
        )

        # Subtitle inside cobalt stripe (y: 25..30 SVG units => scale * 25..30)
        draw_tracked_text(
            canvas,
            (origin_x + 45 * scale, origin_y + 27.5 * scale),
            "SIDE A · C-90 · LIVE SET",
            fonts["mono_700"],
            size=3.05 * scale,
            tracking=0.28 * scale,
            fill=ELEVATED,
            anchor_y="middle",
            align="left",
            supersample=4,
        )

    return (180 * scale, 84 * scale)


def draw_social_dot_grid(
    draw: ImageDraw.ImageDraw,
    width: int,
    y_start: int,
    y_end: int,
    pitch: int = 24,
    phase_y: int = 0,
    color: str = DOT_SOCIAL,
) -> None:
    """Draw the 2x2 pixel hardware dot grid centered at pitch multiples."""
    fill = rgba(color)
    for y in range(phase_y, y_end + 1, pitch):
        if y < y_start or y - 1 >= y_end:
            continue
        y0 = max(y_start, y - 1)
        y1 = min(y_end - 1, y)
        if y0 > y1:
            continue
        for x in range(0, width + 1, pitch):
            x0 = max(0, x - 1)
            x1 = min(width - 1, x)
            draw.rectangle([x0, y0, x1, y1], fill=fill)


def draw_social_guides(
    draw: ImageDraw.ImageDraw,
    xs: tuple[int, ...],
    y_start: int,
    y_end: int,
    color: str = GUIDE_SOCIAL,
) -> None:
    """Draw 1px vertical column guide hairlines."""
    fill = rgba(color)
    for vx in xs:
        draw.line([(vx, y_start), (vx, y_end - 1)], fill=fill, width=1)
