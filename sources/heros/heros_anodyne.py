"""Give Anodyne the TeX Gyre Heros design.

Anodyne's compiled variable fonts keep everything that is not Latin text: Greek,
Cyrillic, operators, delimiters, script/fraktur/double-struck/monospace
alphabets, the MATH table and its constructions. The Latin letters, figures and
text punctuation that TeX Gyre Heros draws, the Latin-based maths alphabets
(bold, italic, bold italic and their sans-serif aliases) and their script-size
(ssty) forms are replaced by Heros drawings at each of Anodyne's masters:

  wght 100 / 400 / 705 / 900  x  wdth 62.5 / 100  x  GRAD -100 / 0 / 150

The eight Heros styles (Regular, Bold, Italic, Bold Italic and Condensed) are
the drawings at 400/700 and 62.5/100; weights 100 and 900 and the grades are
derived from them, calibrated on Anodyne's own stems so the Heros letters keep
pace with the rest of the font on every axis.
"""
import copy
import json
import math
import os
import sys
import unicodedata
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if os.path.isdir(os.path.join(HERE, "..", "tools")):
    sys.path.insert(0, os.path.join(HERE, "..", "tools"))

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph as TTGlyph, GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.ttLib.tables import otTables as ot
from fontTools.varLib.models import VariationModel
from fontTools.varLib.iup import iup_delta_optimize
from fontTools.cu2qu import curves_to_quadratic
import uharfbuzz as hb

from geom import Glyph, Contour
import source2 as S2
from masters2 import make_glyph, glyph_offsets

# ---------------------------------------------------------------- Anodyne's design space

WGHT = [100, 400, 705, 900]
WDTH = [62.5, 100]
GRAD = [-100, 0, 150]
OPSZ = [6, 14, 72]
NORM = {"wght": {100: -1.0, 400: 0.0, 705: 0.61, 900: 1.0},
        "wdth": {62.5: -1.0, 100: 0.0},
        "GRAD": {-100: -1.0, 0: 0.0, 150: 1.0},
        "opsz": {6: -1.0, 14: 0.0, 72: 1.0}}
AXIS_ORDER = ["wght", "wdth", "GRAD", "opsz"]
# optical sizes: a share of the grade axis' stems plus spacing, width and x-height
OPSZ_GRADE = {6: 75, 14: 0, 72: -35}
OPSZ_SB = {6: 1.25, 14: 1.0, 72: 0.80}
OPSZ_S = {6: 1.04, 14: 1.0, 72: 0.985}
OPSZ_XH = {6: 14, 14: 0, 72: -4}

# Anodyne's measured lowercase stems (n), o thickness and x-height at each master,
# so the Heros letters follow the same weight, width and grade behaviour
ANODYNE_STEM = {  # (wght, wdth): {grade: stem}
    (100, 100): {-100: 26, 0: 26, 150: 47}, (400, 100): {-100: 60, 0: 88, 150: 115},
    (705, 100): {-100: 130, 0: 151, 150: 177}, (900, 100): {-100: 172, 0: 191, 150: 191},
    (100, 62.5): {-100: 26, 0: 26, 150: 44}, (400, 62.5): {-100: 58, 0: 81, 150: 100},
    (705, 62.5): {-100: 116, 0: 130, 150: 148}, (900, 62.5): {-100: 149, 0: 162, 150: 162},
}
ANODYNE_OH = {
    (100, 100): {-100: 25, 0: 25, 150: 42}, (400, 100): {-100: 49, 0: 73, 150: 92},
    (705, 100): {-100: 99, 0: 115, 150: 135}, (900, 100): {-100: 127, 0: 142, 150: 142},
    (100, 62.5): {-100: 25, 0: 25, 150: 41}, (400, 62.5): {-100: 48, 0: 71, 150: 89},
    (705, 62.5): {-100: 95, 0: 110, 150: 128}, (900, 62.5): {-100: 122, 0: 135, 150: 135},
}
ANODYNE_XH = {100: -8, 400: 0, 705: 0, 900: 7}           # x-height change against the drawn style
ANODYNE_ADV = {(100, 100): 573 / 618, (100, 62.5): 408 / 456, (900, 100): 670 / 650, (900, 62.5): 529 / 501}
# maths alphabets keep their advance on every axis; stems at each weight (Anodyne, at width 100)
MATH_STEM = {"regular": {100: 26, 400: 88, 705: 151, 900: 191},
             "bold": {100: 121, 400: 149, 705: 177, 900: 195},
             "italic": {100: 66, 400: 94, 705: 123, 900: 142},
             "bolditalic": {100: 118, 400: 147, 705: 176, 900: 194}}

TEXT_PUNCT = set(".,:;!?¡¿'\"‘’‚“”„‹›«»‐–—…&@#%·•¶§†‡*ªº")


OPSZ_MASTERS = [(w, 100, 0, o) for w in (100, 400, 900) for o in (6, 72)]


def master_grid():
    """Anodyne's 24 masters at text size, and the optical-size ends at normal width for
    Thin, Regular and Black (705 and the condensed width add their deltas to these)."""
    grid = [(w, d, g, 14) for w in WGHT for d in WDTH for g in GRAD]
    return grid + OPSZ_MASTERS


def _first_grid():
    grid = [(w, d, g, 14) for w in WGHT for d in WDTH for g in GRAD]
    return grid + [(w, d, 0, o) for w in WGHT for d in WDTH for o in (6, 72)]


def norm_loc(m):
    w, d, g, o = m
    loc = {"wght": NORM["wght"][w], "wdth": NORM["wdth"][d], "GRAD": NORM["GRAD"][g], "opsz": NORM["opsz"][o]}
    return {k: v for k, v in loc.items() if v}


def _interp(table, g):
    if g <= 0:
        return table[0] + (table[-100] - table[0]) * (-g / 100.0)
    return table[0] + (table[150] - table[0]) * (g / 150.0)


# ---------------------------------------------------------------- what to replace

class Shaper:
    def __init__(self, path):
        self.font = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
        self.names = TTFont(path, lazy=True).getGlyphOrder()

    def __call__(self, text, feats=None):
        b = hb.Buffer(); b.add_str(text); b.guess_segment_properties()
        hb.shape(self.font, b, feats or {})
        return [self.names[i.codepoint] for i in b.glyph_infos]


