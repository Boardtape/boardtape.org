---
name: "Boardtape"
description: "Broadcast LCD Putty & Cobalt visual system for Boardtape, a self-hosted live performance archiver."
colors:
  broadcast-cobalt: "oklch(0.470 0.190 262)"
  pressed-cobalt: "oklch(0.395 0.185 262)"
  cobalt-ink: "oklch(0.975 0.006 115)"
  cobalt-cue-highlight: "oklch(0.845 0.045 256)"
  cobalt-on-hardware: "oklch(0.720 0.155 258)"
  cobalt-bay-deep: "oklch(0.370 0.175 262)"
  cobalt-muted-ink: "oklch(0.910 0.025 255)"
  ready-green: "oklch(0.440 0.125 148)"
  ready-led-hardware: "oklch(0.770 0.145 148)"
  dot-matrix-putty: "oklch(0.905 0.018 115)"
  recessed-lcd-panel: "oklch(0.840 0.024 118)"
  bright-index-sheet: "oklch(0.945 0.012 114)"
  matte-rack-bay: "oklch(0.160 0.015 125)"
  terminal-well-deep: "oklch(0.115 0.012 125)"
  graphite-olive-ink: "oklch(0.190 0.020 125)"
  secondary-body-ink: "oklch(0.390 0.020 125)"
  timecode-muted-ink: "oklch(0.450 0.018 125)"
  hardware-silkscreen-ink: "oklch(0.920 0.014 115)"
  hardware-metadata-ink: "oklch(0.710 0.016 118)"
  hairline-rule: "oklch(0.695 0.022 118)"
  hardware-rule: "oklch(0.295 0.016 125)"
typography:
  hero:
    fontFamily: "Overused Grotesk, ui-sans-serif, system-ui, -apple-system, \"Segoe UI\", Roboto, Helvetica, Arial, sans-serif"
    fontSize: "clamp(2.35rem, 1.35rem + 3.8vw, 5.15rem)"
    fontWeight: 800
    lineHeight: 0.98
    letterSpacing: "-0.028em"
  h2:
    fontFamily: "Overused Grotesk, ui-sans-serif, system-ui, -apple-system, \"Segoe UI\", Roboto, Helvetica, Arial, sans-serif"
    fontSize: "clamp(1.65rem, 1.15rem + 1.8vw, 2.85rem)"
    fontWeight: 800
    lineHeight: 1.08
    letterSpacing: "-0.028em"
  h3:
    fontFamily: "Overused Grotesk, ui-sans-serif, system-ui, -apple-system, \"Segoe UI\", Roboto, Helvetica, Arial, sans-serif"
    fontSize: "clamp(1.15rem, 1.02rem + 0.5vw, 1.45rem)"
    fontWeight: 700
    lineHeight: 1.22
    letterSpacing: "0em"
  lead:
    fontFamily: "Overused Grotesk, ui-sans-serif, system-ui, -apple-system, \"Segoe UI\", Roboto, Helvetica, Arial, sans-serif"
    fontSize: "clamp(1.0625rem, 0.98rem + 0.35vw, 1.3125rem)"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0em"
  body:
    fontFamily: "Overused Grotesk, ui-sans-serif, system-ui, -apple-system, \"Segoe UI\", Roboto, Helvetica, Arial, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.58
    letterSpacing: "0em"
  code:
    fontFamily: "Commit Mono, ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, \"Liberation Mono\", monospace"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.6
    letterSpacing: "0em"
    fontFeature: "\"tnum\" 1"
  stamp:
    fontFamily: "Commit Mono, ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, \"Liberation Mono\", monospace"
    fontSize: "0.75rem"
    fontWeight: 400
    lineHeight: 1.58
    letterSpacing: "0.07em"
    fontFeature: "\"tnum\" 1"
rounded:
  none: "0px"
spacing:
  space-1: "0.25rem"
  space-2: "0.5rem"
  space-3: "0.75rem"
  space-4: "1rem"
  space-5: "1.5rem"
  space-6: "2rem"
  space-8: "3rem"
  space-10: "4rem"
  space-12: "5.5rem"
  space-16: "7.5rem"
components:
  button-primary:
    backgroundColor: "{colors.broadcast-cobalt}"
    textColor: "{colors.cobalt-ink}"
    typography: "{typography.stamp}"
    rounded: "{rounded.none}"
    padding: "0.75rem 1.25rem"
    height: "2.875rem"
  button-primary-hover:
    backgroundColor: "{colors.pressed-cobalt}"
    textColor: "{colors.cobalt-ink}"
  button-secondary:
    backgroundColor: "{colors.bright-index-sheet}"
    textColor: "{colors.graphite-olive-ink}"
    typography: "{typography.stamp}"
    rounded: "{rounded.none}"
    padding: "0.75rem 1.25rem"
    height: "2.875rem"
  button-secondary-hover:
    backgroundColor: "{colors.graphite-olive-ink}"
    textColor: "{colors.bright-index-sheet}"
  button-hardware-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.hardware-silkscreen-ink}"
    typography: "{typography.stamp}"
    rounded: "{rounded.none}"
    padding: "0.75rem 1.25rem"
    height: "2.875rem"
  button-hardware-ghost-hover:
    backgroundColor: "{colors.hardware-silkscreen-ink}"
    textColor: "{colors.matte-rack-bay}"
  copy-button:
    backgroundColor: "{colors.matte-rack-bay}"
    textColor: "{colors.hardware-silkscreen-ink}"
    typography: "{typography.stamp}"
    rounded: "{rounded.none}"
    padding: "0.55rem 0.9rem"
    height: "2.375rem"
  copy-button-copied:
    backgroundColor: "{colors.ready-led-hardware}"
    textColor: "{colors.matte-rack-bay}"
  filter-button:
    backgroundColor: "{colors.bright-index-sheet}"
    textColor: "{colors.graphite-olive-ink}"
    typography: "{typography.stamp}"
    rounded: "{rounded.none}"
    padding: "0.45rem 0.9rem"
    height: "2.375rem"
  filter-button-active:
    backgroundColor: "{colors.broadcast-cobalt}"
    textColor: "{colors.cobalt-ink}"
  header-bar:
    backgroundColor: "{colors.dot-matrix-putty}"
    textColor: "{colors.graphite-olive-ink}"
    height: "3.5rem"
  specimen-plate:
    backgroundColor: "{colors.bright-index-sheet}"
    textColor: "{colors.graphite-olive-ink}"
    rounded: "{rounded.none}"
  chapter-row:
    backgroundColor: "{colors.bright-index-sheet}"
    textColor: "{colors.graphite-olive-ink}"
    padding: "0.5rem 1rem"
    height: "2.75rem"
  chapter-row-active:
    backgroundColor: "{colors.cobalt-cue-highlight}"
    textColor: "{colors.graphite-olive-ink}"
  hardware-bay:
    backgroundColor: "{colors.terminal-well-deep}"
    textColor: "{colors.hardware-silkscreen-ink}"
    rounded: "{rounded.none}"
  roadmap-bay:
    backgroundColor: "{colors.cobalt-bay-deep}"
    textColor: "{colors.cobalt-ink}"
    rounded: "{rounded.none}"
    padding: "2rem"
  spec-table:
    backgroundColor: "{colors.bright-index-sheet}"
    textColor: "{colors.secondary-body-ink}"
    rounded: "{rounded.none}"
  timecode-rail:
    backgroundColor: "{colors.dot-matrix-putty}"
    textColor: "{colors.timecode-muted-ink}"
    width: "clamp(2.5rem, 3.4vw, 3.75rem)"
