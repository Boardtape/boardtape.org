#!/usr/bin/env python3
"""Generate Boardtape changelog HTML and Atom 1.0 feed from Boardtape/boardtape CHANGELOG.md."""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import urllib.request
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import urlparse
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "changelog.json"
OUT_DIR = ROOT / "public" / "changelog"
OUT_HTML = OUT_DIR / "index.html"
OUT_FEED = OUT_DIR / "feed.xml"
SITE_INDEX_HTML = ROOT / "public" / "index.html"

DEFAULT_CHANGELOG_URL = "https://raw.githubusercontent.com/Boardtape/boardtape/main/CHANGELOG.md"
REPO_BLOB_BASE = "https://github.com/Boardtape/boardtape/blob/main/"
REPO_CHANGELOG_BLOB = "https://github.com/Boardtape/boardtape/blob/main/CHANGELOG.md"
RELEASE_TAG_BASE = "https://github.com/Boardtape/boardtape/releases/tag/v"

RELEASE_MARKER_RE = re.compile(
    r"(<!--\s*release:(version|label)\s*-->)(.*?)(<!--\s*/release:\2\s*-->)",
    re.DOTALL,
)
JSONLD_SCRIPT_RE = re.compile(
    r'(<script\s+type="application/ld\+json"\s*>)(.*?)(</script>)',
    re.DOTALL | re.IGNORECASE,
)
JSONLD_VERSION_RE = re.compile(r'("softwareVersion"\s*:\s*")([^"]*)(")')

LINK_DEF_RE = re.compile(r"^\s*\[[^\]]+\]:\s*\S+")
PEP440_RE = re.compile(
    r"^(?:\d+!)?\d+(?:\.\d+)*"
    r"(?P<pre>[._-]?(?:a|alpha|b|beta|c|rc)\d*)?"
    r"(?:[._-]?(?:post|rev|r)\d+|-\d+)?"
    r"(?P<dev>[._-]?dev\d*)?$",
    re.IGNORECASE,
)
INLINE_TOKEN_RE = re.compile(
    r"`([^`]+)`"
    r"|\[([^\]]+)\]\(([^)]+)\)"
    r"|\*\*([^*]+)\*\*"
    r"|\*([^*\n]+)\*"
)

BRAND_MARK_RECTS = """          <rect x="0" y="0" width="12" height="1" />
          <rect x="0" y="1" width="14" height="1" />
          <rect x="0" y="2" width="15" height="2" />
          <rect x="0" y="4" width="5" height="2" />
          <rect x="11" y="4" width="5" height="2" />
          <rect x="0" y="7" width="5" height="1" />
          <rect x="10" y="7" width="5" height="1" />
          <rect x="0" y="8" width="14" height="1" />
          <rect x="0" y="9" width="2" height="1" />
          <rect x="12" y="9" width="2" height="1" />
          <rect x="0" y="10" width="14" height="1" />
          <rect x="0" y="11" width="15" height="1" />
          <rect x="0" y="12" width="5" height="1" />
          <rect x="11" y="12" width="5" height="1" />
          <rect x="0" y="14" width="5" height="2" />
          <rect x="11" y="14" width="5" height="2" />
          <rect x="0" y="16" width="16" height="1" />
          <rect x="0" y="17" width="15" height="1" />
          <rect x="0" y="18" width="3" height="1" />
          <rect x="6" y="18" width="2" height="1" />
          <rect x="11" y="18" width="3" height="1" />
          <rect x="0" y="19" width="13" height="1" />"""

FOOTER_MARK_RECTS = """            <rect x="0" y="0" width="12" height="1" />
            <rect x="0" y="1" width="14" height="1" />
            <rect x="0" y="2" width="15" height="2" />
            <rect x="0" y="4" width="5" height="2" />
            <rect x="11" y="4" width="5" height="2" />
            <rect x="0" y="7" width="5" height="1" />
            <rect x="10" y="7" width="5" height="1" />
            <rect x="0" y="8" width="14" height="1" />
            <rect x="0" y="9" width="2" height="1" />
            <rect x="12" y="9" width="2" height="1" />
            <rect x="0" y="10" width="14" height="1" />
            <rect x="0" y="11" width="15" height="1" />
            <rect x="0" y="12" width="5" height="1" />
            <rect x="11" y="12" width="5" height="1" />
            <rect x="0" y="14" width="5" height="2" />
            <rect x="11" y="14" width="5" height="2" />
            <rect x="0" y="16" width="16" height="1" />
            <rect x="0" y="17" width="15" height="1" />
            <rect x="0" y="18" width="3" height="1" />
            <rect x="6" y="18" width="2" height="1" />
            <rect x="11" y="18" width="3" height="1" />
            <rect x="0" y="19" width="13" height="1" />"""


def ensure_repo_path(path: Path) -> Path:
    """Resolve a path and confirm it stays strictly inside the repository root."""
    root_resolved = ROOT.resolve()
    resolved = path.resolve()
    if not resolved.is_relative_to(root_resolved):
        raise ValueError(f"Path escapes repository root: {resolved}")
    return resolved


def validate_https_url(url: str | None) -> str | None:
    """Allow only valid https:// URLs; return None for empty or invalid values."""
    if not url:
        return None
    cleaned = url.strip()
    if not cleaned or any(ch.isspace() for ch in cleaned):
        return None
    parsed = urlparse(cleaned)
    if parsed.scheme != "https" or not parsed.netloc:
        return None
    return cleaned


def is_pep440_prerelease(version: str) -> bool:
    """Return True if a PEP 440 version string has a pre-release (a/b/rc) or dev segment."""
    clean = version.strip().lstrip("v").split("+", 1)[0]
    match = PEP440_RE.match(clean)
    if match:
        return bool(match.group("pre") or match.group("dev"))
    return bool(re.search(r"(?:^|[0-9._-])(?:a|alpha|b|beta|rc|dev)\d*", clean, re.IGNORECASE))


def normalize_date(date_str: str | None) -> str:
    """Normalize an ISO YYYY-MM-DD date string; return empty string if missing/invalid."""
    if date_str:
        candidate = date_str.strip()[:10]
        try:
            dt.date.fromisoformat(candidate)
            return candidate
        except ValueError:
            pass
    return ""


