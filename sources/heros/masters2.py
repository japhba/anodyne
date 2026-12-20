"""Full-factorial master grid in the manner of Google Sans Flex.

Google Sans Flex stores an explicit master at every combination of its axis
extremes (wght x wdth x opsz x slnt x ROND: 143 deltas per glyph), so no corner
of the design space is a sum of independent deltas. This module does the same:
the eight TeX Gyre Heros styles are the masters at wght 400/700, wdth 75/100,
slnt 0/-12; every other grid point is derived from the nearest real style.
"""
import math

from geom import offset_contour, remap_fn, round_corners, Glyph, Contour
from source2 import unskew, reskew

WGHTS = [1, 400, 700, 1000]
WDTHS = [25, 75, 100, 151]
SLNTS = [0, -12]
OPSZS = [9, 18, 144]
RONDS = [0, 100]
GRADS = [-50, 0, 200]
AXES = {"opsz": (1, 18, 144), "wdth": (25, 100, 151), "wght": (1, 400, 1000),
        "GRAD": (-50, 0, 200), "ROND": (0, 0, 100), "slnt": (-12, 0, 0)}

# absolute targets beyond the drawn weights (lowercase stem, o thickness, x-height),
# calibrated on Google Sans Flex: hairline 14-16, ultra-black ~225 at normal width
EXTREME = {
    ("n", 1): dict(v=14, h=14, xh=512), ("n", 1000): dict(v=225, h=165, xh=560),
    ("c", 1): dict(v=13, h=14, xh=511), ("c", 1000): dict(v=184, h=166, xh=550),
}


def style_for(styles, w, d, slnt):
    wb = 400 if w <= 400 else 700
    db = 75 if d <= 75 else 100
    it = slnt != 0
    for s in styles:
        if s.wght == wb and s.wdth == db and s.italic == it:
            return s
    raise KeyError((w, d, slnt))


def ops_for(styles, loc):
    w, d, sl = loc["wght"], loc["wdth"], loc["slnt"]
    base = style_for(styles, w, d, sl)
    tv, th, xh = base.stem_v, base.stem_h, base.xh
    s, sb = 1.0, 1.0
    cls = "c" if d <= 75 else "n"
    if w in (1, 1000):
        e = EXTREME[(cls, w)]
        tv, th, xh = e["v"], e["h"], e["xh"]
        s, sb = (1.0, 1.25) if w == 1 else (1.03, 0.93)
    if d == 25:
        s *= 0.60; sb *= 0.65; tv *= 0.97; th *= 0.95
    elif d == 151:
        s *= 1.62; sb *= 1.5; th *= 0.93
    o = loc["opsz"]
    if o <= 9:
        tv += 14; th += 10; s *= 1.05; sb *= 1.3; xh += 16
    elif o >= 144:
        f = tv / 83.0
        tv -= 12 * f; th -= 8 * f; s *= 0.97; sb *= 0.76
    g = loc.get("GRAD", 0)
    f = tv / 83.0
    dxg = (-9.5 * f if g < 0 else 17.0) * abs(g) / (50 if g < 0 else 200) if g else 0.0
    dyg = (-9.0 * f if g < 0 else 15.0) * abs(g) / (50 if g < 0 else 200) if g else 0.0
    return dict(base=base, s=s, sb=sb, tv=tv, th=th, xh=xh, dxg=dxg, dyg=dyg,
                round=loc.get("ROND", 0) / 100.0)


def glyph_offsets(meta, base, op, s_ref=None):
    k = meta.get("k", 1.0)
    s = op["s"]
    hg = meta.get("hgap")
    if not hg and s_ref:
        s = max(s, s_ref)
    if hg:
        gt = max(0.22 * hg, 0.35 * hg * op["s"])
        need = (gt + k * (op["tv"] + 2 * op["dxg"])) / (hg + k * base.stem_v)
        s = max(s, need)
    dx = k * (op["tv"] - s * base.stem_v) / 2 + k * op["dxg"]
    dy = k * ((op["th"] - base.stem_h) / 2 + op["dyg"])
    vg = meta.get("vgap")
    if vg and dy > 0:
        cap = (vg - max(16.0, 0.25 * vg)) / 2
        dy = max(0.25 * dy, min(dy, cap))
    return s, dx, dy, k


