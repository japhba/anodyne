"""Measure comparable strokes on the actual CFF or TrueType lowercase outlines."""

from __future__ import annotations

from dataclasses import dataclass
from math import radians, tan
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
import numpy as np
import uharfbuzz as hb


HEROS = Path(__file__).resolve().parent / 'heros/texgyreheros'


def reference(weight, width, italic):
    stem = 'texgyreheroscn' if width == 62.5 else 'texgyreheros'
    style = (
        ('bolditalic' if italic else 'bold')
        if weight == 700
        else ('italic' if italic else 'regular')
    )
    return HEROS / f'{stem}-{style}.otf'


class Outline(BasePen):
    """Sample curves without depending on the point order of either design."""

    def __init__(self):
        super().__init__(None)
        self.loops = []

    def _moveTo(self, p):
        self.points = [p]

    def _lineTo(self, p):
        self.points.append(p)

    def _curveToOne(self, p1, p2, p3):
        start = np.array(self.points[-1])
        t = np.linspace(0, 1, 81)[1:, None]
        u = 1 - t
        self.points.extend(u**3 * start + 3 * u**2 * t * p1 + 3 * u * t**2 * p2 + t**3 * p3)

    def _closePath(self):
        points = np.array(self.points, dtype=float)
        self.loops.append(np.vstack([points, points[0]]))


@dataclass(frozen=True)
class Stroke:
    start: np.ndarray
    end: np.ndarray

    @property
    def thickness(self):
        return float(np.linalg.norm(self.start - self.end))


def join(loops, width):
    """Shortest distance from the lower-right notch of a to its counter."""
    outer, inner = sorted(loops, key=lambda p: np.ptp(p[:, 1]), reverse=True)
    p = outer[:-1]
    y = p[:, 1]
    peaks = (y > np.roll(y, 1)) & (y >= np.roll(y, -1))
    notches = p[peaks & (p[:, 0] > width * 0.52) & (y > 20) & (y < 150)]
    if not len(notches):
        raise ValueError('Missing notch between the bowl and stem of a')
    point = min(notches, key=lambda pt: pt[0])
    segments = np.diff(inner, axis=0)
    lengths = (segments**2).sum(axis=1)
    t = ((point - inner[:-1]) * segments).sum(axis=1) / np.maximum(lengths, 1e-12)
    projections = inner[:-1] + t.clip(0, 1)[:, None] * segments
    index = np.argmin(np.linalg.norm(projections - point, axis=1))
    return Stroke(point, projections[index])


def sections(loops, x, slope):
    """Intersect the drawing along the stem direction, through (x, 236)."""
    heights = []
    for p in loops:
        xs = p[:, 0] - (p[:, 1] - 236) * slope
        ids = np.flatnonzero((xs[:-1] < x) != (xs[1:] < x))
        t = (x - xs[ids]) / (xs[ids + 1] - xs[ids])
        heights.extend(p[ids, 1] * (1 - t) + p[ids + 1, 1] * t)
    points = [np.array([x + (y - 236) * slope, y]) for y in sorted(heights)]
    return [Stroke(a, b) for a, b in zip(points[::2], points[1::2], strict=True)]


def slope_of(path):
    with TTFont(path, lazy=True) as f:
        return tan(radians(-f['post'].italicAngle))


def measure(font, slope, variant=False):
    """Return actual stroke ends in design coordinates at the selected setting."""
    if font.scale != (1000, 1000):
        raise ValueError('Lowercase comparisons use a 1,000-unit em')

    def letter(ch):
        buf = hb.Buffer()
        buf.add_str(ch)
        buf.guess_segment_properties()
        hb.shape(font, buf, {'cv07': 1} if variant else {})
        pen = Outline()
        font.draw_glyph_with_pen(buf.glyph_infos[0].codepoint, pen)
        return pen.loops, buf.glyph_positions[0].x_advance

    a, aw = letter('a')
    e, ew = letter('e')
    n, nw = letter('n')
    floor, bar, head = sections(e, ew * 0.5, slope)
    return {
        'a': join(a, aw),
        'a floor': sections(a, aw * 0.415, slope)[0],
        'a head': sections(a, aw * 0.5, slope)[-1],
        'e': floor,
        'e bar': bar,
        'e head': head,
        'n': sections(n, nw * 0.54, slope)[-1],
        'n turn': sections(n, nw * 0.635, slope)[-1],
    }
