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
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "changelog.json"
OUT_DIR = ROOT / "public" / "changelog"
OUT_HTML = OUT_DIR / "index.html"
OUT_FEED = OUT_DIR / "feed.xml"

DEFAULT_CHANGELOG_URL = "https://raw.githubusercontent.com/Boardtape/boardtape/main/CHANGELOG.md"
REPO_CHANGELOG_BLOB = "https://github.com/Boardtape/boardtape/blob/main/CHANGELOG.md"
RELEASES_URL = "https://github.com/Boardtape/boardtape/releases"

ALLOWED_CATEGORIES = ("Added", "Changed", "Fixed", "Security", "Removed")
IGNORED_SUBSECTIONS = {"internal", "chore", "maintenance", "known limitations"}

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
    if not cleaned:
        return None
    parsed = urlparse(cleaned)
    if parsed.scheme != "https" or not parsed.netloc:
        return None
    if any(ch.isspace() for ch in cleaned):
        return None
    return cleaned


def normalize_date(date_str: str | None) -> str:
    """Normalize an ISO date or timestamp string to YYYY-MM-DD."""
    if date_str:
        candidate = date_str.strip()[:10]
        try:
            dt.date.fromisoformat(candidate)
            return candidate
        except ValueError:
            pass
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


def github_heading_anchor(heading_text: str) -> str:
    """Compute a GitHub Markdown heading slug matching github.com anchor links."""
    slug = heading_text.strip().lower()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = slug.replace(" ", "-")
    return slug


def strip_markdown_links(text: str) -> str:
    """Replace [label](url) links with plain label text so repo-relative URLs do not leak."""
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)


def format_rich_inline(text: str) -> str:
    """Escape HTML safely while rendering `code` and **bold** inline spans."""
    parts = re.split(r"`([^`]+)`", text)
    out: list[str] = []
    for idx, part in enumerate(parts):
        if idx % 2 == 1:
            out.append(f"<code>{html.escape(part, quote=True)}</code>")
        else:
            bold_parts = re.split(r"\*\*([^*]+)\*\*", part)
            for b_idx, b_part in enumerate(bold_parts):
                escaped = html.escape(b_part, quote=True)
                if b_idx % 2 == 1:
                    out.append(f"<strong>{escaped}</strong>")
                else:
                    out.append(escaped)
    return "".join(out)


def infer_phase_from_version(version: str) -> str:
    """Map Boardtape version strings to roadmap phase labels."""
    clean = version.strip().lstrip("v").lower()
    if clean == "unreleased":
        return "In Progress"
    if clean.startswith("0.1.0a"):
        return "Phase 0"
    if clean.startswith("0.1."):
        return "Phase 1"
    if clean.startswith("0.2."):
        return "Phase 2"
    if clean.startswith("0.3.") or clean.startswith("1."):
        return "Phase 3"
    return ""


