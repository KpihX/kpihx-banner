# TODO

## Now

- [ ] Drop `hiparis.svg` and `ipai.svg` into `assets/inputs/logos/`, then
      `make banners` to fill the last two empty slots.
- [ ] Upload the chosen `@2x` banner to LinkedIn and keep the variant name in
      `CHANGELOG.md`.

## Next

- [ ] Per-milestone colour overrides, so a variant can highlight one step.
- [ ] A `make preview` target rendering a single low-res PNG for fast iteration
      without paying the full 2x rasterisation.
- [ ] Cache the grain tile across variants: it is regenerated per render and is
      the slowest step of the dark art directions.
- [ ] Optional `Poppins`/`Inter` webfont embedding for the year labels, which
      currently fall back to whatever sans the renderer host provides.

## Later

- [ ] A `--theme` flag to expose the palette without editing `variants.py`.
- [ ] CI job rendering the variants on tag to catch geometry regressions early.