def build_plan(font_path, heros_path):
    """Anodyne glyph name -> spec of the Heros drawing that replaces it."""
    import construct as C
    font = TTFont(font_path)
    glyf, hmtx = font["glyf"], font["hmtx"]
    order = set(font.getGlyphOrder())
    acm = font.getBestCmap()
    heros = TTFont(heros_path)
    hcm = heros.getBestCmap()
    hnames = set(heros.getGlyphOrder())
    keep = set()
    mv = font["MATH"].table.MathVariants
    for cov in (mv.VertGlyphCoverage, mv.HorizGlyphCoverage):
        if cov:
            keep.update(cov.glyphs)
    A, H = Shaper(font_path), Shaper(heros_path)

    def wanted(u):
        c = chr(u)
        cat = unicodedata.category(c)
        return cat[0] in "LN" or c in TEXT_PUNCT
    plan = OrderedDict()

    def put(name, spec):
        if name in order and name not in plan and name not in keep:
            plan[name] = spec

    def centre(name):
        g = glyf[name]
        if g.isComposite() or g.numberOfContours > 0:
            xs = [x for x, y in g.getCoordinates(glyf)[0]]
            return (min(xs) + max(xs)) / 2 if xs else 0
        return 0
    chars = [u for u in sorted(set(acm) & set(hcm)) if wanted(u) and not (0x1D400 <= u <= 0x1D7FF)]
    for feats in ({}, {"smcp": True}, {"c2sc": True}):
        for u in chars:
            a, h = A(chr(u), feats), H(chr(u), feats)
            if len(a) == 1 and len(h) == 1:
                if feats and (a[0] == A(chr(u))[0] or h[0] == H(chr(u))[0]):
                    continue
                put(a[0], {"kind": "text", "src": h[0]})
    # figures: Anodyne's names against Heros' sets
    figs = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    for f in figs:
        put(f + ".lf", {"kind": "text", "src": f + ".prop"})
        put(f + ".tosf", {"kind": "text", "src": f + ".taboldstyle"})
        put(f + ".osf", {"kind": "text", "src": f + ".oldstyle"})
        put(f + ".numr", {"kind": "text", "src": f + ".numr"})
        put(f + ".dnom", {"kind": "text", "src": f + ".dnom"})
    put("zero.slash", {"kind": "text", "src": "zero.slash"})
    sups = [0x2070, 0x00B9, 0x00B2, 0x00B3, 0x2074, 0x2075, 0x2076, 0x2077, 0x2078, 0x2079]
    for i, u in enumerate(sups):
        if u in acm:
            plan.pop(acm[u], None)
            put(acm[u], {"kind": "text", "src": figs[i] + ".sups"})
        if 0x2080 + i in acm:
            put(acm[0x2080 + i], {"kind": "text", "src": figs[i] + ".sinf"})
    # alternates of replaced glyphs that only exist to restore Anodyne's earlier drawings
    for g in sorted(order):
        if "." in g and g not in plan:
            b, suf = g.split(".", 1)
            if b in plan and plan[b]["kind"] == "text" and suf == "salt":
                put(g, dict(plan[b]))
    for g in ("J", "t.anodyne.tapered"):
        base = "J.salt" if g == "J" else "t"
        if base in plan:
            put(g, dict(plan[base]))
    # Cyrillic and other letters drawn from Heros parts (composites follow their bases)
    for u, src in C.UNI.items():
        g = acm.get(u)
        if g and not glyf[g].isComposite():
            put(g, {"kind": "text", "src": src})
    # marks: spacing accents, Greek and Cyrillic marks, simple combining marks
    for g, src in C.MARKS.items():
        if g in order and not glyf[g].isComposite():
            spec = {"kind": "text", "src": src}
            if hmtx[g][0] == 0:
                spec["zero"] = centre(g)
            put(g, spec)
    for u in C.COMBINING:
        g = acm.get(u)
        if g and not glyf[g].isComposite():
            put(g, {"kind": "text", "src": "uni%04X" % u, "zero": centre(g)})
    # IPA and other Latin letters drawn from Heros parts
    for u, src in C.IPA_UNI.items():
        g = acm.get(u)
        if g and not glyf[g].isComposite():
            put(g, {"kind": "text", "src": src})
    # superscript and subscript letters and signs
    src_of = dict(hcm)
    src_of.update(C.UNI)
    src_of.update(C.IPA_UNI)
    for u, g in sorted(acm.items()):
        d = unicodedata.decomposition(chr(u))
        if not (d.startswith("<super>") or d.startswith("<sub>")) or glyf[g].isComposite():
            continue
        parts = d.split()
        if len(parts) != 2:
            continue
        bu = int(parts[1], 16)
        if 0x30 <= bu <= 0x39 or bu not in src_of:
            continue
        src = C.OVERRIDE.get(src_of[bu], src_of[bu])
        put(g, {"kind": "text", "src": src + (".sup" if d.startswith("<super>") else ".sub")})
    # maths alphanumerics: bold, italic, bold italic (Latin, Greek, digits), double-struck, monospace
    greek_src = {u: n for u, n in hcm.items() if 0x370 <= u < 0x400}
    syms = {"NABLA": None, "PARTIAL DIFFERENTIAL": "partialdiff", "EPSILON SYMBOL": "uni03F5",
            "THETA SYMBOL": "uni03D1", "KAPPA SYMBOL": None, "PHI SYMBOL": "uni03D5", "RHO SYMBOL": "uni03F1",
            "PI SYMBOL": "uni03D6", "CAPITAL THETA SYMBOL": "Theta"}
    digit = {w.upper(): w for w in figs}

    def letter_src(rest):
        if rest in syms:
            return syms[rest]
        w = rest.split()
        if w[0] == "DIGIT":
            return digit.get(w[1])
        if w[0] == "DOTLESS":
            return {"I": "dotlessi", "J": "uni0237"}.get(w[1])
        if w[0] in ("CAPITAL", "SMALL") and len(w) >= 2:
            if len(w) == 2 and len(w[1]) == 1:
                return w[1] if w[0] == "CAPITAL" else w[1].lower()
            try:
                gu = ord(unicodedata.lookup("GREEK " + w[0] + " LETTER " + " ".join(w[1:])))
            except KeyError:
                return None
            return greek_src.get(gu)
        return None
    for u in sorted(acm):
        if not (0x1D400 <= u <= 0x1D7FF or 0x2100 <= u <= 0x214F):
            continue
        nm = unicodedata.name(chr(u), "")
        if not (nm.startswith("MATHEMATICAL") or nm.startswith("DOUBLE-STRUCK")):
            continue
        toks = nm.replace("MATHEMATICAL ", "").split()
        st = set()
        while toks and toks[0] in ("BOLD", "ITALIC", "SANS-SERIF", "DOUBLE-STRUCK", "MONOSPACE", "SCRIPT", "FRAKTUR"):
            st.add(toks.pop(0))
        if st & {"SCRIPT", "FRAKTUR"} or not toks:
            continue
        src = letter_src(" ".join(toks))
        if not src:
            continue
        src = C.OVERRIDE.get(src, src)
        g = acm[u]
        if "DOUBLE-STRUCK" in st:
            if "ITALIC" not in st:
                put(g, {"kind": "ds", "src": src + ".ds"})
        elif "MONOSPACE" in st:
            put(g, {"kind": "mono", "src": src + ".mono"})
        else:
            bold, ital = "BOLD" in st, "ITALIC" in st
            if bold or ital:
                put(g, {"kind": "math", "style": ("bold" if bold else "") + ("italic" if ital else ""), "src": src})
    for u, style, src in ((0x210E, "italic", "h"), (0x1D6A4, "italic", "dotlessi"), (0x1D6A5, "italic", "uni0237")):
        if u in acm:
            put(acm[u], {"kind": "math", "style": style, "src": src})
    # Greek alphabets that stylistic sets select
    for g in sorted(order):
        if ".anodyne.grk." in g:
            base, style = g.split(".anodyne.grk.", 1)
            try:
                gu = int(base[3:], 16) if base.startswith("uni") else None
            except ValueError:
                gu = None
            src = greek_src.get(gu)
            if not src:
                continue
            src = C.OVERRIDE.get(src, src)
            if style == "double-struck":
                put(g, {"kind": "ds", "src": src + ".ds"})
            elif style == "monospace":
                put(g, {"kind": "mono", "src": src + ".mono"})
    # glyphs Anodyne does not have yet (told-apart I and l, ss15)
    for g, src in C.NEW_GLYPHS.items():
        if g not in order:
            plan[g] = {"kind": "text", "src": src, "new": True}
    # better drawings of what Heros draws loosely (Greek), wherever it is used
    for spec in plan.values():
        if spec.get("src") in C.OVERRIDE:
            spec["src"] = C.OVERRIDE[spec["src"]]
    # script-size forms of everything replaced
    for g in list(plan):
        for lvl in (1, 2):
            v = f"{g}.ssty{lvl}"
            if v in order and v not in keep and v not in plan:
                plan[v] = {"kind": "ssty", "level": lvl, "of": g}
    available = hnames | set(constructed_names()) | construction_names()
    order = order | set(C.NEW_GLYPHS)

    def ok(src):
        if src in available:
            return True
        b, _, suf = src.rpartition(".")
        return suf in DERIVED and ok(b)
    missing = sorted({s["src"] for s in plan.values() if s["kind"] != "ssty" and not ok(s["src"])})
    if missing:
        print("  no drawing for", missing[:20])
    for g in [n for n, s in plan.items() if s.get("src") in missing]:
        plan.pop(g)
    for g in [n for n, s in plan.items() if s["kind"] == "ssty" and s["of"] not in plan]:
        plan.pop(g)
    return plan


