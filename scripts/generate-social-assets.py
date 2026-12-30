#!/usr/bin/env python3
"""Generate Boardtape's six non-YouTube social and README PNG assets."""

from __future__ import annotations

import base64
import sys
import zlib
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))

from social_assets_common import (
    AMBER,
    BAR_RULE,
    BAY_BORDER,
    BG_DARK,
    BG_DEEP,
    COBALT,
    DOT_SOCIAL,
    ELEVATED,
    GUIDE_SOCIAL,
    INK,
    LCD_PANEL,
    LED_GREEN_VU,
    LED_UNLIT_SOCIAL,
    META_INK,
    MUTED_INK,
    MUTED_LIGHT,
    OUT_DIR,
    PUTTY,
    PUTTY_DOT,
    ROOT,
    SILKSCREEN,
    SUB_INK_DARK,
    TAGLINE,
    draw_cassette,
    draw_mark_pil,
    draw_social_dot_grid,
    draw_social_guides,
    draw_tracked_text,
    load_font_bytes,
    make_font,
    measure_tracked_text,
    parse_cassette_rects,
    rgb,
    rgba,
)
from social_waveforms import WAVE_PALETTE, WAVEFORMS


def draw_dithered_waveform(canvas: Image.Image, key: str) -> None:
    """Draw a deterministic pixel-grid waveform, amber peaks, and cassette glow halo."""
    cell, y_start, payload = WAVEFORMS[key]
    raw = zlib.decompress(base64.b85decode(payload)).decode("ascii")
    draw = ImageDraw.Draw(canvas)
    palette = {k: rgba(v) for k, v in WAVE_PALETTE.items()}
    for row_idx, line in enumerate(raw.split("\n")):
        y0 = y_start + row_idx * cell
        y1 = y0 + cell - 1
        x = 0
        n = len(line)
        while x < n:
            ch = line[x]
            if ch == ".":
                x += 1
                continue
            sx = x
            while x < n and line[x] == ch:
                x += 1
            draw.rectangle([sx * cell, y0, x * cell - 1, y1], fill=palette[ch])


def draw_social_cassette(
    canvas: Image.Image,
    origin_x: int,
    origin_y: int,
    scale: int,
    rects: list[tuple[float, float, float, float, str]],
    fonts: dict[str, bytes],
) -> tuple[int, int]:
    """Draw the canonical 180x84 cassette with social-banner label typography."""
    w, h = draw_cassette(canvas, origin_x, origin_y, scale, rects, fonts, draw_label=False)

    draw_tracked_text(
        canvas,
        (origin_x + 45 * scale, origin_y + 15.8 * scale),
        "BOARDTAPE",
        fonts["display_800"],
        size=5.6 * scale,
        tracking=0.35 * scale,
        fill=INK,
        anchor_y="middle",
        align="left",
        supersample=4,
    )
    draw_tracked_text(
        canvas,
        (origin_x + 45 * scale, origin_y + 27.5 * scale),
        "SIDE A · C-90 · LIVE SET",
        fonts["mono_700"],
        size=2.7 * scale,
        tracking=0.22 * scale,
        fill=ELEVATED,
        anchor_y="middle",
        align="left",
        supersample=4,
    )
    return (w, h)