---

# Design System: Boardtape

## Overview

**Creative North Star: "The Broadcast Rack & Liner Sheet"**

Boardtape's visual system translates the physical discipline of live broadcast audio—warm studio hardware chassis, writable console label tape, stepped LCD meters, and ruled archival liner sheets—into a zero-shadow web interface built with plain CSS custom properties. Its name carries two live-music meanings: a direct front-of-house soundboard recording and the low-tack paper tape engineers use to label console channels cleanly without leaving residue. Every surface, rule, and stamp honors that utilitarian precision rather than mimicking consumer music-streaming spectacle.

The aesthetic rejects three common visual traps: glossy consumer streaming UI (no pill buttons, rounded cards, blurred album-art backdrops, or neon gradients), soft SaaS polish (no drop shadows, glassmorphism, floating cards, or bouncy spring animations), and retro-novelty skeuomorphism (no photorealistic woodgrain, fake brushed metal, CRT scanlines, or grunge textures). Contrast comes strictly from calibrated OKLCH value steps, structural 1px and 2px ink rules, crisp 4px pixel geometry, and disciplined tabular typography.

**Key Characteristics:**
- Warm **Broadcast LCD Putty** archival canvases alternating with **Broadcast Cobalt** identity bands and inverted **Matte Rack Bay** hardware sections.
- Universal square geometry (0px corner radius) framed by 1px internal hairlines and 2px heavy structural borders.
- Zero drop shadows, blurs, or translucent glass surfaces; depth emerges purely from stepped tonal fills.
- Two self-hosted SIL OFL 1.1 typefaces: **Overused Grotesk** for bold display and readable prose, paired with **Commit Mono** for tabular timecodes, stamps, and CLI readouts.
- Tactile, mechanical motion using snapped easing (`cubic-bezier(0.16, 1, 0.3, 1)`), discrete 4-step meter transitions, and 12-step cassette reel rotation—collapsed cleanly under `prefers-reduced-motion: reduce`.

## Tagline

**Bring the show home.**

- **Exact spelling:** Capital `B`, everything else lowercase, ending with a period (`Bring the show home.`). Keep the exact same casing and punctuation inside social titles such as `Boardtape: Bring the show home.`.
- **Never stands alone:** Always pair the tagline with a plain descriptive line explaining that Boardtape is a self-hosted audio archiver for DJ sets, concerts, festival streams, and radio sessions. Because Boardtape keeps audio recordings—it does not sell tickets, stream concerts, or save video—the tagline must not appear without nearby context.
- **History:** Replaces the previous tagline `"Own your live sets."` and its longer forms (`"Not a folder of nameless MP3s."` and `"Not nameless MP3s."`).

## Colors

Boardtape's palette pairs warm olive-tinted hardware putty neutrals with dark graphite-olive ink and a single disciplined **Broadcast Cobalt** signal hue, authored in OKLCH for predictable perceptual contrast (WCAG AA verified in `public/assets/css/tokens.css`). The root sets `color-scheme: light`—Boardtape is light-first with intentional inverted dark hardware bands, not a global dark-mode interface. Text selection (`::selection`) fills with Broadcast Cobalt and Cobalt Ink on light surfaces, inverting to Cobalt Ink fill with Broadcast Cobalt text inside `[data-theme-surface="accent"]` bands.

### Primary
- **Broadcast Cobalt** (`oklch(0.470 0.190 262)` / `#154FC3`): Primary brand mark, primary CTA fills, active cue indicators, active filter states, selection backgrounds, and full-bleed roadmap and ecosystem bands.
- **Pressed Cobalt** (`oklch(0.395 0.185 262)`): Hover and pressed state for Broadcast Cobalt buttons and light-surface cobalt links, and text color for small cobalt text on Recessed LCD Panel (`--bg-subtle`) and Cobalt Cue Highlight (`--accent-subtle`) surfaces to meet WCAG AA (`>= 4.5:1`, ~`6.1:1`).
- **Cobalt Ink** (`oklch(0.975 0.006 115)`): High-contrast foreground text and rules on Broadcast Cobalt surfaces.
- **Cobalt Cue Highlight** (`oklch(0.845 0.045 256)`): Soft active-row highlight inside the interactive Sample Archive Specimen, highlighted pipeline diagram items and steps (`.pipeline-item--accent`, `.pipeline-step--accent`), and active UI showcase screen tabs (`.ui-screen-btn[aria-pressed="true"]`).
- **Cobalt on Hardware** (`oklch(0.720 0.155 258)`): Luminous cobalt links, phase labels, press labels, and keyboard focus outlines on inverted Matte Rack Bay surfaces.
- **Cobalt Bay Deep** (`oklch(0.370 0.175 262)`): Recessed sub-panel fill for roadmap bays, source phase bays, and Home Assistant pack cards inside Broadcast Cobalt bands.
- **Cobalt Muted Ink** (`oklch(0.910 0.025 255)`): Secondary prose and status metadata inside Broadcast Cobalt bands.

