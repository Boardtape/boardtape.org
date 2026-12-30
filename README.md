# boardtape.org

Standalone static marketing site for **[Boardtape](https://github.com/Boardtape/boardtape)**, an open-source, self-hosted live performance archiver for DJ sets, concerts, festival streams, and radio sessions.

Built with plain semantic HTML, CSS custom properties, and minimal vanilla JavaScript. No bundler, framework, or build step required.

## Local Preview

Serve the `public/` directory from any static HTTP server:

```sh
python3 -m http.server 8080 --directory public
```

Then open `http://localhost:8080/`.

## Cloudflare Pages Deployment

Deploy directly from the `Boardtape` Cloudflare account:

- **Production branch:** `main`
- **Framework preset:** `None`
- **Build command:** *(leave empty)*
- **Build output directory:** `public`
- **Custom domain:** `boardtape.org` (with a redirect rule sending `www.boardtape.org/*` to `https://boardtape.org/$1` with status `301`)

Security headers, strict CSP (`default-src 'self'`), and static asset caching are configured in `public/_headers`.

## Install Guides Panel

The `#phase-1-quickstart` hardware bay panel in `public/index.html` links directly to the four official install guides on `docs.boardtape.org` (Home Assistant, Docker Compose, Docker, and PyPI) rather than embedding version-pinned commands that would go out of date.

## Pages & Automated Changelog

- **Landing page:** [`public/index.html`](public/index.html) (`https://boardtape.org/`)
- **Compatibility matrix:** [`public/compatibility/index.html`](public/compatibility/index.html) (`https://boardtape.org/compatibility/`)
- **Stack comparison:** [`public/compare/index.html`](public/compare/index.html) (`https://boardtape.org/compare/`)
- **Privacy notice:** [`public/privacy/index.html`](public/privacy/index.html) (`https://boardtape.org/privacy/`)
- **Legal & notices:** [`public/legal/index.html`](public/legal/index.html) (`https://boardtape.org/legal/`)
- **Changelog & Atom feed:** [`public/changelog/index.html`](public/changelog/index.html) and [`public/changelog/feed.xml`](public/changelog/feed.xml), generated from [`data/changelog.json`](data/changelog.json):

```sh
python3 scripts/generate-changelog.py
python3 scripts/generate-changelog.py --check
```

To sync merged PRs and releases automatically from `Boardtape/boardtape` (including PRs opened from Claude Code), follow [`docs/changelog-automation/SETUP.md`](docs/changelog-automation/SETUP.md).

## Licensing & Brand Identity

- This static website repository is licensed under the **MIT License** ([`LICENSE`](LICENSE)).
- Self-hosted fonts in `public/assets/fonts/` (`Overused Grotesk` and `Commit Mono`) are distributed under the **SIL Open Font License 1.1** (`public/assets/fonts/OFL-ATTRIBUTION.txt`).
- The **Boardtape** application (`Boardtape/boardtape`) is licensed under **`AGPL-3.0-or-later`**. The Boardtape name and `16×20` segmented pixel logomark remain project identity marks.
- Downloadable marks, outlined lockups, Home Assistant / Music Assistant assets, and the brand kit bundle are published at [`public/brand/`](public/brand/index.html) (`https://boardtape.org/brand/`) and generated from `scripts/generate-brand-assets.py`:

```sh
python3 scripts/generate-brand-assets.py
```

- Social banners, link-preview cards, and the README hero in `public/assets/img/` are generated from `scripts/generate-youtube-assets.py` and `scripts/generate-social-assets.py` (sharing tokens, font loading, the pixel mark, and cassette drawing via `scripts/social_assets_common.py`, with waveform cell data in `scripts/social_waveforms.py`):

```sh
python3 scripts/generate-youtube-assets.py
python3 scripts/generate-social-assets.py
```