def draw_social_vu(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    levels: list[int],
    rows: int,
    seg_w: int,
    seg_h: int,
    gap_x: int,
    gap_y: int,
    pad_top: int,
    label: str,
    label_y: float,
    label_size: float,
    fonts: dict[str, bytes],
) -> None:
    """Draw a stepped hardware VU meter bay matching the social banners."""
    x0, y0, x1, y1 = box
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([x0, y0, x1, y1], fill=rgba(INK), outline=rgba(BAY_BORDER), width=2)

    cols = len(levels)
    grid_w = cols * seg_w + (cols - 1) * gap_x
    gx = x0 + (x1 - x0 + 1 - grid_w) // 2
    gy = y0 + pad_top

    for c, lvl in enumerate(levels):
        cx = gx + c * (seg_w + gap_x)
        for r in range(rows):
            from_bottom = rows - 1 - r
            ry = gy + r * (seg_h + gap_y)
            if from_bottom < lvl:
                if from_bottom >= rows - 1:
                    color = WAVE_PALETTE["3"]
                elif from_bottom >= rows - 3:
                    color = AMBER
                else:
                    color = LED_GREEN_VU
            else:
                color = LED_UNLIT_SOCIAL
            draw.rectangle([cx, ry, cx + seg_w - 1, ry + seg_h - 1], fill=rgba(color))

    draw_tracked_text(
        canvas,
        ((x0 + x1) / 2.0, label_y),
        label,
        fonts["mono_400"],
        size=label_size,
        tracking=1.1,
        fill="#8D9484",
        anchor_y="middle",
        align="center",
        supersample=2,
    )


def draw_social_tape_strip(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    cells: list[tuple[str, str, bool]],
    div_xs: list[int],
    fonts: dict[str, bytes],
    num_size: float = 9.0,
    label_size: float = 12.5,
) -> None:
    """Draw the writable console label tape strip on the left flank."""
    x0, y0, x1, y1 = box
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([x0, y0, x1, y1], fill=rgba(ELEVATED), outline=rgba(INK), width=2)

    edges = [x0] + div_xs + [x1]
    for i, (num, label, is_accent) in enumerate(cells):
        cx0 = edges[i]
        cx1 = edges[i + 1]
        if is_accent:
            draw.rectangle([cx0 + 2, y0 + 2, cx1 - 2, y1 - 2], fill=rgba("#D5D9C8"))
        if i > 0:
            dx = div_xs[i - 1]
            draw.line([(dx, y0 + 2), (dx, y1 - 2)], fill=rgba(INK), width=2)
        pad_x = 12 if len(cells) == 2 else 9
        draw_tracked_text(
            canvas,
            (cx0 + pad_x, y0 + 7),
            num,
            fonts["mono_400"],
            size=num_size,
            tracking=0.4,
            fill=MUTED_LIGHT,
            anchor_y="top",
            align="left",
            supersample=2,
        )
        draw_tracked_text(
            canvas,
            (cx0 + pad_x, y0 + (y1 - y0) * 0.50),
            label,
            fonts["mono_700"],
            size=label_size,
            tracking=0.4,
            fill=COBALT if is_accent else INK,
            anchor_y="top",
            align="left",
            supersample=2,
        )


def draw_timecodes(
    canvas: Image.Image,
    ticks: list[tuple[int, str, bool]],
    y: int,
    fonts: dict[str, bytes],
    tick_h: int = 8,
    active_tick_h: int = 11,
) -> None:
    """Draw the horizontal timecode tick strip above the cassette."""
    draw = ImageDraw.Draw(canvas)
    for tx, label, active in ticks:
        th = active_tick_h if active else tick_h
        top = round(y - th / 2)
        draw.rectangle(
            [tx, top, tx + 3, top + th - 1],
            fill=rgba(WAVE_PALETTE["3"] if active else "#394132"),
        )
        draw_tracked_text(
            canvas,
            (tx + 12, y),
            label,
            fonts["mono_700"] if active else fonts["mono_400"],
            size=12.0,
            tracking=1.1,
            fill=WAVE_PALETTE["4"] if active else MUTED_INK,
            anchor_y="middle",
            align="left",
            supersample=2,
        )


