"""Ten art directions for the KπX-Labs LinkedIn banner."""

from __future__ import annotations

import itertools
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from .config import NATURAL_EARTH_SHP
from .kit import (
    APPROACH,
    MILESTONES,
    ORIGIN,
    H,
    W,
    blur_filter,
    catmull_rom,
    core_point,
    f,
    grain,
    journey,
    lattice,
    linear,
    luminous_bulb,
    path_d,
    plug_point,
    radial,
    slot,
    slot_defs,
    star4,
    svg_doc,
    tethers,
    vignette,
)


def glow_path(
    past,
    future,
    *,
    line,
    glow,
    future_col,
    spark,
    w=2.2,
    gw=8,
    gop=0.6,
    dotted=True,
    future_glow=True,
    pid="p",
    x_from=0,
    x_to=0,
) -> tuple[str, str]:
    dp, df = path_d(past), path_d(future)
    defs = [
        blur_filter(f"{pid}b6", 6),
        linear(f"{pid}trav", x_from, 0, x_to, 0, [(0, line, 0), (0.28, line, 0.8), (1, line, 1)]),
        linear(f"{pid}ahead", x_to, 0, plug_point()[0], 0, [(0, future_col, 0.9), (0.7, spark, 0.9), (1, spark, 1)]),
    ]
    g = [
        f'<path d="{dp}" fill="none" stroke="{glow}" stroke-width="{gw}" stroke-opacity="{gop}" filter="url(#{pid}b6)"/>',
        f'<path d="{dp}" fill="none" stroke="url(#{pid}trav)" stroke-width="{w}" stroke-linecap="round"/>',
    ]
    if future_glow:
        g.append(
            f'<path d="{df}" fill="none" stroke="{spark}" stroke-width="6" stroke-opacity="0.28" filter="url(#{pid}b6)"/>'
        )
    dash = 'stroke-dasharray="0.1 7"' if dotted else 'stroke-dasharray="7 6"'
    g.append(f'<path d="{df}" fill="none" stroke="url(#{pid}ahead)" stroke-width="2" {dash} stroke-linecap="round"/>')
    return "".join(defs), "".join(g)


def slots(ms, style, P, prefix="a"):
    return "".join(slot(m, style, P, prefix) for m in ms)


# ═════════════════════════════════════════════════════════════════════════════
# 1 · NOVA — night sky, the bulb lights the π
# ═════════════════════════════════════════════════════════════════════════════
def v_nova():
    past, fut, segs, x0, x1 = journey()
    cx, cy = core_point()
    defs = [
        linear("sky", 0, 0, 500, H, [(0, "#030912", 1), (1, "#0A1D31", 1)]),
        radial("pool", cx, cy + 40, 620, [(0, "#3D8BFF", 0.30), (0.5, "#3D8BFF", 0.08), (1, "#3D8BFF", 0)]),
        radial("fieldLit", cx, cy, 1150, [(0, "#B9DAFF", 0.42), (0.3, "#A9CFF5", 0.15), (1, "#9FC2E6", 0.05)]),
        radial("wordLit", cx, cy, 1080, [(0, "#E6F2FF", 0.85), (0.45, "#CFE4FA", 0.40), (1, "#CFE4FA", 0.16)]),
        slot_defs("#4A9EFF", "#FFC46B"),
    ]
    body = [
        f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
        f'<rect width="{W}" height="{H}" fill="url(#pool)"/>',
        lattice("url(#fieldLit)", "url(#wordLit)", "#6FB4FF"),
    ]
    d, g = glow_path(
        past, fut, line="#E8F2FC", glow="#4A9EFF", future_col="#E8F2FC", spark="#FFC46B", x_from=x0, x_to=x1
    )
    defs.append(d)
    body.append(g)
    body.append(tethers(MILESTONES, segs, "#E8F2FC"))
    d, g = luminous_bulb(line="#F7FBFF", glow="#5AA8FF", core="#FFCF70", rays=26, bloom=1.0)
    defs.append(d)
    body.append(g)
    body.append(
        slots(
            MILESTONES,
            "ring",
            dict(line="#DDEBFA", fill="#0A1828", muted="#8FA8BE", spark="#FFC46B", glow="#4A9EFF", year="#9DB6CC"),
        )
    )
    d, g = vignette(0.45)
    defs.append(d)
    body.append(g)
    d, g = grain()
    defs.append(d)
    body.append(g)
    return svg_doc(defs, body)


# ═════════════════════════════════════════════════════════════════════════════
# 2 · ODYSSÉE — Yaoundé → Paris on a map drawn in π
# ═════════════════════════════════════════════════════════════════════════════
LON0, LON1, LAT0, LAT1 = -20.0, 44.0, -8.0, 60.0
MAP_X0 = 356.0
SY = H / (LAT1 - LAT0)
SX = SY * math.cos(math.radians(26))


def geo(lon, lat):
    return MAP_X0 + (lon - LON0) * SX, (LAT1 - lat) * SY


def land_masks(cw, ch):
    import shapefile

    rd = shapefile.Reader(str(NATURAL_EARTH_SHP))
    k = 4
    cols, rows = math.ceil(W / cw) + 1, math.ceil(H / ch) + 1
    size_ = (math.ceil(cols * cw * k), math.ceil(rows * ch * k))
    img = Image.new("L", size_, 0)
    hl = Image.new("L", size_, 0)
    d, dh = ImageDraw.Draw(img), ImageDraw.Draw(hl)
    for sr in rd.iterShapeRecords():
        name = sr.record["name"]
        shape = sr.shape
        assert shape is not None, "shapefile record without geometry"
        pts, parts = shape.points, [*list(shape.parts), len(shape.points)]
        for a, b in itertools.pairwise(parts):
            ring = pts[a:b]
            lon_c = sum(p[0] for p in ring) / len(ring)
            if not (-25 <= lon_c <= 62):
                continue
            poly = [tuple(v * k for v in geo(lo, la)) for lo, la in ring]
            if len(poly) > 2:
                d.polygon(poly, fill=255)
                if name in ("Cameroon", "France") and -10 <= lon_c <= 20:
                    dh.polygon(poly, fill=255)
    land = np.asarray(img.resize((cols, rows), Image.Resampling.BOX)) > 90
    home = np.asarray(hl.resize((cols, rows), Image.Resampling.BOX)) > 90
    return land, home


ODYSSEE_MILESTONES = [
    dict(id="enspy", at=(612, 336), kind="major", year="2021"),
    dict(id="polytechnique", at=(566, 74), kind="major", year="2024"),
    dict(id="apprentis", at=(596, 160), kind="minor", year="2024"),
    dict(id="lokad", at=(708, 112), kind="major", year="2025"),
    dict(id="hiparis", at=(808, 46), kind="minor", year="2025", award=True),
    dict(id="ipai", at=(880, 196), kind="minor", year="2026", award=True),
    dict(id="dxo", at=(964, 140), kind="major", year="2026"),
    dict(id="next", at=(1132, 190), kind="ghost", year="2027"),
]

