#!/usr/bin/env python3
"""Build the eight true-size overlay sheets for review/heros.html.

The base comparison is a cmap join. Substitutions are explicit so neither
normalization nor contextual shaping silently replaces the requested mark.
"""
from __future__ import annotations

import argparse
from base64 import b64encode
from html import escape
from itertools import product
import json
from pathlib import Path
from typing import NamedTuple
import unicodedata
import zipfile

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
import pathops
import uharfbuzz as hb

from build import VERSION, VF
from greekstyles import single_mapping
from masters import deterministic_zip
from lowercase import measure as measure_lowercase, reference, slope_of
from proof_sheet import Font, sha
from review import master_coordinates, measure


ROOT = Path(__file__).resolve().parents[1]
CUTS = tuple(product((100, 62.5), (400, 700), (False, True)))
FIGURES = ('pnum', 'onum pnum', 'onum tnum', 'zero')


class Pair(NamedTuple):
    code: int
    feature: str
    anodyne: str
    heros: str


def cut_name(width, weight, italic):
    face = ('Bold Italic' if italic else 'Bold') if weight == 700 else ('Italic' if italic else 'Regular')
    return ('Condensed ' if width == 62.5 else '') + face


def group(code, feature):
    ch = chr(code)
    name = unicodedata.name(ch)
    category = unicodedata.category(ch)
    if feature in ('smcp', 'c2sc'):
        return 'Small caps'
    if ch.isascii() and ch.isalpha():
        return 'Latin'
    if name.startswith('LATIN'):
        return 'Accented Latin' if len(unicodedata.normalize('NFD', ch)) > 1 else 'Other Latin'
    if name.startswith('GREEK'):
        return 'Greek'
    if category.startswith('N'):
        return 'Figures'
    if category.startswith('M') or category in ('Sk', 'Lm'):
        return 'Marks'
    if category.startswith('P') or category in ('Zs', 'Cf'):
        return 'Punctuation and spaces'
    return 'Signs'


def figure(font, code, feature):
    buf = hb.Buffer()
    buf.add_str(chr(code))
    buf.guess_segment_properties()
    hb.shape(font, buf, dict.fromkeys(feature.split(), 1))
    info, = buf.glyph_infos
    return font.get_glyph_name(info.codepoint)


def pairs(first, second, anodyne, heros):
    """Match nominal glyphs, shared single small caps and equivalent numeral sets."""
    a, b = first.getBestCmap(), second.getBestCmap()
    shared = sorted(a.keys() & b.keys())
    for cp in shared:
        yield Pair(cp, '', a[cp], b[cp])
    # Some Latin capitals have no matching encoded lowercase in one family.
    # Include c2sc as well as smcp and count each pair of drawings just once.
    seen = set()
    for tag in ('smcp', 'c2sc'):
        left, right = single_mapping(first, tag), single_mapping(second, tag)
        for cp in shared:
            if a[cp] in left and b[cp] in right:
                names = left[a[cp]], right[b[cp]]
                if names not in seen:
                    yield Pair(cp, tag, *names)
                    seen.add(names)
    # onum alone selects different spacing in the two families.
    for feature in FIGURES:
        for ch in ('0' if feature == 'zero' else '0123456789'):
            cp = ord(ch)
            yield Pair(cp, feature, figure(anodyne, cp, feature), figure(heros, cp, feature))


def compact(x):
    return f'{x:.2f}'.rstrip('0').rstrip('.')


def drawing(font, table, name):
    """Measure filled ink, then draw the original contours for the overlay."""
    gid = table.getGlyphID(name)
    values = measure(font, gid)
    if values[-1]:
        raise ValueError(f'Could not measure {name}')
    pen = SVGPathPen(None, ntos=compact)
    font.draw_glyph_with_pen(gid, pen)
    return dict(name=name, advance=values[0], box=[round(v, 2) for v in values[1:5]],
                area=round(values[5]), parts=values[6], counters=values[7], path=pen.getCommands())


def overlap(left, right, first, second, a, h):
    """Area common to the two silhouettes at the original origins."""
    if not a['area'] or not h['area']:
        return 0
    x, y = pathops.Path(), pathops.Path()
    left.draw_glyph_with_pen(first.getGlyphID(a['name']), x.getPen())
    right.draw_glyph_with_pen(second.getGlyphID(h['name']), y.getPen())
    shared = pathops.op(x, y, pathops.PathOp.INTERSECTION, keep_starting_points=False)
    area = round(shared.area)
    if not 0 <= area <= min(a['area'], h['area']) + 1:
        raise ValueError(f"Invalid intersection for {a['name']} and {h['name']}")
    return min(area, a['area'], h['area'])


def key_strokes(font, path):
    """Reuse the lowercase proof’s cuts in each font's own design coordinates."""
    primary = {'a': 'join', 'e': 'floor', 'n': 'shoulder'}
    result = {ch: {} for ch in primary}
    for key, segment in measure_lowercase(font, slope_of(path)).items():
        letter, _, part = key.partition(' ')
        result[letter][part or primary[letter]] = dict(
            start=[round(float(v), 3) for v in segment.start],
            end=[round(float(v), 3) for v in segment.end],
            thickness=round(segment.thickness, 1),
        )
    return result