### Secondary
- **Ready / Copied Green** (`oklch(0.440 0.125 148)` / `#056426`): Confirmation states on light surfaces, release tags, OK status dots, and active unmuted audio deck toggles.
- **Ready LED on Hardware** (`oklch(0.770 0.145 148)` / `#6DCD7E`): Ready status LED indicator, copied confirmation fill, and topology I/O readouts on inverted Matte Rack Bay surfaces.

### Neutral
- **Dot-Matrix Putty** (`oklch(0.905 0.018 115)` / `#DFE1D4`): Primary page canvas, sticky utility header, timecode margin rail, hero, workflow, and light app tile base.
- **Recessed LCD Panel** (`oklch(0.840 0.024 118)` / `#C9CDBC`): Alternating subtle band wells, footer colophon, specimen topbars, table headers, and empty meter segments.
- **Bright Index Sheet** (`oklch(0.945 0.012 114)` / `#ECEEE4`): Specimen plates, secondary buttons, data table bodies, changelog rows, swatch cards, and dark-tile mark ink.
- **Matte Rack Bay** (`oklch(0.160 0.015 125)` / `#0C0E08`): Inverted dark band surface, hardware bay headers, dark code plates, and dark app tile background.
- **Terminal Well Deep** (`oklch(0.115 0.012 125)`): Recessed interior well for deployment bay panels and topology bays inside Matte Rack Bay sections.
- **Graphite-Olive Ink** (`oklch(0.190 0.020 125)` / `#12150B`): Headlines, primary lockup wordmark, heavy 2px structural boundary rules, and filled meter segments.
- **Secondary Body Ink** (`oklch(0.390 0.020 125)` / `#42473B`): Long-form prose, descriptions, inactive navigation links, and table cell copy.
- **Timecode Muted Ink** (`oklch(0.450 0.018 125)` / `#53574C`): Captions, timestamps, inactive timecode rail ticks, and muted status metadata.
- **Hardware Silkscreen Ink** (`oklch(0.920 0.014 115)` / `#E4E6DB`): Primary text and button outlines on inverted Matte Rack Bay surfaces.
- **Hardware Metadata Ink** (`oklch(0.710 0.016 118)` / `#A0A398`): Secondary copy, keys, and ghost button borders on dark hardware surfaces.
- **Hairline Rule** (`oklch(0.695 0.022 118)`): Internal 1px grid dividers, ledger column separators, and subtle component borders on light putty surfaces.
- **Hardware Rule** (`oklch(0.295 0.016 125)`): Internal 1px and 2px structural dividers inside dark hardware rack bays.

Supporting translucent and specialty tones in code include `--rule-cobalt-hairline` (`oklch(0.975 0.006 115 / 0.34)`), `--pixel-cobalt-grid` (`oklch(0.975 0.006 115 / 0.11)`), `--pixel-watermark` (`oklch(0.190 0.020 125 / 0.055)`), `--pixel-grid-dot` (`oklch(0.190 0.020 125 / 0.11)`), the dark showcase dot grid (`oklch(0.920 0.014 115 / 0.11)`), the lightbox backdrop (`oklch(0.080 0.010 125 / 0.88)`), and the physical writable console label tape strip background (`#F7F7F0`, used in both `.tape-strip` and `.pipeline-tape`).

### Named Rules
**The Three-Surface Cadence Rule.** Every page alternates calmly across light putty bands (Dot-Matrix Putty, Recessed LCD Panel, Bright Index Sheet), uses Broadcast Cobalt strictly for high-commitment identity and roadmap bands, and drops to inverted Matte Rack Bay for CLI, deployment, and press boilerplate blocks. Each surface sets its own focus ring via `[data-theme-surface]`: Broadcast Cobalt on light, Cobalt on Hardware on dark, and Cobalt Ink on cobalt.

**The Cobalt Signal Budget Rule.** Outside full-bleed Cobalt bands, reserve Broadcast Cobalt for primary actions, active selections, cue playheads, and ledger index numbers—never for decorative paragraph borders or competing secondary tags.

**The Recessed Cobalt Contrast Rule.** Small cobalt text on **Recessed LCD Panel** (`--bg-subtle`) or **Cobalt Cue Highlight** (`--accent-subtle`) uses **Pressed Cobalt** (`--accent-hover`) rather than Broadcast Cobalt (`--accent`) so contrast stays above WCAG AA (`~6.1:1` vs. `4.38:1`–`4.44:1`), while structural borders and rules remain Broadcast Cobalt.

## Typography

**Display & Body Font:** Overused Grotesk (`Overused Grotesk, ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`) — a self-hosted variable grotesk (weights 300–900, SIL OFL 1.1) with crisp geometric shoulders and tight display tracking.

**Telemetry & Stamp Font:** Commit Mono (`Commit Mono, ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace`) — a self-hosted mechanical monospace (weights 400 and 700, SIL OFL 1.1) giving timecodes, CUE readouts, CLI commands, and uppercase hardware stamps uniform tabular rhythm.