DERIVED = ("ds", "mono", "sup", "sub")


def construction_names():
    import construct as C
    return set(C.recipes()) | {n + ".sp" for n in C.RESPACE} | set(C.MARK_RECIPES) | set(C.IPA_RECIPES)


def is_construction(src):
    b, _, suf = src.rpartition(".")
    return src in construction_names() or suf in DERIVED


def constructed_names():
    figs = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    return [f + s for f in figs for s in (".numr", ".dnom", ".sups", ".sinf")]


# ---------------------------------------------------------------- Heros styles for an arbitrary glyph list

MEASURE = ["x", "H", "one", "p", "l", "o", "n", "d", "g", "f", "t"] + \
    [f + ".prop" for f in ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")]


def load_heros(source_names, analyse=True, construct_names=None):
    styles = [S2.Style(s) for s in S2.ORDER]
    flags = [s.italic for s in styles]
    needed = sorted(set(source_names) | set(MEASURE))
    for hn in needed:
        per = [s.raw(hn) for s in styles]
        comp = per if not per[0] else S2.compatible_glyph(per, flags)[0]
        for s, cs in zip(styles, comp):
            uni = []
            s.glyphs[hn] = Glyph(hn, s.hmtx[hn][0], cs, uni)
    for s in styles:
        s.measure()
        G = s.glyphs
        figs = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
        for fg in figs:
            base = G[fg + ".prop"]
            G[fg + ".numr"] = S2.derive_small(s, base, fg + ".numr", 0.60, 0.80, 0)
            G[fg + ".dnom"] = S2.derive_small(s, base, fg + ".dnom", 0.60, 0.80, 0)

        def vshift(g, dy):
            return S2.in_frame(s, g.contours, lambda cs: S2.translated(cs, 0, dy))

        def ys(g):
            cs = S2.unskew(g.contours, s.tan) if s.italic else g.contours
            return [y for c in cs for _, y in c.pts]
        top = max(ys(G["one.numr"]))
        bot = min(ys(G["one.dnom"]))
        for fg in figs:
            n, d = G[fg + ".numr"], G[fg + ".dnom"]
            n.contours = vshift(n, s.fig - top)
            d.contours = vshift(d, -bot)
            # superiors sit a little higher than numerators, as in Anodyne
            G[fg + ".sups"] = Glyph(fg + ".sups", n.width, vshift(n, 60), [])
            G[fg + ".sinf"] = Glyph(fg + ".sinf", d.width, vshift(d, -150), [])
    if construct_names is not None:
        import construct
        made, failed = construct.build(styles, construct_names or None)
        for name, why in failed:
            print(f"  construction {name} failed: {why}")
    if analyse:
        for s in styles:
            for n, g in s.glyphs.items():
                g.meta = S2.analyse(s, g)
                g.dots = g.meta.get("dots", set())
    return styles


def style_of(styles, w, d, italic):
    wb = 400 if w <= 400 else 700
    db = 75 if d < 100 else 100
    for s in styles:
        if s.wght == wb and s.wdth == db and s.italic == italic:
            return s


# ---------------------------------------------------------------- per-master operations

def _ratio(d):
    # Heros / Anodyne stem ratio at the drawn weights, by width
    return 83.0 / 88.0 if d == 100 else 72.0 / 81.0


def text_op(styles, w, d, g, italic, o=14):
    g = g + OPSZ_GRADE[o]
    base = style_of(styles, w, d, italic)
    r = _ratio(d)
    tv, th, xh = base.stem_v, base.stem_h, base.xh
    s, sb = 1.0, 1.0
    if w in (100, 900):
        tv = ANODYNE_STEM[(w, d)][0] * r
        th = ANODYNE_OH[(w, d)][0] * (base.stem_h / ANODYNE_OH[(400 if w == 100 else 705, d)][0])
        xh = base.xh + ANODYNE_XH[w] - (0 if w == 100 else 0)
    dg = (_interp(ANODYNE_STEM[(w, d)], g) - ANODYNE_STEM[(w, d)][0]) * r
    dgh = (_interp(ANODYNE_OH[(w, d)], g) - ANODYNE_OH[(w, d)][0]) * (base.stem_h / max(ANODYNE_OH[(w, d)][0], 1))
    op = dict(base=base, s=s, sb=sb, tv=tv, th=th, xh=xh, dxg=dg / 2, dyg=dgh / 2, round=0.0)
    if w in (100, 900):
        op["sb"] = fit_spacing(op, ANODYNE_ADV[(w, d)])
    op["sb"] *= OPSZ_SB[o]
    op["s"] *= OPSZ_S[o]
    op["xh"] += OPSZ_XH[o]
    return op


def fit_spacing(op, ratio):
    """Choose the sidebearing factor so that n's advance changes like Anodyne's."""
    base = op["base"]
    n0 = base.glyphs["n"]
    target = n0.width * ratio
    trial = make_glyph(n0, dict(op, sb=1.0))
    ink = trial.width - (n0.meta["lsb"] + n0.meta["rsb"])
    return max(0.5, min(1.6, (target - ink) / (n0.meta["lsb"] + n0.meta["rsb"])))


def math_op(styles, w, d, g, style, o=14):
    g = g + OPSZ_GRADE[o]
    italic = "italic" in style
    bold = "bold" in style
    base = style_of(styles, 700 if bold else 400, d, italic)
    r = base.stem_v / MATH_STEM[style][400]
    tv = MATH_STEM[style][w] * r
    dg = (_interp(ANODYNE_STEM[(w, d)], g) - ANODYNE_STEM[(w, d)][0]) * _ratio(d)
    # advance stays put: the whole weight change goes into a grade-like offset
    return dict(base=base, s=1.0, sb=1.0, tv=base.stem_v, th=base.stem_h, xh=base.xh,
                dxg=(tv - base.stem_v) / 2 + dg / 2, dyg=(tv - base.stem_v) * 0.35 + dg * 0.35, round=0.0)


def ssty_op(op, level):
    k = 1.4 if level == 1 else 1.45
    o = dict(op)
    o["tv"] = op["tv"] * 1.0
    o["dxg"] = op["dxg"] + (k - 1) * (op["tv"] + 2 * op["dxg"]) / 2
    o["dyg"] = op["dyg"] + (k - 1) * 0.8 * op["th"] / 2
    o["s"] = op["s"] * (1.04 if level == 1 else 1.08)
    o["sb"] = op["sb"] * (1.45 if level == 1 else 1.9)
    o["force_advance"] = True
    return o


def generate(styles, plan, m, italic):
    """Cubic outlines and advances of every planned glyph at one Anodyne master."""
    w, d, g, o = m
    t_op = text_op(styles, w, d, g, italic, o)
    u_op = text_op(styles, w, d, g, False, o) if italic else t_op
    # double-struck letters are line drawings: their lines follow weight and grade at 40 %,
    # so the doubled strokes stay open at Black and do not vanish at Thin
    b0 = u_op["base"]
    u_op = dict(u_op, tv=b0.stem_v + 0.4 * (u_op["tv"] - b0.stem_v), th=b0.stem_h + 0.4 * (u_op["th"] - b0.stem_h),
                dxg=0.4 * u_op["dxg"], dyg=0.4 * u_op["dyg"])
    m_ops = {st: math_op(styles, w, d, g, st, o) for st in MATH_STEM}
    out = {}

    def op_for(spec):
        k = spec["kind"]
        if k == "text":
            return t_op
        if k == "ds":
            return u_op
        if k == "mono":
            return m_ops["regular"]
        return m_ops[spec["style"]]

    def one(spec):
        if spec["kind"] == "ssty":
            parent = plan[spec["of"]]
            op = ssty_op(op_for(parent), spec["level"])
            spec = parent
        else:
            op = op_for(spec)
        base = op["base"]
        g0 = base.glyphs[spec["src"]]
        res = make_ssty(g0, op) if op.get("force_advance") else make_glyph(g0, op)
        return res
    for name, spec in plan.items():
        res = one(spec)
        if "zero" in spec:
            # zero-width marks keep their width and the centre of their ink
            b = res.bounds()
            if b:
                dx = spec["zero"] - (b[0] + b[2]) / 2
                res.transform(lambda x, y: (x + dx, y))
            res.width = 0
        out[name] = res
    return out


def make_ssty(g0, op):
    """Script-size form: heavier and looser, with the advance following the spacing."""
    o = dict(op)
    grade_x = o.pop("dxg")
    o["dxg"] = 0.0
    o["tv"] = op["tv"] + 2 * grade_x
    o.pop("force_advance", None)
    return make_glyph(g0, o)


# ---------------------------------------------------------------- binary patching

def to_quadratic(masters):
    """masters: list (per master) of Glyph with identical structure -> per-master TT point lists."""
    n = len(masters)
    first = masters[0]
    res = [[] for _ in range(n)]          # per master: list of contours (points, flags)
    for ci in range(len(first.contours)):
        segs_per = [m.contours[ci].segments() for m in masters]
        pts = [[] for _ in range(n)]
        flags = []
        for k, s in enumerate(segs_per[0]):
            if len(s) == 2:
                for mi in range(n):
                    P = masters[mi].contours[ci].pts
                    pts[mi].append(tuple(P[s[0]]))
                flags.append(1)
            else:
                curves = [[tuple(masters[mi].contours[ci].pts[i]) for i in segs_per[mi][k]] for mi in range(n)]
                if all(_degenerate(c) for c in curves):
                    for mi in range(n):
                        pts[mi].append(curves[mi][0])
                    flags.append(1)
                    continue
                quads = curves_to_quadratic(curves, [0.6] * n, all_quadratic=True)
                for mi in range(n):
                    q = quads[mi]
                    pts[mi].append(q[0])
                    for c in q[1:-1]:
                        pts[mi].append(c)
                flags += [1] + [0] * (len(quads[0]) - 2)
        for mi in range(n):
            res[mi].append((pts[mi], list(flags)))
    return res


def _degenerate(c):
    return all(abs(p[0] - c[0][0]) < 1e-6 and abs(p[1] - c[0][1]) < 1e-6 for p in c)


def tt_glyph(contours):
    g = TTGlyph()
    coords, flags, ends = [], [], []
    for pts, fl in contours:
        coords += [(round(x), round(y)) for x, y in pts]
        flags += fl
        ends.append(len(coords) - 1)
    g.numberOfContours = len(ends)
    g.coordinates = GlyphCoordinates(coords)
    g.flags = bytearray(flags)
    g.endPtsOfContours = ends
    g.program = None
    if g.numberOfContours == 0:
        g = TTGlyph()
        g.numberOfContours = 0
    else:
        from fontTools.ttLib.tables import ttProgram
        g.program = ttProgram.Program()
        g.program.fromBytecode(b"")
    return g


def patch_font(font, plan, outlines, advances):
    """outlines[name] = list over master_grid() of TT contour lists; advances[name] = list."""
    grid = master_grid()
    locs = [norm_loc(m) for m in grid]
    model = VariationModel(locs, axisOrder=AXIS_ORDER)
    default = locs.index({})
    glyf, hmtx, gvar = font["glyf"], font["hmtx"], font["gvar"]
    old_geom = {}
    for name in plan:
        old = glyf[name]
        old_geom[name] = (old.getCoordinates(glyf)[0] if old.numberOfContours else None, hmtx[name][0])
    for name in plan:
        per = outlines[name]
        tg = tt_glyph(per[default])
        glyf[name] = tg
        tg.recalcBounds(glyf)
        adv = advances[name]
        hmtx[name] = (adv[default], tg.xMin if tg.numberOfContours else 0)
        # deltas including the four phantom points
        coords = []
        for mi in range(len(grid)):
            c = [(x, y) for pts, _ in per[mi] for (x, y) in pts]
            c += [(0, 0), (adv[mi], 0), (0, 0), (0, 0)]
            coords.append(GlyphCoordinates([(round(x), round(y)) for x, y in c]))
        deltas = model.getDeltas(coords, round=round)
        supports = model.supports
        variations = []
        ends = list(tg.endPtsOfContours) if tg.numberOfContours else []
        base_coords = coords[default]
        for sup, delta in zip(supports, deltas):
            if not sup:
                continue
            dl = list(delta)
            if all(dx == 0 and dy == 0 for dx, dy in dl):
                continue
            opt = iup_delta_optimize(dl, base_coords, ends, tolerance=1.0)
            if all(v is None for v in opt):
                continue
            variations.append(TupleVariation(sup, opt))
        gvar.variations[name] = variations
    return old_geom


def ink_box(coords):
    xs = [p[0] for p in coords]; ys = [p[1] for p in coords]
    return min(xs), min(ys), max(xs), max(ys)


def remap_positioning(font, moved, old_geom, kern_drop, kerning):
    """Anchors and MATH attachments follow the new drawings; Heros kerning replaces Anodyne's
    for every glyph that now has a Heros shape (drawn, or a composite on a drawn base)."""
    glyf, hmtx = font["glyf"], font["hmtx"]
    done = set()

    def xmap(name, x, y):
        if name not in old_geom:
            return x, y
        old_c, old_adv = old_geom[name]
        new = glyf[name]
        if not old_c or not (new.isComposite() or new.numberOfContours > 0):
            return x, y
        nc = new.getCoordinates(glyf)[0]
        ox0, oy0, ox1, oy1 = ink_box(old_c)
        nx0, ny0, nx1, ny1 = ink_box(nc)
        nxv = nx0 + (x - ox0) * ((nx1 - nx0) / max(ox1 - ox0, 1))
        mid = (oy0 + oy1) / 2
        nyv = y + (ny1 - oy1) if y >= mid else y + (ny0 - oy0)
        return round(nxv), round(nyv)

    def remap_list(gname, anchors):
        out = [copy.deepcopy(a) for a in anchors]
        for a in out:
            if a is not None:
                a.XCoordinate, a.YCoordinate = xmap(gname, a.XCoordinate, a.YCoordinate)
        return out
    gpos = font["GPOS"].table
    for lk in gpos.LookupList.Lookup:
        for st in lk.SubTable:
            s = st.ExtSubTable if lk.LookupType == 9 else st
            typ = s.LookupType if lk.LookupType == 9 else lk.LookupType
            if typ == 4:   # mark-to-base
                for i, gname in enumerate(s.BaseCoverage.glyphs):
                    rec = s.BaseArray.BaseRecord[i]
                    if gname in moved and id(rec) not in done:
                        done.add(id(rec))
                        rec.BaseAnchor = remap_list(gname, rec.BaseAnchor)
                for i, gname in enumerate(s.MarkCoverage.glyphs):
                    rec = s.MarkArray.MarkRecord[i]
                    if gname in moved and id(rec) not in done:
                        done.add(id(rec))
                        rec.MarkAnchor = remap_list(gname, [rec.MarkAnchor])[0]
            elif typ == 6:  # mark-to-mark
                for i, gname in enumerate(s.Mark1Coverage.glyphs):
                    rec = s.Mark1Array.MarkRecord[i]
                    if gname in moved and id(rec) not in done:
                        done.add(id(rec))
                        rec.MarkAnchor = remap_list(gname, [rec.MarkAnchor])[0]
                for i, gname in enumerate(s.Mark2Coverage.glyphs):
                    rec = s.Mark2Array.Mark2Record[i]
                    if gname in moved and id(rec) not in done:
                        done.add(id(rec))
                        rec.Mark2Anchor = remap_list(gname, rec.Mark2Anchor)
            elif typ == 5:  # mark-to-ligature
                for i, gname in enumerate(s.LigatureCoverage.glyphs):
                    if gname in moved:
                        for comp in s.LigatureArray.LigatureAttach[i].ComponentRecord:
                            if id(comp) not in done:
                                done.add(id(comp))
                                comp.LigatureAnchor = remap_list(gname, comp.LigatureAnchor)
            elif typ == 2:  # pair positioning: drop Anodyne's kerning of glyphs that kern as Heros
                if s.Format == 1:
                    keep_cov, keep_sets = [], []
                    for gname, ps in zip(s.Coverage.glyphs, s.PairSet):
                        if gname in kern_drop:
                            continue
                        ps.PairValueRecord = [r for r in ps.PairValueRecord if r.SecondGlyph not in kern_drop]
                        ps.PairValueCount = len(ps.PairValueRecord)
                        keep_cov.append(gname); keep_sets.append(ps)
                    s.Coverage.glyphs = keep_cov
                    s.PairSet = keep_sets
                    s.PairSetCount = len(keep_sets)
                elif s.Format == 2:
                    s.Coverage.glyphs = [gname for gname in s.Coverage.glyphs if gname not in kern_drop]
                    for gname in list(s.ClassDef1.classDefs):
                        if gname in kern_drop:
                            del s.ClassDef1.classDefs[gname]
                    for gname in list(s.ClassDef2.classDefs):
                        if gname in kern_drop:
                            del s.ClassDef2.classDefs[gname]
    # anchors that used to be shared are now distinct: split large mark-to-base
    # subtables so their 16-bit offsets keep fitting
    for lk in gpos.LookupList.Lookup:
        ext = lk.LookupType == 9
        new_subs = []
        for st in lk.SubTable:
            s = st.ExtSubTable if ext else st
            typ = s.LookupType if ext else lk.LookupType
            if typ == 4 and len(s.BaseCoverage.glyphs) > 200:
                for part in split_markbase(s, 120):
                    if ext:
                        e = ot.ExtensionPos(); e.Format = 1; e.ExtensionLookupType = 4; e.ExtSubTable = part
                        new_subs.append(e)
                    else:
                        new_subs.append(part)
            else:
                new_subs.append(st)
        lk.SubTable = new_subs
        lk.SubTableCount = len(new_subs)
    # Heros kerning as its own lookup in every kern feature
    if kerning:
        from fontTools.otlLib.builder import buildPairPosGlyphs, buildLookup, buildValue
        pairs = {(a, b): (buildValue({"XAdvance": v}), None) for (a, b), v in kerning.items() if v}
        subtables = buildPairPosGlyphs(pairs, font.getReverseGlyphMap())
        lookup = buildLookup(subtables)
        gpos.LookupList.Lookup.append(lookup)
        gpos.LookupList.LookupCount = len(gpos.LookupList.Lookup)
        idx = len(gpos.LookupList.Lookup) - 1
        for fr in gpos.FeatureList.FeatureRecord:
            if fr.FeatureTag == "kern" and idx not in fr.Feature.LookupListIndex:
                fr.Feature.LookupListIndex.append(idx)
                fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
    # MATH: top-accent attachment and italic correction follow the drawings
    math_t = font["MATH"].table.MathGlyphInfo
    ta = math_t.MathTopAccentAttachment
    top_x = {}
    circ = font.getBestCmap().get(0x0302)
    for lk in gpos.LookupList.Lookup:
        for st in lk.SubTable:
            sub = getattr(st, "ExtSubTable", st)
            if sub.__class__.__name__ == "MarkBasePos" and circ in sub.MarkCoverage.glyphs:
                cls = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(circ)].Class
                for gname, rec in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
                    a = rec.BaseAnchor[cls]
                    if a is not None and gname not in top_x:
                        top_x[gname] = a.XCoordinate
    for i, gname in enumerate(ta.TopAccentCoverage.glyphs):
        if gname in moved:
            rec = ta.TopAccentAttachment[i]
            new = glyf[gname]
            if gname in top_x:
                # the same attachment as text accents
                rec.Value = top_x[gname]
            elif new.isComposite() or new.numberOfContours:
                coords = new.getCoordinates(glyf)[0]
                ys = [y for x, y in coords]
                top = max(ys) - (max(ys) - min(ys)) * 0.25
                xs = [x for x, y in coords if y >= top]
                rec.Value = round((min(xs) + max(xs)) / 2)
    ic = math_t.MathItalicsCorrectionInfo
    for i, gname in enumerate(ic.Coverage.glyphs):
        if gname in moved:
            new = glyf[gname]
            adv = hmtx[gname][0]
            rec = ic.ItalicsCorrection[i]
            if new.isComposite() or new.numberOfContours:
                coords = new.getCoordinates(glyf)[0]
                ys = [y for x, y in coords]
                top = max(ys) - (max(ys) - min(ys)) * 0.3
                right = max(x for x, y in coords if y >= top)
                rec.Value = max(0, round(right - adv + 10))


