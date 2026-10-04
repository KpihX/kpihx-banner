"""Shared building blocks for the KπX banner explorations."""

from __future__ import annotations

import base64
import io
import math
import random
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .config import FONT_BOLD, LOGO_PATH, LOGOS_DIR, MONO_ADV

W, H = 1584, 396
LOGO = LOGO_PATH  # the KπX-Labs logo (the bulb is cropped from it)
LOGOS = LOGOS_DIR  # official logos: <id>.svg|png|jpg|webp

# ── journey (same story in every variant unless a variant overrides it) ──────
MILESTONES = [
    dict(id="enspy", at=(508, 318), kind="major", year="2021"),
    dict(id="polytechnique", at=(676, 262), kind="major", year="2024"),
    dict(id="apprentis", at=(756, 352), kind="minor", year="2024"),
    dict(id="lokad", at=(846, 300), kind="major", year="2025"),
    dict(id="hiparis", at=(914, 222), kind="minor", year="2025", award=True),
    dict(id="ipai", at=(986, 346), kind="minor", year="2026", award=True),
    dict(id="dxo", at=(1064, 262), kind="major", year="2026"),
    dict(id="next", at=(1222, 300), kind="ghost", year="2027"),
]
ORIGIN = [(262, 440), (372, 378)]
APPROACH = (1342, 362)
BULB = dict(cx=1414, top=44, h=236)
R = {"major": 30.0, "minor": 19.0, "ghost": 30.0}


def f(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".")


def png_uri(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return r, g, b


def svg_doc(defs: list[str], body: list[str]) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        f"<defs>{''.join(defs)}</defs>{''.join(body)}</svg>"
    )


def blur_filter(fid: str, sd: float) -> str:
    return (
        f'<filter id="{fid}" x="-50%" y="-50%" width="200%" height="200%">'
        f'<feGaussianBlur stdDeviation="{f(sd)}"/></filter>'
    )


def radial(gid: str, cx, cy, r, stops, user=True) -> str:
    units = ' gradientUnits="userSpaceOnUse"' if user else ""
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{f(a)}"/>' for o, c, a in stops)
    return f'<radialGradient id="{gid}" cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}"{units}>{s}</radialGradient>'


def linear(gid: str, x1, y1, x2, y2, stops) -> str:
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{f(a)}"/>' for o, c, a in stops)
    return (
        f'<linearGradient id="{gid}" x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" '
        f'gradientUnits="userSpaceOnUse">{s}</linearGradient>'
    )


def vignette(strength=0.45, color="#000") -> tuple[str, str]:
    d = radial("vig", 0.55, 0.45, 0.78, [(0.5, color, 0), (1, color, strength)], user=False)
    return d, f'<rect width="{W}" height="{H}" fill="url(#vig)"/>'


def grain(op=1.0, strength=14, seed=1) -> tuple[str, str]:
    """Film grain tile (kills gradient banding, adds tooth)."""
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (256, 256))
    a = np.clip(np.abs(n) * strength, 0, 255)
    c = np.where(n > 0, 255, 0)
    tile = Image.fromarray(np.dstack([c, c, c, a]).astype(np.uint8), "RGBA")
    d = (
        f'<pattern id="grain" width="128" height="128" patternUnits="userSpaceOnUse">'
        f'<image href="{png_uri(tile)}" width="128" height="128"/></pattern>'
    )
    return d, f'<rect width="{W}" height="{H}" fill="url(#grain)" opacity="{f(op)}"/>'


def star4(cx, cy, r, k=0.28) -> str:
    q = r * k
    pts = [
        (cx, cy - r),
        (cx + q, cy - q),
        (cx + r, cy),
        (cx + q, cy + q),
        (cx, cy + r),
        (cx - q, cy + q),
        (cx - r, cy),
        (cx - q, cy - q),
    ]
    return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts) + "Z"