### Hierarchy
- **Hero** (`800`, `clamp(2.35rem, 1.35rem + 3.8vw, 5.15rem)`, line-height `0.98`, tracking `-0.028em`, max measure `18ch`, `text-wrap: balance`): Subpage thesis headlines. The homepage `.hero__split .hero__title` scales up to `clamp(2.75rem, 1.5rem + 5.2vw, 6.5rem)` (`line-height: 0.96`, `max-width: 11ch`; `clamp(2.25rem, 10.5vw, 2.85rem)` and `0.98` below `540px`) for the two-line tagline lockup.
- **H2** (`800`, `clamp(1.65rem, 1.15rem + 1.8vw, 2.85rem)`, line-height `1.08`, tracking `-0.028em`, max measure `20ch`): Band section headings.
- **H3** (`700`, `clamp(1.15rem, 1.02rem + 0.5vw, 1.45rem)`, line-height `1.22`, tracking `0em`): Card, ledger column, bay, table row group, and changelog entry titles.
- **Lead** (`400`, `clamp(1.0625rem, 0.98rem + 0.35vw, 1.3125rem)`, line-height `1.5`, max measure `60ch`, `text-wrap: pretty`): Hero supporting copy and closing editorial paragraphs.
- **Body** (`400`, `1rem`, line-height `1.58`, max measure `60ch` prose / `46ch` compact): Standard body copy, ledger descriptions, and table cells (`0.9375rem` for dense bay notes, `0.875rem` for card notes).
- **Code** (`400`, `0.875rem`, line-height `1.6`, tabular numerals): CLI snippets, file extensions, inline technical identifiers, and hardware copy rows.
- **Stamp** (`0.75rem`, `0.07em` tracking, uppercase, tabular numerals; `.stamp` sets neither `font-weight` nor `line-height`, inheriting regular weight `400` and `1.58` body line-height): Hardware labels, utility metadata, and stamped indicators. Regular weight (`400`) is kept on `.site-nav__link` and `.footer-col__link` (except `[aria-current="page"]`), `.skip-link`, `.hero__meta-strip`, `.ui-lightbox__counter`, `.ui-lightbox__url`, and unbolded `.stamp` labels such as topbars, metadata keys, and status notes. Bold weight (`700`) is set explicitly on all buttons and controls (`.btn`, `.header-cta`, `.copy-btn`, `.filter-btn`, `.deck-btn`, `.asset-dl-btn`, `.ha-dl-btn`, `.ui-mode-btn`, `.ui-zoom-btn`, `.ui-step-btn`, `.ui-close-btn`, `.ui-screen-btn`), active nav/footer links (`[aria-current="page"]`), `.changelog-entry__link`, and emphasized codes/tags/badges (such as `.ledger-col__code`, `.status-badge`, `.changelog-tag`, `.roadmap-bay__tag`, `.pipeline-col__title`, `.footer-col__heading`, `.arch-split__license-head`, `.bay-readout__label`, `.manifest-row__key`, `.not-found__code`, `.origin-def__num`, `.press-row__label`, `.roadmap-queue__slot`, `.rules-item__num`, `.source-bay__tag`, `.topology-bay__k`, `.type-card__role`, `.grammar-cell__k`, `.ui-controls__meta`, `.ui-lightbox__title`, `.ui-stage__note`, `.ui-window__env`, and `.wave-track__title`). Micro labels inside dense readouts drop to `0.6875rem`.

The uppercase `BOARDTAPE` lockup wordmark uses Overused Grotesk `800` at `0.08em` tracking (`0.9375rem` in the header, `0.06em` in the footer). Inline links set `text-underline-offset: 0.22em` and `text-decoration-thickness: 1px` (`public/assets/css/reset.css`).

### Named Rules
**The Tabular Telemetry Rule.** Always render timecodes, counters, cue indices, table specs, and stamped labels in Commit Mono with `font-variant-numeric: tabular-nums` so columns and live cassette counters never jitter as digits tick.

## Layout

Boardtape uses a full-bleed ruled-band layout rather than a centered floating container. Each `.band` spans 100% width with fluid horizontal gutters (`--gutter-x: clamp(1rem, 2.6vw, 3rem)`), generous vertical padding (`--space-10` standard, `--space-12` on subtle/workflow/interface/roadmap/hardware bands, `--space-8` on hero), and a 2px bottom boundary rule (`--rule-strong-color`, or `--rule-hw-color` on dark bands).

At desktop widths (`>= 1200px`), `.page-shell` splits into a two-column grid (`minmax(0, 1fr) var(--rail-width)`) placing the sticky right-hand **Timecode Margin Rail** (`clamp(2.5rem, 3.4vw, 3.75rem)`) beside `<main>` separated by a 1px hairline rule. Below `1200px`, the rail hides and `<main>` takes full width.

**Asymmetric Split Ratios:**
- **Landing hero (`--split-hero`):** `minmax(0, 1.28fr) minmax(0, 1fr)` (thesis copy + Sample Archive Specimen separated by a 2px vertical rule; stacks below `960px`).
- **Subpage hero (`--split-hero`):** `minmax(0, 1.28fr) minmax(0, 1fr)` on `.subpage-hero__split` and `.brand-hero__split` (copy + manifest specimen; stacks below `960px`).
- **Architecture ledger (`--split-ledger`):** `minmax(0, 0.72fr) minmax(0, 1.28fr)` with a sticky left aside (`top: calc(3.5rem + 3rem)`); stacks below `960px`.
- **Hardware deployment (`--split-quickstart`):** `minmax(0, 0.85fr) minmax(0, 1.15fr)`; stacks below `960px`.
- **Pipeline diagram (`.pipeline-diagram` / `.pipeline-grid`):** `minmax(0, 1fr) minmax(0, 1.7fr) minmax(0, 1fr)`, collapsing to 1 column at `<= 1024px`.
- **Plugin architecture dock (`.arch-dock__bays`):** 4 equal columns on desktop, 2 columns at `<= 1024px`, 1 column at `<= 640px`.
- **Ruled ledger / Source / Topology grids:** 3 equal columns (`repeat(3, minmax(0, 1fr))`), collapsing to 1 column below `960px` (`900px` for asset grids).
- **Swatch grid:** 4 columns on desktop, 2 columns at `<= 1024px`, 1 column at `<= 540px`.

