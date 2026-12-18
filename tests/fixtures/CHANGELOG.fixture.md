# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/) as interpreted by [PEP 440](https://peps.python.org/pep-0440/).

## [Unreleased]

Preview of Phase 1 work landing on `main` ahead of `0.1.0`. See [ADR-0006](docs/adr/0006-open-interface-decisions.md).

### Highlights

- Added `import-dir` dry-run mode for existing `/library` folders.
- Added safe handling for `<script>alert(1)</script>` titles in tracklist parsers.

### Added

- Granular `boardtape_sdk.testing.contracts` fixture helpers.

### Internal

- Internal CI ruff bump that must never appear on boardtape.org.

## [1.0.0] - 2027-01-15

First stable homelab and studio-ready release of Boardtape.

### Highlights

- Full Music Assistant library sync and Home Assistant webhook notifications.
- Embedded MP4 chapters, `.cue` sidecars, normalized tags, and cover artwork.

### Added

- Added `boardtape export --cue` command.

### Fixed

- Fixed trailing whitespace in CUE `REM SKIPPED` lines.

### Internal

- Refactored internal SQLite migration helper.

## [0.2.0rc1] - 2026-12-20

Release candidate introducing Setlist.fm enrichment and [request limits](README.md#request-limits).

### Highlights

- Setlist.fm and MusicBrainz enrichment for live concert recordings.
- S3-compatible remote storage driver behind `boardtape-sdk`.

### Changed

- Updated internal job queue polling interval.

### Security

- Hardened OIDC state parameter validation.

## [0.1.0a1] - 2026-12-05

The first pre-release: a Phase 0 bootstrap that claims the package names on PyPI and the image name on GHCR. It is not usable yet.

It contains the uv workspace, the plugin SDK's 0.x scaffolding, a server shell with a health endpoint and a placeholder UI, the empty migration baseline, the core modules ported from the prototype, the image and the Compose setup, and the CI and release automation.

### Known limitations

- Nothing works end to end: nothing is downloaded, imported or published.
- The SDK is 0.x and unstable ([ADR-0006](docs/adr/0006-open-interface-decisions.md)).

### Added

- **Repository bootstrap:** the uv workspace with `boardtape` and `boardtape-sdk`.

### Security

- **SDK storage keys** reject Windows/SMB-reserved characters.

[unreleased]: https://github.com/Boardtape/boardtape/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/Boardtape/boardtape/compare/v0.2.0rc1...v1.0.0
[0.2.0rc1]: https://github.com/Boardtape/boardtape/compare/v0.1.0a1...v0.2.0rc1
[0.1.0a1]: https://github.com/Boardtape/boardtape/releases/tag/v0.1.0a1