# ── text → π mask ────────────────────────────────────────────────────────────
def word_mask(text, cap_rows, aspect, tracking=0.03, font=FONT_BOLD):
    size = 800
    ft = ImageFont.truetype(font, size)
    width = int(sum(ft.getlength(c) for c in text) + tracking * size * len(text)) + 400
    img = Image.new("L", (width, size * 2), 0)
    d = ImageDraw.Draw(img)
    x, y0 = 200.0, 300
    for c in text:
        d.text((x, y0), c, font=ft, fill=255)
        x += ft.getlength(c) + tracking * size
    _, top, _, base = d.textbbox((0, y0), "H", font=ft)
    bbox = img.getbbox()
    if bbox is None:
        return np.zeros((cap_rows, 1), dtype=bool)
    left, _, right, _ = bbox
    crop = img.crop((left, top, right, base))
    cols = max(1, round(aspect * cap_rows * crop.width / crop.height))
    return np.asarray(crop.resize((cols, cap_rows), Image.Resampling.BOX)) > 127


def lattice(
    field_paint,
    word_paint,
    sparkle_color=None,
    *,
    cw=8.0,
    ch=9.5,
    size=13.3,
    density=0.5,
    sparkle=0.016,
    sparkle_op=0.55,
    word="KπX-Labs",
    cap_rows=13,
    left=410,
    cy=112,
    word_weight="bold",
    seed=314,
    field=True,
    font="DejaVu Sans Mono",
    glyph="π",
    region=None,
) -> str:
    rng = random.Random(seed)
    cols, rows = math.ceil(W / cw) + 1, math.ceil(H / ch) + 1
    wmask = np.zeros((rows, cols), bool)
    if word:
        m = word_mask(word, cap_rows, ch / cw)
        r0, c0 = round((cy - cap_rows * ch / 2) / ch), round(left / cw)
        rr, cc = np.nonzero(m)
        ok = (rr + r0 < rows) & (cc + c0 < cols) & (rr + r0 >= 0)
        wmask[rr[ok] + r0, cc[ok] + c0] = True
    dx = (cw - size * MONO_ADV) / 2
    base = ch / 2 + size * 0.27
    frows, wrows, sp = [], [], []
    for r in range(rows):
        y = r * ch + base
        if field:
            free = [
                c
                for c in range(cols)
                if not wmask[r, c] and rng.random() < density and (region is None or region(c * cw, y))
            ]
            lit = [c for c in free if sparkle_color and rng.random() < sparkle]
            plain = sorted(set(free) - set(lit))
            if plain:
                frows.append(
                    f'<text x="{" ".join(f(c * cw + dx) for c in plain)}" y="{f(y)}">{glyph * len(plain)}</text>'
                )
            for c in lit:
                sp.append(
                    f'<text x="{f(c * cw + dx)}" y="{f(y)}" fill-opacity="{f(sparkle_op * rng.uniform(0.35, 1))}">{glyph}</text>'
                )
        hits = np.nonzero(wmask[r])[0]
        if hits.size:
            wrows.append(f'<text x="{" ".join(f(c * cw + dx) for c in hits)}" y="{f(y)}">{glyph * hits.size}</text>')
    out = f'<g font-family="{font}, monospace" font-size="{f(size)}">'
    if frows:
        out += f'<g fill="{field_paint}">{"".join(frows)}</g>'
    if sp:
        out += f'<g fill="{sparkle_color}">{"".join(sp)}</g>'
    if wrows:
        out += f'<g fill="{word_paint}" font-weight="{word_weight}">{"".join(wrows)}</g>'
    return out + "</g>"


# ── journey path ─────────────────────────────────────────────────────────────
def catmull_rom(points):
    P = [np.array(p, float) for p in points]
    P = [P[0], *P, P[-1]]
    return [
        (P[i], P[i] + (P[i + 1] - P[i - 1]) / 6, P[i + 1] - (P[i + 2] - P[i]) / 6, P[i + 1])
        for i in range(1, len(P) - 2)
    ]


def path_d(segs) -> str:
    s = segs[0][0]
    return f"M{f(s[0])},{f(s[1])} " + " ".join(
        f"C{f(a[0])},{f(a[1])} {f(b[0])},{f(b[1])} {f(p[0])},{f(p[1])}" for _, a, b, p in segs
    )


def bez(seg, u):
    p0, c1, c2, p1 = seg
    return (1 - u) ** 3 * p0 + 3 * (1 - u) ** 2 * u * c1 + 3 * (1 - u) * u**2 * c2 + u**3 * p1