def split_markbase(st, n):
    bases, recs = st.BaseCoverage.glyphs, st.BaseArray.BaseRecord
    parts = []
    for i in range(0, len(bases), n):
        new = ot.MarkBasePos()
        new.Format = 1
        new.MarkCoverage = st.MarkCoverage
        new.MarkArray = st.MarkArray
        new.ClassCount = st.ClassCount
        new.BaseCoverage = ot.Coverage()
        new.BaseCoverage.glyphs = bases[i:i + n]
        ba = ot.BaseArray()
        ba.BaseRecord = recs[i:i + n]
        ba.BaseCount = len(ba.BaseRecord)
        new.BaseArray = ba
        parts.append(new)
    return parts


def proxies(font, plan):
    """Anodyne glyph -> (left-side, right-side) Heros glyph whose kerning it takes."""
    import construct as C
    glyf = font["glyf"]
    prox = {}
    for name, spec in plan.items():
        if spec["kind"] != "text" or "zero" in spec:
            continue
        src = spec["src"]
        if src in C.PROXY:
            prox[name] = C.PROXY[src]
        elif src.endswith(".sp"):
            prox[name] = (src[:-3], src[:-3])
        elif src in construction_names():
            continue
        else:
            prox[name] = (src, src)

    def base_of(n, depth=0):
        g = glyf[n]
        if depth < 6 and g.isComposite():
            return base_of(g.components[0].glyphName, depth + 1)
        return n
    for n in font.getGlyphOrder():
        if n not in prox and glyf[n].isComposite():
            b = base_of(n)
            if b in prox and font["hmtx"][n][0] > 0:
                prox[n] = prox[b]
    return prox


