# Project cover originals

The rules every cover follows (canvas, safe zone, style, motion tokens, hover,
performance) are in [SPEC.md](SPEC.md).

Source artwork for the animated project covers on the home page, kept as exported so
changes can be requested against a known file. The covers on the site are inline SVGs
in `index.html`; their animation styles live in `assets/css/covers/`.

What the site adds on top of these files: IDs renamed with a per-cover prefix (so they
can't clash on the page), class names on the animated parts, wrapper groups, and
`xlink:href` → `href`. Nothing else in the artwork is changed.

Note: GitHub Pages publishes this folder too (it's reachable by URL, not linked).

| Cover | Tile in `index.html` | SVG class / ID prefix | Styles | Original in this folder |
|---|---|---|---|---|
| White label eCommerce App | `#project2` | `.wl` / `wl-` | `wl.css` | `wl/white-label.svg` (drawn for the site, from a reference export); stills `white-label-1-blue.svg`, `-2-pink.svg`, `-3-orange.svg` |
| DesignOps | `#project10` | `.ops` / `ops-` | `ops.css` | `ops/designops.svg` (site export, animated) |
| Pantry Design System | `#project1` | `.pds` / `pds-` | `pds.css` | `pds/pantry.svg` (drawn for the site, from a screenshot) |
| Data tool | `#project15` | `.xl` / `xl-` | `xl.css` | `xl/data-tool.svg` (drawn for the site, from an Excel-style reference); stills `data-tool-1-spreadsheet.svg`, `data-tool-2-dashboard.svg` |
| Home energy app | `#project16` | `.nrg` / `nrg-` | `nrg.css` | `nrg/home-energy.svg` (site export, animated; edit it in Figma, see below) |
| AH Compact | `#project4` | `.ah` / `ah-` | `ah.css` | `ah/ah-compact.svg` (site export, animated; edit it in Figma, see below); original `ah/groceries.svg` |
| Not the brief | `#project13` (currently commented out) | `.ntb` / `ntb-` | `ntb.css` | — Built from `not the brief.svg`, not stored yet |
| Cookbook.md | `#project14` | `.cbk` / `cbk-` | `cbk.css` | `cbk/cookbook.svg` (drawn for the site, including the flat tarte tatin) |
| Island Slide Puzzle | `#project5` | `.isl` / `isl-` | `isl.css` | `isl/island.svg` (site export, animated) |
| Digital Sketching | `.portfolio-wrap.craft` | — | `custom.css` | — Photo (`assets/img/portfolio/portfolio-7.jpg`) |
| Handmade wooden lamp | `#project9` | — | `custom.css` | — Photos (`portfolio-9-day.jpg`, `portfolio-9-night.jpg`) |

## Notes per original

- `isl/island.svg` is no longer the raw Figma export: it is the cover as it is on the
  site, exported from `index.html` with `isl.css` embedded, so it animates when opened in
  a browser (hover the "8" block to slide it). Compared with the original artwork, the
  "8" block sits fully on its front grid slot (`translate(64.6 37.7)` on `.eight-wrap`).
  The animated parts: the two lighthouse beams (`.beam-l`, `.beam-r`), the lamp
  (`.lamp`), the sun halo (`.sun-halo`), the "8" block (`.eight-wrap > .eight`), the
  small water waves (`.wave`, added for the site) and the foam (`.foam`, also copied around the "8" block; its wavy edge
  morphs with SMIL).
  Re-export it after changing the cover. The Figma original is in git history
  (commit 8727804).

## Covers drawn for the site

`wl/`, `pds/`, `xl/` and `cbk/` hold covers that were drawn in code, so the version on
the site *is* the original. Each file is that inline SVG exported from `index.html` as a
standalone SVG, with its cover's stylesheet (and `base.css`, for the shared motion tokens) embedded: open it in a browser and it
animates as on the site. Edits should go to `index.html` and `assets/css/covers/`, then
be re-exported here. Note that design tools such as Figma ignore the embedded CSS, so on
import some parts show in their pre-animation state (for example the Cookbook editor's
cover boxes and the Data tool's hidden spreadsheet layers).

## Editing a cover in Figma (AH Compact, Home energy app)

These two covers are drawn in Figma. The standalone SVG is the file you edit; the inline
SVG in `index.html` is the live version.

1. Import `ah/ah-compact.svg` or `nrg/home-energy.svg` into Figma and edit it.
2. Export the frame as SVG with **Include "id" attribute** checked, over the same file
   (or anywhere, then pass the path).
3. Run `python3 assets/covers/import-figma.py ah` (or `nrg`), optionally followed by the
   export's path. It updates the cover in `index.html` and re-runs `export.py`.

Figma keeps the drawing and the layer names but drops the animation (classes, embedded
CSS, SMIL, live text). The script restores it by finding layers by name, so **keep the
names of these layers** (with or without the `ah-`/`nrg-` prefix; Figma's `_2`, `_3`
suffixes on duplicates are fine):

- AH Compact: `todo` (×2), `done`, `c0`–`c2`, `badge`, `ok`, `bar`, `added` (×2, the
  steppers in order), `groceries` (every group inside it lifts on hover), `light` (the
  point of light) and the two lines it runs along, `outbound` then `inbound`.
- Home energy app: `notif`, `area`, `line`, `halo`, `dot`, `tip`, `prog` (×2), `light`
  with `supply` then `redelivery`, `blades` (×2, each turns around the `hub` layer next
  to it), `pill` (×4, each with a `pill_bg` and a `pill_text`).

The pill labels and amounts, and the blades' speeds, are set in the script (`COVERS`),
not taken from Figma. The script stops with a message if a named layer is missing, and
leaves `index.html` unchanged.

## Exporting

All exports come from `index.html` through one script:

```
python3 assets/covers/export.py            # animated exports, one per cover
python3 assets/covers/export.py --stills   # also the stills (needs Google Chrome)
```

- **Animated** (`<folder>/<name>.svg`): the cover's inline SVG with `base.css` and its own
  stylesheet embedded; open it in a browser to see it animate.
- **Stills** (`<name>-1-….svg`, `<name>-2-….svg`, …): for covers whose story has distinct
  stages (Data tool: spreadsheet, dashboard; White label: one per brand). Headless
  Chrome freezes the animation at a moment of the loop and writes the values inline, so
  each file shows one stage. Moments are set in `STILLS` at the top of the script.

Re-run the script after any change to a cover.

## Adding an original

Export from Figma as SVG and save it here under the cover's prefix folder (for example
`ops/designops.svg`), then update the table.