def draw_feature_strip(
    canvas: Image.Image,
    items: list[str],
    center_x: float,
    center_y: float,
    fonts: dict[str, bytes],
    size: float = 12.5,
    tracking: float = 1.6,
    sq: int = 6,
    gap: float = 14.0,
    fill: str = SUB_INK_DARK,
    align: str = "center",
    square_color: str = WAVE_PALETTE["3"],
    leading_square: bool = False,
) -> None:
    """Draw an inline feature list separated or prefixed by crisp cobalt squares."""
    draw = ImageDraw.Draw(canvas)
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    f = make_font(fonts["mono_400"], max(1, round(size * 2)))
    widths = [measure_tracked_text(probe, item, f, tracking * 2) / 2.0 for item in items]
    if leading_square:
        total_w = sum(sq + gap * 0.65 + w for w in widths) + (len(items) - 1) * (gap * 1.6)
    else:
        total_w = sum(widths) + (len(items) - 1) * (gap + sq + gap)

    if align == "left":
        cx = center_x
    else:
        cx = center_x - total_w / 2.0

    for idx, (item, tw) in enumerate(zip(items, widths)):
        if leading_square:
            sy0 = round(center_y - sq / 2.0)
            draw.rectangle([round(cx), sy0, round(cx) + sq - 1, sy0 + sq - 1], fill=rgba(square_color))
            cx += sq + gap * 0.65
        elif idx > 0:
            sy0 = round(center_y - sq / 2.0)
            draw.rectangle([round(cx), sy0, round(cx) + sq - 1, sy0 + sq - 1], fill=rgba(square_color))
            cx += sq + gap
        draw_tracked_text(
            canvas,
            (cx, center_y),
            item,
            fonts["mono_400"],
            size=size,
            tracking=tracking,
            fill=fill,
            anchor_y="middle",
            align="left",
            supersample=2,
        )
        cx += tw + (gap * 1.6 if leading_square else gap)


def fit_headline(
    text: str,
    font_bytes: bytes,
    start_size: int,
    tracking: float,
    max_width: float,
    min_size: int = 28,
) -> tuple[int, float]:
    """Return largest integer font size <= start_size keeping text within max_width."""
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    size = start_size
    while size >= min_size:
        f = make_font(font_bytes, size * 2)
        w = measure_tracked_text(probe, text, f, tracking * 2) / 2.0
        if w <= max_width:
            return (size, w)
        size -= 2
    f = make_font(font_bytes, min_size * 2)
    return (min_size, measure_tracked_text(probe, text, f, tracking * 2) / 2.0)


def generate_og_card(fonts: dict[str, bytes]) -> Path:
    """Draw public/assets/img/og-card.png (1200x630)."""
    w, h = 1200, 630
    img = Image.new("RGB", (w, h), rgb(PUTTY))
    draw = ImageDraw.Draw(img)

    # Top LCD bar and 2px structural rule
    draw.rectangle([0, 0, w - 1, 63], fill=rgb(LCD_PANEL))
    draw.rectangle([0, 64, w - 1, 65], fill=rgb(INK))

    # Upright 2px divider rule
    draw.rectangle([780, 66, 781, 557], fill=rgb(INK))

    # Right-panel 3x3 dot grid
    dot_fill = rgb(PUTTY_DOT)
    for dy in range(88, 521, 24):
        for dx in range(804, 1165, 24):
            draw.rectangle([dx, dy, dx + 2, dy + 2], fill=dot_fill)

    # Canonical 16x20 B mark at 18x scale
    draw_mark_pil(draw, 846, 131, 18, rgb(INK))

    # Bottom rule, dark hardware bar, cobalt square
    draw.rectangle([0, 558, w - 1, 559], fill=rgb(INK))
    draw.rectangle([0, 560, w - 1, h - 1], fill=rgb(BG_DARK))
    draw.rectangle([56, 586, 68, 598], fill=rgb(COBALT))

    # Left Broadcast Cobalt accent stripe (sits flush over top and bottom rules)
    draw.rectangle([0, 64, 12, 558], fill=rgb(COBALT))

    # Header text (exact Pillow direct match to original)
    f_hdr_l = make_font(fonts["mono_700"], 20)
    f_hdr_r = make_font(fonts["mono_400"], 18)
    draw.text((56, 20), "BOARDTAPE.ORG", font=f_hdr_l, fill=rgb(INK))
    draw.text((810, 22), "COMPLETELY FREE // OPEN SOURCE", font=f_hdr_r, fill=rgb(MUTED_LIGHT))

    # Two-line headline (stays well clear of upright rule at x=780)
    f_head = make_font(fonts["display_vf"], 72, wght=700)
    draw.text((56, 132), "Bring the", font=f_head, fill=rgb(INK))
    draw.text((56, 210), "show home.", font=f_head, fill=rgb(INK))

    # Two-line subtitle
    f_sub = make_font(fonts["display_vf"], 30, wght=400)
    draw.text((56, 326), "Open-source, self-hosted archiver for DJ sets,", font=f_sub, fill=rgb(MUTED_LIGHT))
    draw.text((56, 368), "concerts, festival streams, and radio sessions.", font=f_sub, fill=rgb(MUTED_LIGHT))

    # Footer text (exact Pillow direct match to original)
    f_foot = make_font(fonts["mono_400"], 18)
    draw.text(
        (82, 581),
        "CHAPTERS  ·  CUE SHEETS  ·  BOARDTAPE-SDK  ·  HOMELAB DOCKER",
        font=f_foot,
        fill=rgb(SILKSCREEN),
    )

    out_path = OUT_DIR / "og-card.png"
    img.save(out_path, format="PNG", optimize=True)
    return out_path