**Spacing Scale (4px base):** `--space-1` (`0.25rem`), `--space-2` (`0.5rem`), `--space-3` (`0.75rem`), `--space-4` (`1rem`), `--space-5` (`1.5rem`), `--space-6` (`2rem`), `--space-8` (`3rem`), `--space-10` (`4rem`), `--space-12` (`5.5rem`), `--space-16` (`7.5rem`). Background dot planes and ruled-line textures align to a `24px` pitch (`--grid-pitch`); the closing origin band (`.band--origin`) renders a `24px` horizontal ink-ruled liner-sheet backdrop (`oklch(0.190 0.020 125 / 0.055)`). Note that `--band-pad-y`, `--band-pad-tight`, `--dur-instant`, `--dur-base`, `--dur-slow`, `--leading-code`, `--pixel-unit`, `--px-depth-bg`, `--px-depth-grid`, `--px-depth-rail`, `--px-max-shift`, `--rule-pixel`, `--space-16`, and `--track-normal` are defined in `tokens.css` as reserved tokens and are never read via `var()` (for instance, `.band` uses `--space-8`, `--space-10`, and `--space-12`).

**Observed Breakpoints:** `1200px` (`min-width`: timecode rail & `.page-shell` two-column activation), `1024px` (`max-width`: swatch grid 2-col, `.pipeline-grid` 1-col, `.arch-dock__bays` 2-col and hides `.arch-dock__bus-split`), `960px` (`max-width`: primary splits, 3-column ledgers/grids, `.arch-diagram-wrap__head` & `.arch-dock__controls`, `.roadmap-deck`, `.ha-grid`, `.origin-split`, `.footer-sitemap` brand row), `900px` (`max-width`: asset, typography & visual grammar grids), `820px` (`max-width`: changelog entry rail), `768px` (`min-width`: brand tag & JS parallax activation), `720px` (`max-width`: mobile 2-row utility header, UI showcase screen strip 2-col, hides `.ui-ha-sidebar`, stacks showcase footer), `640px` (`max-width`: roadmap queue, footer sitemap 1-col, manifest rows, `.pipeline-steps` & `.pipeline-shortcuts`, `.arch-dock__bays` 1-col & `.arch-dock__core-flow` 2-col, hides `.ui-window__env` & `.ui-lightbox__url`), `540px` (`max-width`: compact specimen/bay/HA readouts, swatch grid 1-col, grammar strip 1-col), `480px` (`max-width`: 2×2 console label tape strips `.tape-strip` & `.pipeline-tape`).

## Elevation & Depth

Boardtape is intentionally flat: no drop shadows, no inner shadows, no ambient glows, and no backdrop blurs anywhere in the system. Depth comes strictly from tonal value stepping between adjacent fills framed by sharp 1px and 2px borders:

- **Light tiers:** Recessed LCD Panel (`#C9CDBC`) sits behind Dot-Matrix Putty (`#DFE1D4`), while Bright Index Sheet (`#ECEEE4`) rises slightly above as interactive plates, buttons, and data tables.
- **Dark tiers:** Terminal Well Deep (`oklch(0.115 0.012 125)`) recesses inside Matte Rack Bay (`#0C0E08`) for command wells and topology bays.
- **Cobalt tiers:** Cobalt Bay Deep (`oklch(0.370 0.175 262)`) grounds roadmap, source phase, and ecosystem pack plates inside Broadcast Cobalt (`#154FC3`) bands.

Subtle physical depth is reinforced on desktop (`>= 768px`) by disciplined GPU-only vertical parallax (`transform: translate3d`) on non-content background planes whose depths come from `data-parallax` attributes in the HTML: hero pixel watermark (`0.08`), workflow dot plane (`0.06`), and cobalt grid plane (`0.05`). Vertical travel is hard-clamped to `±44px` by `MAX_SHIFT` in `public/assets/js/main.js` (the matching `--px-depth-bg`, `--px-depth-grid`, and `--px-max-shift` custom properties in `tokens.css` are reserved and unread at runtime) and zeroed out under `prefers-reduced-motion: reduce`.

### Shadow Vocabulary
- **none** (`box-shadow: none`): Universal across buttons, plates, tables, sticky headers, and bays.

### Named Rules
**The Zero-Shadow Stepping Rule.** Never introduce `box-shadow`, `filter: drop-shadow()`, or `backdrop-filter: blur()` to lift a surface. Express nesting by stepping between surface tokens and framing the seam with a 1px hairline or 2px structural border.

## Shapes

Every interactive control, card, table wrapper, badge, tag, and button uses strict 0px corner radii (`--radius-none`). Visual hierarchy relies on rule weight contrast rather than rounding:

- **Hairline rules (`1px`):** Internal column dividers, ledger rows, table cell seams, metadata strips, inline `<code>` plates, and secondary tag frames.
- **Heavy structural rules (`2px`):** Band boundaries, outer frames for specimen plates, hardware bay panels, cobalt roadmap bays, data table shells, primary/secondary buttons, and sticky header bottom edge.
- **Pixel grid (`4px`, `--pixel-unit`):** Crisp-edge stepped geometry (`shape-rendering="crispEdges"`, `image-rendering: pixelated`) unifies the `16×20` Boardtape `B` logomark, 16-segment LCD progress meter (`3px` gaps, `10px` segment height), soundboard/audience waveform bars, and 12-step cassette reel animation.

### Named Rules
**The Zero-Radius Hardware Rule.** Keep every box, button, badge, input, and media plate at `border-radius: 0px`. When marking the brand icon or waveforms, align coordinates to integer pixel units with crisp edges rather than antialiasing or rounding corners.

## Components

Machined hardware plates with zero-radius rules and stepped, mechanical feedback.