# The original 02 · odyssee palette, kept verbatim so variant 02 never drifts.
ODYSSEE_BASE = dict(
    sky=("#02121A", "#063040"),
    pool="#2FD3C2",
    pool_a=(0.24, 0.06),
    word=("#E6FFFB", "#BFEDE6"),
    word_a=(0.75, 0.28, 0.14),
    land="#7FD9CC",
    land_a=(0.07, 0.30),
    home="#FFD08A",
    line="#E9FFFC",
    glow="#2FD3C2",
    spark="#FFC46B",
    slot_line="#DDF7F3",
    slot_fill="#05202A",
    muted="#7FB5AE",
    year="#9CC9C2",
    bulb=("#F2FFFD", "#3FE0CF", "#FFD27A"),
    vig=0.4,
    fill_op=0.9,
    logo_plate=None,
    logo_plate_op=0.94,
)

# ── the odyssee family ─────────────────────────────────────────────────────────
# Fifteen siblings of 02, walking the blue axis: light blue, dark blue, tech on a
# light ground, tech on a dark ground, and the neutrals in between.
#
# `logo_plate` is the point of the family. On the base variant a logo sits in a
# flat white disc, which is a sticker. Here each palette names the local
# background colour and the plate dissolves into it, so the mark reads as part of
# the artwork. `None` means no plate at all: on a light ground the navy marks
# (X, Lokad, DxO) are already legible, and a disc would only subtract.
ODYSSEE_PALETTES: dict[str, dict] = {
    # ── dark grounds ──────────────────────────────────────────────────────────
    "abyss": dict(
        sky=("#030D16", "#07202E"),
        pool="#39C6E8",
        pool_a=(0.20, 0.05),
        word=("#EAF9FF", "#B9E4F4"),
        word_a=(0.78, 0.30, 0.15),
        land="#5FC7E8",
        land_a=(0.07, 0.30),
        home="#FFC46B",
        line="#EAF8FF",
        glow="#39C6E8",
        spark="#FFC46B",
        slot_line="#CFE9F7",
        slot_fill="#04141F",
        muted="#6E93A8",
        year="#9BBACD",
        bulb=("#F2FDFF", "#4FD2F0", "#FFD27A"),
        vig=0.42,
        fill_op=0.16,
        logo_plate="#D6F4FD",
        logo_plate_op=0.86,
    ),
    "tide": dict(
        sky=("#04182B", "#0A3350"),
        pool="#3FA9F5",
        pool_a=(0.24, 0.06),
        word=("#EAF4FF", "#BDD9F7"),
        word_a=(0.76, 0.30, 0.15),
        land="#7FC4F5",
        land_a=(0.08, 0.32),
        home="#FFC46B",
        line="#EDF6FF",
        glow="#3FA9F5",
        spark="#FFC46B",
        slot_line="#D3E7FA",
        slot_fill="#062338",
        muted="#7C9FBC",
        year="#A3C2DC",
        bulb=("#F4FAFF", "#57B8F7", "#FFD27A"),
        vig=0.42,
        fill_op=0.16,
        logo_plate="#DCEBFD",
        logo_plate_op=0.86,
    ),
    "cobalt": dict(
        sky=("#061530", "#0B2A6B"),
        pool="#5B8CFF",
        pool_a=(0.26, 0.07),
        word=("#EEF2FF", "#C2CEFF"),
        word_a=(0.78, 0.32, 0.16),
        land="#8FA8FF",
        land_a=(0.08, 0.34),
        home="#FFCE7A",
        line="#F0F4FF",
        glow="#5B8CFF",
        spark="#FFCE7A",
        slot_line="#D8DEFF",
        slot_fill="#081E45",
        muted="#8391C4",
        year="#AEBBF0",
        bulb=("#F6F8FF", "#7BA1FF", "#FFD98F"),
        vig=0.44,
        fill_op=0.16,
        logo_plate="#E2E7FF",
        logo_plate_op=0.86,
    ),
    "cyanotype": dict(
        sky=("#04121F", "#0C2E4A"),
        pool="#7FD4FF",
        pool_a=(0.18, 0.05),
        word=("#F2FAFF", "#C9E8FA"),
        word_a=(0.70, 0.26, 0.13),
        land="#BFE4F7",
        land_a=(0.10, 0.40),
        home="#FFFFFF",
        line="#FFFFFF",
        glow="#7FD4FF",
        spark="#FFFFFF",
        slot_line="#DCF0FC",
        slot_fill="#062338",
        muted="#8FB4CB",
        year="#B4D4E6",
        bulb=("#FFFFFF", "#9BDCFF", "#FFFFFF"),
        vig=0.36,
        fill_op=0.16,
        logo_plate="#F2FAFF",
        logo_plate_op=0.86,
    ),
    "nocturne": dict(
        sky=("#05070D", "#0D1424"),
        pool="#4C7DFF",
        pool_a=(0.22, 0.05),
        word=("#EDF1FF", "#BFC9E8"),
        word_a=(0.72, 0.28, 0.14),
        land="#7E93C9",
        land_a=(0.07, 0.28),
        home="#FFC46B",
        line="#F0F3FF",
        glow="#4C7DFF",
        spark="#FFC46B",
        slot_line="#D2D9EE",
        slot_fill="#080D18",
        muted="#6D7794",
        year="#98A1BC",
        bulb=("#F8FAFF", "#6E93FF", "#FFD27A"),
        vig=0.46,
        fill_op=0.16,
        logo_plate="#E2E8FF",
        logo_plate_op=0.86,
    ),
    "marine": dict(
        sky=("#02141F", "#06414F"),
        pool="#2FD3B8",
        pool_a=(0.24, 0.06),
        word=("#E9FFFA", "#BCEEE4"),
        word_a=(0.76, 0.30, 0.15),
        land="#67D8C6",
        land_a=(0.08, 0.32),
        home="#FFC46B",
        line="#E9FFFA",
        glow="#2FD3B8",
        spark="#FFC46B",
        slot_line="#D2F5EC",
        slot_fill="#04262E",
        muted="#74AFA6",
        year="#9ACFC5",
        bulb=("#F2FFFC", "#45E2C8", "#FFD27A"),
        vig=0.42,
        fill_op=0.16,
        logo_plate="#D9FBF3",
        logo_plate_op=0.86,
    ),
    "lagoon": dict(
        sky=("#03202B", "#0A4A50"),
        pool="#5FE0C8",
        pool_a=(0.28, 0.08),
        word=("#F0FFFB", "#C6F2E8"),
        word_a=(0.80, 0.34, 0.17),
        land="#8FEBD6",
        land_a=(0.10, 0.38),
        home="#FFD08A",
        line="#F0FFFB",
        glow="#5FE0C8",
        spark="#FFD08A",
        slot_line="#DCFAF2",
        slot_fill="#063038",
        muted="#7FBCB2",
        year="#A8DCD2",
        bulb=("#F5FFFD", "#78F0DA", "#FFE0A0"),
        vig=0.40,
        fill_op=0.16,
        logo_plate="#DFFBF5",
        logo_plate_op=0.86,
    ),
    "techdark": dict(
        sky=("#070B10", "#101A26"),
        pool="#22D3EE",
        pool_a=(0.16, 0.04),
        word=("#E6FBFF", "#A9DDE8"),
        word_a=(0.62, 0.24, 0.12),
        land="#5E8FA0",
        land_a=(0.09, 0.34),
        home="#22D3EE",
        line="#DDF6FF",
        glow="#22D3EE",
        spark="#F97316",
        slot_line="#B9D6E0",
        slot_fill="#0A1017",
        muted="#5D7480",
        year="#8AA5AF",
        bulb=("#F0FDFF", "#38E0F8", "#22D3EE"),
        vig=0.48,
        fill_op=0.16,
        logo_plate="#D9F8FE",
        logo_plate_op=0.86,
    ),
    # ── light grounds ──────────────────────────────────────────────────────────
    "azure": dict(
        sky=("#DCEEFB", "#B9D9F2"),
        pool="#2E7FC2",
        pool_a=(0.16, 0.04),
        word=("#0B2C46", "#1D4E70"),
        word_a=(0.34, 0.16, 0.09),
        land="#2E6FA8",
        land_a=(0.16, 0.52),
        home="#C2410C",
        line="#0B2C46",
        glow="#2E7FC2",
        spark="#C2410C",
        slot_line="#0B3A5C",
        slot_fill="#EAF4FD",
        muted="#5E87A6",
        year="#3E7BA6",
        bulb=("#0B2C46", "#2E7FC2", "#F59E0B"),
        vig=0.20,
        fill_op=0.10,
        logo_plate="none",
        logo_plate_op=0.72,
    ),
    "glacier": dict(
        sky=("#F2F8FC", "#DCEAF5"),
        pool="#3D8FC7",
        pool_a=(0.14, 0.03),
        word=("#0D2F4A", "#1F5678"),
        word_a=(0.32, 0.15, 0.08),
        land="#2F74AC",
        land_a=(0.14, 0.50),
        home="#B45309",
        line="#0D2F4A",
        glow="#3D8FC7",
        spark="#B45309",
        slot_line="#123D5C",
        slot_fill="#FFFFFF",
        muted="#6A90AC",
        year="#2F6288",
        bulb=("#0D2F4A", "#3D8FC7", "#F59E0B"),
        vig=0.18,
        fill_op=0.10,
        logo_plate="none",
        logo_plate_op=0.70,
    ),
    "frost": dict(
        sky=("#FAFCFE", "#EAF2F8"),
        pool="#4C93C9",
        pool_a=(0.13, 0.03),
        word=("#10293D", "#264A66"),
        word_a=(0.30, 0.14, 0.07),
        land="#376F9E",
        land_a=(0.13, 0.46),
        home="#A94F0B",
        line="#10293D",
        glow="#4C93C9",
        spark="#A94F0B",
        slot_line="#173F5C",
        slot_fill="#FFFFFF",
        muted="#7594AC",
        year="#35617F",
        bulb=("#10293D", "#4C93C9", "#F59E0B"),
        vig=0.16,
        fill_op=0.10,
        logo_plate="none",
        logo_plate_op=0.7,
    ),
    "techlight": dict(
        sky=("#F4F6F8", "#E4E9EF"),
        pool="#0F6FBF",
        pool_a=(0.12, 0.03),
        word=("#111C26", "#2C3A47"),
        word_a=(0.28, 0.13, 0.07),
        land="#3B6E92",
        land_a=(0.12, 0.44),
        home="#0F6FBF",
        line="#111C26",
        glow="#0F6FBF",
        spark="#0F6FBF",
        slot_line="#1E2C38",
        slot_fill="#FFFFFF",
        muted="#6D7C8A",
        year="#41525F",
        bulb=("#111C26", "#0F6FBF", "#111C26"),
        vig=0.14,
        fill_op=0.10,
        logo_plate="none",
        logo_plate_op=0.7,
    ),
    "mist": dict(
        sky=("#F7FAFC", "#E8EFF5"),
        pool="#5A93B8",
        pool_a=(0.16, 0.04),
        word=("#1A3348", "#375A75"),
        word_a=(0.26, 0.12, 0.06),
        land="#4A7B9C",
        land_a=(0.11, 0.38),
        home="#8A5A2B",
        line="#1A3348",
        glow="#5A93B8",
        spark="#8A5A2B",
        slot_line="#28475F",
        slot_fill="#FFFFFF",
        muted="#7D95A6",
        year="#3C5D75",
        bulb=("#1A3348", "#5A93B8", "#C98A3C"),
        vig=0.15,
        fill_op=0.10,
        logo_plate="none",
        logo_plate_op=0.66,
    ),
    "steel": dict(
        sky=("#EEF2F5", "#D6DEE5"),
        pool="#2B5D7A",
        pool_a=(0.18, 0.05),
        word=("#0E1C26", "#24384A"),
        word_a=(0.30, 0.14, 0.07),
        land="#35647F",
        land_a=(0.14, 0.46),
        home="#A85A12",
        line="#0E1C26",
        glow="#2B5D7A",
        spark="#A85A12",
        slot_line="#1B3040",
        slot_fill="#FFFFFF",
        muted="#68798A",
        year="#2F4E66",
        bulb=("#0E1C26", "#2B5D7A", "#E08A2B"),
        vig=0.17,
        fill_op=0.10,
        logo_plate="none",
        logo_plate_op=0.72,
    ),
    "skyline": dict(
        sky=("#E9F4FE", "#C6E0F5"),
        pool="#1F6FB2",
        pool_a=(0.20, 0.05),
        word=("#08283F", "#17456A"),
        word_a=(0.36, 0.17, 0.09),
        land="#27618F",
        land_a=(0.16, 0.54),
        home="#C2410C",
        line="#08283F",
        glow="#1F6FB2",
        spark="#C2410C",
        slot_line="#0E3A5C",
        slot_fill="#F5FAFE",
        muted="#5B87A8",
        year="#2A6188",
        bulb=("#08283F", "#1F6FB2", "#F59E0B"),
        vig=0.21,
        fill_op=0.10,
        logo_plate="none",
        logo_plate_op=0.74,
    ),
}


