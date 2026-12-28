#!/usr/bin/env python3
"""Generate Boardtape YouTube channel banner and watermark PNG assets."""

from __future__ import annotations

import argparse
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

# Design tokens from DESIGN.md & existing social banners
BG_DARK = "#0C0E08"          # Matte Rack Bay
DOT_DARK = "#191C14"         # Hardware dot plane
GUIDE_LINE = "#161912"       # Subtle vertical column guides
RACK_RAIL = "#1D2218"        # Horizontal framing rails (TV area)
COBALT = "#154FC3"           # Broadcast Cobalt
COBALT_MID = "#2665E0"       # Mid cobalt waveform
COBALT_BRIGHT = "#4B86F5"    # Core / highlighted cobalt on hardware
COBALT_DIM = "#0D2558"       # Waveform halo / dither
INK = "#12150B"              # Graphite-Olive Ink
WHITE = "#FFFFFF"
SILKSCREEN = "#E4E6DB"       # Hardware Silkscreen Ink
ELEVATED = "#ECEEE4"         # Bright Index Sheet
META_INK = "#A0A398"         # Hardware Metadata Ink
MUTED_INK = "#7B8270"        # Secondary hardware metadata
LED_GREEN = "#6DCD7E"        # Ready LED on Hardware
LED_GREEN_MID = "#34B861"    # VU meter green
LED_UNLIT = "#242A1F"        # Unlit VU segment
AMBER = "#E8A438"            # Peak hold / REC LED
BAY_BORDER = "#2B3224"       # Hardware panel frame
TAPE_BG = "#F7F7F0"          # Writable console label tape strip
TAPE_RULE = "#B8BCA9"        # Tape dashed divider

# Official YouTube banner dimensions & safe zones
BANNER_W = 2560
BANNER_H = 1440
SAFE_STRIP_TOP = 508         # (1440 - 423) // 2
SAFE_STRIP_BOTTOM = 931      # SAFE_STRIP_TOP + 423
MOBILE_LEFT = 507            # (2560 - 1546) // 2
MOBILE_RIGHT = 2053          # MOBILE_LEFT + 1546
TABLET_LEFT = 352            # (2560 - 1855) // 2
TABLET_RIGHT = 2207          # TABLET_LEFT + 1855


def rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    r, g, b = rgb(hex_color)
    return (r, g, b, alpha)


def load_font_bytes() -> dict[str, bytes]:
    """Convert repo WOFF2 fonts into in-memory TTF/OTF bytes for Pillow."""
    og_vf = TTFont(FONTS_DIR / "OverusedGroteskRoman-VF.woff2")
    og_bold = instantiateVariableFont(og_vf, {"wght": 800})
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
        "display_800": og_buf.getvalue(),
        "mono_400": cm400_buf.getvalue(),
        "mono_700": cm700_buf.getvalue(),
    }


def make_font(font_bytes: bytes, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(io.BytesIO(font_bytes), size=size)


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
) -> tuple[float, float]:
    """Render tracked text crisply via supersampling and return (width, height)."""
    ss_font = make_font(font_bytes, max(1, round(size * supersample)))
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
    """Extract positioned <rect> elements from <svg class="cassette-svg"> in public/index.html."""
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
        "SIDE A · C-90 · LIVE ARCHIVE",
        fonts["mono_700"],
        size=3.05 * scale,
        tracking=0.28 * scale,
        fill=ELEVATED,
        anchor_y="middle",
        align="left",
        supersample=4,
    )

    return (180 * scale, 84 * scale)