### Buttons
- **Primary Button (`.btn--primary`):** Broadcast Cobalt fill, Cobalt Ink uppercase Commit Mono stamp text (`0.75rem`, `700`, `0.07em` tracking), 2px Cobalt border, `0px` radius, `0.75rem 1.25rem` padding, `2.875rem` min-height. Hover shifts cleanly to Pressed Cobalt (`--accent-hover`) and nudges trailing diagonal arrow icons `translate(2px, -2px)`.
- **Secondary Button (`.btn--secondary`):** Bright Index Sheet fill, Graphite-Olive Ink text, 2px Graphite-Olive Ink border, matching geometry. Hover inverts to Graphite-Olive Ink fill with Bright Index Sheet text.
- **Hardware & Hardware Ghost Buttons (`.btn--hardware`, `.btn--hardware-ghost`):** Dark-band counterparts matching button geometry; ghost buttons keep a transparent fill with a 2px Hardware Metadata Ink border and invert to Hardware Silkscreen Ink fill with Matte Rack Bay text on hover.
- **Copy-to-Clipboard Button (`.copy-btn`, `.copy-btn--light`):** Compact `2.375rem` min-height (`2.125rem` on light swatch cards), `0.55rem 0.9rem` padding, 1px border, Commit Mono stamp label. Hover inverts fill/text; copied state (`[data-copied="true"]`) flips to Ready LED on Hardware (dark) or Ready / Copied Green (light) for `1800ms` with screen-reader live announcement.
- **Download Button (`.asset-dl-btn`, `.ha-dl-btn`):** Compact `2.375rem` / `2.25rem` min-height, 1px border, `0.5rem 0.875rem` padding, inverting to Broadcast Cobalt on light cards or Cobalt Ink on Cobalt pack rows.

### Filter Bar, Status Badges & Stamps
- **Filter Buttons (`.filter-btn`):** Square `2.375rem` min-height buttons (`0.45rem 0.9rem` padding, 1px Graphite-Olive border, Bright Index Sheet fill). Hover inverts to Graphite-Olive Ink; active (`[aria-pressed="true"]`) switches to Broadcast Cobalt fill with Cobalt Ink text.
- **Brand Tag (`.brand-tag`):** Recessed LCD Panel fill, 1px Hairline Rule border, Secondary Body Ink `0.6875rem` mono stamp (`0.18rem 0.45rem` padding); shown at `>= 768px`.
- **Status Badges (`.status-badge`):** Inline Commit Mono label (`0.75rem`, `700`) with a square `6px × 6px` LED indicator (`--status-ok` for OK, `--accent` for accent, hollow 2px square for partial, `--ink-muted` for muted).
- **Changelog Tags (`.changelog-tag`):** Compact bordered `0.6875rem` mono chips (`0.15rem 0.45rem` padding) on Dot-Matrix Putty; `Release` uses Ready Green border/text, `Preview` uses Broadcast Cobalt, `Pre-release` uses Graphite-Olive Ink.

### Sticky Utility Header & Timecode Margin Rail
- **Utility Header (`.site-header`):** Sticky full-bleed `3.5rem` minimum bar on Dot-Matrix Putty with a 2px bottom boundary rule. Three-column CSS grid (`auto 1fr auto`) divided by 1px Hairline Rule gaps: brand cell (`24×30` pixel mark + `BOARDTAPE` + tag), horizontally scrollable primary nav with 2px Cobalt active underline, and full-height Bright Index Sheet GitHub CTA that fills Cobalt on hover. Wraps to 2 rows at `<= 720px`.
- **Timecode Margin Rail (`.timecode-rail`):** Desktop-only (`>= 1200px`) sticky vertical navigation rail running down the right edge beside `<main>`. Displays tabular timecode ticks (`0.6875rem`) adapting to each page's section count and cadence (`00:00`–`04:30` at 30s steps on `/`; `00:00`–`02:00` through `00:00`–`05:00` at 1m steps on subpages), paired with horizontal tick marks (`10px × 2px`); active tick (`aria-current="location"`) widens to `16px` and turns bold Broadcast Cobalt.

### Sample Archive Specimen (Signature Component)
A framed archival index plate (`.specimen`) showcasing a live set's metadata, cue position, and chapter navigation. Outer 2px Graphite-Olive border on Bright Index Sheet with a Recessed LCD Panel topbar (`8px × 8px` Cobalt LED), two-column header with bold Cobalt timecode (`1.375rem`), a 16-segment LCD progress meter (`.specimen__meter`, `10px` tall blocks transitioning via `steps(4, end)` with Cobalt playhead `.is-head`), interactive chapter rows (`.chapter-btn`, `2.75rem` min-height, Cobalt Cue Highlight with Pressed Cobalt `.chapter-btn__time` when `[aria-pressed="true"]`), and a two-column Recessed LCD Panel readout strip.

### Pipeline Diagram
A three-column ingestion diagram (`.pipeline-diagram`) framed in 2px Graphite-Olive on Bright Index Sheet with a Recessed LCD Panel topbar (`8px × 8px` Cobalt LED) and footer (`--status-ok` check mark). Its `.pipeline-grid` (`minmax(0, 1fr) minmax(0, 1.7fr) minmax(0, 1fr)`, collapsing to 1 column at `<= 1024px`) pairs input items, a Broadcast Cobalt–headed durable processing core containing a 5-column `.pipeline-steps` job bar (2 columns at `<= 640px`), a 2-column `.pipeline-shortcuts` strip, and a 4-cell `#F7F7F0` `.pipeline-tape` output strip (wrapping `2×2` at `<= 480px`), and Ready-Green delivery outputs. Accented items and steps (`.pipeline-item--accent`, `.pipeline-step--accent`) fill with Cobalt Cue Highlight and use Pressed Cobalt text.