def generate_bluesky_banner(
    cassette_rects: list[tuple[float, float, float, float, str]],
    fonts: dict[str, bytes],
) -> Path:
    """Draw public/assets/img/bluesky-banner.png (1500x500)."""
    w, h = 1500, 500
    canvas = Image.new("RGBA", (w, h), rgba(BG_DARK))
    draw = ImageDraw.Draw(canvas)

    draw_social_dot_grid(draw, w, 0, h, pitch=24, phase_y=0, color=DOT_SOCIAL)
    draw_social_guides(draw, (250, 500, 750, 1000, 1250), 0, h, color=GUIDE_SOCIAL)
    draw_dithered_waveform(canvas, "bluesky")
    draw_timecodes(
        canvas,
        [
            (160, "00:00", False),
            (442, "00:30", False),
            (723, "01:00", True),
            (1005, "01:30", False),
            (1286, "02:00", False),
        ],
        y=54,
        fonts=fonts,
    )
    draw_social_cassette(canvas, 480, 94, 3, cassette_rects, fonts)
    draw_social_tape_strip(
        canvas,
        (224, 230, 380, 269),
        [("01", "DJ SET", False), ("02", "FOH L/R", True)],
        div_xs=[301],
        fonts=fonts,
    )
    draw_social_vu(
        canvas,
        (1084, 148, 1214, 269),
        levels=[5, 7, 8, 6, 4],
        rows=8,
        seg_w=15,
        seg_h=6,
        gap_x=6,
        gap_y=4,
        pad_top=14,
        label="FOH VU",
        label_y=252,
        label_size=10.5,
        fonts=fonts,
    )

    h_size, _ = fit_headline(TAGLINE, fonts["display_800"], start_size=44, tracking=-1.1, max_width=1100)
    draw_tracked_text(
        canvas,
        (w / 2.0, 400.0),
        TAGLINE,
        fonts["display_800"],
        size=h_size,
        tracking=-1.1,
        fill=ELEVATED,
        anchor_y="middle",
        align="center",
        supersample=2,
    )
    draw_feature_strip(
        canvas,
        ["DJ SETS", "CONCERTS", "RADIO", "CHAPTERS + .CUE"],
        center_x=w / 2.0,
        center_y=443.0,
        fonts=fonts,
        size=12.5,
        tracking=1.5,
        sq=6,
        gap=14.0,
    )

    out_path = OUT_DIR / "bluesky-banner.png"
    canvas.convert("RGB").save(out_path, format="PNG", optimize=True)
    return out_path