def github_heading_anchor(heading_text: str) -> str:
    """Compute a GitHub Markdown heading slug matching github.com anchor links."""
    slug = heading_text.strip().lower()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    return slug.replace(" ", "-")


def resolve_markdown_link(target: str) -> str | None:
    """Resolve an https:// URL or rewrite a safe repo-relative path to Boardtape/boardtape blob/main."""
    cleaned = target.strip()
    if cleaned.startswith("<") and cleaned.endswith(">") and len(cleaned) >= 2:
        cleaned = cleaned[1:-1].strip()
    if not cleaned or any(ch.isspace() for ch in cleaned):
        return None
    if cleaned.startswith("https://"):
        return validate_https_url(cleaned)
    if cleaned.startswith("//") or cleaned.startswith("#"):
        return None
    head = cleaned.split("/", 1)[0]
    if ":" in head:
        return None

    path_part, sep, frag = cleaned.partition("#")
    while path_part.startswith("./"):
        path_part = path_part[2:]
    path_part = path_part.lstrip("/")
    if not path_part:
        return None
    posix = PurePosixPath(path_part)
    if ".." in posix.parts:
        return None
    normalized_path = posix.as_posix()
    if not normalized_path or normalized_path == ".":
        return None
    return f"{REPO_BLOB_BASE}{normalized_path}" + (f"#{frag}" if sep and frag else "")


def rewrite_relative_links_in_markdown(text: str) -> str:
    """Rewrite repo-relative Markdown links to GitHub blob URLs and drop unsafe link targets."""
    def _repl(match: re.Match[str]) -> str:
        label = match.group(1)
        target = match.group(2)
        resolved = resolve_markdown_link(target)
        if not resolved:
            return label
        return f"[{label}]({resolved})"

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _repl, text)


def _format_emphasis_only(text: str) -> str:
    """Escape HTML and format `code`, **bold**, and *italic* without raw HTML."""
    out: list[str] = []
    pos = 0
    for match in re.finditer(r"`([^`]+)`|\*\*([^*]+)\*\*|\*([^*\n]+)\*", text):
        if match.start() > pos:
            out.append(html.escape(text[pos:match.start()], quote=True))
        if match.group(1) is not None:
            out.append(f"<code>{html.escape(match.group(1), quote=True)}</code>")
        elif match.group(2) is not None:
            out.append(f"<strong>{html.escape(match.group(2), quote=True)}</strong>")
        elif match.group(3) is not None:
            out.append(f"<em>{html.escape(match.group(3), quote=True)}</em>")
        pos = match.end()
    if pos < len(text):
        out.append(html.escape(text[pos:], quote=True))
    return "".join(out)


def format_rich_inline(text: str) -> str:
    """Safely render inline Markdown (`code`, **bold**, *italic*, [links](url)) with raw HTML disabled."""
    out: list[str] = []
    pos = 0
    for match in INLINE_TOKEN_RE.finditer(text):
        if match.start() > pos:
            out.append(html.escape(text[pos:match.start()], quote=True))

        if match.group(1) is not None:
            out.append(f"<code>{html.escape(match.group(1), quote=True)}</code>")
        elif match.group(2) is not None and match.group(3) is not None:
            label = match.group(2)
            resolved = resolve_markdown_link(match.group(3))
            label_html = _format_emphasis_only(label)
            if resolved:
                out.append(
                    f'<a class="changelog-inline-link" href="{html.escape(resolved, quote=True)}" '
                    'target="_blank" rel="noopener noreferrer">'
                    f"{label_html}</a>"
                )
            else:
                out.append(label_html)
        elif match.group(4) is not None:
            out.append(f"<strong>{html.escape(match.group(4), quote=True)}</strong>")
        elif match.group(5) is not None:
            out.append(f"<em>{html.escape(match.group(5), quote=True)}</em>")

        pos = match.end()

    if pos < len(text):
        out.append(html.escape(text[pos:], quote=True))
    return "".join(out)


def parse_changelog_markdown(md_text: str) -> list[dict[str, Any]]:
    """Parse Keep a Changelog Markdown into Highlights-only entries for boardtape.org."""
    normalized = md_text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.split("\n")

    heading_re = re.compile(r"^##\s+\[([^\]]+)\](?:\s*-\s*(\d{4}-\d{2}-\d{2}))?\s*$")
    sub_re = re.compile(r"^###\s+(.+?)\s*$")
    bullet_re = re.compile(r"^[-*+]\s+(.+)$")

    sections: list[tuple[str, str | None, str, list[str]]] = []
    current_ver: str | None = None
    current_date: str | None = None
    current_raw_heading = ""
    current_lines: list[str] = []

    for line in lines:
        if LINK_DEF_RE.match(line):
            continue
        m = heading_re.match(line.strip())
        if m:
            if current_ver is not None:
                sections.append((current_ver, current_date, current_raw_heading, current_lines))
            current_ver = m.group(1).strip()
            current_date = m.group(2).strip() if m.group(2) else None
            current_raw_heading = line.strip()[3:].strip()
            current_lines = []
        elif current_ver is not None:
            current_lines.append(line)

    if current_ver is not None:
        sections.append((current_ver, current_date, current_raw_heading, current_lines))

    entries: list[dict[str, Any]] = []
    for ver, date_str, raw_heading, sec_lines in sections:
        intro_paragraphs: list[str] = []
        current_para: list[str] = []
        subsection: str | None = None
        highlights: list[str] = []

        for raw in sec_lines:
            sub_match = sub_re.match(raw.strip())
            if sub_match:
                if current_para and subsection is None:
                    intro_paragraphs.append(rewrite_relative_links_in_markdown(" ".join(current_para)))
                    current_para = []
                subsection = sub_match.group(1).strip()
                continue

            if subsection is None:
                stripped = raw.strip()
                if not stripped:
                    if current_para:
                        intro_paragraphs.append(rewrite_relative_links_in_markdown(" ".join(current_para)))
                        current_para = []
                else:
                    current_para.append(stripped)
            elif subsection.lower() == "highlights":
                if not raw.startswith((" ", "\t")):
                    b_match = bullet_re.match(raw.strip())
                    if b_match:
                        cleaned_bullet = rewrite_relative_links_in_markdown(b_match.group(1).strip())
                        if cleaned_bullet:
                            highlights.append(cleaned_bullet)

        if current_para and subsection is None:
            intro_paragraphs.append(rewrite_relative_links_in_markdown(" ".join(current_para)))

        anchor = github_heading_anchor(raw_heading)
        changelog_url = f"{REPO_CHANGELOG_BLOB}#{anchor}" if anchor else REPO_CHANGELOG_BLOB

        if ver.lower() == "unreleased":
            if not highlights:
                continue
            paragraphs = intro_paragraphs or [
                "Preview of highlights currently landing on main ahead of the next release."
            ]
            entries.append(
                normalize_entry(
                    {
                        "id": "unreleased",
                        "date": "",
                        "kind": "unreleased",
                        "version": "Unreleased",
                        "prerelease": False,
                        "preview": True,
                        "title": "Unreleased Preview",
                        "summary_paragraphs": paragraphs,
                        "summary": " ".join(paragraphs),
                        "highlights": highlights,
                        "changelog_url": changelog_url,
                    }
                )
            )
            continue

        clean_ver = ver.lstrip("v")
        prerelease = is_pep440_prerelease(clean_ver)
        paragraphs = intro_paragraphs or [f"Boardtape {clean_ver} release."]
        entries.append(
            normalize_entry(
                {
                    "id": f"release-{clean_ver}",
                    "date": normalize_date(date_str),
                    "kind": "release",
                    "version": clean_ver,
                    "prerelease": prerelease,
                    "preview": False,
                    "title": f"Boardtape {clean_ver}",
                    "summary_paragraphs": paragraphs,
                    "summary": " ".join(paragraphs),
                    "highlights": highlights,
                    "changelog_url": changelog_url,
                    "release_url": f"{RELEASE_TAG_BASE}{clean_ver}",
                }
            )
        )

    return sort_entries(entries)


