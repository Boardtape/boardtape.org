#!/usr/bin/env python3
"""Generate Boardtape brand kit SVGs, PNGs, Home Assistant pack, and ZIP bundle."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_PATH = ROOT / "public" / "assets" / "fonts" / "OverusedGroteskRoman-VF.woff2"
OUT_DIR = ROOT / "public" / "assets" / "brand"
HA_DIR = OUT_DIR / "home-assistant"

# Exact 16x20 pixel mark rectangles from public/assets/img/logo-square.svg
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

COLORS = {
    "cobalt": "#154FC3",
    "ink": "#12150B",
    "white": "#FFFFFF",
    "dark": "#0C0E08",
    "putty": "#DFE1D4",
    "elevated": "#ECEEE4",
}


def hex_to_rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mark_svg_rects(indent: str = "  ") -> str:
    return "\n".join(
        f'{indent}<rect x="{x}" y="{y}" width="{w}" height="{h}"/>'
        for x, y, w, h in MARK_RECTS
    )


def write_out_text(filename: str, content: str) -> Path:
    """Write UTF-8 text to a basename-only file inside OUT_DIR."""
    safe_name = Path(filename).name
    if safe_name != filename or filename in ("", ".", ".."):
        raise ValueError(f"Invalid output filename: {filename!r}")
    out_root = OUT_DIR.resolve()
    target = (out_root / safe_name).resolve()
    if not target.is_relative_to(out_root):
        raise ValueError(f"Output path escapes OUT_DIR: {target}")
    target.write_text(content, encoding="utf-8")
    return target


def write_mark_svg(filename: str, color: str) -> Path:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 20" '
        'width="512" height="640" shape-rendering="crispEdges">\n'
        f'  <g fill="{color}">\n'
        f'{mark_svg_rects("    ")}\n'
        "  </g>\n"
        "</svg>\n"
    )
    return write_out_text(filename, svg)


def draw_mark_pil(
    draw: ImageDraw.ImageDraw,
    origin_x: float,
    origin_y: float,
    pixel_w: float,
    pixel_h: float,
    fill: tuple[int, ...],
) -> None:
    for x, y, w, h in MARK_RECTS:
        x0 = round(origin_x + x * pixel_w)
        y0 = round(origin_y + y * pixel_h)
        x1 = round(origin_x + (x + w) * pixel_w) - 1
        y1 = round(origin_y + (y + h) * pixel_h) - 1
        draw.rectangle([x0, y0, x1, y1], fill=fill)


def write_mark_png(path: Path, color: str, width: int = 512, height: int = 640) -> None:
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw_mark_pil(draw, 0, 0, width / 16, height / 20, hex_to_rgba(color))
    img.save(path, format="PNG", optimize=True)


def write_tile_svg(filename: str, bg_color: str, mark_color: str) -> Path:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" '
        'width="1024" height="1024" shape-rendering="crispEdges">\n'
        f'  <rect fill="{bg_color}" width="32" height="32"/>\n'
        f'  <g fill="{mark_color}" transform="translate(8 6)">\n'
        f'{mark_svg_rects("    ")}\n'
        "  </g>\n"
        "</svg>\n"
    )
    return write_out_text(filename, svg)


def write_tile_png(
    path: Path,
    bg_color: str,
    mark_color: str,
    size: int = 1024,
    mode: str = "RGB",
) -> None:
    if mode == "RGBA":
        img = Image.new("RGBA", (size, size), hex_to_rgba(bg_color))
        fill: tuple[int, ...] = hex_to_rgba(mark_color)
    else:
        img = Image.new("RGB", (size, size), hex_to_rgb(bg_color))
        fill = hex_to_rgb(mark_color)
    draw = ImageDraw.Draw(img)
    unit = size / 32
    draw_mark_pil(draw, 8 * unit, 6 * unit, unit, unit, fill)
    img.save(path, format="PNG", optimize=True)


def load_bold_font() -> tuple[TTFont, bytes]:
    vf = TTFont(FONT_PATH)
    inst = instantiateVariableFont(vf, {"wght": 800})
    inst.flavor = None
    buf = io.BytesIO()
    inst.save(buf)
    return inst, buf.getvalue()


def build_wordmark_svg_path(
    font: TTFont,
    text: str,
    start_x: float,
    baseline_y: float,
    font_size: float,
    tracking_em: float = 0.08,
) -> tuple[str, float]:
    """Outline uppercase text into an SVG path string with positive-Y coordinates."""
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    upem = font["head"].unitsPerEm
    scale = font_size / upem
    tracking_units = tracking_em * upem

    pen = SVGPathPen(gs)
    cursor_x = start_x
    max_x = start_x

    for idx, ch in enumerate(text):
        gname = cmap[ord(ch)]
        glyph = gs[gname]
        tpen = TransformPen(pen, (scale, 0, 0, -scale, cursor_x, baseline_y))
        glyph.draw(tpen)

        bp = BoundsPen(gs)
        glyph.draw(bp)
        if bp.bounds is not None:
            max_x = max(max_x, cursor_x + bp.bounds[2] * scale)

        cursor_x += (glyph.width + (tracking_units if idx < len(text) - 1 else 0)) * scale

    return pen.getCommands(), max_x


def build_lockup_geometry(font: TTFont) -> dict[str, float | str]:
    """Compute canonical SVG geometry for the horizontal [B] BOARDTAPE lockup."""
    # 1 mark pixel = 4 SVG units => mark is 64 x 80
    mark_scale = 4.0
    mark_w = 16.0 * mark_scale  # 64
    mark_h = 20.0 * mark_scale  # 80

    cap_height_units = font["OS/2"].sCapHeight  # 1300
    upem = font["head"].unitsPerEm  # 2000
    target_cap_h = 48.0  # 60% of 80 mark height
    font_size = target_cap_h * (upem / cap_height_units)
    baseline_y = (mark_h - target_cap_h) / 2.0 + target_cap_h  # 64.0
    gap = 28.0  # ~0.44x mark width
    text_start_x = mark_w + gap

    path_d, word_max_x = build_wordmark_svg_path(
        font=font,
        text="BOARDTAPE",
        start_x=text_start_x,
        baseline_y=baseline_y,
        font_size=font_size,
        tracking_em=0.08,
    )

    total_w = round(word_max_x + 2.0, 2)
    return {
        "mark_scale": mark_scale,
        "mark_w": mark_w,
        "mark_h": mark_h,
        "font_size": font_size,
        "baseline_y": baseline_y,
        "text_start_x": text_start_x,
        "path_d": path_d,
        "total_w": total_w,
        "total_h": mark_h,
    }


def write_lockup_svg(
    filename: str,
    geom: dict[str, float | str],
    mark_color: str,
    text_color: str,
) -> Path:
    total_w = geom["total_w"]
    total_h = geom["total_h"]
    mark_scale = geom["mark_scale"]
    path_d = geom["path_d"]

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" '
        f'width="{round(float(total_w) * 4)}" height="{round(float(total_h) * 4)}">\n'
        f'  <g fill="{mark_color}" transform="scale({mark_scale})" shape-rendering="crispEdges">\n'
        f'{mark_svg_rects("    ")}\n'
        "  </g>\n"
        f'  <path fill="{text_color}" d="{path_d}"/>\n'
        "</svg>\n"
    )
    return write_out_text(filename, svg)


def write_lockup_png(
    path: Path,
    font: TTFont,
    ttf_bytes: bytes,
    geom: dict[str, float | str],
    mark_color: str,
    text_color: str,
    target_height: int,
) -> None:
    """Render crisp mark + 4x-supersampled letter-spaced wordmark, then trim tightly."""
    svg_h = float(geom["total_h"])
    svg_w = float(geom["total_w"])
    scale = target_height / svg_h

    supersample = 4
    ss_w = round((svg_w + 16) * scale * supersample)
    ss_h = round(svg_h * scale * supersample)

    text_layer = Image.new("RGBA", (ss_w, ss_h), (0, 0, 0, 0))
    text_draw = ImageDraw.Draw(text_layer)

    ss_font_size = round(float(geom["font_size"]) * scale * supersample)
    pil_font = ImageFont.truetype(io.BytesIO(ttf_bytes), size=ss_font_size)

    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    upem = font["head"].unitsPerEm
    tracking_px = 0.08 * ss_font_size
    cursor_x = float(geom["text_start_x"]) * scale * supersample
    baseline_y = float(geom["baseline_y"]) * scale * supersample
    text_rgba = hex_to_rgba(text_color)

    for ch in "BOARDTAPE":
        text_draw.text(
            (cursor_x, baseline_y),
            ch,
            font=pil_font,
            fill=text_rgba,
            anchor="ls",
        )
        advance_px = (gs[cmap[ord(ch)]].width / upem) * ss_font_size
        cursor_x += advance_px + tracking_px

    out_w = round(ss_w / supersample)
    out_h = target_height
    wordmark = text_layer.resize((out_w, out_h), resample=Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    canvas.alpha_composite(wordmark)

    mark_draw = ImageDraw.Draw(canvas)
    mark_px_w = (float(geom["mark_w"]) * scale) / 16.0
    mark_px_h = out_h / 20.0
    draw_mark_pil(mark_draw, 0, 0, mark_px_w, mark_px_h, hex_to_rgba(mark_color))

    bbox = canvas.getbbox()
    if bbox is None:
        raise RuntimeError(f"Empty image generated for {path}")
    # Keep exact target_height vertically (the 16x20 mark spans 0..target_height)
    # and trim only horizontal whitespace tightly.
    trimmed = canvas.crop((bbox[0], 0, bbox[2], out_h))
    trimmed.save(path, format="PNG", optimize=True)


def write_readme_txt(filename: str) -> Path:
    content = """BOARDTAPE BRAND & PRESS KIT