def _odyssee(p: dict, seed: int = 5):
    cw, ch, size = 7.0, 8.0, 11.6
    land, home = land_masks(cw, ch)
    yao, pal = geo(11.52, 3.87), geo(2.21, 48.71)
    ms = ODYSSEE_MILESTONES
    cxb, cyb = core_point()
    pts = [yao, (408, 200), pal, ms[1]["at"], ms[3]["at"], ms[6]["at"], ms[7]["at"], APPROACH, plug_point()]
    segs = catmull_rom(pts)
    past, fut = segs[:5], segs[5:]
    lo, hi = p["sky"]
    wa = p["word_a"]
    la = p["land_a"]
    defs = [
        linear("sky", 0, 0, 300, H, [(0, lo, 1), (1, hi, 1)]),
        radial(
            "pool",
            cxb,
            cyb + 30,
            640,
            [(0, p["pool"], p["pool_a"][0]), (0.5, p["pool"], p["pool_a"][1]), (1, p["pool"], 0)],
        ),
        radial(
            "wordLit", cxb, cyb, 900, [(0, p["word"][0], wa[0]), (0.6, p["word"][1], wa[1]), (1, p["word"][1], wa[2])]
        ),
        slot_defs(p["glow"], p["spark"]),
    ]
    body = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>', f'<rect width="{W}" height="{H}" fill="url(#pool)"/>']
    dx = (cw - size * 0.6021) / 2
    rows_l, rows_h, rows_s = [], [], []
    rng = random.Random(seed)
    for r in range(land.shape[0]):
        y = r * ch + ch / 2 + size * 0.27
        lc = [c for c in range(land.shape[1]) if land[r, c] and not home[r, c] and c * cw < 700]
        lc_far = [c for c in range(land.shape[1]) if land[r, c] and c * cw >= 700]
        hc = [c for c in range(land.shape[1]) if home[r, c]]
        sc = [c for c in range(land.shape[1]) if not land[r, c] and rng.random() < 0.10 and c * cw > 330]
        for lst, out in ((lc, rows_l), (hc, rows_h), (sc + lc_far, rows_s)):
            if lst:
                out.append(f'<text x="{" ".join(f(c * cw + dx) for c in lst)}" y="{f(y)}">{"π" * len(lst)}</text>')
    body.append(
        f'<g font-family="DejaVu Sans Mono" font-size="{size}">'
        f'<g fill="{p["land"]}" fill-opacity="{f(la[0])}">{"".join(rows_s)}</g>'
        f'<g fill="{p["land"]}" fill-opacity="{f(la[1])}">{"".join(rows_l)}</g>'
        f'<g fill="{p["home"]}" fill-opacity="1">{"".join(rows_h)}</g></g>'
    )
    body.append(lattice("none", "url(#wordLit)", None, field=False, cap_rows=9, left=724, cy=304, size=13.3))
    d, g = glow_path(
        past,
        fut,
        line=p["line"],
        glow=p["glow"],
        future_col=p["line"],
        spark=p["spark"],
        x_from=400,
        x_to=964,
        pid="o",
    )
    defs.append(d)
    body.append(g)
    body.append(tethers(ms, segs, p["line"]))
    body.append(
        f'<line x1="{f(yao[0])}" y1="{f(yao[1])}" x2="{f(ms[0]["at"][0])}" y2="{f(ms[0]["at"][1])}" stroke="{p["line"]}" stroke-opacity="0.7" stroke-width="1"/>'
    )
    for px, py in (yao, pal):
        body.append(
            f'<circle cx="{f(px)}" cy="{f(py)}" r="11" fill="url(#asparkHalo)"/><circle cx="{f(px)}" cy="{f(py)}" r="3.6" fill="{p["spark"]}"/>'
        )
    bl = p["bulb"]
    d, g = luminous_bulb(line=bl[0], glow=bl[1], core=bl[2], rays=24)
    defs.append(d)
    body.append(g)
    body.append(
        slots(
            ms,
            "ring",
            dict(
                line=p["slot_line"],
                fill=p["slot_fill"],
                muted=p["muted"],
                spark=p["spark"],
                glow=p["glow"],
                year=p["year"],
                fill_op=p["fill_op"],
                logo_plate=p["logo_plate"],
                logo_plate_op=p["logo_plate_op"],
            ),
        )
    )
    d, g = vignette(p["vig"])
    defs.append(d)
    body.append(g)
    d, g = grain()
    defs.append(d)
    body.append(g)
    return svg_doc(defs, body)


