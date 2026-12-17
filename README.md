# boardtape.org

Standalone static marketing site for **[Boardtape](https://github.com/Boardtape/boardtape)**, an open-source, self-hosted live performance archive for DJ sets, concerts, festival streams, and radio sessions.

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

## Populating Phase 1 Quick Start Commands

Quick Start CLI snippets are intentionally deferred until Phase 1 ships. When ready, update the `#phase-1-quickstart` hardware bay panel in `public/index.html`. The copy-to-clipboard button behavior (`[data-copy]` in `public/assets/js/main.js`) is already wired and ready to reuse.

## Licensing & Brand Identity

- This static website repository is licensed under the **MIT License** ([`LICENSE`](LICENSE)).
- Self-hosted fonts in `public/assets/fonts/` (`Overused Grotesk` and `Commit Mono`) are distributed under the **SIL Open Font License 1.1** (`public/assets/fonts/OFL-ATTRIBUTION.txt`).
- The **Boardtape** application (`Boardtape/boardtape`) is licensed under **`AGPL-3.0-or-later`**. The Boardtape name and `16×20` segmented pixel logomark remain project identity marks.
- Downloadable marks, outlined lockups, Home Assistant / Music Assistant assets, and the brand kit bundle are published at [`public/brand/`](public/brand/index.html) (`https://boardtape.org/brand/`) and generated from `scripts/generate-brand-assets.py`:

```sh
python3 scripts/generate-brand-assets.py
```