https://boardtape.org/brand/
Repository: https://github.com/Boardtape/boardtape

CONTENTS
--------
marks/           Transparent 16x20 pixel B marks (cobalt, ink, white; SVG + PNG)
lockups/         Horizontal [B] BOARDTAPE lockups (cobalt, ink, white; SVG + PNG)
tiles/           Square app tiles (cobalt, dark, putty; SVG + PNG)
home-assistant/  Tightly trimmed PNGs formatted for home-assistant/brands
                 (icon.png 256x256, icon@2x.png 512x512, logo.png, logo@2x.png,
                  dark_logo.png, dark_logo@2x.png)

COLOR PALETTE (BROADCAST LCD PUTTY & COBALT)
--------------------------------------------
Broadcast Cobalt     #154FC3   oklch(0.455 0.195 262)
Dot-Matrix Putty     #DFE1D4   oklch(0.905 0.018 115)
Recessed LCD Panel   #C9CDBC   oklch(0.840 0.024 118)
Bright Index Sheet   #ECEEE4   oklch(0.945 0.012 114)
Matte Rack Bay       #0C0E08   oklch(0.160 0.015 125)
Graphite-Olive Ink   #12150B   oklch(0.190 0.020 125)
Secondary Body Ink   #42473B   oklch(0.390 0.020 125)
Silkscreen on Dark   #E4E6DB   oklch(0.920 0.014 115)
Status OK (Light)    #056426   oklch(0.440 0.125 148)
Status OK (Dark)     #6DCD7E   oklch(0.770 0.145 148)

