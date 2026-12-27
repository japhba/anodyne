"""Write one glyph at a time on the complete four-dimensional master grid.

The coefficient matrix is the FontTools VariationModel in one operation
for every point. Only integer coefficients occur on this rectangular grid.
Fit quadratic splines across *all* corresponding masters before rounding.
A master is never independently auto-traced or simplified.
"""

from __future__ import annotations

from copy import copy
from dataclasses import dataclass
from functools import lru_cache
from itertools import product

import numpy as np
from fontTools.ttLib.tables._g_l_y_f import (
    Glyph,
    GlyphComponent,
    GlyphCoordinates,
    OVERLAP_COMPOUND,
    flagOverlapSimple,
)
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.varLib.models import VariationModel, supportScalar

from heros_anodyne import AXIS_ORDER, norm_loc, to_quadratic

GRID = tuple(product((400, 100, 705, 900), (100, 62.5), (0, -100, 150), (14, 6, 72)))
LOCS = tuple(norm_loc(m) for m in GRID)
MODEL = VariationModel(LOCS, axisOrder=AXIS_ORDER)
SIZE = len(GRID)
NORMAL = np.array([GRID.index((w, d, 0, o)) for w, d, g, o in GRID])
REFERENCE = np.array([GRID.index((w, d, g, 14)) for w, d, g, o in GRID])


def matrix(model):
    coeff = np.eye(len(model.reverseMapping), dtype=np.float32)[model.reverseMapping]
    for i, weights in enumerate(model.deltaWeights):
        for j, w in weights.items():
            coeff[i] -= w * coeff[j]
    return coeff


COEFF = matrix(MODEL)


def deltas(values):
    """Master values in GRID order -> default and signed model deltas."""
    a = np.asarray(values, dtype=np.float32)
    return np.rint(COEFF @ a.reshape(SIZE, -1)).astype(np.int16).reshape(a.shape)


def shared_width(width):
    a = np.rint(width).astype(np.int16)
    if not np.all(a == a[NORMAL]):
        i = np.flatnonzero(a != a[NORMAL])[0]
        raise ValueError(f'Grade drift at {GRID[i]}: {a[i]} vs {a[NORMAL[i]]}')
    return a


def across_grades(values):
    """Optical allowance for a projecting mark, independent of grade."""
    return np.repeat(values.reshape(4, 2, 3, 3).max(axis=2, keepdims=True), 3, axis=2).reshape(SIZE)


@lru_cache(maxsize=1024)
def scalars(items):
    return [supportScalar(loc, dict(items)) for loc in LOCS]


def contour_samples(m, horizontal=False):
    """Corresponding points around the outline at all master locations.

    For horizontal bearings, sample by vertical travel alone. Joining
    accents to an edge also needs samples across nearly horizontal runs.
    """
    coords = m.coords.astype(np.float32)
    on = np.frombuffer(m.flags, np.uint8) & 1
    axes = slice(None) if horizontal else 1
    start = 0
    points = []
    for end in m.ends:
        for i in range(start, end + 1):
            j = i + 1 if i < end else start
            p = coords[:, i]
            q = coords[:, j]
            if not on[i]:
                k = i - 1 if i > start else end
                a = coords[:, k] if on[k] else 0.5 * (coords[:, k] + p)
                b = q if on[j] else 0.5 * (q + p)
                h = 2 * max(abs((a - p)[:, axes]).max(), abs((p - b)[:, axes]).max())
                steps = max(4, int(h / 15) + 1)
                t = np.arange(steps, dtype=np.float32)[None, :, None] / steps
                points.append(
                    a[:, None, :] * (1 - t) ** 2
                    + 2 * t * (1 - t) * p[:, None, :]
                    + b[:, None, :] * t**2
                )
            elif on[j]:
                steps = int(abs((p - q)[:, axes]).max() / 15) + 1
                t = np.arange(steps, dtype=np.float32)[None, :, None] / steps
                points.append(p[:, None, :] * (1 - t) + q[:, None, :] * t)
        start = end + 1
    return np.concatenate(points, axis=1)


