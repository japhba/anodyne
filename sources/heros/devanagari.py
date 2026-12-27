"""Fit the inherited Devanagari to Anodyne's four axes.

The older outline conversion merged intersecting strokes separately in
each master. This loses the correspondence between points on loops,
especially in ligatures. Read the six compatible quadratics directly
from the same locked 2.015 source that supplies the bootstrap. Keep
the original component and substitution graph in both faces.
"""

from pathlib import Path

from fontTools.ttLib import TTFont
import numpy as np

from devanagari_design import CORNERS, fit
from lattice import Masters
from variation import Evaluator


SOURCE = Path(__file__).resolve().parents[2] / "src/noto/NotoSans[wdth,wght].ttf"


def belongs(name):
    # U+09F3 is a Bengali currency sign.
    return (
        "deva" in name.lower()
        or name.startswith("uni09")
        and len(name) >= 7
        and name[5] in "01234567"
    )


def drawings(source):
    """Yield names, master arrays and the names of any child outlines."""
    ev = Evaluator(source)
    glyf = source["glyf"]
    for name in source.getGlyphOrder():
        if not belongs(name):
            continue
        g = glyf[name]
        components = ()
        if g.isComposite():
            components = tuple(c.glyphName for c in g.components)
            if any(hasattr(c, "transform") for c in g.components):
                raise ValueError(f"Unexpected transform in {name}")
        # Keep fractional values from IUP until the final rounding step.
        pts = [ev.raw(name, dict(wght=w, wdth=d)) for w, d in CORNERS]
        coords = np.array([list(x) for x, c in pts], dtype=np.float64)
        advance = coords[:, -3, 0] - coords[:, -4, 0]
        if not components:
            coords[:, :-4, 0] -= coords[:, -4, 0:1]
        ends = tuple(pts[0][1].endPts)
        original = Masters(coords[:, :-4], advance, ends, bytes(getattr(g, "flags", ())))
        yield name, fit(name, original, components), components


def install(plan, frames, emit=Masters.install):
    """Install each component before any composite using its new dimensions."""
    from placement import Frame, component_frame

    with TTFont(SOURCE, lazy=True) as source:
        plans = {n: (m, parts) for n, m, parts in drawings(source)}

    installed = set()

    def visit(name):
        if name in installed:
            return
        master, children = plans[name]
        for child in children:
            visit(child)
        master = plan.edits.apply(name, master, children)
        emit(master, plan.font, name, children)
        if children:
            frames[name] = component_frame(master, [frames[n] for n in children])
        else:
            frames[name] = Frame.measure(master)
        installed.add(name)

    for name in plans:
        visit(name)
    return len(installed)


def position(plan, positions):
    """Apply the script's own anchors after the shared mark lookups."""
    from devanagari_gpos import anchors

    with TTFont(SOURCE, lazy=True) as source:
        anchors(source, plan.font, positions)
