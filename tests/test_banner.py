"""Tests for kpihx-banner: asset layout, SVG validity, selector logic."""

from __future__ import annotations

import math
import re

import pytest

from kpihx_banner.cli import _missing_logos, _wanted
from kpihx_banner.config import LOGO_PATH, NATURAL_EARTH_SHP, OUTPUTS_DIR, PROJECT_ROOT
from kpihx_banner.kit import MILESTONES, H, W, find_logo
from kpihx_banner.variants import ODYSSEE_PALETTES, VARIANTS


def test_canvas_is_the_linkedin_banner_ratio() -> None:
    assert (W, H) == (1584, 396)
    assert abs(W / H - 4.0) < 0.01


def test_assets_exist() -> None:
    assert PROJECT_ROOT.name == "kpihx-banner"
    assert LOGO_PATH.is_file(), f"missing {LOGO_PATH}"
    assert NATURAL_EARTH_SHP.is_file(), f"missing {NATURAL_EARTH_SHP}"
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)


def test_every_variant_is_named_and_unique() -> None:
    names = [n for n, _ in VARIANTS]
    assert len(names) == len(set(names)) == 25
    assert names[0] == "01_nova" and names[9] == "10_terminal"
    assert names[-1] == "25_odyssee_skyline"
    assert all(re.fullmatch(r"\d{2}_[a-z_]+", n) for n in names)


def test_odyssee_family_is_registered_and_palette_complete() -> None:
    """The 15 siblings must be listed and every palette key must be present."""
    keys = {
        "sky",
        "pool",
        "pool_a",
        "word",
        "word_a",
        "land",
        "land_a",
        "home",
        "line",
        "glow",
        "spark",
        "slot_line",
        "slot_fill",
        "muted",
        "year",
        "bulb",
        "vig",
        "fill_op",
        "logo_plate",
        "logo_plate_op",
    }
    family = [n for n, _ in VARIANTS if re.match(r"(0[2]|1[1-9]|2[0-5])_odyssee", n)]
    assert len(family) == 16  # 02 odyssee plus its 15 siblings
    for name, pal in ODYSSEE_PALETTES.items():
        assert keys <= set(pal), f"{name} misses {keys - set(pal)}"


def test_logo_plate_states_are_explicit() -> None:
    """A plate is either a colour that dissolves, or the literal "none".

    `None` would silently fall back to the flat white disc, which is exactly the
    sticker look the odyssee family exists to avoid.
    """
    for name, pal in ODYSSEE_PALETTES.items():
        plate = pal["logo_plate"]
        assert plate == "none" or re.fullmatch(r"#[0-9A-Fa-f]{6}", plate), f"{name}: {plate!r}"


def test_selector_matches_by_number_or_name() -> None:
    assert _wanted("06_expedition", []) is True
    assert _wanted("06_expedition", ["6"]) is True
    assert _wanted("06_expedition", ["06"]) is True
    assert _wanted("06_expedition", ["expedition"]) is True
    assert _wanted("06_expedition", ["6", "nova"]) is True
    assert _wanted("06_expedition", ["2"]) is False


def test_missing_logos_are_subset_of_the_milestones() -> None:
    ids = {m["id"] for m in MILESTONES}
    assert set(_missing_logos()) <= ids


def test_find_logo_returns_a_path_or_none() -> None:
    result = find_logo(MILESTONES[0]["id"])
    assert result is None or result.is_file()


@pytest.mark.parametrize("name", ["09_prisme", "10_terminal"])
def test_variant_renders_a_wellformed_svg(name: str) -> None:
    svg = dict(VARIANTS)[name]()
    assert svg.startswith("<svg") and svg.rstrip().endswith("</svg>")
    assert f'width="{W}"' in svg and f'height="{H}"' in svg


@pytest.mark.parametrize("name", ["09_prisme", "10_terminal"])
def test_variant_has_no_non_finite_coordinate(name: str) -> None:
    """Every numeric attribute must be finite.

    A plain substring scan for `nan`/`inf` is useless here: the grain tile is an
    inlined base64 PNG whose payload legitimately contains those letter runs.
    """
    svg = dict(VARIANTS)[name]()
    numbers = re.findall(r'="(-?[\d.]+(?:[eE][-+]?\d+)?)"', svg)
    assert numbers, "no numeric attribute found"
    bad = [n for n in numbers if not math.isfinite(float(n))]
    assert not bad, f"non-finite coordinates: {bad[:5]}"
