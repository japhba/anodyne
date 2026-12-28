#!/usr/bin/env python3
"""Build a self-contained copy of the interactive glyph review."""

import argparse
import base64
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from fontTools.ttLib import TTFont

from build import VERSION, VF
from catalog import BASE_VERSION

ROOT = Path(__file__).resolve().parents[1]
BLOCK = 512 * 1024


def drawings(folder, fonts, meta, style):
    """Check that the inventory, the static specimen and the variable font agree."""
    italic = style == 'Italic'
    face = 'Italic' if italic else 'Regular'
    current, old = meta, meta['previous']
    original = folder / BASE_VERSION
    static = fonts / 'static' / f'Anodyne-{face}.ttf'
    variable = fonts / 'variable' / VF[italic]
    snapshot = original / f'{static.name}.gz'
    reference = original / f'Anodyne-{style}.ttf.bin'
    if (
        current['file'] != variable.name
        or old['version'] != BASE_VERSION
        or old['reference'] != snapshot.name
        or old['variableReference'] != reference.name
    ):
        raise ValueError(f'Unexpected file names for {style}')
    for directory, data, default, vf in (
        (folder, current, static, variable),
        (original, old, snapshot, reference),
    ):
        tsv = directory / f'{style}.tsv'
        with tsv.open(encoding='utf-8') as stream:
            rows = csv.DictReader(stream, delimiter='\t', quoting=csv.QUOTE_NONE)
            names = []
            for i, row in enumerate(rows):
                if int(row['gid']) != i:
                    raise ValueError(f'Unexpected glyph ID in {tsv} at row {i + 2}')
                names.append(row['glyph'])
        for path in (vf, default):
            opener = gzip.open if path.suffix == '.gz' else open
            with opener(path, 'rb') as binary, TTFont(binary, lazy=True) as f:
                if f['name'].getDebugName(5) != 'Version ' + data.get('version', VERSION):
                    raise ValueError(f'Unexpected version in {path}')
                if len(names) != data['glyphs'] or f.getGlyphOrder() != names:
                    raise ValueError(f'Glyph order differs between {tsv} and {path}')
    yield f'{style}.tsv', folder / f'{style}.tsv', None
    yield f'../fonts/static/{static.name}', static, None
    yield f'../fonts/variable/{variable.name}', variable, current['sha256']
    yield f'{BASE_VERSION}/{style}.tsv', original / f'{style}.tsv', None
    yield f'{BASE_VERSION}/{snapshot.name}', snapshot, old['referenceSha256']
    yield f'{BASE_VERSION}/{reference.name}', reference, old['sha256']


def assets(root, fonts):
    folder = root / 'review'
    summary = json.loads((folder / 'summary.json').read_text(encoding='utf-8'))
    if summary['version'] != VERSION:
        raise ValueError('Run make catalog to update the inventory')
    for name in (
        'summary.json',
        'Notes.tsv',
        'README.md',
        '../OFL.txt',
        '../images/Anodyne-proof.pdf',
        '../images/Anodyne-lowercase.pdf',
    ):
        yield name, folder / name, None
    for name, digest in sorted(summary['sourceFiles'].items()):
        if not re.fullmatch(r'heros/[\w-]+\.(?:py|md)|relations-review\.tsv', name):
            raise ValueError(f'Unexpected source name {name}')
        path = root / 'sources' / name
        # The catalogue uses normalized newlines for source line references.
        if hashlib.sha256(path.read_text(encoding='utf-8').encode()).hexdigest() != digest:
            raise ValueError(f'{path} changed. Refresh the review before packaging it.')
        yield '../sources/' + name, path, None
    for style in ('Roman', 'Italic'):
        yield from drawings(folder, fonts, summary['styles'][style], style)


def pack(stream, items):
    """Keep blocks outside the JS heap until a glyph needs their bytes."""
    first = 0
    files = {}
    for name, path, expected in items:
        if name in files:
            raise ValueError(f'Duplicate file {name}')
        record = {'first': first, 'length': 0}
        digest = hashlib.sha256()
        with path.open('rb') as src:
            while data := src.read(BLOCK):
                digest.update(data)
                packed = base64.b64encode(gzip.compress(data, compresslevel=6, mtime=0))
                stream.write(f'<script type="application/octet-stream" id="block{first}">'.encode())
                stream.write(packed)
                stream.write(b'</script>\n')
                record['length'] += len(data)
                first += 1
        if expected and digest.hexdigest() != expected:
            raise ValueError(f'{path} changed. Refresh the review before packaging it.')
        record['sha256'] = digest.hexdigest()
        files[name] = record
    index = json.dumps({'block': BLOCK, 'files': files}, separators=(',', ':')).replace(
        '<', r'\u003c'
    )
    stream.write(f'<script type="application/json" id="fileIndex">{index}</script>\n'.encode())
    return files


def page(root, fonts):
    review = root / 'review'
    html = (review / 'index.html').read_text(encoding='utf-8')
    css = (review / 'review.css').read_text(encoding='utf-8')
    latin = base64.b64encode((fonts / 'webfonts/anodyne-roman-latin.woff2').read_bytes()).decode()
    style = (
        '<style>@font-face{font-family:Anodyne;font-weight:100 900;'
        f'src:url(data:font/woff2;base64,{latin}) format("woff2")}}\n{css}</style>'
    )
    for tag, replacement in (
        (
            '<link rel="stylesheet" href="../fonts/webfonts/anodyne.css">',
            '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
            'script-src \'unsafe-inline\'; style-src \'unsafe-inline\'; font-src data:">',
        ),
        ('<link rel="stylesheet" href="review.css">', style),
        ('<script defer src="outlines.js"></script>', ''),
        ('<script defer src="bookmark.js"></script>', ''),
        ('<script defer src="review.js"></script>', ''),
        (
            '<a class="wordmark" href="../index.html">Anodyne</a>',
            '<span class="wordmark">Anodyne</span>',
        ),
        ('<a href="../index.html">Try the font</a>', '<a href="../OFL.txt">Licence</a>'),
        ('<a href="studies.html">Master studies</a>', ''),
        ('<a href="heros.html">Heros overlays</a>', ''),
        ('<h1>Glyph review</h1>', '<h1>Offline glyph review</h1>'),
    ):
        if html.count(tag) != 1:
            raise ValueError(f'Update the offline template for {tag}')
        html = html.replace(tag, replacement)
    scripts = [
        root / 'sources/specimen/offline-review.js',
        review / 'outlines.js',
        review / 'bookmark.js',
        review / 'review.js',
    ]
    code = '\n'.join(p.read_text(encoding='utf-8') for p in scripts)
    if '</script' in code.lower() or html.count('</body>') != 1:
        raise ValueError('Invalid inline script or HTML')
    start, end = html.split('</body>')
    return start.encode(), f'<script>\n{code}\n</script>\n</body>{end}'.encode()


def render(fonts, destination):
    before, after = page(ROOT, fonts)
    destination.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        path = Path(tmp) / destination.name
        with path.open('wb') as stream:
            stream.write(before)
            files = pack(stream, assets(ROOT, fonts))
            stream.write(after)
        path.replace(destination)
    print(f'{destination} · {len(files)} local files · {destination.stat().st_size:,} bytes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--out', type=Path, default=ROOT / 'build/dist/Anodyne-review.html')
    args = parser.parse_args()
    render(args.fonts, args.out)
