"""Quadratic drawing overrides on the actual four-axis source grid.

A UFO contains just the glyphs edited at that location. Shape changes go
through the same attachment, kerning, variation and metric logic as new
drawings. Never mutate a master set shared between two glyph names.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from ufoLib2 import Font

from lattice import GRID, Masters, shared_width

EDITS = Path(__file__).resolve().parent / 'edits'


def master_id(location):
    w, d, g, o = location
    width = f'{d:g}'.replace('.', 'p')
    return f'w{int(w)}-d{width}-g{g}-o{o}'


def style_name(italic):
    return 'Italic' if italic else 'Roman'


@dataclass(frozen=True)
class Drawing:
    width: int
    points: tuple[tuple[int, int], ...]
    ends: tuple[int, ...]
    flags: bytes
    components: tuple[str, ...]

    @classmethod
    def from_masters(cls, m, index, components=()):
        flags = bytes(f & 1 for f in m.flags)
        return cls(
            int(m.width[index]),
            tuple((int(x), int(y)) for x, y in m.coords[index]),
            tuple(m.ends) if not components else (),
            flags,
            tuple(components),
        )

    @classmethod
    def from_ufo(cls, glyph):
        """Read an untransformed composite or a TrueType quadratic outline."""
        names, ends, flags, points = [], [], [], []
        for component in glyph.components:
            if glyph.contours or tuple(component.transformation[:4]) != (1, 0, 0, 1):
                raise ValueError(f'{glyph.name}: keep component order and translations only')
            names.append(component.baseGlyph)
            points.append(tuple(round(v) for v in component.transformation[4:]))
        for contour in glyph.contours:
            if not contour:
                raise ValueError(f'{glyph.name}: empty contour')
            for j, p in enumerate(contour):
                if p.type is not None:
                    expected = 'line' if contour[j - 1].type is not None else 'qcurve'
                    if p.type != expected:
                        raise ValueError(
                            f'{glyph.name}: expected a closed quadratic path, found {p.type}'
                        )
                points.append((round(p.x), round(p.y)))
                flags.append(int(p.type is not None))
            ends.append(len(points) - 1)
        if any(abs(v) > 32767 for pt in points for v in pt) or not 0 <= round(glyph.width) <= 32767:
            raise ValueError(f'{glyph.name}: values outside Anodyne drawing bounds')
        return cls(round(glyph.width), tuple(points), tuple(ends), bytes(flags), tuple(names))

    def write(self, glyph):
        glyph.width = self.width
        pen = glyph.getPointPen()
        for name, (dx, dy) in zip(self.components, self.points):
            pen.addComponent(name, (1, 0, 0, 1, dx, dy))
        start = 0
        for end in self.ends:
            pen.beginPath()
            for j in range(start, end + 1):
                prev = end if j == start else j - 1
                nxt = start if j == end else j + 1
                segment = None
                smooth = False
                if self.flags[j]:
                    segment = 'line' if self.flags[prev] else 'qcurve'
                    if not (self.flags[prev] and self.flags[nxt]):
                        x, y = self.points[j]
                        ux, uy = x - self.points[prev][0], y - self.points[prev][1]
                        vx, vy = self.points[nxt][0] - x, self.points[nxt][1] - y
                        # Allow for unit rounding at a tangent.
                        smooth = abs(ux * vy - uy * vx) < 0.02 * (ux * vx + uy * vy)
                pen.addPoint(self.points[j], segmentType=segment, smooth=smooth)
            pen.endPath()
            start = end + 1


class Edits:
    def __init__(self):
        self.by_name = defaultdict(dict)

    @classmethod
    def read(cls, italic, folder=EDITS):
        edits = cls()
        root = Path(folder) / style_name(italic)
        indices = {master_id(m): i for i, m in enumerate(GRID)}
        for path in sorted(root.glob('*.ufo')):
            if path.stem not in indices:
                raise ValueError(f'Unknown master {path.name} in {root}')
            with Font.open(path) as ufo:
                for n in ufo.keys():
                    edits.by_name[n][indices[path.stem]] = Drawing.from_ufo(ufo[n])
        return edits

    def bind(self, drawing_names):
        """Resolve a saved UFO's production names before building the source drawings."""
        bound = defaultdict(dict)
        for name, changes in self.by_name.items():
            key = drawing_names.get(name, name)
            for i, drawing in changes.items():
                if i in bound[key]:
                    raise ValueError(f'Conflicting aliases for {key} at {GRID[i]}')
                parts = tuple(drawing_names.get(n, n) for n in drawing.components)
                bound[key][i] = replace(drawing, components=parts)
        self.by_name = bound

    def apply(self, n, m, components=()):
        changes = self.by_name.get(n)
        if not changes:
            return m
        sample = next(iter(changes.values()))
        if bool(m.coords.shape[1]) != bool(sample.points):
            raise ValueError(
                f'{n}: cannot change an inkless character into an outline or vice versa'
            )
        rows = []
        for i, location in enumerate(GRID):
            instance = changes.get(i)
            if instance is None:
                instance = Drawing.from_masters(m, i, components)
            if (
                instance.components != tuple(components)
                or instance.flags != sample.flags
                or instance.ends != sample.ends
                or len(instance.points) != len(sample.points)
            ):
                raise ValueError(f'{n}: incompatible point or component structure at {location}')
            rows.append(instance)
        widths = shared_width([row.width for row in rows])
        coords = np.array([row.points for row in rows], np.int16).reshape(len(GRID), -1, 2)
        return Masters(coords, widths, sample.ends, sample.flags)
