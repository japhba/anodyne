#!/usr/bin/env python3
"""Build the interactive master studies for the website and offline distribution."""

import argparse
from base64 import b64encode
from hashlib import file_digest
from html import escape
import json
from math import ceil, floor
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import uharfbuzz as hb

from build import VERSION, VF
from heros.postscript import production_name
from review import AXES, DEFAULT, GRID, THRESHOLD, measure

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / 'sources/specimen'
HISTORY = ROOT / 'review/0.700'
STEPS = 30
CAP_HEIGHT = 729
STOPS = {
    'Thin': (100, 100, 0, 14),
    'Thin, light grade': (100, 100, -100, 14),
    'Black': (900, 100, 0, 14),
    'Black caption': (900, 62.5, 150, 6),
    'Light grade': (400, 100, -100, 14),
    'Dark grade': (400, 100, 150, 14),
    'Extra Condensed': (400, 62.5, 0, 14),
}


class Example(NamedTuple):
    char: str
    drawing: str
    stop: str
    caption: str


# Each printed sheet pairs a Roman and an Italic. Use original drawing names
# so the production mapping can resolve renamed Greek forms in the new fonts.
SHEETS = (
    ('text', 'Text',
        Example('b', 'b', 'Thin',
            'Watch the stem where it meets the bowl. In Thin the earlier upright narrows '
            'towards both ends. The new stem keeps parallel sides above and below the '
            'join.'),
        Example('W', 'W', 'Black caption',
            'Follow the two white notches down from the top. They reach deeper in the new '
            'W, keeping the three heavy strokes distinct even at caption size.'),
    ),
    ('lowercase', 'Lowercase',
        Example('a', 'a', 'Black',
            'Look at the low notch where the bowl meets the stem. Watch the weight '
            'of the join as the counter gets smaller and the foot flattens.'),
        Example('a', 'a', 'Extra Condensed',
            'Follow the top curve into the long stroke on the right. As the letter '
            'gets narrower, compare the turns above and below the counter.'),
    ),
    ('lowercase', 'Lowercase',
        Example('e', 'e', 'Black',
            'Follow the left side past the crossbar and down to the baseline. Compare '
            'the weight of that bend with the curve above the bar.'),
        Example('e', 'e', 'Extra Condensed',
            'Look at the two ends of the crossbar. One meets the steep side of the '
            'bowl. The other sits over a gap that stays open as the letter narrows.'),
    ),
    ('lowercase', 'Lowercase',
        Example('n', 'n', 'Black',
            'Start at the notch beside the left stem. Trace the arch from that join '
            'over the shoulder and compare its weight with the straight strokes.'),
        Example('n', 'n', 'Extra Condensed',
            'Watch the shoulder turn into the right stem. Follow both edges of the '
            'curve as the two stems move closer together.'),
    ),
    ('script', 'Script',
        Example('B', 'uni212C', 'Thin',
            'In the earlier B the fine entry stroke breaks apart near Thin. The new bowls '
            'meet at the waist and enclose two clear spaces throughout the change in '
            'weight.'),
        Example('k', 'u1D4C0', 'Light grade',
            'The old arm and leg sit apart from the stem. Lowering the grade splits them '
            'further. In the new k both strokes grow from the stem beneath a tall loop.'),
    ),
    ('bold-script', 'Bold script',
        Example('q', 'u1D4FA', 'Dark grade',
            'Look below the baseline. The earlier tail folds across a diagonal and traps '
            'a small space as the grade rises. The new tail has a full loop even at the '
            'default.'),
        Example('B', 'u1D4D1', 'Black',
            'In Black, the earlier swash folds back across the stem and the bowls almost '
            'fill. The new entry stroke stays low, leaving room for two broad counters.'),
    ),
    ('fraktur', 'Fraktur',
        Example('C', 'uni212D', 'Thin',
            'The earlier upper terminal breaks into separate pieces near Thin. Follow the '
            'short inner stroke of the new C from its shoulder down into the open bowl.'),
        Example('k', 'u1D528', 'Black',
            'The old foot closes against the leg at Black. The redrawn leg turns out '
            'sooner, keeping a white notch open below the arm.'),
    ),
    ('bold-fraktur', 'Bold Fraktur',
        Example('κ', 'uni03BA.anodyne.grk.bold-fraktur', 'Extra Condensed',
            'The fine line leading up to the old diamond meets a much heavier stroke at '
            'the knee. The new arm leaves the upright in a single stroke and ends with a '
            'broad cut.'),
        Example('O', 'u1D57A', 'Thin',
            'Look at the gap on the left of the earlier O. More breaks appear as the '
            'sides lose weight. The new outline closes around a single space with a short '
            'stroke inside.'),
    ),
    ('double-struck', 'Double-struck',
        Example('7', 'u1D7DF', 'Thin, light grade',
            'Look just below the top right corner. A small spur breaks away as the '
            'earlier 7 gets lighter. The new bar turns cleanly into the two lines of the '
            'diagonal.'),
        Example('ϴ', 'uni03F4.anodyne.grk.double-struck', 'Black',
            'The earlier crossbar pushes through the curve on both sides. The new bar '
            'stops on the inner contour and leaves a clear channel around the left side.'),
    ),
    ('monospace', 'Monospace',
        Example('Ω', 'uni03A9.anodyne.grk.monospace', 'Black',
            'Move towards Black and watch the old opening at the baseline disappear. '
            'Shorter feet leave air between the new uprights within the same fixed cell.'),
        Example('g', 'u1D690', 'Black',
            'At Black a small pocket closes above the old tail. The new curve starts '
            'lower and sweeps left, leaving a gap below the bowl.'),
    ),
    ('chancery', 'Chancery',
        Example('ξ', 'uni03BE.anodyne.grk.chancery', 'Black',
            'In the earlier xi the lower curve sits apart until the strokes grow heavy. '
            'The new spine runs from the top flick to the tail in one continuous line.'),
        Example('ν', 'uni03BD.anodyne.grk.chancery', 'Thin',
            'At Thin the left stroke of the earlier nu breaks up and the exit curls into '
            'a loop. The new nu has a low point and an open, rising finish.'),
    ),
)