def heros_kerning(styles_font_path, prox):
    """Heros' own kern pairs, given to every Anodyne glyph through its proxies."""
    f = TTFont(styles_font_path)
    left, right = {}, {}
    for name, (lp, rp) in prox.items():
        left.setdefault(lp, []).append(name)
        right.setdefault(rp, []).append(name)
    gpos = f["GPOS"].table
    out = {}
    for fr in gpos.FeatureList.FeatureRecord:
        if fr.FeatureTag != "kern":
            continue
        for li in fr.Feature.LookupListIndex:
            lk = gpos.LookupList.Lookup[li]
            for st in lk.SubTable:
                s = st.ExtSubTable if lk.LookupType == 9 else st
                if getattr(s, "Format", None) != 1:
                    continue
                for first, ps in zip(s.Coverage.glyphs, s.PairSet):
                    for r in ps.PairValueRecord:
                        v = r.Value1.XAdvance if r.Value1 else 0
                        for a in right.get(first, []):
                            for b in left.get(r.SecondGlyph, []):
                                out.setdefault((a, b), v)
    return out


def add_glyphs(font, names):
    if not names:
        return
    from fontTools.ttLib.tables._g_l_y_f import Glyph as TTG
    order = list(font.getGlyphOrder())
    glyf, hmtx = font["glyf"], font["hmtx"]
    for n in names:
        order.append(n)
        g = TTG()
        g.numberOfContours = 0
        glyf.glyphs[n] = g
        hmtx.metrics[n] = (0, 0)
    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    font.getReverseGlyphMap(rebuild=True)
    gdef = font["GDEF"].table
    if gdef.GlyphClassDef:
        for n in names:
            gdef.GlyphClassDef.classDefs[n] = 1


