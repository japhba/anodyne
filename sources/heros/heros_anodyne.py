"""The final Anodyne drawing pass and compatible TrueType conversion."""

from pathlib import Path
import sys

from fontTools.ttLib.tables._g_l_y_f import Glyph as TTGlyph, GlyphCoordinates
from fontTools.ttLib.tables import otTables as ot
from fontTools.cu2qu import curves_to_quadratic

HERE = Path(__file__).resolve().parent
for directory in (HERE.parent, HERE):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))

WGHT = [100, 400, 705, 900]
WDTH = [62.5, 100]
GRAD = [-100, 0, 150]
OPSZ = [6, 14, 72]
NORM = {
    "wght": {100: -1.0, 400: 0.0, 705: 0.61, 900: 1.0},
    "wdth": {62.5: -1.0, 100: 0.0},
    "GRAD": {-100: -1.0, 0: 0.0, 150: 1.0},
    "opsz": {6: -1.0, 14: 0.0, 72: 1.0},
}
AXIS_ORDER = ["wght", "wdth", "GRAD", "opsz"]


def master_grid():
    from lattice import GRID

    return list(GRID)


def norm_loc(m):
    w, d, g, o = m
    loc = {
        "wght": NORM["wght"][w],
        "wdth": NORM["wdth"][d],
        "GRAD": NORM["GRAD"][g],
        "opsz": NORM["opsz"][o],
    }
    return {k: v for k, v in loc.items() if v}


def to_quadratic(masters):
    """masters: list (per master) of Glyph with identical structure -> per-master TT point lists."""
    n = len(masters)
    first = masters[0]
    res = [[] for _ in range(n)]  # per master: list of contours (points, flags)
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
                curves = [
                    [tuple(masters[mi].contours[ci].pts[i]) for i in segs_per[mi][k]]
                    for mi in range(n)
                ]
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

    lk = buildLookup([buildSingleSubstSubtable(mapping)])
    params = ot.FeatureParamsStylisticSet()
    params.Version = 0
    params.UINameID = font["name"].addMultilingualName({"en": label}, font, minNameID=256, mac=False)
    add_feature(font, tag, lk, params)


def add_feature(font, tag, lk, params=None):
    """Add a lookup while preserving the font's per-language feature sets."""
    gsub = font["GSUB"].table
    gsub.LookupList.Lookup.append(lk)
    gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)
    li = len(gsub.LookupList.Lookup) - 1
    fr = ot.FeatureRecord()
    fr.FeatureTag = tag
    fr.Feature = ot.Feature()
    fr.Feature.LookupListIndex = [li]
    fr.Feature.LookupCount = 1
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
            if ls.ReqFeatureIndex != 0xFFFF and ls.ReqFeatureIndex >= pos:
                ls.ReqFeatureIndex += 1
            ls.FeatureIndex = [i + 1 if i >= pos else i for i in ls.FeatureIndex] + [pos]
            ls.FeatureIndex.sort()
            ls.FeatureCount = len(ls.FeatureIndex)


def run(font_path, out_path, italic, log=print):
    from finishing import run as finish

    return finish(font_path, out_path, italic, log)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], sys.argv[3] == "italic")
