# Automated Changelog Sync Setup (`Boardtape/boardtape` -> `boardtape.org`)

`Boardtape/boardtape/CHANGELOG.md` is the **single source of truth**. Whenever `CHANGELOG.md` changes on `main` or a release is published, `boardtape.org` fetches the live file, extracts each release's intro summary + `### Highlights` (omitting granular developer bullets and un-highlighted `[Unreleased]` churn), updates `data/changelog.json`, regenerates `public/changelog/index.html` and `public/changelog/feed.xml`, and deploys via Cloudflare Pages.

## Architecture

```
Boardtape/boardtape (push to main touching CHANGELOG.md, or release published)
  └─ .github/workflows/notify-changelog.yml
       └─ POST repository_dispatch -> Boardtape/boardtape.org
            └─ .github/workflows/changelog-sync.yml
                 └─ python3 scripts/generate-changelog.py --sync-url
                      ├─ fetches raw CHANGELOG.md from main
                      ├─ updates data/changelog.json
                      ├─ regenerates public/changelog/index.html
                      └─ regenerates public/changelog/feed.xml
                           └─ pushes to main -> Cloudflare Pages deploys
```

## Setup Steps

### 1. Create a Fine-Grained Personal Access Token (PAT)
In GitHub (`Settings -> Developer settings -> Personal access tokens -> Fine-grained tokens`):
- **Resource owner**: `Boardtape`
- **Repository access**: Only select repositories -> `Boardtape/boardtape.org`
- **Repository permissions**: `Contents: Read and write` (required by GitHub to send `repository_dispatch` events).

### 2. Add the Secret to `Boardtape/boardtape`
In `Boardtape/boardtape` (`Settings -> Secrets and variables -> Actions -> New repository secret`):
- **Name**: `BOARDTAPE_ORG_DISPATCH_TOKEN`
- **Value**: the fine-grained PAT from Step 1.

### 3. Install the Dispatcher Workflow & `CLAUDE.md` Convention
In `Boardtape/boardtape`:
1. Copy [`notify-boardtape-org.yml`](notify-boardtape-org.yml) to `.github/workflows/notify-changelog.yml`.
2. Add the section in [`CLAUDE-SNIPPET.md`](CLAUDE-SNIPPET.md) to `CLAUDE.md`.

### 4. Choose Direct-Push vs. PR Review Mode on `boardtape.org`
By default, [`changelog-sync.yml`](../../.github/workflows/changelog-sync.yml) commits and pushes directly to `main` so Cloudflare Pages publishes automatically.

If you prefer to review automated changelog updates in a PR before publishing:
- Set repository variable `CHANGELOG_OPEN_PR=true` in `Boardtape/boardtape.org` (`Settings -> Secrets and variables -> Actions -> Variables`).

## How Filtering & `[Unreleased]` Gating Work

- **Versioned releases (`## [0.1.0a1] - 2026-12-05`)**: Always published to `boardtape.org/changelog/` with their intro summary, optional `### Highlights` bullets, category badges (`Added`, `Changed`, `Fixed`, `Security`, `Removed`), and a direct link to `CHANGELOG.md#<heading-anchor>`.
- **`## [Unreleased]`**: Omitted during routine commits on `main` **unless** it contains a `### Highlights` subsection, keeping day-to-day churn off the marketing site.
- **`### Internal` / `### Chore` / `### Maintenance`**: Always ignored by the website generator.

## One-Click Manual Sync & Local Commands

Run **Sync Changelog** (`workflow_dispatch`) from the Actions tab in `Boardtape/boardtape.org` anytime to pull the latest live `main/CHANGELOG.md`, or run locally:

```sh
python3 scripts/generate-changelog.py --sync-url
python3 scripts/generate-changelog.py --check
```
