"""Measure the live Latin and Greek controls against the desktop masters."""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import ascii_lowercase, ascii_uppercase, digits
from threading import Thread

import uharfbuzz as hb
from proof_sheet import sha
from verify_instances import open_font
from verify_pairs import GREEK, HANDS, accented_letters

from build import VF
from review import AXES, GRID

ROOT = Path(__file__).resolve().parents[1]
LATIN = ascii_uppercase + ascii_lowercase + digits
SIZE = 200
# Browser boxes are quantized to fractional pixels. A line of 335 Greek
# clusters can exceed 60,000 pixels, with additional floating-point rounding.
LETTER_TOLERANCE = 1 / 32
LINE_TOLERANCE = 0.25


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass


def inputs(site, fonts):
    """Tie measurements to the actual demo, font sources and sample lists."""
    paths = [
        'index.html',
        'assets/math-variants.json',
        'assets/anodyne-ui.woff2',
        'review/Roman.tsv',
        'review/Italic.tsv',
    ]
    paths.extend(str(p.relative_to(site)) for p in sorted((site / 'assets/vendor').glob('*.js')))
    return {name: sha(site / name) for name in paths} | {
        'fonts/' + str(p.relative_to(fonts)): sha(p)
        for p in sorted(fonts.glob('*/*'))
        if p.suffix in ('.css', '.ttf', '.woff2')
    }


def samples(site, face):
    with (site / 'review' / f'{face}.tsv').open(encoding='utf-8') as file:
        stacks = accented_letters(csv.DictReader(file, delimiter='\t', quoting=csv.QUOTE_NONE))
    greek = [*GREEK, *stacks]
    maps = json.loads((site / 'assets/math-variants.json').read_text())['styles']
    for number, hand in enumerate(HANDS, 8):
        source = maps['script' if hand == 'chancery' else hand]
        yield (
            hand,
            'en',
            [source.get(c, c) for c in LATIN],
            {'ss01': 1} if hand == 'chancery' else {},
        )
        yield hand, 'el', greek, {f'ss{number:02d}': 1}


def measure(font, text, lang, features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = lang
    hb.shape(font, buf, features)
    if not all(g.codepoint for g in buf.glyph_infos):
        raise ValueError(f'Missing glyph in reference for {text!r}')
    return sum(pos.x_advance for pos in buf.glyph_positions) * SIZE / font.face.upem


def verify(font, groups, rows):
    counts = {'letters': 0, 'lines': 0, 'max_letter_error': 0, 'max_line_error': 0}
    settings = ((point, level) for point in GRID for level in range(3))
    for (point, level), row in zip(settings, rows, strict=True):
        font.set_variations(dict(zip(AXES, point, strict=True)))
        for (hand, lang, letters, tags), widths in zip(groups, row, strict=True):
            features = dict(tags, ssty=level)
            for i, (text, width) in enumerate(zip([''.join(letters), *letters], widths, strict=True)):
                expected = measure(font, text, lang, features)
                err = abs(width - expected)
                if err > (LETTER_TOLERANCE if i else LINE_TOLERANCE):
                    label = repr(text) if i else f'{lang} line'
                    raise ValueError(
                        f'{hand} {label} at {point} ssty {level} measured {width} px, expected {expected}'
                    )
                unit = 'letter' if i else 'line'
                counts[unit + 's'] += 1
                counts[f'max_{unit}_error'] = max(counts[f'max_{unit}_error'], err)
    return counts


def audit(site, engine):
    fonts = site / 'fonts'
    report = {
        'browser': engine,
        'size_px': SIZE,
        'inputs': inputs(site, fonts),
        'faces': {},
    }
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=site)) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            for italic, filename in VF.items():
                face = 'Italic' if italic else 'Roman'
                groups = list(samples(site, face))
                request = {
                    'engine': engine,
                    'url': f'http://127.0.0.1:{server.server_port}/',
                    'face': face,
                    'size': SIZE,
                    'latin': LATIN,
                    'greek': ''.join(groups[1][2]),
                    'groups': [g[2] for g in groups],
                    'masters': [','.join(map(str, point)) for point in GRID],
                }
                result = subprocess.run(
                    ['node', ROOT / 'tests/alphabet-masters.cjs'],
                    input=json.dumps(request),
                    check=True,
                    stdout=subprocess.PIPE,
                    text=True,
                )
                measurements = json.loads(result.stdout)
                report['version'] = measurements['version']
                font = open_font(fonts / 'variable' / filename)
                stats = verify(font, groups, measurements['widths'])
                report['faces'][face] = stats
                print(engine, face, stats, flush=True)
        finally:
            server.shutdown()
    if inputs(site, fonts) != report['inputs']:
        raise ValueError('The demo files changed during measurement')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', choices=('chromium', 'firefox', 'webkit'), default='chromium')
    parser.add_argument('--site', type=Path, default=ROOT)
    parser.add_argument('--out', type=Path, default=ROOT / 'build/review')
    args = parser.parse_args()
    report = audit(args.site.resolve(), args.browser)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f'controls-{args.browser}.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