def nearest_on(segs, q):
    q = np.array(q, float)
    pts = [bez(s, u) for s in segs for u in np.linspace(0, 1, 50)]
    return min(pts, key=lambda p: float(((p - q) ** 2).sum()))


def plug_point(b=BULB):
    return (b["cx"], b["top"] + b["h"] - 2)


def core_point(b=BULB):
    return (b["cx"], b["top"] + 0.33 * b["h"])


def journey(ms=MILESTONES, origin=ORIGIN, approach=APPROACH, bulb=BULB):
    on = [m for m in ms if m["kind"] in ("major", "ghost")]
    pts = list(origin) + [m["at"] for m in on] + [approach, plug_point(bulb)]
    segs = catmull_rom(pts)
    last = max(i for i, m in enumerate(on) if m["kind"] == "major")
    k = len(origin) + last
    return segs[:k], segs[k:], segs, pts[0][0], pts[k][0]


def tethers(ms, segs, color, op=0.45, dot=True) -> str:
    out = []
    for m in ms:
        if m["kind"] == "minor":
            p = nearest_on(segs, m["at"])
            out.append(
                f'<line x1="{f(m["at"][0])}" y1="{f(m["at"][1])}" x2="{f(p[0])}" y2="{f(p[1])}" '
                f'stroke="{color}" stroke-opacity="{op}" stroke-width="0.9" stroke-dasharray="0.1 3.6" stroke-linecap="round"/>'
            )
            if dot:
                out.append(f'<circle cx="{f(p[0])}" cy="{f(p[1])}" r="2.2" fill="{color}"/>')
    return "".join(out)