def generate_reddit_desktop_banner(
    cassette_rects: list[tuple[float, float, float, float, str]],
    fonts: dict[str, bytes],
) -> Path:
    """Draw public/assets/img/reddit-banner-desktop.png (2144x256)."""
    w, h = 2144, 256
    canvas = Image.new("RGBA", (w, h), rgba(BG_DARK))
    draw = ImageDraw.Draw(canvas)

    draw_social_dot_grid(draw, w, 0, h, pitch=24, phase_y=0, color=DOT_SOCIAL)
    draw_social_guides(draw, (268, 536, 804, 1072, 1340, 1608, 1876), 0, h, color=GUIDE_SOCIAL)
    draw_dithered_waveform(canvas, "reddit_desktop")
    draw_social_cassette(canvas, 568, 44, 2, cassette_rects, fonts)
    draw_social_tape_strip(
        canvas,
        (266, 184, 466, 219),
        [("01", "KICK", False), ("02", "BASS", False), ("03", "CUE", False), ("04", "FOH", True)],
        div_xs=[320, 373, 419],
        fonts=fonts,
        num_size=8.0,
        label_size=11.0,
    )
    draw_social_vu(
        canvas,
        (1624, 52, 1781, 194),
        levels=[7, 9, 10, 8, 9, 6],
        rows=10,
        seg_w=16,
        seg_h=6,
        gap_x=6,
        gap_y=4,
        pad_top=14,
        label="L / R · FOH VU",
        label_y=177,
        label_size=10.5,
        fonts=fonts,
    )

    # Top-right REC badge
    draw.rectangle([1844, 28, 1991, 56], fill=rgba(INK), outline=rgba(BAY_BORDER), width=1)
    draw.rectangle([1858, 39, 1865, 46], fill=rgba(AMBER))
    draw_tracked_text(
        canvas,
        (1876, 42.5),
        "REC 01:04:18",
        fonts["mono_700"],
        size=12.0,
        tracking=0.9,
        fill=ELEVATED,
        anchor_y="middle",
        align="left",
        supersample=2,
    )

    # Center text block: stays clear of the right-side waveform flare (~x=1582) and VU box (x=1624)
    tx = 966
    draw.rectangle([tx, 64, tx + 7, 71], fill=rgba(LED_GREEN_VU))
    draw_tracked_text(
        canvas,
        (tx + 18, 67.5),
        "FOH DIRECT // C-90 · OPEN SOURCE",
        fonts["mono_400"],
        size=12.5,
        tracking=1.1,
        fill="#939A89",
        anchor_y="middle",
        align="left",
        supersample=2,
    )

    h_size, _ = fit_headline(TAGLINE, fonts["display_800"], start_size=56, tracking=-1.6, max_width=520)
    draw_tracked_text(
        canvas,
        (tx, 121.0),
        TAGLINE,
        fonts["display_800"],
        size=h_size,
        tracking=-1.6,
        fill=ELEVATED,
        anchor_y="middle",
        align="left",
        supersample=2,
    )

    draw_feature_strip(
        canvas,
        ["DJ SETS", "CONCERTS", "RADIO", "CHAPTERS + .CUE"],
        center_x=tx,
        center_y=169.5,
        fonts=fonts,
        size=12.5,
        tracking=1.4,
        sq=6,
        gap=12.0,
        fill=META_INK,
        align="left",
    )

    out_path = OUT_DIR / "reddit-banner-desktop.png"
    canvas.convert("RGB").save(out_path, format="PNG", optimize=True)
    return out_path