def open_font(path, version):
    font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
    if font.face.upem != 1000 or font.face.get_name(5) != f'Version {version}':
        raise ValueError(f'Expected Anodyne {version} at 1000 UPM in {path}')
    return font


def embed(path):
    """Subset just the two faces used by the interface. All specimens are SVG."""
    subset = hb.SubsetInput()
    subset.name_id_set.update([9, 13, 14])
    subset.unicode_set.update(list(range(32, 127)) + list(map(ord, '©↗→↑–—’·−Ωϴνκξ')))
    face = open_font(path, VERSION).face
    return b64encode(hb.subset(face, subset).blob.data).decode('ascii')


def locations(stop):
    """Snap interpolations to the same increments as the viewer's four sliders."""
    target = STOPS[stop]
    if target not in GRID:
        raise ValueError(f'{stop} is not a master')
    for step in range(STEPS + 1):
        values = []
        for start, end, scale in zip(DEFAULT, target, (1, 4, 1, 1), strict=True):
            value = round((start * (STEPS - step) + end * step) * scale / STEPS)
            values.append(value / scale if scale != 1 else value)
        yield values


def number(value):
    return str(int(value)) if value == int(value) else f'{value:.6f}'.rstrip('0').rstrip('.')


def sample(example, style, fonts, closeup):
    name = production_name(example.drawing)
    ids = []
    for font, key in zip(fonts, (example.drawing, name), strict=True):
        gid = font.get_glyph_from_name(key)
        if gid is None or font.glyph_to_string(gid) != key:
            raise ValueError(f'Missing {style} drawing {key}')
        ids.append(gid)

    # Share a fixed view box across both versions and all slider positions.
    # Centre on the advance, preserving each drawing's original sidebearings.
    # The lowercase close-ups need less space for descenders and overhangs.
    radius, top, bottom = (360, -770, 115) if closeup else (515, -853, 280)
    frames = []
    for point in locations(example.stop):
        pair = []
        for font, gid in zip(fonts, ids, strict=True):
            font.set_variations(dict(zip(AXES, point, strict=True)))
            row = measure(font, gid)
            advance, xmin, ymin, xmax, ymax, ink, parts, counters = row[:8]
            if row[-1] or ink <= 0:
                raise ValueError(f'Cannot measure {style} {name} at {point}')
            half = advance / 2
            radius = max(radius, half + 27, half - xmin + 55, xmax - half + 55)
            top = min(top, -ymax - 55)
            bottom = max(bottom, -ymin + 55)
            pen = SVGPathPen(None, ntos=number)
            font.draw_glyph_with_pen(gid, TransformPen(pen, (1, 0, 0, -1, -half, 0)))
            pair.append([advance, parts, counters, pen.getCommands()])
        frames.append([point, *pair])
        if pair[1][1:3] != frames[0][2][1:3]:
            raise ValueError(f'Check the joins and counters of {style} {name} at {point}')
    r = ceil(radius)
    return dict(
        style=style, char=example.char, name=name, prev=example.drawing,
        stop=example.stop, caption=example.caption, frames=frames,
        box=[-r, floor(top), 2 * r, ceil(bottom) - floor(top)],
    )