TYPOGRAPHY (SIL OFL 1.1)
------------------------
Display & UI:  Overused Grotesk (https://github.com/RandomMaerks/Overused-Grotesk)
Monospace:     Commit Mono      (https://github.com/eigilnikolajsen/commit-mono)

BOILERPLATE DESCRIPTION
-----------------------
One-liner:
Boardtape is an open-source, self-hosted live performance archiver for DJ sets,
concerts, festival streams, and radio sessions.

LICENSING & MARK USAGE
----------------------
- Boardtape application source code is licensed under AGPL-3.0-or-later.
- The boardtape.org marketing site is licensed under MIT.
- The Boardtape name and 16x20 segmented pixel logomark remain project identity marks.
  If you fork or redistribute modified versions of Boardtape, use your own project
  name and icon so users are not confused about official releases.
"""
    return write_out_text(filename, content)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    HA_DIR.mkdir(parents=True, exist_ok=True)

    font, ttf_bytes = load_bold_font()
    geom = build_lockup_geometry(font)

    marks: list[Path] = []
    lockups: list[Path] = []
    tiles: list[Path] = []
    ha_files: list[Path] = []

    # 1. Standalone transparent marks
    for variant in ("cobalt", "ink", "white"):
        svg_path = write_mark_svg(f"boardtape-mark-{variant}.svg", COLORS[variant])
        png_path = OUT_DIR / f"boardtape-mark-{variant}.png"
        write_mark_png(png_path, COLORS[variant], width=512, height=640)
        marks.extend([svg_path, png_path])

    # 2. Horizontal outlined lockups
    lockup_specs = [
        ("cobalt", COLORS["cobalt"], COLORS["ink"]),
        ("ink", COLORS["ink"], COLORS["ink"]),
        ("white", COLORS["white"], COLORS["white"]),
    ]
    for variant, mark_col, text_col in lockup_specs:
        svg_path = write_lockup_svg(f"boardtape-lockup-{variant}.svg", geom, mark_col, text_col)
        png_path = OUT_DIR / f"boardtape-lockup-{variant}.png"
        write_lockup_png(png_path, font, ttf_bytes, geom, mark_col, text_col, target_height=256)
        lockups.extend([svg_path, png_path])

    # 3. Square tiles
    tile_specs = [
        ("cobalt", COLORS["cobalt"], COLORS["white"]),
        ("dark", COLORS["dark"], COLORS["elevated"]),
        ("putty", COLORS["putty"], COLORS["ink"]),
    ]
    for variant, bg_col, mark_col in tile_specs:
        svg_path = write_tile_svg(f"boardtape-tile-{variant}.svg", bg_col, mark_col)
        png_path = OUT_DIR / f"boardtape-tile-{variant}.png"
        write_tile_png(png_path, bg_col, mark_col, size=1024, mode="RGB")
        tiles.extend([svg_path, png_path])

    # 4. Home Assistant / Music Assistant pack (tightly trimmed PNGs)
    icon_1x = HA_DIR / "icon.png"
    icon_2x = HA_DIR / "icon@2x.png"
    write_tile_png(icon_1x, COLORS["cobalt"], COLORS["white"], size=256, mode="RGBA")
    write_tile_png(icon_2x, COLORS["cobalt"], COLORS["white"], size=512, mode="RGBA")

    logo_1x = HA_DIR / "logo.png"
    logo_2x = HA_DIR / "logo@2x.png"
    write_lockup_png(logo_1x, font, ttf_bytes, geom, COLORS["cobalt"], COLORS["ink"], target_height=160)
    write_lockup_png(logo_2x, font, ttf_bytes, geom, COLORS["cobalt"], COLORS["ink"], target_height=320)

    dark_logo_1x = HA_DIR / "dark_logo.png"
    dark_logo_2x = HA_DIR / "dark_logo@2x.png"
    write_lockup_png(dark_logo_1x, font, ttf_bytes, geom, COLORS["white"], COLORS["white"], target_height=160)
    write_lockup_png(dark_logo_2x, font, ttf_bytes, geom, COLORS["white"], COLORS["white"], target_height=320)

    ha_files.extend([icon_1x, icon_2x, logo_1x, logo_2x, dark_logo_1x, dark_logo_2x])

    # 5. README.txt and ZIP bundle
    readme_txt = write_readme_txt("README.txt")

    zip_path = OUT_DIR / "boardtape-brand-kit.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(readme_txt, "README.txt")
        for f in marks:
            zf.write(f, f"marks/{f.name}")
        for f in lockups:
            zf.write(f, f"lockups/{f.name}")
        for f in tiles:
            zf.write(f, f"tiles/{f.name}")
        for f in ha_files:
            zf.write(f, f"home-assistant/{f.name}")

    readme_txt.unlink()

    # Validate everything we just wrote
    for svg_file in sorted(OUT_DIR.glob("*.svg")):
        tree = ET.parse(svg_file)
        root = tree.getroot()
        if "lockup" in svg_file.name:
            texts = root.findall(".//{http://www.w3.org/2000/svg}text")
            paths = root.findall(".//{http://www.w3.org/2000/svg}path")
            if len(texts) != 0:
                raise RuntimeError(f"Unexpected <text> in {svg_file}")
            if len(paths) < 1:
                raise RuntimeError(f"Missing <path> in {svg_file}")

    for png_file in sorted(list(OUT_DIR.glob("*.png")) + list(HA_DIR.glob("*.png"))):
        with Image.open(png_file) as im:
            print(f"{png_file.relative_to(OUT_DIR)}: {im.mode} {im.size}")
            if "mark-" in png_file.name or "lockup-" in png_file.name or "logo" in png_file.name:
                if im.mode != "RGBA":
                    raise RuntimeError(f"Expected RGBA for {png_file}")
                alpha_min, alpha_max = im.getchannel("A").getextrema()
                if not (alpha_min == 0 and alpha_max == 255):
                    raise RuntimeError(f"Bad alpha extrema for {png_file}: {(alpha_min, alpha_max)}")
            if png_file.parent == HA_DIR:
                if im.getbbox() != (0, 0, im.width, im.height):
                    raise RuntimeError(f"Not tightly trimmed: {png_file}")

    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"ZIP corrupt at {bad}")
        print(f"ZIP OK ({zip_path.stat().st_size} bytes, {len(zf.namelist())} entries)")


if __name__ == "__main__":
    main()