### Plugin Architecture Dock
A stacked hardware diagram (`.arch-dock`) inside `#architecture`, framed in 2px Graphite-Olive on Bright Index Sheet with a Recessed LCD Panel topbar and bottom `.arch-dock__legend`. From top to bottom it renders a 3-column Control Surface (`.arch-dock__controls`, 1 column at `<= 960px`), a Broadcast Cobalt Durable Core spine (`.arch-dock__core`, `data-theme-surface="accent"`, 4 Cobalt Bay Deep steps wrapping `2×2` at `<= 640px`), a desktop-only directional split bus (`.arch-dock__bus-split`, hidden at `<= 1024px`), and four 2px dashed-border `.arch-bay` plugin sockets (4 columns desktop, 2 at `<= 1024px`, 1 at `<= 640px`; Broadcast Cobalt for inbound `.arch-bay--in`, Ready Green for outbound `.arch-bay--out`) containing solid 1px built-in `.arch-chip` plates and dashed `.arch-chip--sdk` future/community chips.

### Film Band
- **Standalone Film Band (`#film`, `.band--hardware.band--film`):** Matte Rack Bay band (`data-theme-surface="dark"`) presenting a centered `16:9` Broadcast Rack monitor plate (`.film`, `2px` `--rule-hw-frame` border, `0px` square corners, `--bg-hardware-deep` fill) sized to fit cleanly inside a `1440×900` viewport. A compact `.film__topbar` (`8px × 8px` `--accent-on-hardware` LED, reel stamp, duration) sits above the `.film__stage`, with a ruled `.film__caption` strip below it. Videos use native browser `controls` and `preload="none"` (no autoplay, no download until play). With JavaScript enabled, `.film__play` stays transparent at rest (subtle hover/focus tint only) with a centered translucent `104×104px` (`68×68px` below `540px`) hardware play square `.film__play-badge` (`oklch(0.115 0.012 125 / 0.68)` fill, `2px` `--accent-ink` border, `0px` radius, zero blur, white `▶` icon with visually hidden `.film__play-label`), snapping to Broadcast Cobalt (`--accent`) on hover/focus and expanding to show `Loading…` when `aria-busy="true"`. It also provides an external `:focus-visible` ring on the `.film` plate, replay state, and coordinates audio with sibling films and the footer cassette deck. Below the plate sits a machined `<details class="film__text">` disclosure button (`>= 44px`, rotating SVG chevron) opening a ruled liner-note panel.
- **Walkthrough Film Section (`.film-section` / `.film-items` / `.film-item`):** Separated from `.ui-showcase` by a `2px` top rule and `.film-section__head` (`Watch both setups.`), with a `1px` hairline rule between `#film-own-server` and `#film-home-assistant`. Each `.film-item` centers at `#film`'s exact plate width (`clamp(20rem, calc((100svh - 25rem) * 16 / 9), 64rem)`) and stacks top-to-bottom across all viewports: a `.film-item__head` block (`<h4>` + summary), a light-theme monitor plate (`--rule-strong-color` border, `--bg-subtle` topbar, `--accent` LED, lazy-loaded `data-poster`), and a `.film-item__actions` row placing the `<details class="film__text">` transcript disclosure (left) inline with the external `target="_blank" rel="noopener noreferrer"` install button (`.film-item__cta` with `.icon-arrow`, right-aligned and flush with the plate edge). When expanded, the transcript panel spans the full plate width cleanly below both buttons; below `600px`, `.film-item__actions` stacks the install CTA beneath the transcript disclosure. Each `.film-item[id]` sets `scroll-margin-top: calc(var(--scroll-offset) + var(--space-4))` (and `--scroll-offset` grows to `6.25rem` at `<= 720px` for the two-row mobile header).

### UI Showcase & Lightbox
An interactive screenshot browser (`.ui-showcase`) paired with mode toggle buttons (`.ui-mode-btn`, `2.625rem` min-height, 2px border, Broadcast Cobalt fill when `[aria-pressed="true"]`). The 2px Graphite-Olive `.ui-showcase` plate on Bright Index Sheet features a Recessed LCD Panel topbar (Cobalt LED, counter, `.ui-zoom-btn`), a flex `.ui-screen-strip` tab bar (2-column grid at `<= 720px`; active `.ui-screen-btn` uses Cobalt Cue Highlight fill, Pressed Cobalt text, and a 2px Broadcast Cobalt bottom border), and a caption/step footer (`.ui-step-btn`). Inside, `.ui-stage` (`data-theme-surface="dark"`) frames a `16 / 10` `.ui-window` (`max-width: 68rem`, border `oklch(0.450 0.018 125)` shifting to Cobalt on Hardware on hover) over a Matte Rack Bay dot plane (`oklch(0.920 0.014 115 / 0.11)` at `24px` pitch). Clicking `.ui-stage__trigger` opens `dialog.ui-lightbox` (`data-theme-surface="dark"`, `min(96vw, 1480px)`, `oklch(0.080 0.010 125 / 0.88)` backdrop, `ArrowLeft`/`ArrowRight` stepping). Home Assistant Ingress window frames (`data-ui-frame="ha-light"` and `data-ui-frame="ha-dark"`, `.ui-ha-sidebar`, hidden at `<= 720px`) use Home Assistant's own hex colors (`#FFFFFF`, `#3C4043`, `#E0E0E0`, `#03A9F4`, `#E5F5FD`, `#01579B` for light; `#1C1C1C`, `#E1E1E1`, `#262626`, `#03A9F4`, `#232A32`, `#4FC3F7` for dark) on purpose to depict the host interface accurately. Screen buttons set `data-ha-item` (`boardtape` or `music-assistant`) to select the active highlighted item in `.ui-ha-sidebar`.