def parse_changelog_markdown(md_text: str, sync_date: str | None = None) -> list[dict[str, Any]]:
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
        categories: list[str] = []

        for raw in sec_lines:
            sub_match = sub_re.match(raw.strip())
            if sub_match:
                if current_para and subsection is None:
                    intro_paragraphs.append(" ".join(current_para))
                    current_para = []
                subsection = sub_match.group(1).strip()
                sub_lower = subsection.lower()
                if sub_lower not in IGNORED_SUBSECTIONS and sub_lower != "highlights":
                    cat_title = subsection.title()
                    if cat_title in ALLOWED_CATEGORIES and cat_title not in categories:
                        categories.append(cat_title)
                continue

            if subsection is None:
                stripped = raw.strip()
                if not stripped:
                    if current_para:
                        intro_paragraphs.append(" ".join(current_para))
                        current_para = []
                else:
                    current_para.append(stripped)
            elif subsection.lower() == "highlights":
                # Only capture top-level bullets under ### Highlights (exclude indented sub-bullets)
                if not raw.startswith((" ", "\t")):
                    b_match = bullet_re.match(raw.strip())
                    if b_match:
                        cleaned_bullet = strip_markdown_links(b_match.group(1).strip())
                        if cleaned_bullet:
                            highlights.append(cleaned_bullet)

        if current_para and subsection is None:
            intro_paragraphs.append(" ".join(current_para))

        intro_text = strip_markdown_links(" ".join(intro_paragraphs).strip())
        anchor = github_heading_anchor(raw_heading)
        changelog_url = f"{REPO_CHANGELOG_BLOB}#{anchor}" if anchor else REPO_CHANGELOG_BLOB

        if ver.lower() == "unreleased":
            if not highlights:
                continue
            entries.append(
                normalize_entry(
                    {
                        "id": "unreleased",
                        "date": normalize_date(sync_date),
                        "kind": "unreleased",
                        "version": "Unreleased",
                        "phase": "In Progress",
                        "title": "In Progress (Unreleased)",
                        "summary": intro_text or "Highlights currently landing on main ahead of the next release.",
                        "categories": categories or ["Added"],
                        "highlights": highlights,
                        "changelog_url": changelog_url,
                        "release_url": RELEASES_URL,
                    }
                )
            )
            continue

        clean_ver = ver.lstrip("v")
        entries.append(
            normalize_entry(
                {
                    "id": f"release-{clean_ver}",
                    "date": normalize_date(date_str or sync_date),
                    "kind": "release",
                    "version": clean_ver,
                    "phase": infer_phase_from_version(clean_ver),
                    "title": f"Boardtape {clean_ver}",
                    "summary": intro_text or f"Boardtape {clean_ver} release.",
                    "categories": categories or ["Changed"],
                    "highlights": highlights,
                    "changelog_url": changelog_url,
                    "release_url": RELEASES_URL,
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

    categories_raw = raw.get("categories") or ["Changed"]
    categories = [
        cat for cat in (str(c).strip().title() for c in categories_raw) if cat in ALLOWED_CATEGORIES
    ] or ["Changed"]

    highlights = [str(item).strip() for item in (raw.get("highlights") or []) if str(item).strip()]

    entry: dict[str, Any] = {
        "id": entry_id,
        "date": normalize_date(raw.get("date")),
        "kind": kind,
        "version": str(raw.get("version") or "").strip(),
        "phase": str(raw.get("phase") or "").strip(),
        "title": str(raw.get("title") or "").strip() or entry_id,
        "summary": str(raw.get("summary") or "").strip(),
        "categories": categories,
        "highlights": highlights,
    }

    for url_key in ("changelog_url", "release_url"):
        valid = validate_https_url(raw.get(url_key))
        if valid:
            entry[url_key] = valid

    return entry


def sort_entries(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sort changelog entries newest-first, keeping Unreleased at the top when present."""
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
    filter_tokens = [entry["kind"]] + [cat.lower() for cat in entry["categories"]]
    tags_attr = html.escape(" ".join(dict.fromkeys(filter_tokens)), quote=True)
    entry_id_attr = html.escape(entry["id"], quote=True)
    date_escaped = html.escape(entry["date"], quote=True)

    rail_badges: list[str] = []
    if entry["kind"] == "unreleased":
        rail_badges.append('<span class="changelog-entry__version stamp">Unreleased</span>')
    elif entry.get("version"):
        rail_badges.append(
            f'<span class="changelog-entry__version stamp">v{html.escape(entry["version"], quote=True)}</span>'
        )
    if entry.get("phase"):
        rail_badges.append(
            f'<span class="changelog-entry__phase stamp">{html.escape(entry["phase"], quote=True)}</span>'
        )

    kind_label = "Next Release" if entry["kind"] == "unreleased" else "Release"
    rail_badges.append(f'<span class="changelog-entry__kind stamp">{html.escape(kind_label, quote=True)}</span>')

    category_chips = "".join(
        f'<span class="changelog-tag changelog-tag--{html.escape(cat, quote=True)} stamp">'
        f"{html.escape(cat, quote=True)}</span>"
        for cat in entry["categories"]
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
        ("release_url", "GitHub Releases"),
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
                <time class="changelog-entry__date mono" datetime="{date_escaped}">{date_escaped}</time>
                {'\n                '.join(rail_badges)}
              </div>
              <div class="changelog-entry__body">
                <div class="changelog-entry__meta">
                  {category_chips}
                </div>
                <h3 class="changelog-entry__title">{format_rich_inline(entry["title"])}</h3>
                <p class="changelog-entry__summary">{format_rich_inline(entry["summary"])}</p>{highlights_html}{links_html}
              </div>
            </article>"""


def render_html(data: dict[str, Any]) -> str:
    """Render the full /changelog/index.html static page."""
    entries = sort_entries([normalize_entry(e) for e in data.get("entries", [])])
    latest_release = next((e for e in entries if e["kind"] == "release" and e.get("version")), None)
    latest_version = latest_release["version"] if latest_release else "0.1.0a1"
    latest_phase = latest_release["phase"] if latest_release and latest_release.get("phase") else "Phase 0"
    latest_date = entries[0]["date"] if entries else "2026-12-05"
    entry_count = len(entries)
    count_label = f"{entry_count} {'entry' if entry_count == 1 else 'entries'}"

    entries_markup = "\n".join(render_entry_html(entry) for entry in entries)

    return f"""<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Changelog · Boardtape</title>
  <meta name="description"
    content="Release highlights and milestones for Boardtape, synced from Boardtape/boardtape/CHANGELOG.md with an Atom 1.0 RSS feed.">
  <link rel="canonical" href="https://boardtape.org/changelog/">

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Boardtape">
  <meta property="og:title" content="Changelog · Boardtape">
  <meta property="og:description"
    content="Release highlights and milestones for Boardtape, synced from Boardtape/boardtape/CHANGELOG.md with an Atom 1.0 RSS feed.">
  <meta property="og:url" content="https://boardtape.org/changelog/">
  <meta property="og:image" content="https://boardtape.org/assets/img/og-card-tape.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Changelog · Boardtape">
  <meta name="twitter:description"
    content="Release highlights and milestones for Boardtape, synced from Boardtape/boardtape/CHANGELOG.md with an Atom 1.0 RSS feed.">
  <meta name="twitter:image" content="https://boardtape.org/assets/img/og-card-tape.png">
  <meta name="theme-color" content="#DFE1D4">

  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="manifest" href="/site.webmanifest">
  <link rel="alternate" type="application/atom+xml" title="Boardtape Changelog"
    href="https://boardtape.org/changelog/feed.xml">

  <link rel="preload" href="/assets/fonts/OverusedGroteskRoman-VF.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/CommitMono-400-Regular.woff2" as="font" type="font/woff2" crossorigin>

  <link rel="stylesheet" href="/assets/css/tokens.css">
  <link rel="stylesheet" href="/assets/css/reset.css">
  <link rel="stylesheet" href="/assets/css/styles.css?v=2">
  <link rel="stylesheet" href="/assets/css/pages.css?v=2">
  <script src="/assets/js/main.js?v=2" defer></script>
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
          <li><a class="site-nav__link" href="https://github.com/Boardtape/boardtape/tree/main/docs" target="_blank"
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
                <li class="hero__meta-item"><span class="hero__meta-dot" aria-hidden="true"></span>{html.escape(latest_phase, quote=True)}</li>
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
                    <span class="manifest-row__val">{html.escape(latest_version, quote=True)} ({html.escape(latest_phase, quote=True)})</span>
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
                    <span class="manifest-row__val">Boardtape/boardtape/CHANGELOG.md</span>
                    <span class="manifest-row__count stamp">Single Truth</span>
                  </div>
                </div>

                <div class="specimen__readout">
                  <div>
                    <span class="readout-cell__key stamp">Feed Endpoint</span>
                    <span class="readout-cell__val mono">https://boardtape.org/changelog/feed.xml</span>
                  </div>
                  <div>
                    <span class="readout-cell__key stamp">Copy URL</span>
                    <button type="button" class="copy-btn copy-btn--light"
                      data-copy="https://boardtape.org/changelog/feed.xml" aria-label="Copy Atom feed URL">
                      <span class="copy-btn__text">Copy Feed URL</span>
                    </button>
                  </div>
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
              Distilled from <code>Boardtape/boardtape/CHANGELOG.md</code>. Each entry shows user-facing
              <code>### Highlights</code> and links directly to the full technical release notes on GitHub.
            </p>
          </div>

          <div class="filter-bar" data-filter-bar data-filter-target="#changelog-list">
            <div class="filter-bar__controls" role="group" aria-label="Filter changelog entries">
              <button type="button" class="filter-btn" data-filter="all" aria-pressed="true">All</button>
              <button type="button" class="filter-btn" data-filter="release" aria-pressed="false">Releases</button>
              <button type="button" class="filter-btn" data-filter="unreleased" aria-pressed="false">In Progress</button>
              <button type="button" class="filter-btn" data-filter="added" aria-pressed="false">Added</button>
              <button type="button" class="filter-btn" data-filter="changed" aria-pressed="false">Changed</button>
              <button type="button" class="filter-btn" data-filter="fixed" aria-pressed="false">Fixed</button>
              <button type="button" class="filter-btn" data-filter="security" aria-pressed="false">Security</button>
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
                When <code>CHANGELOG.md</code> is updated on <code>main</code> or a release is published in
                <code>Boardtape/boardtape</code>, GitHub Actions dispatches a sync event to this repository.
                <code>scripts/generate-changelog.py</code> extracts release summaries and <code>### Highlights</code>
                (filtering out granular developer plumbing and un-highlighted <code>[Unreleased]</code> churn), rebuilds
                this page and the Atom feed, and triggers a fresh Cloudflare Pages deploy.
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
                    Versioned sections and <code>[Unreleased]</code> blocks with <code>### Highlights</code> publish
                    here automatically; detailed migrations, ADRs, and CI changes remain in <code>CHANGELOG.md</code>.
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
                    <span class="bay-spec__v mono">push (CHANGELOG.md) + release + manual</span>
                  </div>
                  <div class="bay-spec">
                    <span class="bay-spec__k stamp">Validation</span>
                    <span class="bay-spec__v mono">--check + Atom XML parse</span>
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
            Self-hosted live performance archiver for DJ sets, concerts, and radio sessions.
          </p>
        </div>

        <nav class="footer-col footer-col--first" aria-label="Product links">
          <p class="footer-col__heading stamp">Product</p>
          <ul class="footer-col__list">
            <li><a class="footer-col__link" href="/">Overview</a></li>
            <li><a class="footer-col__link" href="/compatibility/">Compatibility</a></li>
            <li><a class="footer-col__link" href="/compare/">Compare</a></li>
            <li><a class="footer-col__link" href="/changelog/" aria-current="page">Changelog</a></li>
          </ul>
        </nav>

        <nav class="footer-col" aria-label="Resource links">
          <p class="footer-col__heading stamp">Resources</p>
          <ul class="footer-col__list">
            <li><a class="footer-col__link" href="https://github.com/Boardtape/boardtape/tree/main/docs" target="_blank"
                rel="noopener noreferrer"><span>Docs</span><svg class="icon icon-arrow" width="10" height="10"
                  viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">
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
            <li><a class="footer-col__link" href="https://github.com/Boardtape/boardtape/blob/main/LICENSE"
                target="_blank" rel="noopener noreferrer"><span>AGPL-3.0-or-later</span><svg class="icon icon-arrow"
                  width="10" height="10" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.75"
                  aria-hidden="true">
                  <path d="M2.5 9.5L9.5 2.5M4 2.5H9.5V8" />
                </svg></a></li>
          </ul>
        </nav>
      </div>

      <div class="footer-bottom">
        <p class="footer-meta">0.1.0a1 Pre-Release · AGPL-3.0-or-later</p>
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
    """Render an Atom 1.0 XML feed from data/changelog.json."""
    entries = sort_entries([normalize_entry(e) for e in data.get("entries", [])])
    site_url = validate_https_url(data.get("site_url")) or "https://boardtape.org"
    feed_url = f"{site_url.rstrip('/')}/changelog/feed.xml"
    changelog_url = f"{site_url.rstrip('/')}/changelog/"
    updated_date = entries[0]["date"] if entries else "2026-12-05"
    feed_updated = f"{updated_date}T00:00:00Z"

    entry_xml_blocks: list[str] = []
    for entry in entries:
        entry_id = f"{changelog_url}#{entry['id']}"
        alt_url = (
            entry.get("changelog_url")
            or entry.get("release_url")
            or f"{changelog_url}#{entry['id']}"
        )
        title_prefix = (
            "Unreleased — "
            if entry["kind"] == "unreleased"
            else (f"v{entry['version']} — " if entry.get("version") else "")
        )
        full_title = f"{title_prefix}{entry['title']}"
        updated = f"{entry['date']}T00:00:00Z"

        body_parts = [f"<p>{format_rich_inline(entry['summary'])}</p>"]
        if entry["highlights"]:
            li_items = "".join(f"<li>{format_rich_inline(item)}</li>" for item in entry["highlights"])
            body_parts.append(f"<ul>{li_items}</ul>")
        if entry.get("changelog_url"):
            escaped_url = html.escape(entry["changelog_url"], quote=True)
            body_parts.append(f'<p><a href="{escaped_url}">Read full technical notes in CHANGELOG.md</a></p>')
        content_html = "".join(body_parts)

        category_tags = "\n".join(
            f'    <category term="{xml_escape(cat)}" />' for cat in entry["categories"]
        )

        entry_xml_blocks.append(
            f"""  <entry>
    <id>{xml_escape(entry_id)}</id>
    <title>{xml_escape(full_title)}</title>
    <updated>{xml_escape(updated)}</updated>
    <link rel="alternate" type="text/html" href="{xml_escape(alt_url)}" />
{category_tags}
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
    """Fetch CHANGELOG.md strictly from the Boardtape/boardtape raw GitHub origin."""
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
    """Write rendered changelog HTML and Atom XML files."""
    out_dir = ensure_repo_path(OUT_DIR)
    out_html = ensure_repo_path(OUT_HTML)
    out_feed = ensure_repo_path(OUT_FEED)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_html.write_text(render_html(data), encoding="utf-8")
    out_feed.write_text(render_atom_feed(data), encoding="utf-8")


def check_outputs(data: dict[str, Any]) -> int:
    """Verify generated HTML and Atom XML match data/changelog.json."""
    out_html = ensure_repo_path(OUT_HTML)
    out_feed = ensure_repo_path(OUT_FEED)
    expected_html = render_html(data)
    expected_feed = render_atom_feed(data)

    mismatches: list[str] = []
    if not out_html.exists() or out_html.read_text(encoding="utf-8") != expected_html:
        mismatches.append(str(out_html.relative_to(ROOT)))
    if not out_feed.exists() or out_feed.read_text(encoding="utf-8") != expected_feed:
        mismatches.append(str(out_feed.relative_to(ROOT)))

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
    print(f"Generated {OUT_HTML.relative_to(ROOT)} and {OUT_FEED.relative_to(ROOT)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