def generate_reddit_mobile_banner(
    cassette_rects: list[tuple[float, float, float, float, str]],
    fonts: dict[str, bytes],
) -> Path:
    """Draw public/assets/img/reddit-banner-mobile.png (1600x480)."""
    w, h = 1600, 480
    canvas = Image.new("RGBA", (w, h), rgba(BG_DARK))
    draw = ImageDraw.Draw(canvas)

    draw_social_dot_grid(draw, w, 0, h, pitch=24, phase_y=0, color=DOT_SOCIAL)
    draw_dithered_waveform(canvas, "reddit_mobile")
    draw_timecodes(
        canvas,
        [
            (160, "00:00", False),
            (467, "00:30", False),
            (773, "01:00", True),
            (1080, "01:30", False),
            (1386, "02:00", False),
        ],
        y=78,
        fonts=fonts,
    )
    draw_social_cassette(canvas, 530, 104, 3, cassette_rects, fonts)
    draw_social_tape_strip(
        canvas,
        (236, 266, 392, 305),
        [("01", "DJ SET", False), ("02", "FOH L/R", True)],
        div_xs=[313],
        fonts=fonts,
    )
    draw_social_vu(
        canvas,
        (1144, 150, 1279, 283),
        levels=[6, 8, 9, 7, 5],
        rows=9,
        seg_w=16,
        seg_h=6,
        gap_x=6,
        gap_y=4,
        pad_top=14,
        label="FOH VU",
        label_y=266,
        label_size=10.5,
        fonts=fonts,
    )

    h_size, _ = fit_headline(TAGLINE, fonts["display_800"], start_size=42, tracking=-1.0, max_width=1100)
    draw_tracked_text(
        canvas,
        (w / 2.0, 402.0),
        TAGLINE,
        fonts["display_800"],
        size=h_size,
        tracking=-1.0,
        fill=ELEVATED,
        anchor_y="middle",
        align="center",
        supersample=2,
    )
    draw_feature_strip(
        canvas,
        ["DJ SETS", "CONCERTS", "RADIO", "CHAPTERS + .CUE"],
        center_x=w / 2.0,
        center_y=443.0,
        fonts=fonts,
        size=12.5,
        tracking=1.5,
        sq=6,
        gap=14.0,
    )

    out_path = OUT_DIR / "reddit-banner-mobile.png"
    canvas.convert("RGB").save(out_path, format="PNG", optimize=True)
    return out_path


