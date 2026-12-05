#!/usr/bin/env python3
"""Write the tracked circular-bullet overrides from the prepared masters.

Noto Sans draws U+2022 as an upright oval (222 x 248 units at Regular), and
Lisnoti inherits it. Anodyne replaces it in every master of both styles with a
circle of the same centre (to half a unit) and advance, its diameter
round(sqrt(width * height)) of that master's prepared drawing: the area of an
ellipse in the oval's box (Noto's fuller oval has 4-5 % more ink). All 48 masters share one
16-point quadratic construction (four on-curve extremes, three off-curve points
per quadrant at 15, 45 and 75 degrees on the circumscribed radius), so every
weight, width and grade between the masters is a circle too. Italic keeps an
upright circle.

The result is ordinary tracked partial UFOs under sources/overrides; this
script only regenerates their bullet GLIFs. Re-running it on the same prepared
masters gives the same files.

    build/venv/bin/python sources/round_bullet.py --masters build/masters
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ufoLib import UFOFileStructure
from ufoLib2 import Font

ROOT = Path(__file__).resolve().parents[1]
GLYPH = 'bullet'
LIB_KEY = 'com.overlyx.anodyne.redraw'
NOTE = ('Circular bullet: Noto\'s oval replaced by a circle with the same centre (to half a unit) '
        'and advance, diameter sqrt(width*height) of the prepared drawing; '
        'one 16-point construction in every master. Regenerate with sources/round_bullet.py.')


def half_up(value):
    return math.floor(value + 0.5)


def measure(glyph, layer):
    pen = BoundsPen(layer)
    glyph.draw(pen)
    if pen.bounds is None:
        raise ValueError(f'{GLYPH} has no outline')
    return pen.bounds


def circle(bounds):
    """Integer extremes, so width == height exactly in every master."""
    x0, y0, x1, y1 = bounds
    diameter = half_up(math.sqrt((x1 - x0) * (y1 - y0)))
    left = half_up((x0 + x1) / 2 - diameter / 2)
    bottom = half_up((y0 + y1) / 2 - diameter / 2)
    radius = diameter / 2
    cx, cy = left + radius, bottom + radius
    outer = radius / math.cos(math.radians(15))
    points = []
    # Clockwise from the left extreme, like Noto's contour. The off-curve
    # points next to each extreme lie on its tangent, so joins stay smooth.
    for start in (180, 90, 0, -90):
        x = {180: left, 90: cx, 0: left + diameter, -90: cx}[start]
        y = {180: cy, 90: bottom + diameter, 0: cy, -90: bottom}[start]
        points.append(((half_up(x), half_up(y)), 'qcurve'))
        for offset in (15, 45, 75):
            angle = math.radians(start - offset)
            points.append(((half_up(cx + outer * math.cos(angle)), half_up(cy + outer * math.sin(angle))), None))
    return diameter, (cx, cy), points


def draw(masters_root, overrides_root):
    report = []
    for style in ('Roman', 'Italic'):
        designspace = Path(masters_root) / style / f'Anodyne-{style}.designspace'
        for source in DesignSpaceDocument.fromfile(designspace).sources:
            with Font.open(source.path, lazy=True) as master:
                original = master[GLYPH]
                bounds = measure(original, master)
                advance, unicodes = original.width, list(original.unicodes)
            diameter, centre, points = circle(bounds)
            target = Path(overrides_root) / style / f'{source.name}.ufo'
            if target.exists():
                ufo = Font.open(target, lazy=False)
            else:
                ufo = Font()
                ufo.info.familyName, ufo.info.styleName = 'Anodyne', source.name
            if GLYPH in ufo:
                del ufo[GLYPH]
            glyph = ufo.newGlyph(GLYPH)
            glyph.width = advance
            glyph.unicodes = unicodes
            pen = glyph.getPointPen()
            pen.beginPath()
            for point, segment in points:
                pen.addPoint(point, segmentType=segment)
            pen.endPath()
            glyph.lib[LIB_KEY] = NOTE
            ufo.save(target, structure=UFOFileStructure.PACKAGE, overwrite=True)
            ufo.close()
            x0, y0, x1, y1 = bounds
            report.append((style, source.name, x1 - x0, y1 - y0, ((x0 + x1) / 2, (y0 + y1) / 2), diameter, centre, advance))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--masters', type=Path, default=ROOT / 'build/masters')
    parser.add_argument('--overrides', type=Path, default=ROOT / 'sources/overrides')
    args = parser.parse_args()
    for style, name, width, height, before, diameter, after, advance in draw(args.masters, args.overrides):
        print(f'{name:22} {width:4.0f} x {height:4.0f} centre ({before[0]:.1f}, {before[1]:.1f}) '
              f'-> circle {diameter} centre ({after[0]:.1f}, {after[1]:.1f}), advance {advance:g}')


if __name__ == '__main__':
    main()