def normalize_entry(raw: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize a changelog entry object."""
    entry_id = str(raw.get("id", "")).strip()
    if not entry_id:
        raise ValueError("Changelog entry must have a non-empty 'id'")

    kind = str(raw.get("kind", "release")).strip().lower()
    if kind not in {"release", "unreleased"}:
        kind = "release"

    version = str(raw.get("version") or "").strip()
    prerelease = bool(raw.get("prerelease", is_pep440_prerelease(version) if kind == "release" else False))
    preview = bool(raw.get("preview", kind == "unreleased"))

    raw_paragraphs = raw.get("summary_paragraphs")
    if isinstance(raw_paragraphs, list) and raw_paragraphs:
        paragraphs = [str(p).strip() for p in raw_paragraphs if str(p).strip()]
    else:
        single = str(raw.get("summary") or "").strip()
        paragraphs = [single] if single else []

    highlights = [str(item).strip() for item in (raw.get("highlights") or []) if str(item).strip()]

    entry: dict[str, Any] = {
        "id": entry_id,
        "date": normalize_date(raw.get("date")),
        "kind": kind,
        "version": version,
        "prerelease": prerelease,
        "preview": preview,
        "title": str(raw.get("title") or "").strip() or entry_id,
        "summary_paragraphs": paragraphs,
        "summary": " ".join(paragraphs),
        "highlights": highlights,
    }

    for url_key in ("changelog_url", "release_url"):
        valid = validate_https_url(raw.get(url_key))
        if valid:
            entry[url_key] = valid

    return entry


def sort_entries(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sort changelog entries newest-first, keeping Unreleased preview at the top."""
    return sorted(
        entries,
        key=lambda e: (
            1 if e.get("kind") == "unreleased" else 0,
            e.get("date", "0000-00-00"),
            e.get("version", ""),
            e.get("id", ""),
        ),
        reverse=True,
    )


def render_entry_html(entry: dict[str, Any]) -> str:
    """Render one changelog entry article block."""
    if entry["kind"] == "unreleased":
        filter_tokens = ["unreleased", "preview"]
        status_label = "Preview"
        status_class = "Preview"
        kind_label = "Preview on main"
        date_block = '<span class="changelog-entry__date mono">In Progress</span>'
    elif entry["prerelease"]:
        filter_tokens = ["release", "prerelease"]
        status_label = "Pre-release"
        status_class = "Pre-release"
        kind_label = "Pre-release"
        d = html.escape(entry["date"] or "Undated", quote=True)
        date_block = (
            f'<time class="changelog-entry__date mono" datetime="{d}">{d}</time>'
            if entry["date"]
            else '<span class="changelog-entry__date mono">Undated</span>'
        )
    else:
        filter_tokens = ["release"]
        status_label = "Release"
        status_class = "Release"
        kind_label = "Release"
        d = html.escape(entry["date"] or "Undated", quote=True)
        date_block = (
            f'<time class="changelog-entry__date mono" datetime="{d}">{d}</time>'
            if entry["date"]
            else '<span class="changelog-entry__date mono">Undated</span>'
        )

    tags_attr = html.escape(" ".join(filter_tokens), quote=True)
    entry_id_attr = html.escape(entry["id"], quote=True)

    rail_badges: list[str] = []
    if entry["kind"] == "unreleased":
        rail_badges.append('<span class="changelog-entry__version stamp">Unreleased</span>')
    elif entry.get("version"):
        rail_badges.append(
            f'<span class="changelog-entry__version stamp">v{html.escape(entry["version"], quote=True)}</span>'
        )

    summary_html = "\n".join(
        f'                <p class="changelog-entry__summary">{format_rich_inline(para)}</p>'
        for para in entry["summary_paragraphs"]
    )

    highlights_html = ""
    if entry["highlights"]:
        items = "\n".join(
            f"                  <li>{format_rich_inline(item)}</li>"
            for item in entry["highlights"]
        )
        highlights_html = (
            '\n                <ul class="changelog-highlights">\n'
            f"{items}\n"
            "                </ul>"
        )

    link_defs = (
        ("changelog_url", "Full Changelog (CHANGELOG.md)"),
        ("release_url", "GitHub Release"),
    )
    links_parts: list[str] = []
    for key, label in link_defs:
        url = entry.get(key)
        if url:
            links_parts.append(
                f'<a class="changelog-entry__link" href="{html.escape(url, quote=True)}" '
                'target="_blank" rel="noopener noreferrer">'
                f"<span>{html.escape(label, quote=True)}</span>"
                '<svg class="icon icon-arrow" width="11" height="11" viewBox="0 0 12 12" '
                'fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">'
                '<path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8" /></svg></a>'
            )

    links_html = ""
    if links_parts:
        links_html = (
            '\n                <div class="changelog-entry__links">\n'
            + "\n".join(f"                  {p}" for p in links_parts)
            + "\n                </div>"
        )

    return f"""            <article id="{entry_id_attr}" class="changelog-entry" data-filter-item data-filter-tags="{tags_attr}">
              <div class="changelog-entry__rail">
                {date_block}
                {'\n                '.join(rail_badges)}
              </div>
              <div class="changelog-entry__body">
                <div class="changelog-entry__meta">
                  <span class="changelog-tag changelog-tag--{html.escape(status_class, quote=True)} stamp">{html.escape(status_label, quote=True)}</span>
                </div>
                <h3 class="changelog-entry__title">{format_rich_inline(entry["title"])}</h3>
{summary_html}{highlights_html}{links_html}
              </div>
            </article>"""


def get_latest_release_info(data: dict[str, Any]) -> tuple[str, str, bool]:
    """Return (version, status, is_prerelease) for the newest release entry."""
    entries = sort_entries([normalize_entry(e) for e in data.get("entries", [])])
    latest_release = next((e for e in entries if e["kind"] == "release" and e.get("version")), None)
    if not latest_release:
        return ("0.1.0a1", "Pre-release", True)
    is_prerelease = bool(latest_release["prerelease"])
    status = "Pre-release" if is_prerelease else "Release"
    return (latest_release["version"], status, is_prerelease)


def sync_release_markers(html_text: str, data: dict[str, Any], *, require_markers: bool = False) -> str:
    """Replace <!-- release:version -->, <!-- release:label -->, and JSON-LD softwareVersion."""
    version, _, is_prerelease = get_latest_release_info(data)
    values = {
        "version": html.escape(version, quote=True),
        "label": html.escape(f"Pre-release {version}" if is_prerelease else f"Release {version}", quote=True),
    }

    def _replace(match: re.Match[str]) -> str:
        return f"{match.group(1)}{values[match.group(2)]}{match.group(4)}"

    updated, count = RELEASE_MARKER_RE.subn(_replace, html_text)
    if require_markers and count == 0:
        raise ValueError("No <!-- release:* --> markers found in target HTML.")

    json_version = json.dumps(version)[1:-1].replace("</", r"<\/")

    def _replace_jsonld(match: re.Match[str]) -> str:
        body = JSONLD_VERSION_RE.sub(
            lambda m: f"{m.group(1)}{json_version}{m.group(3)}",
            match.group(2),
        )
        return f"{match.group(1)}{body}{match.group(3)}"

    return JSONLD_SCRIPT_RE.sub(_replace_jsonld, updated)


def render_html(data: dict[str, Any]) -> str:
    """Render the full /changelog/index.html static page."""
    entries = sort_entries([normalize_entry(e) for e in data.get("entries", [])])
    latest_version, latest_status, _ = get_latest_release_info(data)
    latest_date = next((e["date"] for e in entries if e.get("date")), "2026-12-05")
    entry_count = len(entries)
    count_label = f"{entry_count} {'entry' if entry_count == 1 else 'entries'}"

    entries_markup = "\n".join(render_entry_html(entry) for entry in entries)

    return f"""<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Changelog and Release Notes · Boardtape</title>
  <meta name="description"
    content="Release highlights for Boardtape, the self-hosted archiver for DJ sets and concerts, with links to full notes and an Atom feed.">
  <link rel="canonical" href="https://boardtape.org/changelog/">

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Boardtape">
  <meta property="og:title" content="Changelog and Release Notes · Boardtape">
  <meta property="og:description"
    content="Release highlights for Boardtape, the self-hosted archiver for DJ sets and concerts, with links to full notes and an Atom feed.">
  <meta property="og:url" content="https://boardtape.org/changelog/">
  <meta property="og:image" content="https://boardtape.org/assets/img/og-card-home.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="The words Bring the show home, beside a pixel-art living room with a concert on its screen.">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Changelog and Release Notes · Boardtape">
  <meta name="twitter:description"
    content="Release highlights for Boardtape, the self-hosted archiver for DJ sets and concerts, with links to full notes and an Atom feed.">
  <meta name="twitter:image" content="https://boardtape.org/assets/img/og-card-home.png">
  <meta name="theme-color" content="#DFE1D4">

  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <link rel="alternate" type="application/atom+xml" title="Boardtape Changelog"
    href="https://boardtape.org/changelog/feed.xml">

  <link rel="preload" href="/assets/fonts/OverusedGroteskRoman-VF.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/CommitMono-400-Regular.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/CommitMono-700-Regular.woff2" as="font" type="font/woff2" crossorigin>

  <link rel="stylesheet" href="/assets/css/tokens.css?v=3">
  <link rel="stylesheet" href="/assets/css/reset.css">
  <link rel="stylesheet" href="/assets/css/styles.css?v=26">
  <link rel="stylesheet" href="/assets/css/pages.css?v=9">
  <script src="/assets/js/main.js?v=10" defer></script>
</head>

<body>
  <a class="skip-link" href="#main">Skip to main content</a>

  <!-- Sticky Full-Bleed Utility Header -->
  <header class="site-header">
    <div class="site-header__grid">
      <a class="brand-cell" href="/">
        <svg class="brand-mark" viewBox="0 0 16 20" shape-rendering="crispEdges" fill="currentColor" aria-hidden="true">
{BRAND_MARK_RECTS}
        </svg>
        <span class="brand-name">Boardtape</span>
        <span class="brand-tag">RELEASE &amp; BUILD LOG</span>
      </a>

      <nav class="site-nav" aria-label="Primary navigation">
        <ul class="site-nav__list">
          <li><a class="site-nav__link" href="/compatibility/">Compatibility</a></li>
          <li><a class="site-nav__link" href="/compare/">Compare</a></li>
          <li><a class="site-nav__link" href="/changelog/" aria-current="page">Changelog</a></li>
          <li><a class="site-nav__link" href="https://docs.boardtape.org/" target="_blank"
              rel="noopener noreferrer"><span>Docs</span><svg class="icon icon-arrow" width="10" height="10"
                viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">
                <path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8" />
              </svg></a></li>
        </ul>
      </nav>

      <a class="header-cta" href="https://github.com/Boardtape/boardtape" target="_blank" rel="noopener noreferrer">
        <span>GitHub</span>
        <svg class="icon icon-arrow" width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor"
          stroke-width="1.75" aria-hidden="true">
          <path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8" />
        </svg>
      </a>
    </div>
  </header>

  <div class="page-shell">
    <main id="main">
      <!-- 0. Overview Hero -->
      <section id="overview" class="band band--hero hero" aria-labelledby="changelog-hero-title">
        <svg class="hero__watermark" viewBox="0 0 16 20" shape-rendering="crispEdges" fill="currentColor"
          aria-hidden="true" data-parallax="0.08">
{BRAND_MARK_RECTS}
        </svg>

        <div class="band-inner">
          <div class="subpage-hero__split">
            <div class="subpage-hero__copy">
              <div class="hero__headline-group">
                <h1 id="changelog-hero-title" class="hero__title">Release &amp; build log.</h1>
                <p class="hero__lead">
                  User-facing release highlights synced from <code>Boardtape/boardtape/CHANGELOG.md</code>, with direct
                  links to the full engineering notes on GitHub. Subscribe in any RSS or Atom reader as Phase 1 lands.
                </p>
                <div class="hero__actions">
                  <a class="btn btn--primary" href="/changelog/feed.xml">
                    <span>Subscribe via Atom Feed</span>
                  </a>
                  <a class="btn btn--secondary" href="{html.escape(REPO_CHANGELOG_BLOB, quote=True)}" target="_blank"
                    rel="noopener noreferrer">
                    <span>Full CHANGELOG.md</span>
                    <svg class="icon icon-arrow" width="12" height="12" viewBox="0 0 12 12" fill="none"
                      stroke="currentColor" stroke-width="1.75" aria-hidden="true">
                      <path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8" />
                    </svg>
                  </a>
                </div>
              </div>

              <ul class="hero__meta-strip" aria-label="Changelog telemetry">
                <li class="hero__meta-item"><span class="hero__meta-dot" aria-hidden="true"></span>Latest · {html.escape(latest_version, quote=True)}</li>
                <li class="hero__meta-item"><span class="hero__meta-dot" aria-hidden="true"></span>{html.escape(latest_status, quote=True)}</li>
                <li class="hero__meta-item"><span class="hero__meta-dot" aria-hidden="true"></span>Atom 1.0 Feed</li>
                <li class="hero__meta-item"><span class="hero__meta-dot" aria-hidden="true"></span>Synced from CHANGELOG.md</li>
              </ul>
            </div>

            <div class="subpage-hero__aside">
              <div class="specimen" aria-label="Build telemetry">
                <div class="specimen__topbar stamp">
                  <span class="specimen__badge">
                    <span class="specimen__led" aria-hidden="true"></span>
                    Build Telemetry
                  </span>
                  <span>Updated {html.escape(latest_date, quote=True)}</span>
                </div>

                <div class="manifest-rows">
                  <div class="manifest-row">
                    <span class="manifest-row__key stamp">01 // Version</span>
                    <span class="manifest-row__val">{html.escape(latest_version, quote=True)} ({html.escape(latest_status, quote=True)})</span>
                    <span class="manifest-row__count stamp">Latest</span>
                  </div>
                  <div class="manifest-row">
                    <span class="manifest-row__key stamp">02 // Entries</span>
                    <span class="manifest-row__val">Synced release highlights</span>
                    <span class="manifest-row__count stamp">{html.escape(count_label, quote=True)}</span>
                  </div>
                  <div class="manifest-row">
                    <span class="manifest-row__key stamp">03 // Feed</span>
                    <span class="manifest-row__val">/changelog/feed.xml</span>
                    <span class="manifest-row__count stamp">Atom 1.0</span>
                  </div>
                  <div class="manifest-row">
                    <span class="manifest-row__key stamp">04 // Source</span>
                    <span class="manifest-row__val">Boardtape/<wbr>boardtape/<wbr>CHANGELOG.md</span>
                    <span class="manifest-row__count stamp">Single Truth</span>
                  </div>
                </div>

                <div class="specimen__readout specimen__readout--action">
                  <div>
                    <span class="readout-cell__key stamp">Feed Endpoint</span>
                    <span class="readout-cell__val mono">https://boardtape.org/changelog/feed.xml</span>
                  </div>
                  <button type="button" class="copy-btn copy-btn--light"
                    data-copy="https://boardtape.org/changelog/feed.xml" aria-label="Copy Atom feed URL">
                    <span class="copy-btn__text">Copy Feed URL</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 1. Chronological Entries -->
      <section id="entries" class="band band--subtle" aria-labelledby="entries-title">
        <div class="band-inner">
          <div class="band-header">
            <h2 id="entries-title" class="band-header__title">Shipped milestones &amp; releases.</h2>
            <p class="band-header__summary">
              Distilled from <code>Boardtape/boardtape/CHANGELOG.md</code>. Each entry renders the release intro and
              <code>### Highlights</code> (when present) and links straight to the full technical notes on GitHub.
            </p>
          </div>

          <div class="filter-bar" data-filter-bar data-filter-target="#changelog-list">
            <div class="filter-bar__controls" role="group" aria-label="Filter changelog entries">
              <button type="button" class="filter-btn" data-filter="all" aria-pressed="true">All</button>
              <button type="button" class="filter-btn" data-filter="release" aria-pressed="false">Releases</button>
              <button type="button" class="filter-btn" data-filter="prerelease" aria-pressed="false">Pre-releases</button>
              <button type="button" class="filter-btn" data-filter="unreleased" aria-pressed="false">Preview</button>
            </div>
            <span class="filter-bar__meta stamp" data-filter-count>{entry_count} shown</span>
          </div>

          <div id="changelog-list" class="changelog-list">
{entries_markup}
          </div>

          <div class="changelog-empty" data-filter-empty hidden>
            <p>No changelog entries match this filter yet. Inspect the full technical log in <a
                class="spec-note__link" href="{html.escape(REPO_CHANGELOG_BLOB, quote=True)}" target="_blank"
                rel="noopener noreferrer">CHANGELOG.md</a>.</p>
          </div>
        </div>
      </section>

      <!-- 2. CI/CD Sync & Atom Feed Bay -->
      <section id="automation" class="band band--hardware" data-theme-surface="dark"
        aria-labelledby="automation-title">
        <div class="band-inner">
          <div class="hardware-split">
            <div class="hardware-status">
              <h2 id="automation-title" class="hardware-status__title">Single source of truth from CHANGELOG.md.</h2>
              <p class="hardware-status__copy">
                When <code>CHANGELOG.md</code> changes on <code>main</code> or a release publishes in
                <code>Boardtape/boardtape</code>—plus on a daily scheduled safety check—this workflow fetches live
                <code>main/CHANGELOG.md</code>, extracts release intros and <code>### Highlights</code> (omitting
                <code>### Internal</code>, granular developer notes, and un-highlighted <code>[Unreleased]</code> churn),
                and rebuilds this static page and Atom feed.
              </p>
              <div class="hardware-status__links">
                <a class="btn btn--hardware" href="{html.escape(REPO_CHANGELOG_BLOB, quote=True)}" target="_blank"
                  rel="noopener noreferrer">
                  <span>Full CHANGELOG.md</span>
                  <svg class="icon icon-arrow" width="12" height="12" viewBox="0 0 12 12" fill="none"
                    stroke="currentColor" stroke-width="1.75" aria-hidden="true">
                    <path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8" />
                  </svg>
                </a>
                <a class="btn btn--hardware-ghost"
                  href="https://github.com/Boardtape/boardtape.org/blob/main/docs/changelog-automation/SETUP.md"
                  target="_blank" rel="noopener noreferrer">
                  <span>Automation Setup</span>
                  <svg class="icon icon-arrow" width="12" height="12" viewBox="0 0 12 12" fill="none"
                    stroke="currentColor" stroke-width="1.75" aria-hidden="true">
                    <path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8" />
                  </svg>
                </a>
              </div>
            </div>

            <div class="bay-panel">
              <div class="bay-panel__header stamp">
                <span class="bay-panel__status">
                  <span class="bay-panel__led" aria-hidden="true"></span>
                  <span>Atom 1.0 Syndication</span>
                </span>
                <span class="bay-panel__phase">HIGHLIGHTS SYNC · STATIC</span>
              </div>

              <div class="bay-copy-row">
                <code class="bay-copy-row__code">https://boardtape.org/changelog/feed.xml</code>
                <button type="button" class="copy-btn" data-copy="https://boardtape.org/changelog/feed.xml"
                  aria-label="Copy Atom feed URL">
                  <svg class="icon" width="13" height="13" viewBox="0 0 14 14" fill="none" stroke="currentColor"
                    stroke-width="1.5" aria-hidden="true">
                    <rect x="4.5" y="4.5" width="7.5" height="7.5" />
                    <path d="M9.5 4.5V2H2V9.5H4.5" />
                  </svg>
                  <span class="copy-btn__text">Copy</span>
                </button>
              </div>

              <div class="bay-panel__body">
                <div class="bay-readout">
                  <span class="bay-readout__label stamp">Highlights vs. Technical Notes</span>
                  <p class="bay-readout__note">
                    Versioned sections (including PEP 440 pre-releases) and <code>[Unreleased]</code> blocks with
                    <code>### Highlights</code> publish here automatically; detailed migrations, ADRs, and
                    <code>### Internal</code> notes remain in <code>CHANGELOG.md</code>.
                  </p>
                </div>

                <div class="bay-spec-grid">
                  <div class="bay-spec">
                    <span class="bay-spec__k stamp">Upstream File</span>
                    <span class="bay-spec__v mono">Boardtape/boardtape/CHANGELOG.md</span>
                  </div>
                  <div class="bay-spec">
                    <span class="bay-spec__k stamp">Generator</span>
                    <span class="bay-spec__v mono">scripts/generate-changelog.py</span>
                  </div>
                  <div class="bay-spec">
                    <span class="bay-spec__k stamp">Sync Triggers</span>
                    <span class="bay-spec__v mono">dispatch + daily cron + manual</span>
                  </div>
                  <div class="bay-spec">
                    <span class="bay-spec__k stamp">Validation</span>
                    <span class="bay-spec__v mono">unittest + --check + Atom XML</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>

    <!-- Desktop Margin Timecode Rail (>= 1200px) -->
    <nav class="timecode-rail" aria-label="Section timeline">
      <div class="timecode-rail__track">
        <a href="#overview" class="timecode-tick is-active" data-section="overview" aria-current="location"
          aria-label="Overview (00:00)" title="Overview">00:00</a>
        <a href="#entries" class="timecode-tick" data-section="entries" aria-label="Entries (01:00)"
          title="Entries">01:00</a>
        <a href="#automation" class="timecode-tick" data-section="automation" aria-label="Automation (02:00)"
          title="Automation">02:00</a>
      </div>
    </nav>
  </div>

  <!-- Full-Bleed Colophon & Footer -->
  <footer class="site-footer">
    <div class="band-inner">
      <div class="footer-sitemap">
        <div class="footer-brand-col">
          <div class="footer-brand">
            <svg class="brand-mark" viewBox="0 0 16 20" shape-rendering="crispEdges" fill="currentColor"
              aria-hidden="true">
{FOOTER_MARK_RECTS}
            </svg>
            <div class="footer-brand__text">
              <span class="footer-brand__name">Boardtape</span>
            </div>
          </div>
          <p class="footer-brand__desc">
            Bring the show home. A self-hosted live performance archiver for DJ sets, concerts, and radio sessions.
          </p>
        </div>

        <nav class="footer-col footer-col--first" aria-label="Product links">
          <p class="footer-col__heading stamp">Product</p>
          <ul class="footer-col__list">
            <li><a class="footer-col__link" href="/">Overview</a></li>
            <li><a class="footer-col__link" href="/compatibility/">Compatibility</a></li>
            <li><a class="footer-col__link" href="/compatibility/music-assistant/">Music Assistant</a></li>
            <li><a class="footer-col__link" href="/compare/">Compare</a></li>
            <li><a class="footer-col__link" href="/changelog/" aria-current="page">Changelog</a></li>
          </ul>
        </nav>

        <nav class="footer-col" aria-label="Resource links">
          <p class="footer-col__heading stamp">Resources</p>
          <ul class="footer-col__list">
            <li><a class="footer-col__link" href="https://docs.boardtape.org/" target="_blank"
                rel="noopener noreferrer"><span>Docs</span><svg class="icon icon-arrow" width="10" height="10"
                  viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">
                  <path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8" />
                </svg></a></li>
            <li><a class="footer-col__link" href="https://www.youtube.com/@boardtape" target="_blank"
                rel="noopener noreferrer" aria-label="YouTube channel (@boardtape)"><span>YouTube</span><svg
                  class="icon icon-arrow" width="10" height="10" viewBox="0 0 12 12" fill="none" stroke="currentColor"
                  stroke-width="1.75" aria-hidden="true">
                  <path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8" />
                </svg></a></li>
            <li><a class="footer-col__link" href="/brand/">Brand &amp; Press Kit</a></li>
            <li><a class="footer-col__link" href="/changelog/feed.xml">Atom Feed</a></li>
          </ul>
        </nav>

        <nav class="footer-col" aria-label="Project links">
          <p class="footer-col__heading stamp">Project</p>
          <ul class="footer-col__list">
            <li><a class="footer-col__link" href="https://github.com/Boardtape/boardtape" target="_blank"
                rel="noopener noreferrer"><span>GitHub</span><svg class="icon icon-arrow" width="10" height="10"
                  viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">
                  <path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8" />
                </svg></a></li>
            <li><a class="footer-col__link" href="https://www.reddit.com/r/Boardtape/" target="_blank"
                rel="noopener noreferrer" aria-label="Reddit community (r/Boardtape)"><span>Reddit</span><svg
                  class="icon icon-arrow" width="10" height="10" viewBox="0 0 12 12" fill="none" stroke="currentColor"
                  stroke-width="1.75" aria-hidden="true">
                  <path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8" />
                </svg></a></li>
            <li><a class="footer-col__link" href="https://github.com/Boardtape/boardtape/issues" target="_blank"
                rel="noopener noreferrer"><span>Issues</span><svg class="icon icon-arrow" width="10" height="10"
                  viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">
                  <path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8" />
                </svg></a></li>
            <li><a class="footer-col__link" href="https://github.com/Boardtape/boardtape/releases" target="_blank"
                rel="noopener noreferrer"><span>Releases</span><svg class="icon icon-arrow" width="10" height="10"
                  viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">
                  <path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8" />
                </svg></a></li>
          </ul>
        </nav>
      </div>

      <div class="footer-bottom">
        <p class="footer-meta">Open Source · <a class="footer-colophon__link"
            href="https://github.com/Boardtape/boardtape/blob/main/LICENSE" target="_blank"
            rel="noopener noreferrer">AGPL-3.0-or-later</a> · <a class="footer-colophon__link"
            href="/privacy/">Privacy</a> · <a class="footer-colophon__link" href="/legal/">Legal</a></p>
        <p class="footer-colophon">
          Built by <a class="footer-colophon__link" href="https://andrew.egenes.family/" target="_blank"
            rel="noopener noreferrer">Andrew Egenes</a>
        </p>
      </div>
    </div>
  </footer>

  <div id="live-announcer" class="sr-only" aria-live="polite" aria-atomic="true"></div>
</body>

</html>
"""


def render_atom_feed(data: dict[str, Any]) -> str:
    """Render a deterministic Atom 1.0 XML feed from data/changelog.json."""
    entries = sort_entries([normalize_entry(e) for e in data.get("entries", [])])
    site_url = validate_https_url(data.get("site_url")) or "https://boardtape.org"
    feed_url = f"{site_url.rstrip('/')}/changelog/feed.xml"
    changelog_url = f"{site_url.rstrip('/')}/changelog/"
    newest_release_date = next((e["date"] for e in entries if e.get("date")), "2026-12-05")
    feed_updated = f"{newest_release_date}T00:00:00Z"

    entry_xml_blocks: list[str] = []
    for entry in entries:
        entry_id = f"{changelog_url}#{entry['id']}"
        alt_url = (
            entry.get("changelog_url")
            or entry.get("release_url")
            or f"{changelog_url}#{entry['id']}"
        )
        if entry["kind"] == "unreleased":
            full_title = f"Preview — {entry['title']}"
            term = "Preview"
        elif entry["prerelease"]:
            full_title = f"v{entry['version']} (Pre-release) — {entry['title']}"
            term = "Pre-release"
        else:
            full_title = f"v{entry['version']} — {entry['title']}"
            term = "Release"

        entry_date = entry["date"] or newest_release_date
        updated = f"{entry_date}T00:00:00Z"

        body_parts = [f"<p>{format_rich_inline(para)}</p>" for para in entry["summary_paragraphs"]]
        if entry["highlights"]:
            li_items = "".join(f"<li>{format_rich_inline(item)}</li>" for item in entry["highlights"])
            body_parts.append(f"<ul>{li_items}</ul>")
        if entry.get("changelog_url"):
            escaped_url = html.escape(entry["changelog_url"], quote=True)
            body_parts.append(f'<p><a href="{escaped_url}">Read full technical notes in CHANGELOG.md</a></p>')
        content_html = "".join(body_parts)

        entry_xml_blocks.append(
            f"""  <entry>
    <id>{xml_escape(entry_id)}</id>
    <title>{xml_escape(full_title)}</title>
    <updated>{xml_escape(updated)}</updated>
    <link rel="alternate" type="text/html" href="{xml_escape(alt_url)}" />
    <category term="{xml_escape(term)}" />
    <summary>{xml_escape(entry['summary'])}</summary>
    <content type="html">{xml_escape(content_html)}</content>
  </entry>"""
        )

    entries_joined = "\n".join(entry_xml_blocks)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <id>{xml_escape(feed_url)}</id>
  <title>Boardtape Changelog</title>
  <subtitle>Release highlights and milestones for Boardtape.</subtitle>
  <link rel="self" type="application/atom+xml" href="{xml_escape(feed_url)}" />
  <link rel="alternate" type="text/html" href="{xml_escape(changelog_url)}" />
  <updated>{xml_escape(feed_updated)}</updated>
  <author>
    <name>Boardtape</name>
    <uri>{xml_escape(site_url)}</uri>
  </author>
{entries_joined}
</feed>
"""


def fetch_remote_changelog(url: str) -> str:
    """Fetch CHANGELOG.md strictly from the public Boardtape/boardtape raw GitHub origin."""
    valid = validate_https_url(url)
    if not valid or not valid.startswith("https://raw.githubusercontent.com/Boardtape/boardtape/"):
        raise ValueError(f"Refusing untrusted changelog URL: {url!r}")
    req = urllib.request.Request(
        valid,
        headers={"User-Agent": "boardtape-org-changelog-sync"},
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")


def load_data(path: Path = DATA_PATH) -> dict[str, Any]:
    """Load and validate changelog JSON data."""
    safe_path = ensure_repo_path(path)
    return json.loads(safe_path.read_text(encoding="utf-8"))


def save_data(data: dict[str, Any], path: Path = DATA_PATH) -> None:
    """Persist formatted changelog JSON data safely."""
    safe_path = ensure_repo_path(path)
    safe_path.parent.mkdir(parents=True, exist_ok=True)
    safe_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def write_outputs(data: dict[str, Any]) -> None:
    """Write rendered changelog HTML, Atom XML, and synced homepage release markers."""
    out_dir = ensure_repo_path(OUT_DIR)
    out_html = ensure_repo_path(OUT_HTML)
    out_feed = ensure_repo_path(OUT_FEED)
    index_path = ensure_repo_path(SITE_INDEX_HTML)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_html.write_text(render_html(data), encoding="utf-8")
    out_feed.write_text(render_atom_feed(data), encoding="utf-8")
    index_html = index_path.read_text(encoding="utf-8")
    updated_index = sync_release_markers(index_html, data, require_markers=True)
    if updated_index != index_html:
        index_path.write_text(updated_index, encoding="utf-8")


def check_outputs(data: dict[str, Any]) -> int:
    """Verify generated HTML, Atom XML, and homepage release markers match data/changelog.json."""
    out_html = ensure_repo_path(OUT_HTML)
    out_feed = ensure_repo_path(OUT_FEED)
    index_path = ensure_repo_path(SITE_INDEX_HTML)
    expected_html = render_html(data)
    expected_feed = render_atom_feed(data)

    mismatches: list[str] = []
    if not out_html.exists() or out_html.read_text(encoding="utf-8") != expected_html:
        mismatches.append(str(out_html.relative_to(ROOT)))
    if not out_feed.exists() or out_feed.read_text(encoding="utf-8") != expected_feed:
        mismatches.append(str(out_feed.relative_to(ROOT)))
    if not index_path.exists():
        mismatches.append(str(index_path.relative_to(ROOT)))
    else:
        current_index = index_path.read_text(encoding="utf-8")
        try:
            expected_index = sync_release_markers(current_index, data, require_markers=True)
        except ValueError:
            mismatches.append(str(index_path.relative_to(ROOT)))
        else:
            if current_index != expected_index:
                mismatches.append(str(index_path.relative_to(ROOT)))

    if mismatches:
        print(
            "Changelog outputs are out of date: "
            + ", ".join(mismatches)
            + ". Run `python3 scripts/generate-changelog.py`.",
            file=sys.stderr,
        )
        return 1
    print("Changelog outputs are up to date.")
    return 0


def sync_markdown(data: dict[str, Any], md_text: str) -> dict[str, Any]:
    """Replace entries in data with Highlights-only parsed entries from CHANGELOG.md."""
    entries = parse_changelog_markdown(md_text)
    if not entries:
        raise ValueError("Parsed 0 changelog entries from CHANGELOG.md; refusing to overwrite data/changelog.json.")
    data["entries"] = entries
    return data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate Boardtape changelog page and Atom feed.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="Verify outputs match data/changelog.json.")
    group.add_argument("--sync-file", metavar="MD_PATH", help="Sync data/changelog.json from a local CHANGELOG.md file.")
    group.add_argument("--sync-stdin", action="store_true", help="Sync data/changelog.json from CHANGELOG.md on stdin.")
    group.add_argument(
        "--sync-url",
        nargs="?",
        const=DEFAULT_CHANGELOG_URL,
        metavar="URL",
        help="Fetch Boardtape/boardtape CHANGELOG.md and regenerate outputs.",
    )
    args = parser.parse_args(argv)

    data = load_data()

    if args.check:
        return check_outputs(data)

    if args.sync_file:
        md_path = ensure_repo_path(Path(args.sync_file))
        data = sync_markdown(data, md_path.read_text(encoding="utf-8"))
        save_data(data)
        write_outputs(data)
        print(f"Synced {len(data['entries'])} entry/entries from {md_path.relative_to(ROOT)}.")
        return 0

    if args.sync_stdin:
        data = sync_markdown(data, sys.stdin.read())
        save_data(data)
        write_outputs(data)
        print(f"Synced {len(data['entries'])} entry/entries from stdin.")
        return 0

    if args.sync_url:
        md_text = fetch_remote_changelog(args.sync_url)
        data = sync_markdown(data, md_text)
        save_data(data)
        write_outputs(data)
        print(f"Synced {len(data['entries'])} entry/entries from {args.sync_url}.")
        return 0

    write_outputs(data)
    print(
        f"Generated {OUT_HTML.relative_to(ROOT)}, {OUT_FEED.relative_to(ROOT)}, "
        f"and synced {SITE_INDEX_HTML.relative_to(ROOT)}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
