# Project covers

The animated covers on the home page are inline SVGs in `index.html`, styled and animated
by `assets/css/covers/` (`base.css` for the shared motion tokens, plus one file per
cover). The rules every cover follows are in [SPEC.md](SPEC.md).

This folder holds a standalone export of each cover (with its CSS embedded, so it
animates when opened in a browser) and two scripts:

- `export.py` writes the standalone SVGs from `index.html`;
- `import-figma.py` puts a cover edited in Figma back into `index.html`.

GitHub Pages publishes this folder too: it's reachable by URL, but not linked.

| Cover | Tile | Prefix | Standalone SVG | Edited in |
|---|---|---|---|---|
| Pantry Design System | `#project1` | `pds` | `pds/pantry.svg` | code |
| White label eCommerce App | `#project2` | `wl` | `wl/white-label.svg` + 3 stills | code |
| AH Compact | `#project4` | `ah` | `ah/ah-compact.svg` | Figma |
| Island Slide Puzzle | `#project5` | `isl` | `isl/island.svg` | code |
| DesignOps | `#project10` | `ops` | `ops/designops.svg` | code |
| Not the brief (commented out) | `#project13` | `ntb` | — | code |
| Cookbook.md | `#project14` | `cbk` | `cbk/cookbook.svg` | code |
| Data tool | `#project15` | `xl` | `xl/data-tool.svg` + 2 stills | code |
| Home energy app | `#project16` | `nrg` | `nrg/home-energy.svg` | Figma |

The prefix is the SVG's class (`<svg class="nrg">`), its stylesheet (`nrg.css`), and the
prefix of its IDs and keyframes, so covers can't clash on the page. The two photo tiles,
Digital Sketching (`portfolio-7.jpg`) and the wooden lamp (`#project9`,
`portfolio-9-day.jpg` / `-night.jpg`), are styled in `custom.css`.

## Editing a cover in code

Edit the cover's inline SVG in `index.html` and its stylesheet, then run `export.py`.

## Editing a cover in Figma (AH Compact, Home energy app)

1. Drag `ah/ah-compact.svg` or `nrg/home-energy.svg` into Figma and edit it.
2. Export the frame as **SVG** with **Include "id" attribute** checked, over the same
   file.
3. Run `python3 assets/covers/import-figma.py ah` (or `nrg`). If the export is saved
   somewhere else, add its path. The script optimises the export with SVGO (settings in
   `svgo.config.mjs`; it needs Node and skips this step with a warning without it),
   updates `index.html` and re-runs `export.py`.

Figma ignores the embedded CSS and animations, so the cover shows every state at once
(for example AH's three basket counts overlap), and the point of light is invisible.
This is expected.

The script restores the animation by finding layers **by name**, so keep these names.
The `ah-`/`nrg-` prefix and Figma's `_2` suffix on duplicates don't matter.

- **AH Compact:** `todo` (×2), `done`, `c0`, `c1`, `c2`, `badge`, `ok`, `bar`,
  `added` (×2, milk then tomatoes), `groceries` (each group directly inside lifts on
  hover), `light` and the lines it runs along, `outbound` then `inbound`.
- **Home energy app:** `line`, `area`, `dot`, `halo`, `tip`, `prog` (×2), `light`
  with `supply` then `redelivery`, `blades` (×2, each turns around the `hub` next to
  it), `pill_bg` (×4, the pills' backgrounds: the light fades out behind them).

A line the light runs along can be drawn in several pieces with the same name (for
example broken around the pills): the light follows them in order and crosses the gaps.
The blades' speeds and the light's timing are set in `COVERS` at the top of
`import-figma.py`, not taken from Figma.

If a layer is missing or can't be read, the script stops with a message and leaves
`index.html` unchanged. If every layer is reported missing, the export was made without
"Include id attribute".

## Exporting

```
python3 assets/covers/export.py            # animated exports, one per cover
python3 assets/covers/export.py --stills   # also the stills (needs Google Chrome)
```

Stills freeze a cover at moments of its loop set in `STILLS` (Data tool: spreadsheet,
dashboard; White label: one per brand), for slides or Figma. A file the script didn't
write, such as a Figma export saved there but not imported yet, is kept as
`<name>.edited.svg` instead of being overwritten.

## Adding a cover

Add the inline `<svg class="<prefix>">` to its tile in `index.html` and its stylesheet in
`assets/css/covers/`, then add it to `COVERS` in `export.py`. To edit it in Figma later,
also add it to `COVERS` in `import-figma.py`.
