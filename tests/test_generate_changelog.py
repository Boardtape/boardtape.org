"""Unit tests for scripts/generate-changelog.py against CHANGELOG.fixture.md."""

from __future__ import annotations

import importlib.util
import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURE_PATH = ROOT / "tests" / "fixtures" / "CHANGELOG.fixture.md"
SCRIPT_PATH = ROOT / "scripts" / "generate-changelog.py"

spec = importlib.util.spec_from_file_location("generate_changelog", SCRIPT_PATH)
assert spec is not None and spec.loader is not None
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)


class ChangelogParserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.fixture_text = FIXTURE_PATH.read_text(encoding="utf-8")
        cls.entries = gen.parse_changelog_markdown(cls.fixture_text)
        cls.by_id = {entry["id"]: entry for entry in cls.entries}

    def test_fixture_entries_order_and_types(self) -> None:
        self.assertEqual(
            [entry["id"] for entry in self.entries],
            ["unreleased", "release-1.0.0", "release-0.2.0rc1", "release-0.1.0a1"],
        )
        for entry in self.entries:
            self.assertNotIn("phase", entry)

    def test_unreleased_with_highlights_is_labelled_preview(self) -> None:
        preview = self.by_id["unreleased"]
        self.assertEqual(preview["kind"], "unreleased")
        self.assertTrue(preview["preview"])
        self.assertFalse(preview["prerelease"])
        self.assertNotIn("release_url", preview)
        self.assertEqual(preview["date"], "")
        self.assertEqual(
            preview["changelog_url"],
            "https://github.com/Boardtape/boardtape/blob/main/CHANGELOG.md#unreleased",
        )
        self.assertEqual(
            preview["highlights"],
            [
                "Added `import-dir` dry-run mode for existing `/library` folders.",
                "Added safe handling for `<script>alert(1)</script>` titles in tracklist parsers.",
            ],
        )

    def test_unreleased_without_highlights_is_skipped(self) -> None:
        md = """# Changelog

## [Unreleased]

Granular work in progress.

### Added

- Should not show on website.

### Internal

- Internal CI bump.

## [0.1.0a1] - 2026-12-05

Bootstrap pre-release.
"""
        entries = gen.parse_changelog_markdown(md)
        self.assertEqual([e["id"] for e in entries], ["release-0.1.0a1"])

    def test_release_with_highlights_and_prerelease_detection(self) -> None:
        stable = self.by_id["release-1.0.0"]
        self.assertFalse(stable["prerelease"])
        self.assertEqual(len(stable["highlights"]), 2)
        self.assertEqual(
            stable["changelog_url"],
            "https://github.com/Boardtape/boardtape/blob/main/CHANGELOG.md#100---2027-01-15",
        )
        self.assertEqual(
            stable["release_url"],
            "https://github.com/Boardtape/boardtape/releases/tag/v1.0.0",
        )

        rc = self.by_id["release-0.2.0rc1"]
        self.assertTrue(rc["prerelease"])
        self.assertEqual(len(rc["highlights"]), 2)
        self.assertEqual(
            rc["changelog_url"],
            "https://github.com/Boardtape/boardtape/blob/main/CHANGELOG.md#020rc1---2026-12-20",
        )
        self.assertEqual(
            rc["release_url"],
            "https://github.com/Boardtape/boardtape/releases/tag/v0.2.0rc1",
        )

    def test_010a1_without_highlights_falls_back_to_intro_only(self) -> None:
        alpha = self.by_id["release-0.1.0a1"]
        self.assertTrue(alpha["prerelease"])
        self.assertNotIn("phase", alpha)
        self.assertEqual(alpha["highlights"], [])
        self.assertEqual(len(alpha["summary_paragraphs"]), 2)
        self.assertEqual(
            alpha["changelog_url"],
            "https://github.com/Boardtape/boardtape/blob/main/CHANGELOG.md#010a1---2026-12-05",
        )
        self.assertEqual(
            alpha["release_url"],
            "https://github.com/Boardtape/boardtape/releases/tag/v0.1.0a1",
        )

    def test_internal_and_granular_sections_are_excluded_from_rendered_outputs(self) -> None:
        data = {
            "schema_version": 1,
            "project": "Boardtape",
            "repo": "Boardtape/boardtape",
            "site_url": "https://boardtape.org",
            "entries": self.entries,
        }
        rendered_html = gen.render_html(data)
        rendered_xml = gen.render_atom_feed(data)

        forbidden_snippets = (
            "Internal CI ruff bump",
            "Granular `boardtape_sdk.testing.contracts`",
            "boardtape export --cue",
            "Fixed trailing whitespace in CUE",
            "Refactored internal SQLite migration helper",
            "Updated internal job queue polling interval",
            "Hardened OIDC state parameter validation",
            "Nothing works end to end",
            "Repository bootstrap:",
            "SDK storage keys",
            "https://github.com/Boardtape/boardtape/compare/v1.0.0...HEAD",
        )
        for snippet in forbidden_snippets:
            self.assertNotIn(snippet, rendered_html)
            self.assertNotIn(snippet, rendered_xml)

        self.assertIn("Pre-release", rendered_html)
        self.assertIn("Preview", rendered_html)
        ET.fromstring(rendered_xml)

    def test_pep440_prerelease_detection(self) -> None:
        for ver in ("0.1.0a1", "0.2.0b2", "0.2.0rc1", "0.1.0a2.dev0", "1.0.0.dev1", "1!0.1.0c1"):
            self.assertTrue(gen.is_pep440_prerelease(ver), ver)
        for ver in ("0.1.0", "1.0.0", "1.0.0.post1", "2.3.4"):
            self.assertFalse(gen.is_pep440_prerelease(ver), ver)

    def test_relative_link_rewriting_and_unsafe_scheme_rejection(self) -> None:
        self.assertEqual(
            gen.resolve_markdown_link("docs/adr/0006-open-interface-decisions.md"),
            "https://github.com/Boardtape/boardtape/blob/main/docs/adr/0006-open-interface-decisions.md",
        )
        self.assertEqual(
            gen.resolve_markdown_link("README.md#request-limits"),
            "https://github.com/Boardtape/boardtape/blob/main/README.md#request-limits",
        )
        self.assertIsNone(gen.resolve_markdown_link("../secrets.txt"))
        self.assertIsNone(gen.resolve_markdown_link("javascript:alert(1)"))
        self.assertIsNone(gen.resolve_markdown_link("http://example.com/test"))

        preview = self.by_id["unreleased"]
        self.assertIn(
            "[ADR-0006](https://github.com/Boardtape/boardtape/blob/main/docs/adr/0006-open-interface-decisions.md)",
            preview["summary"],
        )
        rc = self.by_id["release-0.2.0rc1"]
        self.assertIn(
            "[request limits](https://github.com/Boardtape/boardtape/blob/main/README.md#request-limits)",
            rc["summary"],
        )

    def test_raw_html_disabled_and_rendering_is_deterministic(self) -> None:
        xss_entry = gen.normalize_entry(
            {
                "id": "release-9.9.9",
                "date": "2026-12-18",
                "kind": "release",
                "version": "9.9.9",
                "title": "<script>alert(1)</script>",
                "summary": "<img onerror=alert(1)> See [bad](javascript:alert(1)) and [ok](docs/a.md).",
                "highlights": ["<b>bold</b> and `<code>`"],
                "changelog_url": "https://github.com/Boardtape/boardtape/blob/main/CHANGELOG.md#999",
            }
        )
        data = {"site_url": "https://boardtape.org", "entries": [xss_entry]}
        html_1 = gen.render_html(data)
        html_2 = gen.render_html(data)
        xml_1 = gen.render_atom_feed(data)
        xml_2 = gen.render_atom_feed(data)

        self.assertEqual(html_1, html_2)
        self.assertEqual(xml_1, xml_2)
        self.assertNotIn("<script>alert(1)</script>", html_1)
        self.assertNotIn("<img onerror=alert(1)>", html_1)
        self.assertNotIn("javascript:alert(1)", html_1)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_1)
        self.assertIn("https://github.com/Boardtape/boardtape/blob/main/docs/a.md", html_1)
        ET.fromstring(xml_1)

    def test_sync_release_markers_prerelease_and_stable(self) -> None:
        template = (
            "<li><!-- release:label -->stale<!-- /release:label --></li>\n"
            "<span>Latest · <!-- release:version -->stale<!-- /release:version --></span>"
        )
        rc_data = {"entries": [self.by_id["release-0.2.0rc1"], self.by_id["release-0.1.0a1"]]}
        rendered_rc = gen.sync_release_markers(template, rc_data, require_markers=True)
        self.assertIn("<!-- release:label -->Pre-release 0.2.0rc1<!-- /release:label -->", rendered_rc)
        self.assertIn("<!-- release:version -->0.2.0rc1<!-- /release:version -->", rendered_rc)

        stable_with_unreleased = {
            "entries": [self.by_id["unreleased"], self.by_id["release-1.0.0"], self.by_id["release-0.2.0rc1"]]
        }
        rendered_stable = gen.sync_release_markers(template, stable_with_unreleased, require_markers=True)
        self.assertIn("<!-- release:label -->Release 1.0.0<!-- /release:label -->", rendered_stable)
        self.assertIn("<!-- release:version -->1.0.0<!-- /release:version -->", rendered_stable)

    def test_sync_release_markers_escapes_html_and_requires_markers(self) -> None:
        template = (
            "<!-- release:label -->old<!-- /release:label --> "
            "<!-- release:version -->old<!-- /release:version -->"
        )
        xss_data = {
            "entries": [
                {
                    "id": "release-bad",
                    "date": "2026-12-19",
                    "kind": "release",
                    "version": "<script>1</script>",
                    "prerelease": False,
                    "title": "Bad",
                }
            ]
        }
        rendered = gen.sync_release_markers(template, xss_data, require_markers=True)
        self.assertNotIn("<script>1</script>", rendered)
        self.assertIn("<!-- release:version -->&lt;script&gt;1&lt;/script&gt;<!-- /release:version -->", rendered)
        self.assertIn("<!-- release:label -->Release &lt;script&gt;1&lt;/script&gt;<!-- /release:label -->", rendered)

        with self.assertRaises(ValueError):
            gen.sync_release_markers("<html><body>No markers</body></html>", xss_data, require_markers=True)

    def test_sync_release_markers_updates_jsonld_software_version(self) -> None:
        template = (
            '<head>\n'
            '  <script type="application/ld+json">\n'
            '  {"@context":"https://schema.org","@type":"SoftwareApplication","softwareVersion":"0.1.0a1"}\n'
            '  </script>\n'
            '</head>\n'
            '<span><!-- release:version -->stale<!-- /release:version --></span>'
        )
        rc_data = {"entries": [self.by_id["release-0.2.0rc1"]]}
        rendered = gen.sync_release_markers(template, rc_data, require_markers=True)
        self.assertIn('"softwareVersion":"0.2.0rc1"', rendered)
        json_block = rendered.split('<script type="application/ld+json">', 1)[1].split("</script>", 1)[0]
        parsed = json.loads(json_block)
        self.assertEqual(parsed["softwareVersion"], "0.2.0rc1")

        # Verify JSON escaping prevents script tag breakout and keeps valid JSON.
        evil_data = {
            "entries": [
                {
                    "id": "release-evil",
                    "date": "2026-12-20",
                    "kind": "release",
                    "version": '1.0"</script><script>alert(1)',
                    "prerelease": False,
                    "title": "Evil",
                }
            ]
        }
        evil_rendered = gen.sync_release_markers(template, evil_data, require_markers=True)
        self.assertNotIn('</script><script>', evil_rendered)
        evil_block = evil_rendered.split('<script type="application/ld+json">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(evil_block)["softwareVersion"], '1.0"</script><script>alert(1)')


if __name__ == "__main__":
    unittest.main()