### Hardware Deployment Bay & Cobalt Roadmap Bay
- **Hardware Bay (`.bay-panel`):** Terminal Well Deep fill with an unpadded outer shell and 2px Hardware Rule border so full-bleed rows sit flush edge-to-edge: Matte Rack Bay header with `8px × 8px` Ready LED (`--status-ok-hw`), copyable CLI row (`.bay-copy-row`), and padded interior `.bay-panel__body` (`1.5rem 1rem`) containing the dashed readout placeholder box (`.bay-readout`) and 2-column spec grid (`.bay-spec-grid`).
- **Cobalt Roadmap & Source Bays (`.roadmap-bay`, `.source-bay`):** Cobalt Bay Deep fill framed by a 2px Cobalt Ink border with crisp pixel icons, phase tags on Broadcast Cobalt fill, and hairline-ruled footer I/O lines.

### Ruled Spec Tables & Ledgers
- **Spec Table (`.table-scroll` / `.spec-table`):** Horizontal scroll container with 2px Graphite-Olive border on Bright Index Sheet (`min-width: 48rem`), sticky left row-header column (`position: sticky; left: 0`), Recessed LCD Panel thead, and row hover stepping back to Dot-Matrix Putty.
- **Ledgers (`.ledger-3col`, `.arch-rows`, `.changelog-list`):** Edge-to-edge hairline-divided rows and columns with zero card margins; changelog entries pair a left metadata rail (`12–15.5rem`) with right-side summary, highlights, and underlined uppercase links.

### Footer Cassette Deck (Signature Component)
Centered inside the Recessed LCD Panel footer (`.cassette-deck`, max-width `54rem`) beneath a hairline divider: full-width inline SVG cassette with dual reels rotating via `steps(12, end)` when `[data-playing="true"]`, paired with transport controls (`Sound`, `Play/Pause`, `Side A/B`), a 5-bar stepped VU meter (`.deck-vu`, bars 1–4 Cobalt, bar 5 Ready Green), and a live Commit Mono `HH:MM:SS` counter. Unmuted audio toggle (`#cassette-sound[aria-pressed="true"]`) highlights in Ready / Copied Green.

### Console Label Tape & Waveform Reference (Editorial Motif)
Inside the closing `.band--origin` section on `/`, crisp-edge SVG waveforms compare a dry front-of-house soundboard feed (Broadcast Cobalt) against an audience bootleg (Timecode Muted Ink), paired with a `#F7F7F0` writable console label tape strip (`.tape-strip`) divided by `1px dashed` hairline seams into four channels (`01`–`04`, highlighting `FOH L/R` in Broadcast Cobalt; wraps `2×2` at `<= 480px`).

### System Chrome & Focus/Motion States Across All Components
Root scrollbars use `scrollbar-width: thin` tinted with Timecode Muted Ink over Recessed LCD Panel (`reset.css`). The keyboard `.skip-link` sits fixed off-screen until focused, landing at `top: var(--space-3); left: var(--gutter-x)` in Broadcast Cobalt with Cobalt Ink text. Most interactive controls show a crisp `2px solid` focus-visible outline (`offset: 2px`; `-2px` on `.timecode-tick`) switching automatically via `[data-theme-surface]`: Broadcast Cobalt on light putty, Cobalt on Hardware inside dark bays, and Cobalt Ink inside Cobalt bands. `.ui-stage__trigger:focus-visible` sets its own outline directly (`2px solid var(--accent-on-hardware)`, `outline-offset: -2px`). Transitions use `150ms` snapped easing (`--ease-snap`) or `steps(4, end)` (`--ease-step`) for LCD meters; no animations persist under `prefers-reduced-motion: reduce`.

## Do's and Don'ts

### Do:
- **Do** keep all corner radii at `0px` (`--radius-none`) across buttons, cards, badges, tables, and hardware bays.
- **Do** write **Boardtape** as one word, capitalized, never "Board Tape" or "boardTape".
- **Do** call Boardtape (the software) an **"archiver"**, never "an archive"; reserve **"archive"** for what Boardtape creates (the user's collection of recordings).
- **Do** keep the `16×20` pixel mark sharp using inline SVGs with `shape-rendering="crispEdges"` or integer-scaled PNGs with `image-rendering: pixelated`.
- **Do** match mark variants to surface contrast: Cobalt + Ink or Ink on light putty/white backgrounds; pure white on Matte Rack Bay dark or Broadcast Cobalt surfaces.
- **Do** author and reference colors through the canonical OKLCH tokens in `public/assets/css/tokens.css`, preserving surface-aware focus outlines via `[data-theme-surface]`.
- **Do** apply `font-variant-numeric: tabular-nums` via `.mono` or `.stamp` on all timecodes, counters, cue indices, and dense tabular metrics.
- **Do** step surfaces tonally (`Dot-Matrix Putty`, `Recessed LCD Panel`, `Bright Index Sheet`, `Matte Rack Bay`, `Terminal Well Deep`, `Cobalt Bay Deep`) and separate them with `1px` or `2px` rules.
- **Do** respect `prefers-reduced-motion: reduce` by collapsing durations to `0.01ms` and disabling parallax transforms, reel rotation, and VU meter animation.

### Don't:
- **Don't** add drop shadows, inner shadows, blurs, glassmorphism, or rounded pill chrome (`box-shadow`, `backdrop-filter`, or `border-radius > 0px`).
- **Don't** apply consumer streaming aesthetics (album-art blur backdrops, neon gradients) or retro-novelty skeuomorphism (woodgrain, fake brushed metal, CRT scanlines, grunge textures).
- **Don't** recolor the Boardtape mark to off-brand hues, round its stepped pixel corners, or apply gradients/shadows to it.
- **Don't** use bouncy spring animations or decorative looping motion unrelated to playback telemetry or meter stepping.
- **Don't** dilute Broadcast Cobalt by spraying it across body prose borders or decorative chips inside light putty bands.
- **Don't** omit sticky first-column pinning or horizontal scroll containment (`.table-scroll`) on multi-column spec tables below desktop widths.
- **Don't** hardcode dark-only or cobalt-only focus rings; always let `[data-theme-surface]` adapt `:focus-visible` contrast.
- **Don't** refer to Boardtape (the software) as "an archive" (write *"self-hosted archiver for DJ sets"*, not *"self-hosted archive for DJ sets"*).
