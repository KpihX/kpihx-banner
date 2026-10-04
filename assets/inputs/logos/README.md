# Official logos (`assets/inputs/logos/`)

Each file is named after the milestone `id` declared in `src/kpihx_banner/kit.py`
(`MILESTONES`), with the extension the renderer supports: `.svg`, `.png`, `.jpg`, `.webp`.
`find_logo()` picks the first match in that order, so one id = one file.

| `id` | Organization | Year | File | Source |
|------|--------------|------|------|--------|
| `enspy` | ENSP Yaoundé | 2021 | `enspy.png` | Wikimedia Commons, `File:Logo ENSP.png` |
| `polytechnique` | École polytechnique | 2024 | `polytechnique.png` | Wikimedia Commons, `File:POLYTECHNIQUE-IP PARIS.png` (vertical lockup: the big X, `ÉCOLE POLYTECHNIQUE` beneath, IP Paris band) |
| `apprentis` | Apprentis d'Auteuil | 2024 | `apprentis.jpg` | Wikimedia Commons, `File:Logo-fondation-auteuil.jpg` (brand of the Fondation d'Auteuil network) |
| `lokad` | Lokad | 2025 | `lokad.svg` | Wikimedia Commons, `File:Lokad-logo.svg` |
| `dxo` | DxO | 2026 | `dxo.svg` | fr.wikipedia, `File:DxO Labs Corporate logo.svg` |
| `hiparis` | HI! PARIS | 2025 | **missing** | drop `hiparis.svg` here |
| `ipai` | IPAI / NXTGN | 2026 | **missing** | drop `ipai.svg` here |

`hiparis` and `ipai` are still empty: both official domains are unreachable from this
machine and neither mark exists on Wikimedia. The renderer degrades gracefully, the
slot stays blank and `kpihx-banner banners` prints the missing ids on startup.

## Adding one

```bash
cp ~/Downloads/hi-paris.svg assets/inputs/logos/hiparis.svg
kpihx-banner banners 9        # re-render just the variant that shows it
```

Raster logos are auto-trimmed and scaled into their slot; SVG logos are read for their
`viewBox` aspect ratio. No manual cropping is ever needed.

## Legal

These marks belong to their respective owners and are used here for a single personal
professional banner, nominative attribution only. They are not licensed, not
redistributed as a set, and must not be reused for any other purpose.