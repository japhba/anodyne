"""Base masters from all eight TeX Gyre Heros styles, made point-compatible.

Regular, Bold, Italic, Bold Italic and the four Condensed styles are real
masters of the variable font, so every named Heros style comes out exactly.
Glyphs Heros lacks are constructed in every style with point-preserving
operations only (scaling, translating, moving points, overlapping contours),
so they stay compatible too. Convex corners get zero-length fillet segments at
the same places in every style (Google Sans Flex stores its corners the same way).
"""
import math
import os

from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen

from geom import Contour, Glyph, offset_contour, runs_on_line, horizontal_extremes, seg_dirs, cross, dot, node_thickness
from source import contours_from_pen, FIGS, PUNCT
from compat import compatible_glyph

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# the TeX Gyre Heros OTFs: next to this module when vendored, src/heros in the workshop
_HERE = os.path.dirname(os.path.abspath(__file__))
HEROS_DIR = os.environ.get("HEROS_DIR") or (os.path.join(_HERE, "texgyreheros")
                                            if os.path.isdir(os.path.join(_HERE, "texgyreheros"))
                                            else os.path.join(ROOT, "src/heros"))
TAN = math.tan(math.radians(12))

STYLES = {  # file suffix: (wght, wdth, italic)
    "-regular": (400, 100, False), "-bold": (700, 100, False),
    "-italic": (400, 100, True), "-bolditalic": (700, 100, True),
    "cn-regular": (400, 75, False), "cn-bold": (700, 75, False),
    "cn-italic": (400, 75, True), "cn-bolditalic": (700, 75, True),
}
ORDER = list(STYLES)
SUPS_U = [0x2070, 0x00B9, 0x00B2, 0x00B3, 0x2074, 0x2075, 0x2076, 0x2077, 0x2078, 0x2079]
SINF_U = [0x2080 + i for i in range(10)]


def heros_names():
    """our glyph name -> (Heros source name, unicode or None)"""
    m = {}
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz":
        m[ch] = (ch, ord(ch))
    for i, fg in enumerate(FIGS):
        m[fg] = (fg, 0x30 + i)                 # Heros default: tabular lining
        m[fg + ".pnum"] = (fg + ".prop", None)
        m[fg + ".osf"] = (fg + ".oldstyle", None)
        m[fg + ".tosf"] = (fg + ".taboldstyle", None)
    m["zero.slash"] = ("zero.slash", None)
    for ch in "abcdefghijklmnopqrstuvwxyz":
        m[ch + ".sc"] = (ch + ".sc", None)
    for lig in ["f_f", "f_i", "f_l", "f_f_i", "f_f_l", "f_k"]:
        m[lig] = (lig, None)
    for name, u in PUNCT.items():
        m[name] = (name, u)
    return m


def unskew(cs, t=TAN):
    return [Contour([(x - y * t, y) for x, y in c.pts], c.on) for c in cs]


def reskew(cs, t=TAN):
    return [Contour([(x + y * t, y) for x, y in c.pts], c.on) for c in cs]


def translated(cs, tx, ty):
    return [Contour([(x + tx, y + ty) for x, y in c.pts], c.on) for c in cs]


def scaled(cs, sx, sy, ox=0.0, oy=0.0):
    return [Contour([(ox + (x - ox) * sx, oy + (y - oy) * sy) for x, y in c.pts], c.on) for c in cs]


