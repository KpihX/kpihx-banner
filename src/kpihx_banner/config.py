"""Runtime configuration for kpihx-banner: filesystem layout and font discovery.

Every path is derived from this file's location, so the package works from a
checkout, an editable install, or a wheel without any environment variable.
"""

from __future__ import annotations

from pathlib import Path

# src/kpihx_banner/config.py -> src/kpihx_banner -> src -> <project root>
PROJECT_ROOT = Path(__file__).resolve().parents[2]

ASSETS_DIR = PROJECT_ROOT / "assets"
INPUTS_DIR = ASSETS_DIR / "inputs"
LOGOS_DIR = INPUTS_DIR / "logos"
DATA_DIR = ASSETS_DIR / "data"
OUTPUTS_DIR = ASSETS_DIR / "outputs"

# The KπX-Labs logo; the bulb is cropped from its alpha channel.
LOGO_PATH = INPUTS_DIR / "kpihx-labs_logo.png"

# Natural Earth low-resolution countries (public domain), used by the map variants.
NATURAL_EARTH_SHP = DATA_DIR / "naturalearth_lowres.shp"

FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)
FONT_BOLD = next((p for p in FONT_CANDIDATES if Path(p).exists()), FONT_CANDIDATES[0])

# DejaVu Sans Mono advance width ratio, used to centre glyphs in the lattice.
MONO_ADV = 0.6021