def draw_waveform(canvas: Image.Image) -> None:
    """Draw a deterministic stepped cobalt pixel waveform centered at y=720."""
    draw = ImageDraw.Draw(canvas)
    center_y = BANNER_H // 2  # 720
    col_w = 6
    col_step = 10
    pix_h = 4
    pix_gap = 2
    row_step = pix_h + pix_gap  # 6px vertical grid

    def envelope(x: int) -> float:
        # Energetic flanks, calm dark center behind the mobile safe area
        if x < 490:
            edge = 0.25 + 0.75 * min(1.0, (x + 20) / 160.0)
            taper = max(0.0, min(1.0, (490 - x) / 65.0))
            return edge * (0.28 + 0.72 * taper)
        if x >= 2110:
            edge = 0.25 + 0.75 * min(1.0, (BANNER_W - x + 20) / 160.0)
            taper = max(0.0, min(1.0, (x - 2110) / 65.0))
            return edge * (0.28 + 0.72 * taper)
        return 0.0

    for idx, x in enumerate(range(4, BANNER_W - 4, col_step)):
        env = envelope(x)
        if env <= 0.01:
            # Subtle 2px dead-center signal trace across the quiet center
            if 505 <= x <= 2055:
                continue
            draw.rectangle([x, center_y - 1, x + col_w - 1, center_y], fill=rgba(COBALT_DIM, 180))
            continue

        # Multi-harmonic deterministic audio envelope
        t = idx * 0.23
        wave = (
            0.48
            + 0.28 * math.sin(t * 1.15)
            + 0.16 * math.sin(t * 2.85 + 0.7)
            + 0.14 * math.cos(t * 0.52 - 0.4)
        )
        # Occasional punchy drum transients
        beat = 1.0 + 0.36 * max(0.0, math.sin(t * 0.85)) ** 6
        amp_px = max(8.0, min(168.0, wave * beat * 128.0 * env))
        half_steps = max(1, round(amp_px / row_step))

        # Subtle background dither pixels behind tall waves
        if half_steps >= 10:
            for s in range(half_steps + 1, min(half_steps + 5, 29)):
                if (idx + s) % 2 == 0:
                    y_top = center_y - s * row_step - pix_h // 2
                    y_bot = center_y + s * row_step - pix_h // 2
                    draw.rectangle([x + 1, y_top, x + col_w - 2, y_top + pix_h - 1], fill=rgba(COBALT_DIM))
                    draw.rectangle([x + 1, y_bot, x + col_w - 2, y_bot + pix_h - 1], fill=rgba(COBALT_DIM))

        # Center bar
        draw.rectangle(
            [x, center_y - pix_h // 2, x + col_w - 1, center_y + pix_h // 2 - 1],
            fill=rgba(COBALT_BRIGHT),
        )

        # Symmetric stepped columns
        for s in range(1, half_steps + 1):
            frac = s / half_steps
            if frac < 0.38:
                col_color = COBALT_BRIGHT
            elif frac < 0.72:
                col_color = COBALT_MID
            else:
                col_color = COBALT

            y_top = center_y - s * row_step - pix_h // 2
            y_bot = center_y + s * row_step - pix_h // 2
            draw.rectangle([x, y_top, x + col_w - 1, y_top + pix_h - 1], fill=rgba(col_color))
            draw.rectangle([x, y_bot, x + col_w - 1, y_bot + pix_h - 1], fill=rgba(col_color))

        # Amber peak-hold caps on strong transients
        if half_steps >= 15 and idx % 3 == 0:
            peak_s = half_steps + 2
            y_pt = center_y - peak_s * row_step - pix_h // 2
            y_pb = center_y + peak_s * row_step - pix_h // 2
            draw.rectangle([x, y_pt, x + col_w - 1, y_pt + pix_h - 1], fill=rgba(AMBER))
            draw.rectangle([x, y_pb, x + col_w - 1, y_pb + pix_h - 1], fill=rgba(AMBER))


def draw_tape_strip(canvas: Image.Image, x: int, y: int, fonts: dict[str, bytes]) -> None:
    """Draw the 4-channel writable console label tape strip on the left desktop flank."""
    draw = ImageDraw.Draw(canvas)
    cells = [
        ("01", "KICK", False),
        ("02", "BASS", False),
        ("03", "CUE", False),
        ("04", "FOH", True),
    ]
    cell_w = 82
    cell_h = 74
    total_w = cell_w * len(cells)

    draw.rectangle([x, y, x + total_w - 1, y + cell_h - 1], fill=rgba(TAPE_BG), outline=rgba(INK), width=2)

    for i, (ch_num, label, is_accent) in enumerate(cells):
        cx = x + i * cell_w
        if i > 0:
            # Subtle dashed vertical rule between label tape channels
            for dy in range(4, cell_h - 4, 8):
                draw.line([(cx, y + dy), (cx, min(y + cell_h - 5, y + dy + 4))], fill=rgba(TAPE_RULE), width=1)
        draw_tracked_text(
            canvas,
            (cx + 12, y + 12),
            ch_num,
            fonts["mono_400"],
            size=14,
            tracking=0.8,
            fill="#53574C",
            anchor_y="top",
            align="left",
            supersample=2,
        )
        draw_tracked_text(
            canvas,
            (cx + 12, y + 36),
            label,
            fonts["mono_700"],
            size=20,
            tracking=0.8,
            fill=COBALT if is_accent else INK,
            anchor_y="top",
            align="left",
            supersample=2,
        )


def draw_vu_meter(canvas: Image.Image, x: int, y: int, fonts: dict[str, bytes]) -> None:
    """Draw the 5-column stepped FOH VU meter bay on the right desktop flank."""
    draw = ImageDraw.Draw(canvas)
    box_w = 216
    box_h = 240
    draw.rectangle([x, y, x + box_w - 1, y + box_h - 1], fill=rgba(INK), outline=rgba(BAY_BORDER), width=2)

    levels = [6, 8, 9, 7, 6]  # Out of 9 segments
    cols = len(levels)
    rows = 9
    seg_w = 28
    seg_h = 12
    gap_x = 8
    gap_y = 6
    grid_w = cols * seg_w + (cols - 1) * gap_x
    grid_h = rows * seg_h + (rows - 1) * gap_y
    gx = x + (box_w - grid_w) // 2
    gy = y + 26

    for c, lvl in enumerate(levels):
        cx = gx + c * (seg_w + gap_x)
        for r in range(rows):
            from_bottom = rows - 1 - r
            ry = gy + r * (seg_h + gap_y)
            if from_bottom < lvl:
                if from_bottom >= 8:
                    color = COBALT_BRIGHT
                elif from_bottom >= 6:
                    color = AMBER
                elif from_bottom >= 3:
                    color = LED_GREEN
                else:
                    color = LED_GREEN_MID
            else:
                color = LED_UNLIT
            draw.rectangle([cx, ry, cx + seg_w - 1, ry + seg_h - 1], fill=rgba(color))

    draw_tracked_text(
        canvas,
        (x + box_w // 2, gy + grid_h + 26),
        "L / R · FOH VU",
        fonts["mono_400"],
        size=15,
        tracking=1.4,
        fill=META_INK,
        anchor_y="middle",
        align="center",
        supersample=2,
    )


def draw_rec_badge(canvas: Image.Image, x: int, y: int, fonts: dict[str, bytes]) -> None:
    """Draw a compact hardware REC timecode badge on the right desktop flank."""
    draw = ImageDraw.Draw(canvas)
    badge_w = 188
    badge_h = 44
    draw.rectangle([x, y, x + badge_w - 1, y + badge_h - 1], fill=rgba(INK), outline=rgba(BAY_BORDER), width=1)
    led_size = 10
    draw.rectangle(
        [x + 16, y + (badge_h - led_size) // 2, x + 16 + led_size - 1, y + (badge_h + led_size) // 2 - 1],
        fill=rgba(AMBER),
    )
    draw_tracked_text(
        canvas,
        (x + 36, y + badge_h / 2),
        "REC 01:04:18",
        fonts["mono_700"],
        size=16,
        tracking=1.0,
        fill="#D5D9C8",
        anchor_y="middle",
        align="left",
        supersample=2,
    )


def draw_background(canvas: Image.Image) -> None:
    draw = ImageDraw.Draw(canvas)

    # 24px pitch hardware dot grid
    dot_color = rgba(DOT_DARK)
    for gy in range(12, BANNER_H, 24):
        for gx in range(12, BANNER_W, 24):
            draw.rectangle([gx, gy, gx + 1, gy + 1], fill=dot_color)

    # Subtle vertical column guide hairlines
    guide_color = rgba(GUIDE_LINE)
    for vx in (320, 800, 1280, 1760, 2240):
        draw.line([(vx, 0), (vx, BANNER_H)], fill=guide_color, width=1)

    # Horizontal rack rails framing the desktop strip (strictly outside y: 508..931)
    rail_color = rgba(RACK_RAIL)
    draw.line([(0, 480), (BANNER_W, 480)], fill=rail_color, width=1)
    draw.line([(0, 960), (BANNER_W, 960)], fill=rail_color, width=1)
    draw.line([(0, 136), (BANNER_W, 136)], fill=rail_color, width=1)
    draw.line([(0, 1300), (BANNER_W, 1300)], fill=rail_color, width=1)


def draw_tv_chrome(canvas: Image.Image, fonts: dict[str, bytes]) -> None:
    """Draw TV-only top header bar, timecode ruler, and bottom feature strip."""
    draw = ImageDraw.Draw(canvas)

    # Top header left: white 16x20 mark (2x = 32x40) + BOARDTAPE.ORG
    draw_mark_pil(draw, 96, 48, 2, rgba(WHITE))
    draw_tracked_text(
        canvas,
        (146, 68),
        "BOARDTAPE.ORG",
        fonts["mono_700"],
        size=22,
        tracking=2.2,
        fill=SILKSCREEN,
        anchor_y="middle",
        align="left",
        supersample=2,
    )

    # Top header right: LED + SELF-HOSTED · AGPL-3.0-OR-LATER
    right_label = "SELF-HOSTED · AGPL-3.0-OR-LATER"
    rw, _ = draw_tracked_text(
        canvas,
        (2464, 68),
        right_label,
        fonts["mono_400"],
        size=18,
        tracking=1.6,
        fill=META_INK,
        anchor_y="middle",
        align="right",
        supersample=2,
    )
    led_x = round(2464 - rw - 24)
    draw.rectangle([led_x, 63, led_x + 10, 73], fill=rgba(LED_GREEN))

    # Timecode ruler above the desktop rail (y = 432)
    ticks = [
        (320, "00:00", False),
        (800, "00:30", False),
        (1280, "01:00", True),
        (1760, "01:30", False),
        (2240, "02:00", False),
    ]
    for tx, label, active in ticks:
        label_color = COBALT_BRIGHT if active else MUTED_INK
        fbytes = fonts["mono_700"] if active else fonts["mono_400"]
        draw.rectangle([tx - 44, 425, tx - 39, 439], fill=rgba(COBALT_BRIGHT if active else "#394132"))
        draw_tracked_text(
            canvas,
            (tx - 28, 432),
            label,
            fbytes,
            size=19,
            tracking=1.5,
            fill=label_color,
            anchor_y="middle",
            align="left",
            supersample=2,
        )

    # Bottom TV footer strip (centered at y = 1368)
    items = [
        "CHAPTERS",
        "CUE SHEETS",
        "TAGS & ARTWORK",
        "HOME ASSISTANT & DOCKER",
        "MUSIC ASSISTANT",
    ]
    probe_draw = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    f_foot = make_font(fonts["mono_700"], 18 * 2)
    item_widths = [measure_tracked_text(probe_draw, s, f_foot, 1.8 * 2) / 2.0 for s in items]
    sq = 8
    sq_gap = 12
    sep_gap = 48
    total_w = sum(sq + sq_gap + w for w in item_widths) + sep_gap * (len(items) - 1)
    cx = (BANNER_W - total_w) / 2.0
    fy = 1368
    for text, tw in zip(items, item_widths):
        draw.rectangle([round(cx), fy - sq // 2, round(cx) + sq - 1, fy + sq // 2 - 1], fill=rgba(COBALT))
        cx += sq + sq_gap
        draw_tracked_text(
            canvas,
            (cx, fy),
            text,
            fonts["mono_700"],
            size=18,
            tracking=1.8,
            fill=META_INK,
            anchor_y="middle",
            align="left",
            supersample=2,
        )
        cx += tw + sep_gap


def draw_mobile_safe_center(
    canvas: Image.Image,
    cassette_rects: list[tuple[float, float, float, float, str]],
    fonts: dict[str, bytes],
) -> None:
    """Draw the core cassette + headline lockup strictly inside 1546x423 mobile safe zone."""
    draw = ImageDraw.Draw(canvas)

    # Cassette on left (180x84 SVG, body spans y=3..80 => center y=41.5 at 3x)
    cas_x = 556
    cas_y = round(BANNER_H / 2 - 41.5 * 3)  # 596 -> body centered on y=720
    cas_w, _ = draw_cassette(canvas, cas_x, cas_y, 3, cassette_rects, fonts)

    # Right text block (inside x: 1148..2000, y: 580..860)
    tx = cas_x + cas_w + 56  # 1152
    max_text_w = 2000 - tx   # 848

    # Dynamically choose headline size so it stays well inside x: 1152..2000
    probe_draw = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    headline = "Own your live sets."
    headline_size = 86
    headline_tracking = -2.2
    while headline_size >= 64:
        pf = make_font(fonts["display_800"], headline_size * 2)
        pw = measure_tracked_text(probe_draw, headline, pf, headline_tracking * 2) / 2.0
        if pw <= max_text_w:
            break
        headline_size -= 2

    # Compute optically balanced vertical stack centered on y = 720
    y_status = 626
    y_headline = 696
    y_features = 772
    y_domain = 812

    # 1. Status stamp: LED + DEMOS & HOW-TOS // OPEN SOURCE
    draw.rectangle([tx, y_status - 6, tx + 11, y_status + 5], fill=rgba(LED_GREEN))
    draw_tracked_text(
        canvas,
        (tx + 24, y_status),
        "DEMOS & HOW-TOS // OPEN SOURCE",
        fonts["mono_700"],
        size=21,
        tracking=1.5,
        fill=META_INK,
        anchor_y="middle",
        align="left",
        supersample=2,
    )

    # 2. Main headline
    draw_tracked_text(
        canvas,
        (tx, y_headline),
        headline,
        fonts["display_800"],
        size=headline_size,
        tracking=headline_tracking,
        fill=WHITE,
        anchor_y="middle",
        align="left",
        supersample=2,
    )

    # 3. Feature row with cobalt square dots
    feats = ["DJ SETS", "CONCERTS", "RADIO", "CHAPTERS + .CUE"]
    fcx = float(tx)
    sq = 8
    for i, feat in enumerate(feats):
        if i > 0:
            draw.rectangle([round(fcx), y_features - sq // 2, round(fcx) + sq - 1, y_features + sq // 2 - 1], fill=rgba(COBALT))
            fcx += sq + 16
        fw, _ = draw_tracked_text(
            canvas,
            (fcx, y_features),
            feat,
            fonts["mono_700"],
            size=20,
            tracking=1.4,
            fill=META_INK,
            anchor_y="middle",
            align="left",
            supersample=2,
        )
        fcx += fw + 16

    # 4. Descriptor line — strictly uses "ARCHIVER" per DESIGN.md
    draw_tracked_text(
        canvas,
        (tx, y_domain),
        "BOARDTAPE.ORG · SELF-HOSTED LIVE PERFORMANCE ARCHIVER",
        fonts["mono_400"],
        size=17,
        tracking=0.95,
        fill="#8D9482",
        anchor_y="middle",
        align="left",
        supersample=2,
    )


def save_safe_zone_debug(banner: Image.Image, out_path: Path) -> None:
    """Save a diagnostic copy with YouTube's official crop overlays."""
    overlay = Image.new("RGBA", banner.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Dim TV-only areas
    od.rectangle([0, 0, BANNER_W, SAFE_STRIP_TOP], fill=(255, 0, 0, 48))
    od.rectangle([0, SAFE_STRIP_BOTTOM, BANNER_W, BANNER_H], fill=(255, 0, 0, 48))

    # Desktop strip border (2560x423)
    od.rectangle([0, SAFE_STRIP_TOP, BANNER_W - 1, SAFE_STRIP_BOTTOM - 1], outline=(0, 220, 255, 230), width=4)
    # Tablet crop (1855x423)
    od.rectangle([TABLET_LEFT, SAFE_STRIP_TOP, TABLET_RIGHT - 1, SAFE_STRIP_BOTTOM - 1], outline=(255, 200, 0, 230), width=4)
    # Mobile all-device safe area (1546x423)
    od.rectangle([MOBILE_LEFT, SAFE_STRIP_TOP, MOBILE_RIGHT - 1, SAFE_STRIP_BOTTOM - 1], outline=(80, 255, 120, 255), width=5)

    # Inner padding guide inside mobile safe area
    od.rectangle([550, 545, 2010, 895], outline=(80, 255, 120, 120), width=2)

    combined = Image.alpha_composite(banner.convert("RGBA"), overlay).convert("RGB")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    combined.save(out_path, format="PNG", optimize=True)


def generate_banner(fonts: dict[str, bytes], debug_path: Path | None) -> Path:
    canvas = Image.new("RGBA", (BANNER_W, BANNER_H), rgba(BG_DARK))
    cassette_rects = parse_cassette_rects()

    draw_background(canvas)
    draw_waveform(canvas)
    draw_tv_chrome(canvas, fonts)
    draw_tape_strip(canvas, 134, 804, fonts)
    draw_vu_meter(canvas, 2088, 600, fonts)
    draw_rec_badge(canvas, 2328, 548, fonts)
    draw_mobile_safe_center(canvas, cassette_rects, fonts)

    out_path = OUT_DIR / "youtube-banner.png"
    rgb_out = canvas.convert("RGB")
    rgb_out.save(out_path, format="PNG", optimize=True)

    if debug_path is not None:
        save_safe_zone_debug(rgb_out, debug_path)

    return out_path


def generate_watermarks() -> tuple[Path, Path]:
    # 1. Recommended solid Broadcast Cobalt 150x150 tile (5px unit => 80x100 centered at x=35, y=25)
    cobalt_path = OUT_DIR / "youtube-watermark.png"
    cobalt_img = Image.new("RGB", (150, 150), rgb(COBALT))
    draw_mark_pil(ImageDraw.Draw(cobalt_img), 35, 25, 5, rgb(WHITE))
    cobalt_img.save(cobalt_path, format="PNG", optimize=True)

    # 2. Transparent white mark alternative (6px unit => 96x120 centered at x=27, y=15)
    white_path = OUT_DIR / "youtube-watermark-white.png"
    white_img = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
    draw_mark_pil(ImageDraw.Draw(white_img), 27, 15, 6, rgba(WHITE))
    white_img.save(white_path, format="PNG", optimize=True)

    return cobalt_path, white_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Boardtape YouTube channel assets.")
    parser.add_argument(
        "--debug-safe-zones",
        type=Path,
        default=None,
        help="Optional output path for a banner copy overlaid with YouTube crop guides.",
    )
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fonts = load_font_bytes()

    banner_path = generate_banner(fonts, args.debug_safe_zones)
    wm_cobalt, wm_white = generate_watermarks()

    for p in (banner_path, wm_cobalt, wm_white):
        with Image.open(p) as im:
            print(f"{p.relative_to(ROOT)}: {im.mode} {im.size} ({p.stat().st_size:,} bytes)")
    if args.debug_safe_zones is not None:
        print(f"safe-zone debug: {args.debug_safe_zones} ({args.debug_safe_zones.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