def v_odyssee():
    return _odyssee(ODYSSEE_BASE)


def v_odyssee_abyss():
    return _odyssee(ODYSSEE_PALETTES["abyss"])


def v_odyssee_tide():
    return _odyssee(ODYSSEE_PALETTES["tide"])


def v_odyssee_cobalt():
    return _odyssee(ODYSSEE_PALETTES["cobalt"])


def v_odyssee_cyanotype():
    return _odyssee(ODYSSEE_PALETTES["cyanotype"])


def v_odyssee_nocturne():
    return _odyssee(ODYSSEE_PALETTES["nocturne"])


def v_odyssee_marine():
    return _odyssee(ODYSSEE_PALETTES["marine"])


def v_odyssee_lagoon():
    return _odyssee(ODYSSEE_PALETTES["lagoon"])


def v_odyssee_techdark():
    return _odyssee(ODYSSEE_PALETTES["techdark"])


def v_odyssee_azure():
    return _odyssee(ODYSSEE_PALETTES["azure"])


def v_odyssee_glacier():
    return _odyssee(ODYSSEE_PALETTES["glacier"])


def v_odyssee_frost():
    return _odyssee(ODYSSEE_PALETTES["frost"])


def v_odyssee_techlight():
    return _odyssee(ODYSSEE_PALETTES["techlight"])


def v_odyssee_mist():
    return _odyssee(ODYSSEE_PALETTES["mist"])


def v_odyssee_steel():
    return _odyssee(ODYSSEE_PALETTES["steel"])


def v_odyssee_skyline():
    return _odyssee(ODYSSEE_PALETTES["skyline"])


# ═════════════════════════════════════════════════════════════════════════════
# 3 · BLUEPRINT — the engineer's drawing
# ═════════════════════════════════════════════════════════════════════════════
def v_blueprint():
    past, fut, segs, x0, x1 = journey()
    cx, cy = core_point()
    defs = [
        linear("sky", 0, 0, 0, H, [(0, "#0F4372", 1), (1, "#0A2F55", 1)]),
        radial("pool", cx, cy, 520, [(0, "#9AD4FF", 0.28), (1, "#9AD4FF", 0)]),
        radial("wordLit", cx, cy, 1000, [(0, "#FFFFFF", 0.62), (1, "#FFFFFF", 0.20)]),
        slot_defs("#9AD4FF", "#FFD27A"),
    ]
    grid = []
    for x in range(0, W + 1, 12):
        major = x % 60 == 0
        grid.append(
            f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="#FFFFFF" stroke-opacity="{0.10 if major else 0.04}" stroke-width="{0.8 if major else 0.5}"/>'
        )
    for y in range(0, H + 1, 12):
        major = y % 60 == 0
        grid.append(
            f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#FFFFFF" stroke-opacity="{0.10 if major else 0.04}" stroke-width="{0.8 if major else 0.5}"/>'
        )
    body = [
        f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
        "".join(grid),
        f'<rect width="{W}" height="{H}" fill="url(#pool)"/>',
        lattice("none", "url(#wordLit)", None, field=False, word_weight="normal"),
    ]
    # construction lines around the bulb
    body.append(
        f'<path d="M{f(cx)},6 V{H - 6} M{f(cx - 190)},{f(cy)} H{W - 6}" stroke="#FFFFFF" stroke-opacity="0.35" '
        f'stroke-width="0.7" stroke-dasharray="14 4 2 4"/>'
    )
    for rr in (120, 165, 210):
        body.append(
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{rr}" fill="none" stroke="#FFFFFF" stroke-opacity="0.22" stroke-width="0.7" stroke-dasharray="6 5"/>'
        )
    # dimension chain between milestones
    xs = [m["at"][0] for m in MILESTONES if m["kind"] != "minor"]
    yd = 18
    dim = [f'<path d="M{f(xs[0])},{yd} H{f(xs[-1])}" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="0.7"/>']
    for x in xs:
        dim.append(
            f'<path d="M{f(x)},{yd - 6} V{yd + 6} M{f(x - 3)},{yd + 3} L{f(x + 3)},{yd - 3}" stroke="#FFFFFF" stroke-opacity="0.6" stroke-width="0.8"/>'
        )
    body.append("".join(dim))
    d, g = glow_path(
        past,
        fut,
        line="#FFFFFF",
        glow="#9AD4FF",
        future_col="#FFFFFF",
        spark="#FFD27A",
        x_from=x0,
        x_to=x1,
        dotted=False,
        w=1.6,
        gw=6,
        gop=0.4,
        pid="bp",
    )
    defs.append(d)
    body.append(g)
    body.append(tethers(MILESTONES, segs, "#FFFFFF"))
    d, g = luminous_bulb(line="#FFFFFF", glow="#AEE0FF", core="#FFE7A8", rays=0, bloom=0.75, glass_strength=0.6)
    defs.append(d)
    body.append(g)
    body.append(
        slots(
            MILESTONES,
            "cross",
            dict(
                line="#FFFFFF",
                fill="#0C3A66",
                fill_op=0.9,
                muted="#BFD9F2",
                spark="#FFD27A",
                glow="#9AD4FF",
                year="#DCEBFA",
                year_font="DejaVu Sans Mono",
                year_weight=400,
                halo=False,
                year_dy=22,
            ),
        )
    )
    return svg_doc(defs, body)


