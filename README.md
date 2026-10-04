# kpihx-banner

Deterministic LinkedIn banner renderer for the KπX journey. Twenty-five art
directions, one command, zero cloud: a lattice of π that spells the name, the
path from Yaoundé to Paris drawn across the frame, and the whole story plugging
into the lit KπX-Labs bulb.

Every variant is generated as SVG, then rasterised with `resvg`, so the output is
sharp at 1x (1584x396) and 2x (3168x792) with no browser and no headless Chrome.

## Install

```bash
uv sync                # project venv
uv run kpihx-banner --help
```

Optional, to get the `kpihx-banner` binary on your `PATH`:

```bash
make uv-link           # editable install
make uv-uninstall      # revert
```

## Render

```bash
make banners                        # all 10 variants + the contact sheet
make banners SELECTORS=6            # one variant, by number
make banners SELECTORS=expedition   # or by name
make banners-svg                    # keep the editable SVG too
kpihx-banner logos                  # which milestone logos are present
```

Output lands in `assets/outputs/`:

```
assets/outputs/01_nova.png        1584x396
assets/outputs/01_nova@2x.png     3168x792   <- upload this one to LinkedIn
assets/outputs/00_planche.png                  <- contact sheet of everything rendered
```

## Layout

```
kpihx-banner/
├── src/kpihx_banner/
│   ├── config.py        paths and font discovery, derived from __file__ (no hardcoding)
│   ├── kit.py           shared primitives: π lattice, journey curve, bulb art, logo slots
│   ├── variants.py      the ten art directions
│   └── cli.py           typer CLI, replaces the old make.py
├── assets/
│   ├── inputs/
│   │   ├── kpihx-labs_logo.png    the bulb is cropped from this logo's alpha
│   │   └── logos/                 official milestone logos, see its README
│   ├── data/                      Natural Earth lowres shapefiles (public domain)
│   └── outputs/                   rendered banners (gitignored, reproducible)
├── tests/
└── Makefile
```

## The variants

### The original ten

| # | Name | Idea |
|---|------|------|
| 1 | nova | night blue, the bulb ignites the π lattice |
| 2 | odyssee | Africa and Europe in π, arc Yaoundé to Paris |
| 3 | blueprint | engineer's plan, registration marks and dimensions |
| 4 | aurora | northern lights |
| 5 | cosmos | constellation leading to a nova |
| 6 | expedition | topographic map, the bulb at the summit |
| 7 | circuit | printed circuit board, stages as chips |
| 8 | lumiere | light background, bulb-sun |
| 9 | prisme | vivid gradient, frosted glass |
| 10 | terminal | phosphor π rain, amber idea |

### The odyssee family, 15 siblings

Variant 2 is the reference: the same geometry, the same map, the same route. Only
the palette moves. One function, `_odyssee(palette)`, twenty keys per palette, so
a new direction is a dictionary entry and not a copy-paste of 80 lines.

| # | Name | Ground | Direction |
|---|------|--------|-----------|
| 11 | odyssee_abyss | dark | near-black blue, cyan pool |
| 12 | odyssee_tide | dark | midnight blue, azure pool |
| 13 | odyssee_cobalt | dark | saturated cobalt, violet pool |
| 14 | odyssee_cyanotype | dark | blueprint dark, white land, white bulb |
| 15 | odyssee_nocturne | dark | near-black slate, restrained indigo |
| 16 | odyssee_marine | dark | deep teal, turquoise pool |
| 17 | odyssee_lagoon | dark | lagoon teal, the brightest dark ground |
| 18 | odyssee_techdark | dark | tech dark, cyan + orange signal only |
| 19 | odyssee_azure | light | pale azure, the lightest blue |
| 20 | odyssee_glacier | light | glacier blue, white landing marks |
| 21 | odyssee_frost | light | frost white-blue, no logo plate at all |
| 22 | odyssee_techlight | light | tech light, grey-blue and near-black ink |
| 23 | odyssee_mist | light | mist, deliberately low contrast |
| 24 | odyssee_steel | light | steel and concrete |
| 25 | odyssee_skyline | light | light sky, strong cobalt line |

#### How the logos sit in the artwork

On the original ten a logo is a flat white disc: a sticker. The family fixes that
with three explicit plate states, all dissolving into the background instead of
ending on a hard rim (`plate_def` in `kit.py`):

| `logo_plate` | Meaning | Used by |
|--------------|---------|---------|
| a `#rrggbb` colour | a light plate tinted with the palette hue, edge faded to zero alpha | the 8 dark grounds |
| `"none"` | no disc at all, the mark sits straight on the artwork | the 7 light grounds |
| `None` | the legacy flat white disc | the original ten |

The rule behind it: these marks are navy and black ink. On a light ground they are
already legible and a disc would only subtract, so there is none. On a dark ground
they need a light ground of their own to exist at all, so the plate is a light tint
of the palette accent, never pure white, and its edge dissolves. The slot body
underneath is dropped to `fill_op` 0.10-0.16 so no opaque bubble survives anywhere.

Add a sibling by appending one entry to `ODYSSEE_PALETTES` and one `v_*` function.

## Customise

| What | Where |
|------|-------|
| Milestones, years, positions | `MILESTONES` in `src/kpihx_banner/kit.py` |
| Bulb size and position | `BULB` in `src/kpihx_banner/kit.py` |
| Asset paths, fonts | `src/kpihx_banner/config.py` |
| Colours and backgrounds | each `v_*` function in `src/kpihx_banner/variants.py` |

## Quality gate

```bash
make check   # smoke + ruff + format-check + py_compile + pyright + pytest
```

## Legal

The organization logos in `assets/inputs/logos/` belong to their respective owners
and are used for one personal professional banner, nominative attribution only.
They are not licensed and must not be redistributed or reused. The Natural Earth
shapefiles are public domain.

MIT licensed, see `LICENSE`.
