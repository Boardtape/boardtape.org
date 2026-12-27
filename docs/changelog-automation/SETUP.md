# Automated Changelog Sync Setup (`Boardtape/boardtape` -> `boardtape.org`)

`Boardtape/boardtape/CHANGELOG.md` is the **single source of truth**. Whenever `CHANGELOG.md` changes on `main` or a release is published—plus on a daily scheduled safety run—`boardtape.org` fetches the public `raw.githubusercontent.com/Boardtape/boardtape/main/CHANGELOG.md` file (no token needed in `boardtape.org`), updates `data/changelog.json`, regenerates `public/changelog/index.html` and `public/changelog/feed.xml`, syncs `<!-- release:* -->` markers in `public/index.html`, and opens or updates a pull request from `changelog/sync` against `main`.

## Architecture

```
Boardtape/boardtape (push to main touching CHANGELOG.md, or release published)
  └─ .github/workflows/notify-changelog.yml
       └─ POST workflow_dispatch of changelog-sync.yml on main -> Boardtape/boardtape.org
            └─ .github/workflows/changelog-sync.yml (+ daily 04:17 UTC cron + manual runs from the Actions tab)
                 └─ python3 scripts/generate-changelog.py --sync-url
                      ├─ runs unittest, --check, and Atom XML parse before pushing
                      ├─ resets & force-pushes fixed branch changelog/sync
                      └─ opens PR if none open (or updates existing PR) -> squash merge -> Cloudflare Workers Builds deploys
```

The authoritative core-repo dispatcher workflow and PR convention live solely in `Boardtape/boardtape`:
- [`Boardtape/boardtape/.github/workflows/notify-changelog.yml`](https://github.com/Boardtape/boardtape/blob/main/.github/workflows/notify-changelog.yml)
- [`Boardtape/boardtape/CLAUDE.md`](https://github.com/Boardtape/boardtape/blob/main/CLAUDE.md)

## Setup Checklist

### 1. Create a Fine-Grained Personal Access Token (PAT)
In GitHub (`Settings -> Developer settings -> Personal access tokens -> Fine-grained tokens`):
- **Resource owner**: `Boardtape`
- **Repository access**: Only select repositories -> `Boardtape/boardtape.org`
- **Repository permissions**: `Actions: Read and write` (required by GitHub to start a workflow with a `workflow_dispatch`), and nothing else besides the `Metadata: Read-only` that GitHub adds. Do not grant `Contents`: the token then cannot push to this repository.
- **Expiration**: note the date. Once the token expires, `notify-changelog.yml` fails and only the daily run keeps the site current, until the token is regenerated and the secret in Step 2 is updated.

### 2. Add the Secret to `Boardtape/boardtape`
In `Boardtape/boardtape` (`Settings -> Secrets and variables -> Actions -> New repository secret`):
- **Name**: `BOARDTAPE_ORG_DISPATCH_TOKEN`
- **Value**: the fine-grained PAT from Step 1.

*(No token or secret is needed in `Boardtape/boardtape.org` because `Boardtape/boardtape` is public.)*

### 3. Allow GitHub Actions to Open PRs on `Boardtape/boardtape.org`
`main` is protected by a ruleset that requires a pull request (squash only, no bypass). In `Boardtape/boardtape.org` (`Settings -> Actions -> General -> Workflow permissions`), enable:
- **Allow GitHub Actions to create and approve pull requests**

### 4. Start `validate` on Each Sync PR
The ruleset on `main` also requires the `validate` check of [`validate-changelog.yml`](../../.github/workflows/validate-changelog.yml), which runs on every pull request. For a PR opened using `GITHUB_TOKEN`, as the sync PR is, GitHub creates that run but holds it (`action_required`) until a person starts it. So open the sync PR, start the waiting `validate` run, and merge once it passes.

[`changelog-sync.yml`](../../.github/workflows/changelog-sync.yml) also runs the full `unittest` suite, `--check`, and Atom XML parse itself before pushing `changelog/sync`, so a sync PR is never opened from output that fails them.

## Contract Rules

- **Triggers**: `Boardtape/boardtape` starts `changelog-sync.yml` with a `workflow_dispatch` on `main`, with no inputs. Every trigger does the same thing: a full refetch of `CHANGELOG.md` and a full rebuild, and nothing from the triggering event is ever used to build page content. That holds for the dispatch, the daily schedule, a manual run, and the `repository_dispatch` types `boardtape-changelog-updated` and `boardtape-release-published`, which the workflow still accepts but `Boardtape/boardtape` no longer sends.
- **Fixed sync PR branch**: [`changelog-sync.yml`](../../.github/workflows/changelog-sync.yml) uses a `changelog-sync` concurrency group (`cancel-in-progress: false`), resets `changelog/sync`, force-pushes with `GH_TOKEN` (`persist-credentials: false` on checkout), and creates a PR only if one is not already open.
- **Daily fallback**: `schedule` (`17 4 * * *` UTC) catches any missed dispatch (for example, if Boardtape's release workflow creates a release without dispatching, or while the token is expired).
- **PEP 440 versions & pre-releases**: Versions containing `a`, `b`, `rc`, or `dev` segments (e.g. `0.1.0a1`, `0.2.0rc1`) are automatically tagged as `Pre-release`.
- **Highlights-only**: Only intro paragraphs and `### Highlights` bullets are shown on `boardtape.org/changelog/`. `### Internal`, `### Added`, `### Changed`, `### Fixed`, `### Removed`, `### Security`, and `### Known limitations` stay on GitHub and are linked via `https://github.com/Boardtape/boardtape/blob/main/CHANGELOG.md#<anchor>` (plus per-tag `https://github.com/Boardtape/boardtape/releases/tag/v<version>`).
- **`## [Unreleased]` gating**: Skipped unless `### Highlights` is present, in which case it appears labelled `Preview`.
- **Homepage release markers**: `scripts/generate-changelog.py` also updates `<!-- release:version -->...<!-- /release:version -->` and `<!-- release:label -->...<!-- /release:label -->` markers in `public/index.html` (and verifies them under `--check`). `Unreleased` preview entries are ignored when choosing the latest release marker.
- **Relative links & safety**: Relative Markdown links (e.g. `docs/adr/0006-open-interface-decisions.md`) rewrite to `https://github.com/Boardtape/boardtape/blob/main/<path>`, link reference definitions (`[0.1.0a1]: https://...`) are ignored, and raw HTML is escaped.

## Running Locally & Tests

```sh
python3 -m unittest discover -s tests -v
python3 scripts/generate-changelog.py --sync-url
python3 scripts/generate-changelog.py --check
```
