"""Fit Anodyne's double-struck drawings to each editable math master."""
from functools import lru_cache
import json
import math
from pathlib import Path
import unicodedata

from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path

from build import Outline, bbox, write
from greekstyles import BASE_CHARACTERS, single_mapping, optical_alternates

DRAWINGS = Path(__file__).with_name('blackboard-drawings.json')


@lru_cache(maxsize=1)
def drawings():
    outlines = {}
    for character, path in json.loads(DRAWINGS.read_text()).items():
        pen = TTGlyphPen(None)
        parse_path(path, Cu2QuPen(pen, max_err=0.5))
        glyph = pen.glyph()
        contours = []
        start = 0
        for end in glyph.endPtsOfContours:
            points = [(*glyph.coordinates[i], bool(glyph.flags[i] & 1))
                      for i in range(start, end + 1)]
            start = end + 1
            # Consecutive identical on-curve nodes can arise at a boolean join.
            contours.append([p for i, p in enumerate(points) if p != points[i-1]])
        outlines[character] = contours
    return outlines


def edge_normal(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy) or 1
    return -dy / length, dx / length


@lru_cache(maxsize=2048)
def weighted(character, expansion, slant, mirrored):
    # All ink lies on the right of the source paths. Move both ink boundaries
    # along the outward bisector, limiting mitres at acute joins. Keep topology
    # fixed so narrow strokes and their counters interpolate together.
    result = []
    for contour in drawings()[character]:
        points = []
        for i, (x, y, on) in enumerate(contour):
            before = edge_normal(contour[i-1], (x, y))
            after = edge_normal((x, y), contour[(i+1) % len(contour)])
            denominator = max(.6, 1 + before[0]*after[0] + before[1]*after[1])
            x += expansion * (before[0] + after[0]) / denominator
            y += expansion * (before[1] + after[1]) / denominator
            x += slant*y
            points.append((-x if mirrored else x, y, on))
        result.append(points[::-1] if mirrored else points)
    return result, bbox(result)


def targets(font):
    cmap = font.getBestCmap()
    result = {}
    for cp, name in cmap.items():
        label = unicodedata.name(chr(cp), '')
        if label.startswith(('DOUBLE-STRUCK ', 'MATHEMATICAL DOUBLE-STRUCK ')):
            decomposition = unicodedata.decomposition(chr(cp)).split()
            if len(decomposition) == 2 and decomposition[0] == '<font>':
                result[name] = (chr(int(decomposition[1], 16)), 'ITALIC' in label)
    for name, character in (('iitalicDoubleStruckdotless', 'ı'), ('jitalicDoubleStruckdotless', 'ȷ')):
        if name in font['glyf']:
            result[name] = (character, True)
    optical = optical_alternates(font) if 'GSUB' in font else {}
    for name, spec in list(result.items()):
        for variant in optical.get(name, []):
            result[variant] = spec
    # The summation operator also has mirrored and display-size drawings.
    if 0x2140 in cmap:
        for name in font.getGlyphOrder():
            if name.startswith(cmap[0x2140] + '.'):
                result[name] = ('∑', False)
    greek = single_mapping(font, 'ss12') if 'GSUB' in font else {}
    for character in BASE_CHARACTERS:
        name = greek.get(cmap.get(ord(character)))
        if name:
            result[name] = (character, False)
    return result


def apply(font, weight, grade, overrides=()):
    # The smaller grade span preserves white space through Black and leaves two
    # readable strokes at Thin. Positive grade keeps the original advance.
    tone = max(100, min(900, weight + grade))
    expansion = (tone-400) * (.032 if tone < 400 else .026)
    for name, (character, italic) in targets(font).items():
        if name in overrides:
            continue
        original = font['glyf'][name]
        x0, y0, x1, y1 = original.xMin, original.yMin, original.xMax, original.yMax
        optical = 4 if '.ssty' in name else 0
        contours, (left, bottom, right, top) = weighted(
            character, min(13, expansion + optical), .22 if italic else 0, '.rtlm' in name)
        sx, sy = (x1-x0)/(right-left), (y1-y0)/(top-bottom)
        fitted = [[(x0+(x-left)*sx, y0+(y-bottom)*sy, on) for x, y, on in contour]
                  for contour in contours]
        write(font, name, Outline(fitted, adv=font['hmtx'][name][0]))