def rect(x0, y0, x1, y1):
    return Contour([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [True] * 4)


def bounds(cs):
    return Glyph("t", 0, cs).bounds()


class Style:
    def __init__(self, suffix):
        self.suffix = suffix
        self.wght, self.wdth, self.italic = STYLES[suffix]
        self.font = TTFont(os.path.join(HEROS_DIR, f"texgyreheros{suffix}.otf"))
        self.gs = self.font.getGlyphSet()
        self.hmtx = self.font["hmtx"]
        self.tan = math.tan(math.radians(-self.font["post"].italicAngle))
        self.glyphs = {}

    def raw(self, name):
        rp = RecordingPen()
        self.gs[name].draw(rp)
        return contours_from_pen(rp.value)

    def measure(self):
        """Zone heights and stems from this style's (unslanted) drawings."""
        def ub(n):
            cs = self.glyphs[n].contours
            return bounds(unskew(cs, self.tan) if self.italic else cs)
        g = lambda n: Glyph(n, 0, unskew(self.glyphs[n].contours, self.tan) if self.italic else self.glyphs[n].contours)
        self.xh = round(ub("x")[3])
        self.cap = round(ub("H")[3])
        self.fig = round(ub("one")[3])
        self.desc = round(ub("p")[1])
        lb = ub("l")
        self.stem_v = lb[2] - lb[0]
        ob = ub("o")
        r = runs_on_line(g("o"), x=(ob[0] + ob[2]) / 2)
        self.stem_h = r[0][1] - r[0][0]
        self.zones = {"desc": (self.desc, -1), "base": (0, -1), "xh": (self.xh, 1), "fig": (self.fig, 1), "cap": (self.cap, 1)}


def load_styles():
    styles = [Style(s) for s in ORDER]
    names = heros_names()
    flags = [s.italic for s in styles]
    for ours, (src, uni) in names.items():
        per = [s.raw(src) for s in styles]
        comp = per if not per[0] else compatible_glyph(per, flags)[0]
        for s, cs in zip(styles, comp):
            s.glyphs[ours] = Glyph(ours, s.hmtx[src][0], cs, [uni] if uni else [])
    for s in styles:
        sp = Glyph("space", s.hmtx["space"][0], [], [0x20])
        s.glyphs["space"] = sp
        s.glyphs["uni00A0"] = Glyph("uni00A0", sp.width, [], [0xA0])
        s.measure()
    return styles


# ---------------------------------------------------------------- constructions (per style)

def in_frame(style, cs, fn):
    """Run fn on unslanted contours and slant the result back for italic styles."""
    if style.italic:
        return reskew(fn(unskew(cs, style.tan)), style.tan)
    return fn(cs)


def derive_small(style, src, name, scale, weight_ratio, shift_y, sx=None, width=None, unicodes=()):
    sx = scale if sx is None else sx
    cdx = (weight_ratio - sx) * style.stem_v / 2
    cdy = (weight_ratio - scale) * style.stem_h / 2

    def fn(cs):
        cs = scaled(cs, sx, scale)
        cs = [offset_contour(c, cdx, cdy) for c in cs]
        return translated(cs, 0, shift_y)
    cs = in_frame(style, src.contours, fn)
    w = src.width * sx + 2 * cdx if width is None else width
    # centre the (unslanted) ink in the advance
    b = bounds(unskew(cs, style.tan) if style.italic else cs)
    tx = (w - (b[2] - b[0])) / 2 - b[0]
    return Glyph(name, round(w), translated(cs, tx, 0), list(unicodes))


def crossbar(style, cs):
    """(y0, y1, x_left, x_right) of an f/t crossbar in the unslanted frame."""
    g = Glyph("t", 0, cs)
    b = g.bounds()
    y0, y1 = [r for r in runs_on_line(g, x=b[0] + 12) if abs(r[1] - style.xh) < 40][0]
    r = runs_on_line(g, y=(y0 + y1) / 2)
    return y0, y1, r[0][0], r[-1][1]


def join_crossbars(style, left, right, name):
    def fn(_):
        lc = unskew(left.contours, style.tan) if style.italic else left.contours
        rc = unskew(right.contours, style.tan) if style.italic else right.contours
        rc = translated(rc, left.width, 0)
        l0, l1, lx0, lx1 = crossbar(style, lc)
        r0, r1, rx0, rx1 = crossbar(style, rc)
        bar = rect(lx1 - 12, max(l0, r0), rx0 + 12, min(l1, r1))
        return lc + rc + [bar]
    cs = fn(None) if not style.italic else reskew(fn(None), style.tan)
    return Glyph(name, left.width + right.width, cs)


def single_storey_a(style):
    d = style.glyphs["d"]

    def fn(cs):
        out = []
        for c in cs:
            out.append(Contour([(x, style.xh) if y > style.xh + 60 else (x, y) for x, y in c.pts], c.on))
        return out
    return Glyph("a.alt", d.width, in_frame(style, d.contours, fn))


def double_storey_g(style):
    """Two o rings, a link and an ear as overlapping contours (no boolean merge)."""
    o = style.glyphs["o"]
    gw = style.glyphs["g"].width
    kx = gw / 556.0
    ky = style.xh / 524.0
    oc = unskew(o.contours, style.tan) if style.italic else o.contours
    ob = bounds(oc)
    ow, oh = ob[2] - ob[0], ob[3] - ob[1]
    # Regular's o strokes: measured from this style
    sv, sh = style.stem_v * 0.98, style.stem_h * 0.94

    def ring(x0, y0, x1, y1, tv, th):
        sx, sy = (x1 - x0) / ow, (y1 - y0) / oh
        cs = scaled(translated(oc, -ob[0], -ob[1]), sx, sy)
        cdx = (tv - (style.stem_v * 1.0) * sx) / 2
        cdy = (th - style.stem_h * sy) / 2
        cs = [offset_contour(c, cdx, cdy) for c in cs]
        bb = bounds(cs)
        k = ((x1 - x0) / (bb[2] - bb[0]), (y1 - y0) / (bb[3] - bb[1]))
        cs = scaled(cs, k[0], k[1], bb[0], bb[1])
        return translated(cs, x0 - bb[0], y0 - bb[1])

    cx = 270 * kx
    top = style.xh + 15
    upper = ring(cx - 166 * kx, 170 * ky, cx + 166 * kx, top, sv, sh * 0.94)
    lower = ring(cx - 200 * kx, style.desc, cx + 214 * kx, 62 * ky, sv * 0.95, sh * 0.86)
    lw = sv * 0.98
    link = Contour([(cx - 84 * kx - lw / 2, 215 * ky), (cx - 137 * kx - lw / 2, 8 * ky), (cx - 137 * kx + lw / 2, 8 * ky),
                    (cx - 84 * kx + lw / 2, 215 * ky)], [True] * 4)
    ear = rect(cx + 96 * kx, style.xh - sh * 0.93, cx + 226 * kx, style.xh)
    cs = upper + lower + [link, ear]
    if style.italic:
        cs = reskew(cs, style.tan)
    return Glyph("g.alt", gw, cs)


def construct(style):
    G = style.glyphs
    # proportional slashed zero
    z, zp = G["zero"], G["zero.pnum"]
    dz = bounds(zp.contours)[0] - bounds(z.contours)[0]
    G["zero.slash.pnum"] = Glyph("zero.slash.pnum", zp.width, translated(G["zero.slash"].contours, dz, 0))
    sc_scale = style.xh / style.fig
    for i, fg in enumerate(FIGS):
        base = G[fg + ".pnum"]
        G[fg + ".numr"] = derive_small(style, base, fg + ".numr", 0.60, 0.80, 0)
        G[fg + ".dnom"] = derive_small(style, base, fg + ".dnom", 0.60, 0.80, 0)
        G[fg + ".sc"] = derive_small(style, base, fg + ".sc", sc_scale, 0.92, (0.92 - sc_scale) * style.stem_h / 2,
                                     width=base.width * sc_scale + 0.24 * style.stem_v + 12)
        G[fg + ".ss03"] = derive_small(style, base, fg + ".ss03", 1.0, 1.0, 0, sx=0.84, width=base.width * 0.86)

    def vshift(g, dy):
        return in_frame(style, g.contours, lambda cs: translated(cs, 0, dy))
    # numerators and superiors: one.numr's flat top on the figure height
    top = max(y for c in (unskew(G["one.numr"].contours, style.tan) if style.italic else G["one.numr"].contours) for _, y in c.pts)
    bot = min(y for c in (unskew(G["one.dnom"].contours, style.tan) if style.italic else G["one.dnom"].contours) for _, y in c.pts)
    for i, fg in enumerate(FIGS):
        n = G[fg + ".numr"]
        n.contours = vshift(n, style.fig - top)
        d = G[fg + ".dnom"]
        d.contours = vshift(d, -bot)
        G[fg + ".sups"] = Glyph(fg + ".sups", n.width, [c.copy() for c in n.contours], [SUPS_U[i]])
        G[fg + ".sinf"] = Glyph(fg + ".sinf", d.width, vshift(d, -150), [SINF_U[i]])
    xs = derive_small(style, G["x"], "x.sups", 0.60, 0.80, 0, unicodes=[0x02E3])
    xb = min(y for c in (unskew(xs.contours, style.tan) if style.italic else xs.contours) for _, y in c.pts)
    sb = min(y for c in (unskew(G["one.sups"].contours, style.tan) if style.italic else G["one.sups"].contours) for _, y in c.pts)
    xs.contours = vshift(xs, sb - xb)
    G["x.sups"] = xs
    for nm, dy in [("hyphen", 88), ("endash", 88), ("emdash", 88), ("parenleft", 70), ("parenright", 70)]:
        g = G[nm]
        G[nm + ".case"] = Glyph(nm + ".case", g.width, vshift(g, dy * style.cap / 729))
    col = G["colon"]
    G["colon.time"] = Glyph("colon.time", col.width, vshift(col, style.fig / 2 - style.xh / 2))
    G["a.alt"] = single_storey_a(style)
    G["g.alt"] = double_storey_g(style)
    for lig, (l, r) in {"f_t": ("f", "t"), "t_t": ("t", "t"), "t_f": ("t", "f")}.items():
        G[lig] = join_crossbars(style, G[l], G[r], lig)


# ---------------------------------------------------------------- corners

def corner_positions(g, min_turn_deg=20.0):
    thr = math.radians(min_turn_deg)
    pos = []
    for ci, c in enumerate(g.contours):
        segs = c.segments()
        dirs = [seg_dirs([c.pts[i] for i in s]) for s in segs]
        ks = []
        for k in range(len(segs)):
            a, b = dirs[k - 1][1], dirs[k][0]
            if a is not None and b is not None and math.atan2(cross(a, b), dot(a, b)) > thr:
                ks.append(k)
        pos.append(ks)
    return pos


def insert_fillets(g, pos):
    new, fillets = [], []
    for ci, (c, ks) in enumerate(zip(g.contours, pos)):
        segs = c.segments()
        kset = set(ks)
        pts, on = [], []
        seg_index = 0
        for k, s in enumerate(segs):
            P0 = c.pts[s[0]]
            pts.append(P0); on.append(True)
            if k in kset:
                fillets.append((ci, seg_index))
                seg_index += 1
                pts += [P0, P0, P0]; on += [False, False, True]
            for i in s[1:-1]:
                pts.append(c.pts[i]); on.append(False)
            seg_index += 1
        new.append(Contour(pts, on))
    g.contours = new
    g.fillets = fillets


# ---------------------------------------------------------------- analysis (per style, unslanted)

def body_zone(style, name, bb):
    base = name.split(".")[0]
    suffix = name[len(base):]
    if any(x in suffix for x in (".numr", ".dnom", ".sups", ".sinf")):
        return bb[1], bb[3]
    if suffix in (".osf", ".tosf") or suffix.startswith(".sc") or (base.islower() and base[0].isalpha()) or "_" in base:
        return 0, style.xh
    if base in FIGS:
        return 0, style.fig
    if base[:1].isupper():
        return 0, style.cap
    return bb[1], bb[3]


def analyse(style, g):
    meta = {}
    cs = unskew(g.contours, style.tan) if style.italic else g.contours
    ug = Glyph(g.name, g.width, cs)
    b = ug.bounds()
    meta["empty"] = b is None
    if b is None:
        return meta
    dots = set()
    if len(cs) > 1:
        for ci, c in enumerate(cs):
            cb = bounds([c])
            if cb[1] > style.xh + 40 and (cb[3] - cb[1]) < 220 and (cb[2] - cb[0]) < 220:
                dots.add(ci)
    meta["dots"] = dots
    body = (set(range(len(cs))) - dots) or set(range(len(cs)))
    found = {}
    for ci in body:
        for y, facing in horizontal_extremes(cs[ci]):
            best = None
            for zn, (zy, zf) in style.zones.items():
                if zf == facing and abs(y - zy) <= 26:
                    if best is None or abs(y - zy) < abs(y - style.zones[best][0]):
                        best = zn
            if best:
                found[best] = True
    meta["zones"] = sorted(found)
    if dots:
        meta["dot_gap"] = bounds([cs[i] for i in dots])[1] - style.xh
    bb = ug.bounds(body)
    meta["lsb"] = b[0]
    meta["rsb"] = g.width - b[2]
    y0, y1 = body_zone(style, g.name, bb)
    gaps = []
    for frac in (0.3, 0.4, 0.5, 0.6, 0.7):
        y = y0 + (y1 - y0) * frac
        r = runs_on_line(ug, y=y, contours=body)
        lo = runs_on_line(ug, y=y - 15, contours=body)
        hi = runs_on_line(ug, y=y + 15, contours=body)
        if len(lo) != len(r) or len(hi) != len(r):
            continue
        for i in range(len(r) - 1):
            gap = r[i + 1][0] - r[i][1]
            steep = abs(hi[i][1] - lo[i][1]) < 18 and abs(hi[i + 1][0] - lo[i + 1][0]) < 18
            if gap >= 30 and steep:
                gaps.append(gap)
    gaps.sort()
    meta["hgap"] = gaps[len(gaps) // 2] if gaps else None
    curved = any(len(sg) == 4 and len({tuple(map(round, c.pts[i])) for i in sg}) > 1 for c in cs for sg in c.segments())
    vg = []
    if curved:
        for i in range(1, 25):
            x = bb[0] + (bb[2] - bb[0]) * i / 25
            r = runs_on_line(ug, x=x, contours=body)
            lo = runs_on_line(ug, x=x - 12, contours=body)
            hi = runs_on_line(ug, x=x + 12, contours=body)
            if len(lo) != len(r) or len(hi) != len(r):
                continue
            for j in range(len(r) - 1):
                gap = r[j + 1][0] - r[j][1]
                if gap >= 25 and abs(hi[j][1] - lo[j][1]) < 16 and abs(hi[j + 1][0] - lo[j + 1][0]) < 16:
                    vg.append(gap)
    meta["vgap"] = min(vg) if vg else None
    k = 1.0
    if any(g.name.endswith(s) for s in (".numr", ".dnom", ".sups", ".sinf")):
        k = 0.80
    elif g.name.endswith(".sc") and g.name.split(".")[0] in FIGS:
        k = 0.92
    meta["k"] = k
    meta["thick"] = node_thickness(cs, style.stem_v, 1.4 * style.stem_v)
    meta["punct"] = g.name.split(".")[0] in ("period", "comma", "colon", "semicolon", "quoteleft", "quoteright",
                                              "quotedblleft", "quotedblright", "quotesingle", "quotedbl")
    return meta


def prepare_styles():
    styles = load_styles()
    for s in styles:
        construct(s)
    # same glyph order everywhere; fillets at Regular's convex corners
    names = list(styles[0].glyphs)
    for n in names:
        ref = styles[0].glyphs[n]
        if not ref.contours:
            continue
        pos = corner_positions(ref)
        for s in styles:
            insert_fillets(s.glyphs[n], pos)
    for s in styles:
        for n in names:
            g = s.glyphs[n]
            g.meta = analyse(s, g)
            g.dots = g.meta.get("dots", set())
    return styles


if __name__ == "__main__":
    import time
    t = time.time()
    st = prepare_styles()
    print(len(st[0].glyphs), "glyphs", round(time.time() - t, 1), "s")
    for s in st:
        print(s.suffix, s.xh, s.cap, s.fig, s.desc, round(s.stem_v), round(s.stem_h))
    # structure check
    for n in st[0].glyphs:
        sig = [[len(c.pts) for c in s.glyphs[n].contours] for s in st]
        if any(x != sig[0] for x in sig):
            print("INCOMPATIBLE", n, sig)