# ═════════════════════════════════════════════════════════════════════════════
# 4 · AURORA — northern lights over the lattice
# ═════════════════════════════════════════════════════════════════════════════
def v_aurora():
    past, fut, segs, x0, x1 = journey()
    rng = random.Random(11)

    def yb(x, ph=0.0, A=1.0):
        return 205 + A * (52 * math.sin(x / 260 + 0.6 + ph) + 22 * math.sin(x / 83 + ph))

    defs = [
        linear("sky", 0, 0, 0, H, [(0, "#020309", 1), (1, "#07102A", 1)]),
        blur_filter("au30", 30),
        blur_filter("au3", 2.2),
        '<linearGradient id="curt" x1="0" y1="1" x2="0" y2="0">'
        '<stop offset="0" stop-color="#5CFFC0" stop-opacity="0.55"/><stop offset="0.35" stop-color="#2EE6B5" stop-opacity="0.30"/>'
        '<stop offset="0.75" stop-color="#7C6CFF" stop-opacity="0.14"/><stop offset="1" stop-color="#A855F7" stop-opacity="0"/></linearGradient>',
        '<linearGradient id="curt2" x1="0" y1="1" x2="0" y2="0">'
        '<stop offset="0" stop-color="#C084FC" stop-opacity="0.35"/><stop offset="0.6" stop-color="#F472B6" stop-opacity="0.12"/>'
        '<stop offset="1" stop-color="#F472B6" stop-opacity="0"/></linearGradient>',
        linear("fieldA", 0, 0, W, 0, [(0, "#FFFFFF", 0.03), (0.6, "#FFFFFF", 0.06), (1, "#FFFFFF", 0.05)]),
        linear("wordA", 0, 0, W, 0, [(0.25, "#FFFFFF", 0.20), (0.85, "#FFFFFF", 0.48)]),
        slot_defs("#3BE4C4", "#FFC46B"),
    ]
    body = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    body.append(
        "".join(
            f'<circle cx="{f(rng.uniform(0, W))}" cy="{f(rng.uniform(0, H))}" r="{f(rng.choice([0.4, 0.6, 0.8]))}" '
            f'fill="#FFFFFF" fill-opacity="{f(rng.uniform(0.15, 0.7))}"/>'
            for _ in range(260)
        )
    )
    base = "M" + " L".join(f"{x},{f(yb(x))}" for x in range(-20, W + 21, 12))
    body.append(
        f'<path d="{base}" fill="none" stroke="#2EE6B5" stroke-width="46" stroke-opacity="0.32" filter="url(#au30)"/>'
    )
    cur = []
    for x in np.arange(-10, W + 10, 3.2):
        L = 70 + 90 * (0.5 + 0.5 * math.sin(x / 140 + 1.3)) * rng.uniform(0.6, 1.15)
        y = yb(x)
        cur.append(
            f'<rect x="{f(x)}" y="{f(y - L)}" width="2.6" height="{f(L)}" fill="url(#curt)" opacity="{f(rng.uniform(0.35, 1))}"/>'
        )
    body.append(f'<g filter="url(#au3)">{"".join(cur)}</g>')
    cur2 = []
    for x in np.arange(300, W + 10, 4.0):
        y = yb(x, 2.1, 0.7) - 70
        L = 40 + 60 * rng.random()
        cur2.append(
            f'<rect x="{f(x)}" y="{f(y - L)}" width="3" height="{f(L)}" fill="url(#curt2)" opacity="{f(rng.uniform(0.3, 0.9))}"/>'
        )
    body.append(f'<g filter="url(#au3)">{"".join(cur2)}</g>')
    body.append(lattice("url(#fieldA)", "url(#wordA)", "#A7F3D0", sparkle_op=0.5))
    d, g = glow_path(
        past, fut, line="#FFFFFF", glow="#3BE4C4", future_col="#F5D0FE", spark="#FFC46B", x_from=x0, x_to=x1, pid="au"
    )
    defs.append(d)
    body.append(g)
    body.append(tethers(MILESTONES, segs, "#FFFFFF"))
    d, g = luminous_bulb(line="#FFFFFF", glow="#5EEAD4", core="#FFD27A", rays=24, ray_color="#C4B5FD")
    defs.append(d)
    body.append(g)
    body.append(
        slots(
            MILESTONES,
            "ring",
            dict(
                line="#F2F7FF",
                fill="#050A1C",
                fill_op=0.85,
                muted="#A5B4FC",
                spark="#FFC46B",
                glow="#3BE4C4",
                year="#C7D2FE",
            ),
        )
    )
    d, g = vignette(0.5)
    defs.append(d)
    body.append(g)
    d, g = grain()
    defs.append(d)
    body.append(g)
    return svg_doc(defs, body)