def make_glyph(g0, op, s_ref=None):
    base = op["base"]
    meta = g0.meta
    g = g0.copy()
    if meta.get("empty"):
        g.width = round(g0.width * (0.6 * op["s"] + 0.4 * op["sb"]) + (op["tv"] - op["s"] * base.stem_v) / 2)
        return g
    identity = (op["s"] == 1 and op["tv"] == base.stem_v and op["th"] == base.stem_h and op["xh"] == base.xh
                and not op["dxg"] and not op["dyg"] and op["sb"] == 1)
    if base.italic:
        g.contours = unskew(g.contours, base.tan)
    if not identity:
        s, dx, dy, k = glyph_offsets(meta, base, op, s_ref)
        g.transform(lambda x, y: (x * s, y))
        dot_like = meta.get("punct", False)
        dots = meta.get("dots", set())

        # thinning scales every stroke by the same ratio (local thickness x ratio),
        # so hairlines stay even and joins thin out; thickening adds a constant
        prop = op["tv"] < base.stem_v - 0.5
        A = (op["tv"] / base.stem_v - s) / 2
        B = (op["th"] / base.stem_h - 1) / 2
        thick = meta.get("thick")

        def off(ci, c):
            f = 0.6 if (dx < 0 and (dot_like or ci in dots)) else 1.0
            if prop and thick:
                gx, gy = k * op["dxg"], k * op["dyg"]
                cc = offset_contour(c, A * f, B * f, mult=thick[ci])
                return offset_contour(cc, gx, gy) if (gx or gy) else cc
            return offset_contour(c, dx * f, dy * f)
        g.contours = [off(ci, c) for ci, c in enumerate(g.contours)]
        knots = []
        for zn in meta.get("zones", []):
            zy, facing = base.zones[zn]
            post = op["xh"] if zn == "xh" else zy
            knots.append((zy + facing * dy, post))
        fy = remap_fn(knots)
        for ci, c in enumerate(g.contours):
            if ci not in dots:
                c.pts = [[x, fy(y)] for x, y in c.pts]
        if dots:
            bottom = min(y for ci in dots for _, y in g.contours[ci].pts)
            gap = meta.get("dot_gap", 79) * (1 - 0.3 * max(-1.0, min(1.0, dy / 50.0)))
            target = op["xh"] + gap
            for ci in dots:
                g.contours[ci].pts = [[x, y + target - bottom] for x, y in g.contours[ci].pts]
        b = g.bounds()
        grade = k * op["dxg"]
        lsb = meta["lsb"] * (op["sb"] if meta["lsb"] > 0 else s)
        rsb = meta["rsb"] * (op["sb"] if meta["rsb"] > 0 else s)
        shift = (lsb - grade) - b[0]
        g.transform(lambda x, y: (x + shift, y))
        g.width = max(0, round(lsb + (b[2] - b[0] - 2 * grade) + rsb))
        stem = k * (op["tv"] + 2 * op["dxg"])
    else:
        stem = base.stem_v * meta.get("k", 1.0)
    if op["round"] > 0:
        round_corners(g, 0.5 * 1.15 * stem, op["round"])
    if base.italic:
        g.contours = reskew(g.contours, base.tan)
    return g


def make_master(styles, loc):
    op = ops_for(styles, loc)
    base = op["base"]
    s_ref = glyph_offsets(base.glyphs["n"].meta, base, op)[0] if base.glyphs["n"].meta else None
    glyphs = {n: make_glyph(g, op, s_ref) for n, g in base.glyphs.items()}
    info = {"xHeight": round(op["xh"]), "capHeight": base.cap, "kern_scale": op["s"], "base": base,
            "slant": math.degrees(math.atan(base.tan)) if base.italic else 0.0}
    return glyphs, info


def grid():
    locs = []
    for w in WGHTS:
        for d in WDTHS:
            for sl in SLNTS:
                for o in OPSZS:
                    for r in RONDS:
                        locs.append({"wght": w, "wdth": d, "slnt": sl, "opsz": o, "ROND": r, "GRAD": 0})
    for w in WGHTS:
        for sl in SLNTS:
            for g in (-50, 200):
                locs.append({"wght": w, "wdth": 100, "slnt": sl, "opsz": 18, "ROND": 0, "GRAD": g})
    return locs