def generate_og_card_tape(
    cassette_rects: list[tuple[float, float, float, float, str]],
    fonts: dict[str, bytes],
) -> Path:
    """Draw public/assets/img/og-card-tape.png (1200x630)."""
    w, h = 1200, 630
    canvas = Image.new("RGBA", (w, h), rgba(BG_DARK))
    draw = ImageDraw.Draw(canvas)

    # Top and bottom bars
    draw.rectangle([0, 0, w - 1, 54], fill=rgba(BG_DEEP))
    draw.line([(0, 55), (w - 1, 55)], fill=rgba(BAR_RULE), width=1)
    draw.line([(0, 568), (w - 1, 568)], fill=rgba(BAR_RULE), width=1)
    draw.rectangle([0, 569, w - 1, h - 1], fill=rgba(BG_DEEP))

    # Dot grid inside main bay (starts below header bar)
    draw_social_dot_grid(draw, w, 57, 568, pitch=24, phase_y=57, color=DOT_SOCIAL)

    # Header left: white mark + BOARDTAPE.ORG
    draw_mark_pil(draw, 44, 18, 1, rgba(ELEVATED))
    draw_tracked_text(
        canvas,
        (72, 27.5),
        "BOARDTAPE.ORG",
        fonts["mono_700"],
        size=14.0,
        tracking=1.2,
        fill=ELEVATED,
        anchor_y="middle",
        align="left",
        supersample=2,
    )

    # Header right: green LED + SELF-HOSTED · AGPL-3.0-OR-LATER
    draw.rectangle([856, 24, 863, 31], fill=rgba(LED_GREEN_VU))
    draw_tracked_text(
        canvas,
        (874, 27.5),
        "SELF-HOSTED · AGPL-3.0-OR-LATER",
        fonts["mono_400"],
        size=12.0,
        tracking=1.1,
        fill="#8D9484",
        anchor_y="middle",
        align="left",
        supersample=2,
    )

    # Waveform, cassette, tape strip, VU meter
    draw_dithered_waveform(canvas, "og_tape")
    draw_social_cassette(canvas, 330, 76, 3, cassette_rects, fonts)
    draw_social_tape_strip(
        canvas,
        (72, 232, 224, 269),
        [("01", "DJ SET", False), ("02", "FOH L/R", True)],
        div_xs=[144],
        fonts=fonts,
    )
    draw_social_vu(
        canvas,
        (944, 124, 1072, 243),
        levels=[5, 7, 8, 6, 4],
        rows=8,
        seg_w=15,
        seg_h=6,
        gap_x=6,
        gap_y=4,
        pad_top=13,
        label="FOH VU",
        label_y=227,
        label_size=10.0,
        fonts=fonts,
    )

    # Headline
    h_size, _ = fit_headline(TAGLINE, fonts["display_800"], start_size=64, tracking=-1.8, max_width=900)
    draw_tracked_text(
        canvas,
        (w / 2.0, 401.0),
        TAGLINE,
        fonts["display_800"],
        size=h_size,
        tracking=-1.8,
        fill=ELEVATED,
        anchor_y="middle",
        align="center",
        supersample=2,
    )

    # Two unchanged subtitle lines
    draw_tracked_text(
        canvas,
        (w / 2.0, 464.5),
        "Open-source, self-hosted archiver for DJ sets,",
        fonts["display_vf"],
        size=21.5,
        tracking=0.0,
        fill=META_INK,
        anchor_y="middle",
        align="center",
        supersample=2,
        wght=400,
    )
    draw_tracked_text(
        canvas,
        (w / 2.0, 496.5),
        "concerts, festival streams, and radio sessions.",
        fonts["display_vf"],
        size=21.5,
        tracking=0.0,
        fill=META_INK,
        anchor_y="middle",
        align="center",
        supersample=2,
        wght=400,
    )

    # Bottom footer strip
    draw_feature_strip(
        canvas,
        ["CHAPTERS", "CUE SHEETS", "TAGS & ARTWORK", "HOMELAB DOCKER"],
        center_x=w / 2.0,
        center_y=599.0,
        fonts=fonts,
        size=12.0,
        tracking=1.4,
        sq=6,
        gap=13.0,
        leading_square=True,
    )

    out_path = OUT_DIR / "og-card-tape.png"
    canvas.convert("RGB").save(out_path, format="PNG", optimize=True)
    return out_path