def measure_style(folder, italic, sheets):
    style = 'Italic' if italic else 'Roman'
    paths = (HISTORY / f'Anodyne-{style}.ttf.bin', folder / 'variable' / VF[italic])
    hashes = []
    for path in paths:
        with path.open('rb') as stream:
            hashes.append(file_digest(stream, 'sha256').hexdigest())
    if hashes[0] != json.loads((HISTORY / f'{style}.json').read_text())['sha256']:
        raise ValueError(f'The original {style} comparison font has changed')
    fonts = (open_font(paths[0], HISTORY.name), open_font(paths[1], VERSION))
    for key, font in zip(('previous', 'current'), fonts, strict=True):
        if font.get_metric_position(hb.OTMetricsTag.CAP_HEIGHT) != CAP_HEIGHT:
            raise ValueError(f'Update the cap height guide for the {key} {style} font')
    for sheet, (hand, _, roman, slanted) in zip(sheets, SHEETS, strict=True):
        entry = slanted if italic else roman
        sheet['samples'].append(sample(entry, style, fonts, hand == 'lowercase'))
    return hashes


def write_page(destination, page):
    destination.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        path = Path(tmp) / destination.name
        path.write_text(page, encoding='utf-8')
        path.replace(destination)
    print(f'{destination} · {destination.stat().st_size:,} bytes')


def render(folder, web, offline):
    sheets = [dict(hand=key, title=title, samples=[]) for key, title, *_ in SHEETS]
    source = {
        style: measure_style(folder, style == 'Italic', sheets)
        for style in ('Roman', 'Italic')
    }
    data = dict(
        steps=STEPS, versions=[HISTORY.name, VERSION], tags=AXES,
        capHeight=CAP_HEIGHT, source=source, studies=sheets,
    )
    # Keep one frame per line in the generated file for useful source diffs.
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    payload = payload.replace('<', r'\u003c').replace(']],[[', ']],\n[[')
    page = (TEMPLATES / 'studies.html').read_text(encoding='utf-8')
    links = dict.fromkeys((key, title) for key, title, *_ in SHEETS)
    content = {
        'MENU': '\n    '.join(
            f'<a id="{escape(key)}" href="#{escape(key)}">{escape(title)}</a>'
            for key, title in links
        ),
        'CSS': (TEMPLATES / 'studies.css').read_text(encoding='utf-8'),
        'SCRIPT': (TEMPLATES / 'studies.js').read_text(encoding='utf-8'),
        'REGULAR': embed(folder / 'static/Anodyne-Regular.ttf'),
        'BOLD': embed(folder / 'static/Anodyne-Bold.ttf'),
        'LICENCE': escape((ROOT / 'OFL.txt').read_text(encoding='utf-8')),
        'VERSIONS': f'{HISTORY.name} → {VERSION}',
        'THRESHOLD': str(THRESHOLD),
        'DATA': payload,
    }
    for key, value in content.items():
        page = page.replace(f'@@{key}@@', value)
    write_page(web, page.replace('@@VIEWER@@', 'index.html')
               .replace('@@BRAND@@', '<a href="../">Anodyne</a>')
               .replace('@@FOOT@@', '<a href="../?sample=lowercase#try">Type with a, e and n</a> · '
                        '<a href="heros.html">Heros overlays</a> · '
                        '<a href="../images/Anodyne-lowercase.pdf">Lowercase PDF</a> · '
                        '<a href="../OFL.txt">SIL Open Font License</a>'))
    write_page(offline, page.replace('@@VIEWER@@', 'Anodyne-review.html')
               .replace('@@BRAND@@', 'Anodyne')
               .replace('@@FOOT@@', 'Keep <b>Anodyne-review.html</b> beside this file '
                        'to follow the glyph links offline.'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--web', type=Path, default=ROOT / 'review/studies.html')
    parser.add_argument('--offline', type=Path, default=ROOT / 'build/dist/Anodyne-studies.html')
    args = parser.parse_args()
    render(args.fonts, args.web, args.offline)