# ── the bulb ─────────────────────────────────────────────────────────────────
class BulbArt:
    """The bulb cropped from the KπX-Labs logo, with an interior mask for lit glass."""

    PAD = 60

    def __init__(self, path=LOGO):
        a = np.asarray(Image.open(path).convert("RGBA"))[..., 3]
        ink = a > 20
        rows = np.nonzero(ink.any(1))[0]
        y_end = next(y for y in range(rows.min(), rows.max() + 1) if not ink[y].any())
        ys, xs = np.nonzero(ink[:y_end])
        crop = a[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
        crop = np.where(crop > 40, crop, 0).astype(np.uint8)  # drop background-removal haze
        p = self.PAD
        self.alpha = np.pad(crop, p)
        walls = Image.new("L", (self.alpha.shape[1], self.alpha.shape[0]), 0)
        walls.paste(Image.fromarray(np.where(self.alpha > 60, 255, 0).astype(np.uint8)))
        ImageDraw.floodfill(walls, (0, 0), 128)
        self.inside = np.asarray(walls) == 0
        self.h0, self.w0 = crop.shape
        self.aspect = self.w0 / self.h0

    def _rgba(self, color, alpha):
        r, g, b = rgb(color)
        h, w = alpha.shape
        return png_uri(
            Image.fromarray(
                np.dstack([np.full((h, w), r), np.full((h, w), g), np.full((h, w), b), np.clip(alpha, 0, 255)]).astype(
                    np.uint8
                ),
                "RGBA",
            )
        )

    def lines(self, color):
        return self._rgba(color, self.alpha.astype(float))

    def glow(self, color, radius, gain):
        bl = np.asarray(Image.fromarray(self.alpha).filter(ImageFilter.GaussianBlur(radius))).astype(float)
        return self._rgba(color, bl * gain)

    def glass(self, core, edge, strength=1.0, cy=0.36):
        h, w = self.alpha.shape
        yy, xx = np.mgrid[0:h, 0:w]
        cx, cyy = w / 2, self.PAD + cy * self.h0
        d = np.sqrt(((xx - cx) / (0.5 * self.w0)) ** 2 + ((yy - cyy) / (0.42 * self.h0)) ** 2)
        t = np.clip(1 - d, 0, 1) ** 1.3
        c1, c2 = np.array(rgb(core), float), np.array(rgb(edge), float)
        col = c2 * (1 - t[..., None]) + c1 * t[..., None]
        a = self.inside * np.clip((0.22 + 0.78 * t) * 255 * strength, 0, 255)
        return png_uri(Image.fromarray(np.dstack([col, a]).astype(np.uint8), "RGBA"))


_BULB = None


def bulb_art() -> BulbArt:
    global _BULB
    if _BULB is None:
        _BULB = BulbArt()
    return _BULB


def luminous_bulb(
    *,
    line,
    glow,
    core,
    white="#FFFFFF",
    bloom=1.0,
    rays=24,
    ray_color=None,
    ray_len=(0.9, 1.9),
    glass_edge=None,
    glass_strength=1.05,
    line_glow_gain=2.4,
    b=BULB,
    seed=7,
    prefix="b",
) -> tuple[str, str]:
    art = bulb_art()
    h = b["h"]
    s = h / art.h0
    w = art.w0 * s
    pad = art.PAD * s
    x0, y0 = b["cx"] - w / 2 - pad, b["top"] - pad
    iw, ih = art.alpha.shape[1] * s, art.alpha.shape[0] * s
    cx, cy = core_point(b)
    rng = random.Random(seed)
    defs = [
        radial(
            f"{prefix}bloomA", cx, cy, 1.75 * h, [(0, glow, 0.42 * bloom), (0.35, glow, 0.16 * bloom), (1, glow, 0)]
        ),
        radial(
            f"{prefix}bloomB", cx, cy, 0.85 * h, [(0, core, 0.85 * bloom), (0.45, core, 0.28 * bloom), (1, core, 0)]
        ),
        radial(f"{prefix}hot", cx, cy, 0.22 * h, [(0, white, 0.80), (0.4, white, 0.25), (1, white, 0)]),
        radial(
            f"{prefix}ray",
            cx,
            cy,
            ray_len[1] * h,
            [(0, ray_color or glow, 0.38 * bloom), (0.55, ray_color or glow, 0.10 * bloom), (1, ray_color or glow, 0)],
        ),
    ]
    g = [f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(1.75 * h)}" fill="url(#{prefix}bloomA)"/>']
    if rays:
        polys = []
        for i in range(rays):
            a = 2 * math.pi * i / rays + rng.uniform(-0.12, 0.12)
            hw = math.radians(rng.uniform(0.7, 2.6))
            L = h * rng.uniform(*ray_len)
            p1 = (cx + L * math.cos(a - hw), cy + L * math.sin(a - hw))
            p2 = (cx + L * math.cos(a + hw), cy + L * math.sin(a + hw))
            polys.append(f"M{f(cx)},{f(cy)} L{f(p1[0])},{f(p1[1])} L{f(p2[0])},{f(p2[1])}Z")
        g.append(f'<path d="{" ".join(polys)}" fill="url(#{prefix}ray)"/>')
    g.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(0.85 * h)}" fill="url(#{prefix}bloomB)"/>')

    def img(uri: str, op: float = 1.0) -> str:
        return f'<image href="{uri}" x="{f(x0)}" y="{f(y0)}" width="{f(iw)}" height="{f(ih)}" opacity="{f(op)}"/>'

    g.append(img(art.glass(core, glass_edge or glow, glass_strength)))
    g.append(img(art.glow(glow, 16, line_glow_gain), 0.9))
    g.append(img(art.glow(white if line_glow_gain > 0 else line, 4, 2.0), 0.8))
    g.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(0.30 * h)}" fill="url(#{prefix}hot)"/>')
    g.append(img(art.lines(line)))
    return "".join(defs), "".join(g)


# ── official logos (dropped by you in logos/) ────────────────────────────────
MIME = {
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}


def find_logo(mid: str) -> Path | None:
    for ext in MIME:
        p = LOGOS / f"{mid}{ext}"
        if p.exists():
            return p
    return None


def logo_uri(path: Path) -> tuple[str, float]:
    """(data URI, width/height). Raster margins are trimmed so every logo fills its slot alike."""
    if path.suffix.lower() == ".svg":
        txt = path.read_text(errors="ignore")
        m = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', txt)
        a = float(m.group(1)) / float(m.group(2)) if m else 1.0
        return "data:image/svg+xml;base64," + base64.b64encode(path.read_bytes()).decode(), a
    im = Image.open(path).convert("RGBA")
    arr = np.asarray(im).astype(int)
    ink = arr[..., 3] > 10 if (arr[..., 3] < 250).any() else np.abs(arr[..., :3] - arr[0, 0, :3]).sum(-1) > 24
    ys, xs = np.nonzero(ink)
    if xs.size:
        mg = max(2, int(0.04 * max(np.ptp(xs), np.ptp(ys))))
        im = im.crop(
            (
                max(0, xs.min() - mg),
                max(0, ys.min() - mg),
                min(im.width, xs.max() + mg + 1),
                min(im.height, ys.max() + mg + 1),
            )
        )
    return png_uri(im), im.width / im.height


def plate_def(gid, x, y, r, colour, strength=0.94, user=True):
    """A plate that dissolves into the background instead of ending on a hard rim.

    This is what lets a logo sit *on* the banner rather than *in* a white disc:
    the fill starts at `strength` under the mark and reaches zero alpha at `r`.
    Always userSpaceOnUse: the caller passes pixels, not fractions.
    """
    if colour is None or colour == "none":
        return ""
    return radial(
        gid,
        x,
        y,
        r,
        [(0, colour, strength), (0.62, colour, strength * 0.88), (1, colour, 0)],
        user=True,
    )


def logo_in_circle(mid, x, y, r, bg, prefix, plate=None, plate_strength=0.94):
    p = find_logo(mid)
    if not p:
        return ""
    uri, a = logo_uri(p)
    Rr = (r - 2) * 0.80
    lw, lh = 2 * Rr * a / math.hypot(a, 1), 2 * Rr / math.hypot(a, 1)
    cid = f"{prefix}clip_{mid}"
    if plate == "none":
        # Explicitly bare: the mark sits straight on the artwork, no disc at all.
        under, extra = "", ""
    elif plate is None:
        under = f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r - 1.5)}" fill="{bg}"/>'
        extra = ""
    else:
        pid = f"{prefix}plate_{mid}"
        under = f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r + 9)}" fill="url(#{pid})"/>'
        extra = f"<defs>{plate_def(pid, x, y, r + 9, plate, plate_strength)}</defs>"
    return (
        f'{extra}<defs><clipPath id="{cid}"><circle cx="{f(x)}" cy="{f(y)}" r="{f(r - 2)}"/></clipPath></defs>'
        f"{under}"
        f'<image href="{uri}" x="{f(x - lw / 2)}" y="{f(y - lh / 2)}" width="{f(lw)}" height="{f(lh)}" '
        f'preserveAspectRatio="xMidYMid meet" clip-path="url(#{cid})"/>'
    )


def logo_in_square(mid, x, y, s, rx, bg, prefix, plate=None, plate_strength=0.94):
    p = find_logo(mid)
    if not p:
        return ""
    uri, a = logo_uri(p)
    inner = s - 5
    box = inner * 0.82
    lw, lh = (box, box / a) if a >= 1 else (box * a, box)
    if plate == "none":
        under, extra = "", ""
    elif plate is None:
        under = (
            f'<rect x="{f(x - inner / 2)}" y="{f(y - inner / 2)}" width="{f(inner)}" height="{f(inner)}" '
            f'rx="{f(max(1, rx - 2))}" fill="{bg}"/>'
        )
        extra = ""
    else:
        pid = f"{prefix}plate_{mid}"
        under = (
            f'<rect x="{f(x - inner / 2 - 6)}" y="{f(y - inner / 2 - 6)}" width="{f(inner + 12)}" '
            f'height="{f(inner + 12)}" rx="{f(max(1, rx + 4))}" fill="url(#{pid})"/>'
        )
        extra = f"<defs>{plate_def(pid, x, y, (inner + 12) * 0.78, plate, plate_strength)}</defs>"
    return (
        f"{extra}{under}"
        f'<image href="{uri}" x="{f(x - lw / 2)}" y="{f(y - lh / 2)}" width="{f(lw)}" height="{f(lh)}" preserveAspectRatio="xMidYMid meet"/>'
    )


# ── milestone slots ──────────────────────────────────────────────────────────
def year_label(m, x, y, r, color, font="Poppins, sans-serif", weight=300, op=0.85, size=None, dy=17):
    if not m.get("year"):
        return ""
    sz = size or (11 if m["kind"] != "minor" else 9.5)
    return (
        f'<text x="{f(x)}" y="{f(y + r + dy)}" text-anchor="middle" font-family="{font}" '
        f'font-weight="{weight}" font-size="{f(sz)}" letter-spacing="1.3" fill="{color}" '
        f'fill-opacity="{f(op if m["kind"] != "ghost" else op * 0.8)}">{m["year"]}</text>'
    )


def award(x, y, r, spark, prefix="a"):
    sx, sy = x + r * 0.8, y - r * 0.8
    return (
        f'<circle cx="{f(sx)}" cy="{f(sy)}" r="11" fill="url(#{prefix}sparkHalo)"/>'
        f'<path d="{star4(sx, sy, 6.8)}" fill="{spark}"/>'
    )


def slot_defs(glow, spark, prefix="a"):
    return radial(f"{prefix}halo", 0.5, 0.5, 0.5, [(0.45, glow, 0.45), (1, glow, 0)], user=False) + radial(
        f"{prefix}sparkHalo", 0.5, 0.5, 0.5, [(0, spark, 0.8), (1, spark, 0)], user=False
    )


def slot(m, style, P, prefix="a") -> str:
    """P: palette with line, fill, muted, spark, glow, year, year_font."""
    k = m["kind"]
    r = R[k]
    x, y = m["at"]
    g = []
    ghost = k == "ghost"
    halo = P.get("halo", True)
    if halo:
        g.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r + 20)}" fill="url(#{prefix}halo)"/>')
    dash = ' stroke-dasharray="3.2 4.2" stroke-linecap="round"' if ghost else ""
    L, F = P["line"], P["fill"]

    if style in ("ring", "disc", "frost", "star", "pin"):
        if style == "disc" and not ghost:
            if P.get("shadow"):
                g.append(
                    f'<circle cx="{f(x)}" cy="{f(y + 3)}" r="{f(r + 1)}" fill="#0B1F33" fill-opacity="0.18" filter="url(#{prefix}soft)"/>'
                )
            g.append(
                f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r + 5)}" fill="none" stroke="{L}" stroke-opacity="0.3" stroke-width="0.8"/>'
            )
        fill_op = 0.0 if ghost else P.get("fill_op", 0.9)
        sw = 2.2 if style == "pin" else 1.4
        g.append(
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{F}" fill-opacity="{f(fill_op)}" '
            f'stroke="{L}" stroke-opacity="{0.95 if not ghost else 0.8}" stroke-width="{sw}"{dash}/>'
        )
        if style == "ring" and not ghost:
            g.append(
                f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r + 5.5)}" fill="none" stroke="{L}" stroke-opacity="0.35" stroke-width="0.8"/>'
            )
        logo = (
            ""
            if ghost
            else logo_in_circle(
                m["id"], x, y, r, P.get("logo_bg", "#FFFFFF"), prefix, P.get("logo_plate"), P.get("logo_plate_op", 0.94)
            )
        )
        if logo:
            g.append(logo)
        elif style == "star" and not ghost:
            g.append(f'<path d="{star4(x, y, r * 0.42, 0.18)}" fill="{L}" fill-opacity="0.85"/>')
        elif style == "pin" and not ghost:
            g.append(
                f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * 0.62)}" fill="none" stroke="{L}" stroke-opacity="0.45" stroke-width="1"/>'
            )
        elif not ghost:
            g.append(
                f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * 0.6)}" fill="none" stroke="{P["muted"]}" '
                f'stroke-opacity="0.5" stroke-width="1" stroke-dasharray="1.4 3" stroke-linecap="round"/>'
            )

    elif style == "cross":  # blueprint registration mark
        g.append(
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{F}" fill-opacity="{0 if ghost else P.get("fill_op", 0.55)}" stroke="{L}" stroke-width="1.2"{dash}/>'
        )
        e = r + 11
        g.append(
            f'<path d="M{f(x - e)},{f(y)} H{f(x - r * 0.35)} M{f(x + r * 0.35)},{f(y)} H{f(x + e)} '
            f'M{f(x)},{f(y - e)} V{f(y - r * 0.35)} M{f(x)},{f(y + r * 0.35)} V{f(y + e)}" '
            f'stroke="{L}" stroke-opacity="0.7" stroke-width="0.8"/>'
        )
        logo = (
            ""
            if ghost
            else logo_in_circle(
                m["id"], x, y, r, P.get("logo_bg", "#FFFFFF"), prefix, P.get("logo_plate"), P.get("logo_plate_op", 0.94)
            )
        )
        if logo:
            g.append(logo)
        elif not ghost:
            g.append(
                f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * 0.62)}" fill="none" stroke="{L}" stroke-opacity="0.45" stroke-width="0.8" stroke-dasharray="4 2 1 2"/>'
            )

    elif style in ("chip", "term", "square"):
        s = r * 1.7 if k != "minor" else r * 1.8
        rx = {"chip": 4, "term": 5, "square": 13}[style]
        if style == "chip" and not ghost:
            n = 4 if k != "minor" else 3
            pins = []
            for i in range(n):
                t = -s / 2 + s * (i + 0.5) / n
                for px, py, w_, h_ in (
                    (x + t - 1.6, y - s / 2 - 6, 3.2, 6),
                    (x + t - 1.6, y + s / 2, 3.2, 6),
                    (x - s / 2 - 6, y + t - 1.6, 6, 3.2),
                    (x + s / 2, y + t - 1.6, 6, 3.2),
                ):
                    pins.append(f'<rect x="{f(px)}" y="{f(py)}" width="{f(w_)}" height="{f(h_)}" rx="0.8"/>')
            g.append(f'<g fill="{P["spark"]}" fill-opacity="0.9">{"".join(pins)}</g>')
        g.append(
            f'<rect x="{f(x - s / 2)}" y="{f(y - s / 2)}" width="{f(s)}" height="{f(s)}" rx="{rx}" '
            f'fill="{F}" fill-opacity="{0 if ghost else P.get("fill_op", 0.9)}" stroke="{L}" '
            f'stroke-opacity="{0.95 if not ghost else 0.8}" stroke-width="1.4"{dash}/>'
        )
        if style == "term" and not ghost:
            c = 7
            br = []
            for sx_, sy_ in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                cx_, cy_ = x + sx_ * (s / 2 + 5), y + sy_ * (s / 2 + 5)
                br.append(f"M{f(cx_)},{f(cy_ - sy_ * c)} V{f(cy_)} H{f(cx_ - sx_ * c)}")
            g.append(f'<path d="{" ".join(br)}" fill="none" stroke="{L}" stroke-opacity="0.8" stroke-width="1.2"/>')
        if style == "square" and not ghost:
            g.append(
                f'<rect x="{f(x - s / 2 + 1)}" y="{f(y - s / 2 + 1)}" width="{f(s - 2)}" height="{f(s * 0.45)}" rx="{rx - 1}" fill="#fff" fill-opacity="0.08"/>'
            )
        if not ghost:
            g.append(
                logo_in_square(
                    m["id"],
                    x,
                    y,
                    s,
                    rx,
                    P.get("logo_bg", "#FFFFFF"),
                    prefix,
                    P.get("logo_plate"),
                    P.get("logo_plate_op", 0.94),
                )
            )
        if ghost and style == "term":
            g.append(f'<rect x="{f(x - 5)}" y="{f(y - 9)}" width="10" height="18" fill="{P["spark"]}"/>')

    if ghost and style != "term":
        g.append(
            f'<circle cx="{f(x)}" cy="{f(y)}" r="10" fill="url(#{prefix}sparkHalo)"/>'
            f'<circle cx="{f(x)}" cy="{f(y)}" r="3.2" fill="{P["spark"]}"/>'
        )
        for rr, op in ((r + 11, 0.22), (r + 22, 0.11)):
            g.append(
                f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rr)}" fill="none" stroke="{P["muted"]}" stroke-opacity="{op}" stroke-width="0.8"/>'
            )
    if m.get("award"):
        g.append(award(x, y, r, P["spark"], prefix))
    g.append(
        year_label(
            m,
            x,
            y,
            r if style not in ("chip", "term", "square") else r * 0.95,
            P["year"],
            P.get("year_font", "Poppins, sans-serif"),
            P.get("year_weight", 300),
            P.get("year_op", 0.85),
            dy=P.get("year_dy", 17),
        )
    )
    return "".join(g)