def generate_readme_hero(
    cassette_rects: list[tuple[float, float, float, float, str]],
    fonts: dict[str, bytes],
) -> Path:
    """Draw public/assets/img/readme-hero.png (1600x1040)."""
    w, h = 1600, 1040
    canvas = Image.new("RGBA", (w, h), rgba(BG_DARK))
    draw = ImageDraw.Draw(canvas)

    # Top divider rule (header sits at y=0..78)
    draw.line([(0, 79), (w - 1, 79)], fill=rgba(BAR_RULE), width=1)

    # Dot grid inside main canvas below top rule
    draw_social_dot_grid(draw, w, 81, h, pitch=24, phase_y=81, color=DOT_SOCIAL)

    # Centered header lockup: mark (2x = 32x40? Measured bbox 718..759 = 42w -> mark ~1.5x or 2x) + Boardtape
    draw_mark_pil(draw, 718, 25, 1, rgba(ELEVATED))
    # Wait: match exact 24x30 mark bounding box centered with Boardtape
    draw.rectangle([718, 25, 748, 55], fill=rgba(BG_DARK))
    for rx, ry, rw, rh in (
        (0, 0, 12, 1), (0, 1, 14, 1), (0, 2, 15, 2), (0, 4, 5, 2), (11, 4, 5, 2),
        (0, 7, 5, 1), (10, 7, 5, 1), (0, 8, 14, 1), (0, 9, 2, 1), (12, 9, 2, 1),
        (0, 10, 14, 1), (0, 11, 15, 1), (0, 12, 5, 1), (11, 12, 5, 1),
        (0, 14, 5, 2), (11, 14, 5, 2), (0, 16, 16, 1), (0, 17, 15, 1),
        (0, 18, 3, 1), (6, 18, 2, 1), (11, 18, 3, 1), (0, 19, 13, 1),
    ):
        x0 = 718 + round(rx * 1.5)
        y0 = 25 + round(ry * 1.5)
        x1 = 718 + round((rx + rw) * 1.5) - 1
        y1 = 25 + round((ry + rh) * 1.5) - 1
        draw.rectangle([x0, y0, x1, y1], fill=rgba(ELEVATED))

    draw_tracked_text(
        canvas,
        (756, 40.0),
        "Boardtape",
        fonts["display_800"],
        size=25.0,
        tracking=-0.4,
        fill=ELEVATED,
        anchor_y="middle",
        align="left",
        supersample=2,
    )

    draw_dithered_waveform(canvas, "readme_hero")
    draw_timecodes(
        canvas,
        [
            (80, "00:00", False),
            (427, "00:30", False),
            (773, "01:00", True),
            (1120, "01:30", False),
            (1466, "02:00", False),
        ],
        y=106,
        fonts=fonts,
    )
    draw_social_cassette(canvas, 350, 120, 5, cassette_rects, fonts)

    # One centered headline + two subtitle lines, vertically balanced between
    # cassette bottom (y=520) and footer strip top (y=955).
    h_size, _ = fit_headline(TAGLINE, fonts["display_800"], start_size=98, tracking=-2.6, max_width=1160)
    # Approximate block: headline (~78px vis height) + 52px gap + 2 subtitle lines (~60px) = 190px
    # Center of y=520..955 is y=737.5 -> headline center ~682, sub L1 ~776, sub L2 ~813
    draw_tracked_text(
        canvas,
        (w / 2.0, 682.0),
        TAGLINE,
        fonts["display_800"],
        size=h_size,
        tracking=-2.6,
        fill=ELEVATED,
        anchor_y="middle",
        align="center",
        supersample=2,
    )
    draw_tracked_text(
        canvas,
        (w / 2.0, 776.0),
        "Boardtape is the open-source, self-hosted archiver",
        fonts["display_vf"],
        size=27.0,
        tracking=0.0,
        fill=META_INK,
        anchor_y="middle",
        align="center",
        supersample=2,
        wght=400,
    )
    draw_tracked_text(
        canvas,
        (w / 2.0, 814.0),
        "for DJ sets, concerts, festival streams, and radio sessions.",
        fonts["display_vf"],
        size=27.0,
        tracking=0.0,
        fill=META_INK,
        anchor_y="middle",
        align="center",
        supersample=2,
        wght=400,
    )

    draw_feature_strip(
        canvas,
        ["CHAPTERS", "CUE SHEETS", "TAGS & ARTWORK", "SELF-HOSTED", "AGPL-3.0+"],
        center_x=w / 2.0,
        center_y=959.5,
        fonts=fonts,
        size=12.0,
        tracking=1.4,
        sq=6,
        gap=13.0,
        leading_square=True,
    )

    out_path = OUT_DIR / "readme-hero.png"
    canvas.convert("RGB").save(out_path, format="PNG", optimize=True)
    return out_path


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fonts = load_font_bytes()
    cassette_rects = parse_cassette_rects()

    outputs = [
        generate_og_card(fonts),
        generate_bluesky_banner(cassette_rects, fonts),
        generate_reddit_desktop_banner(cassette_rects, fonts),
        generate_reddit_mobile_banner(cassette_rects, fonts),
        generate_og_card_tape(cassette_rects, fonts),
        generate_readme_hero(cassette_rects, fonts),
    ]
    for p in outputs:
        with Image.open(p) as im:
            print(f"{p.relative_to(ROOT)}: {im.mode} {im.size} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