def add_single_feature(font, tag, mapping, label):
    """A stylistic set as one single-substitution lookup, registered for every script."""
    if not mapping:
        return
    from fontTools.otlLib.builder import buildSingleSubstSubtable, buildLookup
    gsub = font["GSUB"].table
    lk = buildLookup([buildSingleSubstSubtable(mapping)])
    gsub.LookupList.Lookup.append(lk)
    gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)
    li = len(gsub.LookupList.Lookup) - 1
    fr = ot.FeatureRecord()
    fr.FeatureTag = tag
    fr.Feature = ot.Feature()
    fr.Feature.LookupListIndex = [li]
    fr.Feature.LookupCount = 1
    params = ot.FeatureParamsStylisticSet()
    params.Version = 0
    params.UINameID = font["name"].addMultilingualName({"en": label}, font, minNameID=256)
    fr.Feature.FeatureParams = params
    recs = gsub.FeatureList.FeatureRecord
    pos = len(recs)
    for i, r in enumerate(recs):
        if r.FeatureTag > tag:
            pos = i
            break
    recs.insert(pos, fr)
    gsub.FeatureList.FeatureCount = len(recs)
    for sr in gsub.ScriptList.ScriptRecord:
        systems = [sr.Script.DefaultLangSys] + [l.LangSys for l in sr.Script.LangSysRecord]
        for ls in systems:
            if ls is None:
                continue
            ls.FeatureIndex = [i + 1 if i >= pos else i for i in ls.FeatureIndex] + [pos]
            ls.FeatureIndex.sort()
            ls.FeatureCount = len(ls.FeatureIndex)