# ═════════════════════════════════════════════════════════════════════════════
# 5 · COSMOS — a constellation leading to a nova
# ═════════════════════════════════════════════════════════════════════════════
def v_cosmos():
    _, _, segs, _, _ = journey()
    rng = random.Random(21)
    cx, cy = core_point()
    on = [m for m in MILESTONES if m["kind"] != "minor"]
    pts = list(ORIGIN[1:]) + [m["at"] for m in on] + [plug_point()]
    last = max(i for i, m in enumerate(on) if m["kind"] == "major") + 1
    defs = [
        radial("sky", 900, 140, 1100, [(0, "#1B1042", 1), (0.5, "#0B0620", 1), (1, "#030108", 1)]),
        blur_filter("neb", 55),
        blur_filter("st", 1.2),
        radial("wordC", cx, cy, 1050, [(0, "#FFFFFF", 0.85), (1, "#E9D5FF", 0.26)]),
        slot_defs("#A78BFA", "#FFD68A"),
    ]
    body = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    for col, (x, y), r, op in (
        ("#6D28D9", (560, 110), 230, 0.45),
        ("#2563EB", (1120, 260), 260, 0.35),
        ("#C026D3", (260, 60), 170, 0.30),
        ("#7C3AED", (1450, 120), 210, 0.35),
    ):
        body.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" fill-opacity="{op}" filter="url(#neb)"/>')
    stars = []
    for _ in range(700):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        stars.append(
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rng.choice([0.35, 0.5, 0.6, 0.8, 1.1]))}" fill="#FFFFFF" fill-opacity="{f(rng.uniform(0.15, 0.9))}"/>'
        )
    for _ in range(9):
        x, y = rng.uniform(80, W - 260), rng.uniform(15, H - 40)
        stars.append(f'<path d="{star4(x, y, rng.uniform(5, 9), 0.12)}" fill="#FFFFFF" fill-opacity="0.85"/>')
    body.append("".join(stars))
    body.append(lattice("none", "url(#wordC)", None, field=False, word_weight="normal"))
    # constellation lines
    lines = []
    for i, (a, b) in enumerate(itertools.pairwise(pts)):
        future = i >= last
        lines.append(
            f'<line x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" stroke="{"#FFD68A" if future else "#FFFFFF"}" '
            f'stroke-opacity="{0.85 if future else 0.6}" stroke-width="{1.4 if future else 1.1}"'
            f"{' stroke-dasharray="0.1 6" stroke-linecap="round"' if future else ''}/>"
        )
    body.append("".join(lines))
    body.append(tethers(MILESTONES, segs, "#FFFFFF", dot=False))
    d, g = luminous_bulb(
        line="#FFFFFF", glow="#B79CFF", core="#FFE3A3", rays=36, ray_len=(0.7, 2.3), bloom=1.15, ray_color="#E9D5FF"
    )
    defs.append(d)
    body.append(g)
    body.append(
        slots(
            MILESTONES,
            "star",
            dict(
                line="#FFFFFF",
                fill="#120A2C",
                fill_op=0.7,
                muted="#C4B5FD",
                spark="#FFD68A",
                glow="#A78BFA",
                year="#D8CCFF",
            ),
        )
    )
    d, g = vignette(0.35)
    defs.append(d)
    body.append(g)
    d, g = grain()
    defs.append(d)
    body.append(g)
    return svg_doc(defs, body)


# ═════════════════════════════════════════════════════════════════════════════
# 6 · EXPÉDITION — a topographic map; the bulb is the summit
# ═════════════════════════════════════════════════════════════════════════════
def v_topo():
    from scipy.ndimage import gaussian_filter
    from skimage import measure

    past, fut, segs, _x0, _x1 = journey()
    cx, cy = core_point()
    rng = np.random.default_rng(3)
    k = 4.0
    gw, gh = int(W / k), int(H / k)
    yy, xx = np.mgrid[0:gh, 0:gw] * k
    z = 1.0 * np.exp(-(((xx - cx) / 210) ** 2 + ((yy - cy) / 150) ** 2))
    for _ in range(14):
        px, py = rng.uniform(0, W * 0.85), rng.uniform(-40, H + 40)
        s = rng.uniform(60, 170)
        z += rng.uniform(0.15, 0.5) * np.exp(-(((xx - px) / s) ** 2 + ((yy - py) / (s * 0.8)) ** 2))
    z += gaussian_filter(rng.normal(0, 1, (gh, gw)), 9) * 0.9
    levels = np.linspace(z.min() + 0.02, z.max() - 0.01, 30)
    paths = []
    for i, lv in enumerate(levels):
        idx = i % 5 == 0
        for c in measure.find_contours(z, lv):
            if len(c) < 6:
                continue
            d_ = "M" + " L".join(f"{f(p[1] * k)},{f(p[0] * k)}" for p in c[::2])
            paths.append(
                f'<path d="{d_}" fill="none" stroke="#8DB8A8" stroke-opacity="{0.30 if idx else 0.14}" stroke-width="{1.1 if idx else 0.6}"/>'
            )
    defs = [
        linear("sky", 0, 0, 400, H, [(0, "#0B1715", 1), (1, "#13272A", 1)]),
        radial("pool", cx, cy, 560, [(0, "#FFB36B", 0.25), (0.5, "#FFB36B", 0.06), (1, "#FFB36B", 0)]),
        radial("wordT", cx, cy, 1050, [(0, "#FFE7C2", 0.75), (1, "#CFE3DB", 0.18)]),
        slot_defs("#F2A65A", "#FFD27A"),
    ]
    body = [
        f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
        "".join(paths),
        f'<rect width="{W}" height="{H}" fill="url(#pool)"/>',
        lattice("none", "url(#wordT)", None, field=False),
    ]
    # compass rose (no letters)
    rx, ry = 70, 66
    body.append(
        f'<g opacity="0.55"><circle cx="{rx}" cy="{ry}" r="30" fill="none" stroke="#CFE3DB" stroke-width="0.8"/>'
        f'<path d="{star4(rx, ry, 26, 0.16)}" fill="none" stroke="#CFE3DB" stroke-width="0.9"/>'
        f'<path d="M{rx},{ry - 26} L{rx + 4},{ry} L{rx},{ry} Z" fill="#F2A65A"/></g>'
    )
    dp, df = path_d(past), path_d(fut)
    defs.append(blur_filter("tb", 5))
    body.append(
        f'<path d="{dp}" fill="none" stroke="#F2A65A" stroke-width="7" stroke-opacity="0.35" filter="url(#tb)"/>'
    )
    body.append(
        f'<path d="{dp}" fill="none" stroke="#F7B977" stroke-width="2.4" stroke-dasharray="9 5" stroke-linecap="round"/>'
    )
    body.append(
        f'<path d="{df}" fill="none" stroke="#FFE2B8" stroke-width="2" stroke-dasharray="0.1 7" stroke-linecap="round"/>'
    )
    body.append(tethers(MILESTONES, segs, "#F7B977"))
    d, g = luminous_bulb(line="#FFF6EA", glow="#FFB36B", core="#FFE7B0", rays=28, ray_color="#FFC98A")
    defs.append(d)
    body.append(g)
    body.append(
        slots(
            MILESTONES,
            "pin",
            dict(line="#F7B977", fill="#0E1C1B", muted="#8DB8A8", spark="#FFD27A", glow="#F2A65A", year="#CFE3DB"),
        )
    )
    d, g = vignette(0.45)
    defs.append(d)
    body.append(g)
    d, g = grain()
    defs.append(d)
    body.append(g)
    return svg_doc(defs, body)


# ═════════════════════════════════════════════════════════════════════════════
# 7 · CIRCUIT — a PCB where the career is the main trace
# ═════════════════════════════════════════════════════════════════════════════
def pcb_route(pts):
    """Orthogonal + 45° routing through points (classic PCB look)."""
    out = [pts[0]]
    for (ax, ay), (bx, by) in itertools.pairwise(pts):
        dx, dy = bx - ax, by - ay
        diag = min(abs(dx), abs(dy))
        sx, sy = math.copysign(1, dx), math.copysign(1, dy)
        run = (abs(dx) - diag) / 2
        p1 = (ax + sx * run, ay)
        p2 = (p1[0] + sx * diag, ay + sy * diag)
        if abs(dy) > abs(dx):  # mostly vertical
            run = (abs(dy) - diag) / 2
            p1 = (ax, ay + sy * run)
            p2 = (ax + sx * diag, p1[1] + sy * diag)
        out += [p1, p2, (bx, by)]
    return out


