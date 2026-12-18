# Claude Code Snippet for `Boardtape/boardtape/CLAUDE.md`

Add this section to `CLAUDE.md` in `Boardtape/boardtape` so Claude Code structures `CHANGELOG.md` cleanly for both technical readers and `https://boardtape.org/changelog/`:

```markdown
## Public Changelog Convention (`CHANGELOG.md` -> `boardtape.org/changelog/`)

`CHANGELOG.md` is the single source of truth for both GitHub Release notes and the public changelog at `https://boardtape.org/changelog/`.

- Keep following [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) under `## [Unreleased]` and versioned `## [x.y.z] - YYYY-MM-DD` headings.
- Write a concise 1–2 sentence **intro paragraph** under each version heading summarizing what the release delivers for users.
- Add a `### Highlights` subsection (3–5 short, user-facing bullets, plain product language, no internal ADR/work-package jargon) for milestones that should appear on `boardtape.org/changelog/`.
- Put granular engineering notes under `### Added`, `### Changed`, `### Fixed`, `### Removed`, and `### Security` — these stay in `CHANGELOG.md` and GitHub Release notes, while `boardtape.org/changelog/` displays only the intro summary + `### Highlights` and links directly to the full `CHANGELOG.md` section.
- Put purely internal plumbing (CI tweaks, test harness updates, lint/SAST chores) under `### Internal` (ignored by the website generator).
- Keep `[Unreleased]` free of `### Highlights` during normal day-to-day PRs unless a milestone is intentionally ready to preview on `boardtape.org/changelog/`.
```