def _italic_based(plan, spec, italic_font):
    if spec["kind"] == "ssty":
        spec = plan[spec["of"]]
    if spec["kind"] == "text":
        return italic_font
    if spec["kind"] == "math":
        return "italic" in spec["style"]
    return False


def settle_masters(plan, grid, per_master, italic, old_eval):
    """One slant on every width, and advances that the axes promise not to move: grade keeps
    the text advance, maths letters keep one advance per width, monospace keeps Anodyne's cell."""
    from fontTools.ttLib import TTFont as _T
    tan = lambda f: math.tan(math.radians(-_T(os.path.join(S2.HEROS_DIR, f))["post"].italicAngle))
    dt = tan("texgyreheros-italic.otf") - tan("texgyreheroscn-italic.otf")
    index = {m: i for i, m in enumerate(grid)}

    def centre(g):
        b = g.bounds()
        return (b[0] + b[2]) / 2 if b else None

    def shift(g, dx):
        if dx:
            g.transform(lambda x, y: (x + dx, y))
    for name, spec in plan.items():
        base = plan[spec["of"]] if spec["kind"] == "ssty" else spec
        if abs(dt) > 1e-6 and _italic_based(plan, spec, italic):
            for m, i in index.items():
                if m[1] == 62.5:
                    per_master[i][name].transform(lambda x, y: (x + y * dt, y))
        if "zero" in spec:
            continue
        for m, i in index.items():
            g = per_master[i][name]
            if base["kind"] == "mono":
                ref_w = old_eval.advance(name, {k: v for k, v in norm_loc(m).items() if k != "opsz"}) \
                    if name in old_eval.glyf.glyphs else g.width
                c = centre(g)
                if c is not None:
                    shift(g, ref_w / 2 - c)
                g.width = round(ref_w)
                continue
            if base["kind"] == "math":
                ref = per_master[index[(400, m[1], 0, 14)]][name]
            elif m[2] != 0:
                ref = per_master[index[(m[0], m[1], 0, m[3])]][name]
            else:
                continue
            c, rc = centre(g), centre(ref)
            if c is not None and rc is not None:
                shift(g, rc - c)
            g.width = ref.width