def v_circuit():
    rng = random.Random(8)
    cx, cy = core_point()
    on = [m for m in MILESTONES if m["kind"] != "minor"]
    plug = plug_point()
    pts = [(300, 396), (380, 318)] + [m["at"] for m in on] + [(1414, 360), plug]
    route = pcb_route(pts)
    last = 2 + max(i for i, m in enumerate(on) if m["kind"] == "major")
    k = 3 * last
    past, fut = route[: k + 1], route[k:]

    def poly(P):
        return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in P)

    defs = [
        linear("sky", 0, 0, 300, H, [(0, "#021C15", 1), (1, "#06362A", 1)]),
        radial("pool", cx, cy, 560, [(0, "#FFC870", 0.22), (0.5, "#FFC870", 0.05), (1, "#FFC870", 0)]),
        radial("silk", cx, cy, 1050, [(0, "#FFFFFF", 0.62), (1, "#E8F5EE", 0.22)]),
        blur_filter("cb", 5),
        slot_defs("#3DDC97", "#FFD27A"),
    ]
    body = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    vias = [
        f'<circle cx="{x}" cy="{y}" r="0.9" fill="#8FE3B8" fill-opacity="0.12"/>'
        for x in range(12, W, 24)
        for y in range(12, H, 24)
    ]
    body.append("".join(vias))
    tr = []
    for _ in range(46):
        x, y = rng.randrange(0, W, 12), rng.randrange(0, H, 12)
        P = [(x, y)]
        for _ in range(rng.randint(2, 5)):
            d_ = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1)])
            L = rng.randint(3, 14) * 12
            x, y = x + d_[0] * L, y + d_[1] * L
            P.append((x, y))
        tr.append(
            f'<path d="{poly(P)}" fill="none" stroke="#2FAF7A" stroke-opacity="0.22" stroke-width="1.4" stroke-linejoin="round"/>'
        )
        tr.append(
            f'<circle cx="{P[-1][0]}" cy="{P[-1][1]}" r="3" fill="none" stroke="#2FAF7A" stroke-opacity="0.35" stroke-width="1.2"/>'
        )
    body.append("".join(tr))
    body.append(f'<rect width="{W}" height="{H}" fill="url(#pool)"/>')
    body.append(lattice("none", "url(#silk)", None, field=False))
    body.append(
        f'<path d="{poly(past)}" fill="none" stroke="#FFC870" stroke-width="8" stroke-opacity="0.35" filter="url(#cb)"/>'
    )
    body.append(f'<path d="{poly(past)}" fill="none" stroke="#E3B35C" stroke-width="3.2" stroke-linejoin="round"/>')
    body.append(
        f'<path d="{poly(fut)}" fill="none" stroke="#E3B35C" stroke-width="2.4" stroke-opacity="0.8" stroke-dasharray="6 5" stroke-linejoin="round"/>'
    )
    # current pulses
    pul = []
    for (ax, ay), (bx, by) in itertools.pairwise(past):
        L = math.hypot(bx - ax, by - ay)
        for t in np.arange(0.2, 1, 0.5):
            if L > 30:
                pul.append(
                    f'<circle cx="{f(ax + (bx - ax) * t)}" cy="{f(ay + (by - ay) * t)}" r="2.3" fill="#FFF3D6"/>'
                )
    body.append("".join(pul))

    def y_on_route(x):
        for (ax, ay), (bx, by) in itertools.pairwise(route):
            if min(ax, bx) <= x <= max(ax, bx) and ax != bx:
                return ay + (by - ay) * (x - ax) / (bx - ax)
        return None

    for m in MILESTONES:
        if m["kind"] == "minor":
            x, y = m["at"]
            yr = y_on_route(x)
            if yr is not None:
                body.append(
                    f'<path d="M{f(x)},{f(y)} V{f(yr)}" stroke="#E3B35C" stroke-opacity="0.75" stroke-width="1.6"/>'
                    f'<circle cx="{f(x)}" cy="{f(yr)}" r="3.2" fill="#E3B35C"/>'
                )
    d, g = luminous_bulb(line="#FFF8EA", glow="#FFC870", core="#FFFFFF", rays=24, ray_color="#FFD99A")
    defs.append(d)
    body.append(g)
    body.append(
        slots(
            MILESTONES,
            "chip",
            dict(
                line="#E3B35C",
                fill="#0A1A15",
                muted="#8FE3B8",
                spark="#E3B35C",
                glow="#3DDC97",
                year="#B9E8D0",
                year_font="DejaVu Sans Mono",
                year_weight=400,
                halo=False,
                year_dy=24,
            ),
        )
    )
    d, g = vignette(0.45)
    defs.append(d)
    body.append(g)
    d, g = grain()
    defs.append(d)
    body.append(g)
    return svg_doc(defs, body)


# ═════════════════════════════════════════════════════════════════════════════
# 8 · LUMIÈRE — light paper, golden radiance
# ═════════════════════════════════════════════════════════════════════════════
def v_lumiere():
    past, fut, segs, x0, x1 = journey()
    cx, cy = core_point()
    defs = [
        linear("sky", 0, 0, 300, H, [(0, "#F5F8FB", 1), (1, "#D8E3EE", 1)]),
        radial("fieldL", cx, cy, 1150, [(0, "#C98A1B", 0.45), (0.3, "#5B6F86", 0.10), (1, "#1E3A55", 0.06)]),
        radial("wordL", cx, cy, 1100, [(0, "#C98A1B", 0.85), (0.4, "#4C6680", 0.35), (1, "#1E3A55", 0.20)]),
        blur_filter("asoft", 3),
        slot_defs("#7DB4E6", "#E09A28"),
    ]
    body = [
        f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
        lattice("url(#fieldL)", "url(#wordL)", "#3E7CC0", sparkle_op=0.35),
    ]
    d_, g_ = grain(0.6)
    defs.append(d_)
    d, g = glow_path(
        past,
        fut,
        line="#132638",
        glow="#7DB4E6",
        future_col="#132638",
        spark="#E09A28",
        x_from=x0,
        x_to=x1,
        gop=0.45,
        pid="lu",
    )
    defs.append(d)
    body.append(g)
    body.append(tethers(MILESTONES, segs, "#132638"))
    d, g = luminous_bulb(
        line="#132638",
        glow="#FFB627",
        core="#FFC93C",
        white="#FFF6D6",
        rays=30,
        ray_color="#FFAE1A",
        bloom=1.6,
        glass_edge="#FFD866",
        glass_strength=1.5,
        line_glow_gain=1.6,
    )
    defs.append(d)
    body.append(g)
    body.append(
        slots(
            MILESTONES,
            "disc",
            dict(
                line="#132638",
                fill="#FFFFFF",
                fill_op=1,
                muted="#4E6A82",
                spark="#E09A28",
                glow="#7DB4E6",
                year="#3E5871",
                shadow=True,
            ),
        )
    )
    body.append(g_)
    return svg_doc(defs, body)


