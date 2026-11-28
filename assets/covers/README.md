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

## Editing a cover in Figma

How to change the artwork of the **AH Compact** and **Home energy app** covers in Figma,
then put it back on the site with its animation.

- The **inline SVG in `index.html`** is the live cover.
- The **standalone SVG** in this folder is the file you open in Figma:
  `ah/ah-compact.svg` or `nrg/home-energy.svg`.
- **`import-figma.py`** takes what Figma exports, restores the animation and updates
  `index.html` and the standalone SVG.

### The loop

1. **Open in Figma.** Drag `ah/ah-compact.svg` or `nrg/home-energy.svg` onto the canvas.
   It comes in as an 800 × 500 frame.
2. **Edit** the artwork. Keep the names of the layers listed below.
3. **Export.** Select the frame, then in the Export panel choose **SVG**, open the
   settings (…) and check **Include "id" attribute**. Save it over the same file
   (`ah/ah-compact.svg` or `nrg/home-energy.svg`).
4. **Import.** From the repository root:

   ```
   python3 assets/covers/import-figma.py ah     # or nrg
   ```

   If you saved the export somewhere else, add its path:
   `python3 assets/covers/import-figma.py nrg ~/Downloads/home-energy.svg`.
5. **Check** the page in a browser (Live Server), then commit `index.html` and the
   standalone SVG.

The script also re-runs `export.py`, so the standalone SVG is rewritten from
`index.html` and is ready for the next round.

### What you'll see in Figma

Figma ignores the CSS and animations embedded in the SVG, so the cover shows every state
of the animation at once. This is expected:

- **AH Compact:** the basket counts `0/2`, `1/2` and `2/2` overlap; "Free delivery from 2
  items" and "Free delivery unlocked" overlap; both steppers show.
- **Both covers:** the point of light (`light`) is invisible, with its opacity at 0. It
  sits at the top left corner, because its position comes from the animation.

### Layers the script relies on

The script finds the animated parts **by layer name**. Keep these names. Two variations
are fine:

- the cover prefix can be there or not (`nrg-halo` or `halo`);
- Figma's suffix for duplicates (`prog_2`, `pill_bg_3`) is ignored.

#### AH Compact (`ah`)

| Layer | What it does |
|---|---|
| `todo` (×2) | "Free delivery from 2 items" and its group: shown before the order is complete |
| `done` | "Free delivery unlocked": shown once the order is complete |
| `c0`, `c1`, `c2` | Basket count 0/2, 1/2, 2/2 |
| `badge` | Count badge: pops on each change |
| `ok` | Check mark: scales in |
| `bar` | Free-delivery progress bar: fills up |
| `added` (×2) | The two steppers (− 1 +), in order: milk, then tomatoes |
| `groceries` | Every group directly inside it lifts on hover |
| `light` | The point of light |
| `outbound`, `inbound` | The two lines the light runs along, in that order |

#### Home energy app (`nrg`)

| Layer | What it does |
|---|---|
| `notif` | "New reading" notification: slides down |
| `line` | Usage line: draws itself |
| `area` | Area under the line: fades in |
| `dot`, `halo` | Today's point on the chart and its pulse |
| `tip` | Tooltip above today's point |
| `prog` (×2) | Stat bars: fill up |
| `light` | The point of light |
| `supply`, `redelivery` | The two lines the light runs along, in that order |
| `blades` (×2) | Turbine blades: turn around the `hub` layer in the same group |
| `hub` (×2) | Centre of each turbine (the pivot) |
| `pill` (×4) | Frosted pills, in order: Electricity, Gas, Yearly bill, To the grid |
| `pill_bg`, `pill_text` | Inside each pill: its background and its text |

### Good to know

- **You can** move, recolour and reshape anything, add or remove layers that aren't
  listed, and move a turbine: its pivot follows the `hub`.
- **New grocery item:** put the group directly inside `groceries` and it lifts on hover
  too.
- **Pill text** (labels and amounts) and the **blades' speeds** are set in the script
  (`COVERS` at the top of `import-figma.py`), not taken from Figma. Figma outlines text on
  export, so the script rebuilds it as live text. A pill should only be moved, not
  rotated or scaled.
- **The motion itself** (timing, easing) is in `assets/css/covers/ah.css` and `nrg.css`.
  The point of light's timing (7 s per line) is in the script.

### If something goes wrong

The script checks everything before it writes. If it stops, `index.html` is unchanged.

| Message | Fix |
|---|---|
| `expected one layer named "hub", found 0` (or another name) | A listed layer was renamed or deleted in Figma. Rename it back and export again. |
| `expected 2 layer(s) named "added", found 1` | A duplicate layer is missing, or one copy was renamed. |
| `pill "…" should only be moved` | A pill was rotated or scaled. Undo that and only move it. |
| `unsupported transform …` or `unsupported path command …` | Figma exported something the script can't read on a light line or hub (for example an arc). Redraw that line as straight segments and curves. |
| Every layer is reported missing, starting with the first in the list | The export was saved without **Include "id" attribute**. Export again with it checked. |

When it works, the script prints `nrg: cover updated in index.html`, followed by the list
of exported files. Reload the page to see the cover.

### Adding another cover

`import-figma.py` only knows `ah` and `nrg`. To edit another cover in Figma, add an entry
to `COVERS` in the script, with its file, title and the layers its CSS animates.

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
