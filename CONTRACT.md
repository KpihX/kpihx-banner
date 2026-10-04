# CONTRACT

Public operation surface of `kpihx-banner`. This file is the source of truth for
external behaviour: anything not described here is internal and may change.

## CLI

Entry point: `kpihx-banner` (`src/kpihx_banner/cli.py`, exposed as `main`).

```
kpihx-banner [SELECTORS...] [--out DIR] [--svg]
kpihx-banner banners [SELECTORS...] [--out DIR] [--svg]
kpihx-banner logos
```

| Element | Type | Default | Meaning |
|---------|------|---------|---------|
| `SELECTORS` | `list[str]` | `[]` | Variant numbers (`6`, `06`) or name fragments (`expedition`). Empty means every variant. |
| `--out`, `-o` | `path` | `assets/outputs` | Directory receiving the PNGs. Created if absent. |
| `--svg` | `flag` | off | Also write `<variant>.svg` next to the PNGs. |

`kpihx-banner` with no subcommand is equivalent to `kpihx-banner banners`.

## Output contract

For each selected variant `<nn>_<name>`:

| File | Size | Guarantee |
|------|------|-----------|
| `<nn>_<name>.png` | 1584 x 396 | LinkedIn banner, 1x |
| `<nn>_<name>@2x.png` | 3168 x 792 | LinkedIn banner, 2x, this is the upload |
| `<nn>_<name>.svg` | 1584 x 396 viewBox | only with `--svg`, editable source |
| `00_planche.png` | 2-up contact sheet | only when more than one variant is rendered |

Guarantees:

- Rasterisation is deterministic: the same source and the same assets produce
  byte-identical PNGs (the only stochastic input, the film grain, is seeded).
- A missing milestone logo never fails the run: the slot renders empty and the
  id is listed in the startup notice and by `kpihx-banner logos`.
- Exit code `0` on success, `1` when the selector matches no variant.

## Asset contract

`find_logo(id)` resolves, in order, `assets/inputs/logos/<id>.{svg,png,jpg,webp}`.
Ids come from `MILESTONES` in `src/kpihx_banner/kit.py`.

Raster logos are auto-trimmed and scaled into their slot, so no manual cropping
is required. SVG logos are read for their `viewBox` aspect ratio.

`assets/inputs/kpihx-labs_logo.png` and `assets/data/naturalearth_lowres.shp` are
mandatory: the bulb art and the map variants fail without them.

## Environment

No network access, no API key, no GPU. CPU only, ~40 s for the ten variants plus
the contact sheet on 22 cores. Fonts are resolved from a candidate list in
`config.py`, first existing wins.

## Not part of the contract

- The exact glyph layout of a variant (visual taste, not API).
- The set of labels in the Docling-style block classification, which is internal
  to the renderer.
- The `resvg` version: output is stable across the 0.x line but not guaranteed
  byte-identical across major versions.