@dataclass
class Masters:
    """Simple-glyph coordinates, or component translations, and width."""

    coords: np.ndarray
    width: np.ndarray
    ends: tuple
    flags: bytes

    @classmethod
    def from_cubics(cls, glyphs):
        template = [c.on for c in glyphs[0].contours]
        if not template:
            raise ValueError(f'Empty drawing {glyphs[0].name}')
        for i, g in enumerate(glyphs):
            if [c.on for c in g.contours] != template:
                raise ValueError(f'Incompatible {g.name} at {GRID[i]}')
        curves = to_quadratic(glyphs)
        points = np.array(
            [[p for contour, _ in row for p in contour] for row in curves], np.float64
        )
        coords = np.rint(points).astype(np.int16)
        ends = tuple(np.cumsum([len(pts) for pts, _ in curves[0]]).tolist())
        flags = bytes(f for _, flags in curves[0] for f in flags)
        return cls(
            coords, shared_width([g.width for g in glyphs]), tuple(i - 1 for i in ends), flags
        )

    @classmethod
    def from_font(cls, font, name):
        glyf = font['glyf']
        g = glyf[name]
        orig, ctrl = glyf._getCoordinatesAndControls(name, font['hmtx'].metrics, None)
        tvs = font['gvar'].variations.get(name, ())
        defaults = np.array(list(orig), dtype=np.float32)
        coords = np.broadcast_to(defaults, (SIZE, *defaults.shape))
        if tvs:
            variations = []
            weights = []
            for tv in tvs:
                if None in tv.coordinates:
                    tv = copy(tv)
                    tv.calcInferredDeltas(orig, ctrl.endPts)
                variations.append([(0, 0) if xy is None else xy for xy in tv.coordinates])
                weights.append(scalars(tuple(tv.axes.items())))
            data = np.array(variations, dtype=np.float32)
            coords = coords + (
                np.array(weights, dtype=np.float32).T @ data.reshape(len(tvs), -1)
            ).reshape(coords.shape)
        # Coordinate origin is the left phantom, even with a nonzero bearing.
        result = coords[:, :-4, :].copy()
        if not g.isComposite():
            result[:, :, 0] -= coords[:, -4, 0:1]
        width = coords[:, -3, 0] - coords[:, -4, 0]
        return cls(
            np.rint(result).astype(np.int16),
            shared_width(width),
            tuple(ctrl.endPts),
            bytes(getattr(g, 'flags', ())),
        )

    def simple(self):
        g = Glyph()
        g.coordinates = GlyphCoordinates(self.coords[0].tolist())
        g.endPtsOfContours = list(self.ends)
        g.numberOfContours = len(self.ends)
        g.flags = bytearray(self.flags)
        if g.numberOfContours > 1:
            g.flags[0] |= flagOverlapSimple
        g.program = Program()
        g.program.fromBytecode(b'')
        g.recalcBounds(None)
        return g

    def composite(self, names):
        g = Glyph()
        g.numberOfContours = -1
        g.components = []
        for i, n in enumerate(names):
            c = GlyphComponent()
            c.glyphName = n
            c.x, c.y = map(int, self.coords[0, i])
            # No USE_MY_METRICS. Accented capitals, in particular, can own
            # extra space to the left of the base character.
            c.flags = OVERLAP_COMPOUND if i == 0 and len(names) > 1 else 0
            g.components.append(c)
        return g

    def variations(self, composite=False):
        phantoms = np.zeros((SIZE, 4, 2), dtype=np.int16)
        phantoms[:, 1, 0] = self.width
        values = np.concatenate((self.coords, phantoms), axis=1)
        changes = deltas(values)
        active = np.flatnonzero(changes.any(axis=(1, 2)))
        result = []
        points = [tuple(p) for p in values[0].tolist()]
        for i in active:
            if i == 0:
                continue
            d = [tuple(p) for p in changes[i].tolist()]
            # IUP is only used where it reproduces the exact interpolation
            # deltas. One-unit approximations accumulate at grid corners.
            tv = TupleVariation(MODEL.supports[i], d)
            if not composite:
                # A sparse tuple has to encode point numbers as well as
                # deltas. Compare both byte counts, especially on outlines
                # with many small consecutive changes or a run of zeros.
                tv.optimize(points, list(self.ends), tolerance=0.0)
            else:
                tv.coordinates = [None if p == (0, 0) else p for p in d]
            tv.coordinates = [_pair(v) for v in tv.coordinates]
            result.append(tv)
        return result

    def install(self, font, name, names=None):
        glyf = font['glyf']
        g = self.composite(names) if names else self.simple()
        if names:
            g.recalcBounds(glyf)
        glyf[name] = g
        font['hmtx'][name] = (int(self.width[0]), g.xMin)
        font['gvar'].variations[name] = self.variations(bool(names))


# Intern common deltas across all letters. A tuple is immutable.
@lru_cache(maxsize=65536)
def _pair(v):
    return v