def run(font_path, out_path, italic, log=print):
    import time
    import pickle
    import variation as V
    t0 = time.time()
    heros_reg = os.path.join(S2.HEROS_DIR, "texgyreheros-regular.otf")
    plan = build_plan(font_path, heros_reg)
    log(f"{os.path.basename(font_path)}: {len(plan)} glyphs to redraw "
        f"({sum(1 for s in plan.values() if s['kind'] == 'text')} text, "
        f"{sum(1 for s in plan.values() if s['kind'] == 'math')} maths, "
        f"{sum(1 for s in plan.values() if s['kind'] == 'ssty')} script-size)")
    sources = {s["src"] for s in plan.values() if "src" in s}
    cons = {src for src in sources if is_construction(src)}
    bases = set()
    for src in cons:
        b, _, suf = src.rpartition(".")
        while suf in DERIVED:
            bases.add(b)
            b, _, suf = b.rpartition(".")
    cons |= {b for b in bases if is_construction(b)}
    grid = master_grid()
    cache = out_path + ".masters.pkl"
    if os.environ.get("HEROS_REUSE") and os.path.exists(cache):
        plan, per_master = pickle.load(open(cache, "rb"))
        if len(per_master) != len(grid):
            # drawn on the first, full optical-size grid: keep the masters this grid uses
            first = _first_grid()
            per_master = [per_master[first.index(m)] for m in grid]
        log("  reusing drawn masters")
    else:
        import construct as C
        heros_src = sorted(((sources | bases) - cons - set(constructed_names())) | set(C.NEEDS))
        styles = load_heros(heros_src, construct_names=sorted(cons))
        have = set(styles[0].glyphs)
        for g in [n for n, sp in plan.items() if sp["kind"] != "ssty" and sp["src"] not in have]:
            plan.pop(g)
        for g in [n for n, sp in plan.items() if sp["kind"] == "ssty" and sp["of"] not in plan]:
            plan.pop(g)
        log(f"  Heros styles ready ({time.time() - t0:.0f}s), {len(plan)} glyphs drawable")
        per_master = [generate(styles, plan, m, italic) for m in grid]
        log(f"  {len(grid)} masters drawn ({time.time() - t0:.0f}s)")
        pickle.dump((plan, per_master), open(cache, "wb"))
    old_font = TTFont(font_path)
    OE = V.Evaluator(old_font)
    per_master = [{n: g.copy() for n, g in pm.items()} for pm in per_master]
    settle_masters(plan, grid, per_master, italic, OE)
    outlines, advances = {}, {}
    for name in plan:
        masters = [pm[name] for pm in per_master]
        outlines[name] = to_quadratic(masters)
        advances[name] = [m.width for m in masters]
    font = TTFont(font_path)
    gv = font["gvar"]
    gv.variations = {g: list(gv.variations[g]) for g in font.getGlyphOrder() if g in gv.variations}
    V.add_opsz_axis(font)
    add_glyphs(font, [n for n in plan if plan[n].get("new")])
    patch_font(font, plan, outlines, advances)
    # Anodyne drawings that stay: optical sizes from their grade and spacing
    mv = font["MATH"].table.MathVariants
    no_spacing = set()
    for cov, cons_ in ((mv.VertGlyphCoverage, mv.VertGlyphConstruction), (mv.HorizGlyphCoverage, mv.HorizGlyphConstruction)):
        if cov:
            no_spacing.update(cov.glyphs)
            for c in cons_:
                for v in c.MathGlyphVariantRecord:
                    no_spacing.add(v.VariantGlyph)
                if c.GlyphAssembly:
                    for part in c.GlyphAssembly.PartRecords:
                        no_spacing.add(part.glyph)
    # stems follow the optical size for glyphs that sit in text (letters, punctuation, operators,
    # arrows); size variants, other scripts and feature-only alphabets keep their stems
    TEXT_RANGES = [(0x0000, 0x058F), (0x1D00, 0x1FFF), (0x2000, 0x2BFF), (0x2C60, 0x2C7F), (0x2E00, 0x2E7F),
                   (0xA640, 0xA7FF), (0xAB30, 0xAB6F), (0xFB00, 0xFB06)]
    graded = {g for u, g in font.getBestCmap().items() if any(a <= u <= b for a, b in TEXT_RANGES)}
    graded |= {g for g in font.getGlyphOrder() if g.split(".")[0] in graded and ".anodyne.grk." not in g}
    graded -= no_spacing
    n = V.synth_opsz(font, set(plan), no_spacing, graded=graded)
    log(f"  optical sizes for {n} kept drawings ({time.time() - t0:.0f}s)")
    locs = [norm_loc(m) for m in grid]
    changed_before = {}
    old_names = set(old_font.getGlyphOrder())
    for name in font.getGlyphOrder():
        if name in old_names and (font["glyf"][name].isComposite() or name in plan):
            changed_before[name] = (OE.points(name, {}), OE.advance(name, {}))
    # composite maths signs (≔, ⩴ ...) keep Anodyne's cells and offsets
    frozen = {g for u, g in font.getBestCmap().items()
              if (0x2190 <= u <= 0x2BFF or 0x1EE00 <= u <= 0x1EEFF) and font["glyf"][g].isComposite()}
    nfix = V.fix_composites(old_font, font, locs, AXIS_ORDER, frozen=frozen)
    log(f"  {nfix} composites re-seated ({time.time() - t0:.0f}s)")
    NE = V.Evaluator(font)
    moved = set(plan)
    for name in font.getGlyphOrder():
        if font["glyf"][name].isComposite() and name in changed_before:
            if [tuple(map(round, p)) for p in NE.points(name, {})] != [tuple(map(round, p)) for p in changed_before[name][0]]:
                moved.add(name)
    prox = proxies(font, plan)
    kern = heros_kerning(os.path.join(S2.HEROS_DIR, "texgyreheros-italic.otf" if italic else "texgyreheros-regular.otf"), prox)
    remap_positioning(font, moved, changed_before, set(prox) | set(plan), kern)
    import construct as C
    add_single_feature(font, "ss15", {a: b for a, b in C.TOLD_APART.items() if b in plan},
                       "Told apart: serifed I and tailed l")
    from fontTools.varLib.hvar import add_HVAR
    if "HVAR" in font:
        del font["HVAR"]
    add_HVAR(font)
    font.save(out_path)
    log(f"  saved {out_path} ({time.time() - t0:.0f}s)")
    return plan


if __name__ == "__main__":
    src, dst, ital = sys.argv[1], sys.argv[2], sys.argv[3] == "italic"
    plan = run(src, dst, ital)
    json.dump(plan, open(dst + ".plan.json", "w"), indent=0)