def sheet(variable, width, weight, italic):
    source = reference(weight, width, italic)
    a, b = Font(variable), Font(source)
    if a.version != VERSION or not b.version.startswith('2.004'):
        raise ValueError(f'Unexpected versions for {variable} or {source}')
    if a.face.upem != 1000 or b.face.upem != 1000:
        raise ValueError('Both fonts must have 1000 units per em')
    coords = master_coordinates(variable)[weight, width, 0, 14]
    a.font.set_var_coords_normalized(coords)
    strokes_a = key_strokes(a.font, variable)
    strokes_h = key_strokes(b.font, source)
    with TTFont(variable, lazy=True) as first, TTFont(source, lazy=True) as second:
        notice = second['name'].getDebugName(0)
        items = []
        for cp, tag, left, right in pairs(first, second, a.font, b.font):
            anodyne = drawing(a.font, first, left)
            heros = drawing(b.font, second, right)
            if not tag and chr(cp) in strokes_a:
                anodyne['strokes'] = strokes_a[chr(cp)]
                heros['strokes'] = strokes_h[chr(cp)]
            items.append(dict(
                code=cp, feature=tag, group=group(cp, tag), label=unicodedata.name(chr(cp)),
                a=anodyne, h=heros, shared=overlap(a.font, b.font, first, second, anodyne, heros),
            ))
    return dict(
        title=cut_name(width, weight, italic), style='Italic' if italic else 'Roman',
        weight=weight, width=width, grade=0, opticalSize=14,
        anodyne=dict(
            file=variable.name, version=a.version, sha256=sha(variable),
            licence=(ROOT / 'OFL.txt').read_text(encoding='utf-8'),
            source='https://github.com/japhba/anodyne',
        ),
        heros=dict(
            file=source.name, version='2.004', sha256=sha(source), copyright=notice,
            licence=source.with_name('GUST-FONT-LICENSE.txt').read_text(encoding='utf-8'),
            source='https://mirrors.ctan.org/fonts/tex-gyre.zip',
        ),
        items=items,
    )


def standalone(sheets, target, archive):
    """Offer the same overlays from a local file, without a web server."""
    root = ROOT / 'review'
    template = (root / 'heros.html').read_text(encoding='utf-8')
    js = '\n'.join((root / name).read_text(encoding='utf-8')
                   for name in ('bookmark.js', 'heros.js'))
    # The comparison drawings are SVG paths. The site font is only
    # for the surrounding labels, so the proof also works on a fresh machine.
    css = (root / 'heros.css').read_text(encoding='utf-8')
    ui = b64encode((ROOT / 'assets/anodyne-ui.woff2').read_bytes()).decode('ascii')
    css = css.replace('../assets/anodyne-ui.woff2', 'data:font/woff2;base64,' + ui)
    data = json.dumps(sheets, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    payload = data.replace('<', r'\u003c')
    site = 'https://japhba.github.io/anodyne/'
    regular = sheets['regular']
    notices = {
        'OFL.txt': regular['anodyne']['licence'],
        'GUST-FONT-LICENSE.txt': regular['heros']['licence'],
    }
    details = ''.join(
        f'<details><summary>{name}</summary><pre>{escape(notice)}</pre></details>'
        for name, notice in notices.items()
    )
    for before, after in (
        ('<link rel="stylesheet" href="heros.css">', f'<style>\n{css}\n</style>'),
        ('<script defer src="bookmark.js"></script>', ''),
        ('<script defer src="heros.js"></script>', ''),
        ('<a href="Anodyne-heros.zip" download>Save offline · ZIP</a>',
         '<span>Offline copy · Links open online</span>'),
        ('href="../', f'href="{site}'),
        ('href="studies.html', f'href="{site}review/studies.html'),
        ('href="index.html">Inspect glyph', f'href="{site}review/index.html">Inspect online'),
        ('</footer>', f'{details}\n</footer>'),
        ('</body>', f'<script type="application/json" id="sheets">{payload}</script>\n'
                    f'<script>\n{js}\n</script>\n</body>'),
    ):
        if before not in template:
            raise ValueError(f'Update the offline Heros template for {before}')
        template = template.replace(before, after)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(template, encoding='utf-8')
    archive.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive, 'w') as bundle:
        bundle.write(target, target.name)
        for name, notice in notices.items():
            bundle.writestr(name, notice)
    deterministic_zip(archive)
    print(f'Offline overlays in {target} and {archive}')


def render(fonts, out, offline=None, archive=None):
    out.mkdir(exist_ok=True, parents=True)
    order = None
    sheets = {}
    for width, weight, italic in CUTS:
        result = sheet(fonts / 'variable' / VF[italic], width, weight, italic)
        keys = [(r['code'], r['feature']) for r in result['items']]
        if order is None:
            order = keys
        if keys != order or len(set(keys)) != len(keys):
            raise ValueError(f"Inconsistent glyph map for {result['title']}")
        name = result['title'].lower().replace(' ', '-')
        sheets[name] = result
        target = out / (name + '.json')
        text = json.dumps(result, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
        target.write_text(text + '\n', encoding='utf-8')
        print(result['title'], len(keys), 'pairs', target, flush=True)
    if offline and archive:
        standalone(sheets, offline, archive)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--out', type=Path, default=ROOT / 'review/heros')
    parser.add_argument('--offline', type=Path, help='Write a self-contained HTML copy')
    parser.add_argument('--archive', type=Path, help='Bundle the offline copy with both licences')
    args = parser.parse_args()
    if bool(args.offline) != bool(args.archive):
        parser.error('Use --offline and --archive together')
    render(args.fonts, args.out, args.offline, args.archive)
