# Changelog

All notable changes to this project are documented here, newest first.
Format: [semver](https://semver.org).

## [0.1.0] — 2026-10-04

### Added
- **25 variants.** The original ten, plus a 15-strong odyssee family: `abyss`,
  `tide`, `cobalt`, `cyanotype`, `nocturne`, `marine`, `lagoon`, `techdark`
  (dark grounds) and `azure`, `glacier`, `frost`, `techlight`, `mist`, `steel`,
  `skyline` (light grounds).
- Palette-driven rendering: `v_odyssee` became `_odyssee(palette)` over a 20-key
  palette dict, so a new direction is a dictionary entry rather than a copy of
  80 lines. Variant 02 keeps its original palette verbatim and never drifts.
- `logo_plate` in every milestone palette, with `plate_def` rendering a plate
  whose edge fades to zero alpha instead of stopping on a hard rim. Three states:
  a `#rrggbb` tint for the dark grounds, `"none"` for the light grounds where the
  navy marks are already legible, `None` for the legacy flat white disc.
- Slot `fill_op` lowered to 0.10-0.16 across the family, so no opaque bubble
  survives behind a mark.
- `kpihx-banner logos` subcommand: a table of milestone logos, present or missing.
- Ten deterministic banner art directions (`nova`, `odyssee`, `blueprint`,
  `aurora`, `cosmos`, `expedition`, `circuit`, `lumiere`, `prisme`, `terminal`).
- π lattice that spells `KπX-Labs`, the journey curve from origin to the bulb,
  and the bulb art cropped from the KπX-Labs logo alpha channel.
- Typer CLI (`kpihx-banner banners|logos`) with variant selection by number or
  name, `--out`, and `--svg` to keep the editable source.
- Contact sheet (`00_planche.png`) generated whenever more than one variant is
  rendered.
- Five official milestone logos integrated: ENSP, École polytechnique
  (vertical lockup), Apprentis d'Auteuil, Lokad, DxO.

### Fixed
- Typer collapsed the single `banners` command to the root, so the literal word
  `banners` was being consumed as a variant selector and nothing rendered. The
  CLI now has a real subcommand namespace plus a no-argument default.
- `plate_def` passed pixel coordinates into `objectBoundingBox` gradient units,
  so the plate silently never rendered. Now always `userSpaceOnUse`.
- `Image.BOX` and `Image.LANCZOS` are deprecated aliases, replaced by
  `Image.Resampling`.
- A dark plate behind dark navy marks made the logos invisible on the dark
  grounds; the plate is now a light tint of the palette accent.

### Changed
- Moved from the ad-hoc `kpihx-labs-banners` folder to a standard `uv` package
  `kpihx-banner` with a `src/` layout.
- `make.py` replaced by `src/kpihx_banner/cli.py`; `Makefile` is now the single
  entry point (`make banners`, `make check`, `make push`).
- All paths centralised in `src/kpihx_banner/config.py`, resolved from
  `__file__`, so a checkout, an editable install and a wheel all behave the same.
- Asset layout reorganised: `data/` became `assets/data/`, `out/` became
  `assets/outputs/`, `logos/` became `assets/inputs/logos/`, the KπX-Labs logo
  became `assets/inputs/kpihx-labs_logo.png`.
- Rendered PNGs are gitignored: 25 variants at 1x and 2x is ~170 MB and
  reproducible in ~2 min 40 s with `make banners`.

### Known gaps
- `hiparis` and `ipai` logos are still missing: both official domains are
  unreachable from this machine and neither mark exists on Wikimedia. Their
  milestone slots render empty and degrade gracefully.