# ═════════════════════════════════════════════════════════════════════════════
# 9 · PRISME — vivid gradient mesh, frosted glass
# ═════════════════════════════════════════════════════════════════════════════
def v_prisme():
    past, fut, segs, x0, x1 = journey()
    defs = [
        blur_filter("mesh", 85),
        linear("fieldP", 0, 0, W, 0, [(0, "#FFFFFF", 0.04), (1, "#FFFFFF", 0.09)]),
        linear("wordP", 0, 0, W, 0, [(0.25, "#FFFFFF", 0.22), (0.85, "#FFFFFF", 0.52)]),
        slot_defs("#FFFFFF", "#FFD27A"),
    ]
    body = [f'<rect width="{W}" height="{H}" fill="#140F35"/>']
    for i, (col, (x, y), r, op) in enumerate(
        (
            ("#4F46E5", (260, 40), 520, 0.95),
            ("#7C3AED", (720, 380), 520, 0.85),
            ("#DB2777", (1130, -10), 460, 0.80),
            ("#F97316", (1580, 400), 420, 0.75),
            ("#06B6D4", (980, 250), 300, 0.45),
            ("#16123F", (110, 400), 420, 0.85),
        )
    ):
        defs.append(
            radial(f"m{i}", x, y, r, [(0, col, op), (0.35, col, op * 0.75), (0.7, col, op * 0.28), (1, col, 0)])
        )
        body.append(f'<rect width="{W}" height="{H}" fill="url(#m{i})"/>')
    body.append(lattice("url(#fieldP)", "url(#wordP)", "#FFFFFF", sparkle_op=0.4))
    d, g = glow_path(
        past,
        fut,
        line="#FFFFFF",
        glow="#FFFFFF",
        future_col="#FFFFFF",
        spark="#FFD27A",
        x_from=x0,
        x_to=x1,
        gop=0.45,
        pid="pr",
    )
    defs.append(d)
    body.append(g)
    body.append(tethers(MILESTONES, segs, "#FFFFFF"))
    d, g = luminous_bulb(line="#FFFFFF", glow="#FFFFFF", core="#FFD27A", rays=22, bloom=0.9, ray_color="#FFFFFF")
    defs.append(d)
    body.append(g)
    body.append(
        slots(
            MILESTONES,
            "square",
            dict(
                line="#FFFFFF",
                fill="#FFFFFF",
                fill_op=0.16,
                muted="#FFFFFF",
                spark="#FFD27A",
                glow="#FFFFFF",
                year="#FFFFFF",
                year_op=0.8,
                halo=False,
                year_dy=22,
            ),
        )
    )
    d, g = grain(1.2, 18)
    defs.append(d)
    body.append(g)
    return svg_doc(defs, body)


# ═════════════════════════════════════════════════════════════════════════════
# 10 · TERMINAL — phosphor π rain, amber idea
# ═════════════════════════════════════════════════════════════════════════════
def v_terminal():
    past, fut, segs, x0, x1 = journey()
    cx, cy = core_point()
    rng = random.Random(42)
    cw, ch, size = 8.0, 9.5, 13.3
    dx = (cw - size * 0.6021) / 2
    rain = []
    for c in range(int(W / cw) + 1):
        if rng.random() < 0.55:
            head = rng.uniform(-20, H + 60)
            n = rng.randint(6, 26)
            for j in range(n):
                y = head - j * ch
                if 0 < y < H + 10:
                    op = (0.55 if j == 0 else 0.22 * (1 - j / n)) * rng.uniform(0.6, 1)
                    col = "#D9FFE8" if j == 0 else "#39FF88"
                    rain.append(f'<text x="{f(c * cw + dx)}" y="{f(y)}" fill="{col}" fill-opacity="{f(op)}">π</text>')
    scan = "".join(
        f'<rect x="0" y="{y}" width="{W}" height="1.2" fill="#000" fill-opacity="0.22"/>' for y in range(0, H, 3)
    )
    defs = [
        radial("sky", 0.5, 0.45, 0.8, [(0, "#04120A", 1), (1, "#010402", 1)], user=False),
        radial("pool", cx, cy, 540, [(0, "#FFB000", 0.20), (0.5, "#FFB000", 0.05), (1, "#FFB000", 0)]),
        linear("wordG", 0, 0, W, 0, [(0.2, "#39FF88", 0.45), (0.85, "#B8FFD3", 0.85)]),
        slot_defs("#39FF88", "#FFB000"),
    ]
    body = [
        f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
        f'<g font-family="DejaVu Sans Mono" font-size="{size}">{"".join(rain)}</g>',
        f'<rect width="{W}" height="{H}" fill="url(#pool)"/>',
        lattice("none", "url(#wordG)", None, field=False),
        '<text x="36" y="56" font-family="DejaVu Sans Mono" font-size="26" fill="#39FF88" fill-opacity="0.85">&gt;_</text>',
    ]
    d, g = glow_path(
        past, fut, line="#B8FFD3", glow="#39FF88", future_col="#B8FFD3", spark="#FFB000", x_from=x0, x_to=x1, pid="te"
    )
    defs.append(d)
    body.append(g)
    body.append(tethers(MILESTONES, segs, "#B8FFD3"))
    d, g = luminous_bulb(line="#FFE2A0", glow="#FFB000", core="#FFF0C2", rays=24, ray_color="#FFC23D")
    defs.append(d)
    body.append(g)
    body.append(scan)
    body.append(
        slots(
            MILESTONES,
            "term",
            dict(
                line="#39FF88",
                fill="#021208",
                muted="#39FF88",
                spark="#FFB000",
                glow="#39FF88",
                year="#7DFFB0",
                year_font="DejaVu Sans Mono",
                year_weight=400,
                halo=False,
                year_dy=24,
            ),
        )
    )
    d, g = vignette(0.6)
    defs.append(d)
    body.append(g)
    return svg_doc(defs, body)


VARIANTS = [
    ("01_nova", v_nova),
    ("02_odyssee", v_odyssee),
    ("03_blueprint", v_blueprint),
    ("04_aurora", v_aurora),
    ("05_cosmos", v_cosmos),
    ("06_expedition", v_topo),
    ("07_circuit", v_circuit),
    ("08_lumiere", v_lumiere),
    ("09_prisme", v_prisme),
    ("10_terminal", v_terminal),
    ("11_odyssee_abyss", v_odyssee_abyss),
    ("12_odyssee_tide", v_odyssee_tide),
    ("13_odyssee_cobalt", v_odyssee_cobalt),
    ("14_odyssee_cyanotype", v_odyssee_cyanotype),
    ("15_odyssee_nocturne", v_odyssee_nocturne),
    ("16_odyssee_marine", v_odyssee_marine),
    ("17_odyssee_lagoon", v_odyssee_lagoon),
    ("18_odyssee_techdark", v_odyssee_techdark),
    ("19_odyssee_azure", v_odyssee_azure),
    ("20_odyssee_glacier", v_odyssee_glacier),
    ("21_odyssee_frost", v_odyssee_frost),
    ("22_odyssee_techlight", v_odyssee_techlight),
    ("23_odyssee_mist", v_odyssee_mist),
    ("24_odyssee_steel", v_odyssee_steel),
    ("25_odyssee_skyline", v_odyssee_skyline),
]
