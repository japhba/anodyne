"""Build a single offline proof with live text and independent master settings."""

from __future__ import annotations

import argparse
import base64
import gc
import gzip
from html import escape
import json
from pathlib import Path
import string
from tempfile import TemporaryDirectory
import unicodedata as ud

from fontTools import subset
from fontTools.ttLib import TTFont

from build import VERSION, VF
from greekstyles import CHARACTERS
from metadata import finalize_metrics
from proof_sheet import sha
from review import AXES, GRID
from verify_instances import open_font, outline, sequence
from verify_pairs import HANDS

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / 'sources/specimen/alphabets.html'
VARIANTS = ROOT / 'assets/math-variants.json'
HISTORY = ROOT / 'review/0.700'
LATIN = string.ascii_letters + string.digits
# All canonical spellings with an A–Z or a–z base through the Angstrom sign.
# The same combining marks also work independently on the seven alphabets.
ACCENTED = ''.join(
    chr(code)
    for code in range(0xC0, 0x212C)
    if len(parts := ud.normalize('NFD', chr(code))) > 1
    and parts[0] in string.ascii_letters
    and all(ud.category(mark).startswith('M') for mark in parts[1:])
)
LIGATURES = 'Ĳĳﬀﬁﬂﬃﬄ'
EXTRA = ACCENTED + LIGATURES + 'ıȷÆæØøßẞŒœĐđÞþÐðŁłŊŋ'
TITLES = (
    'Script',
    'Bold script',
    'Fraktur',
    'Bold Fraktur',
    'Double-struck',
    'Monospace',
    'Chancery',
)
TAGS = ('ccmp', 'locl', 'mark', 'mkmk', 'rlig', 'kern', 'ssty')
MARKS = '\u0300\u0301\u0304\u0306\u0308\u0313\u0314\u0342\u0345'
SIGNS = ' ∫∑+−=∕∥→×∙∈∉…··'


def configuration():
    data = json.loads(VARIANTS.read_text(encoding='utf-8'))
    styles = {key: data['styles'][key] for key in HANDS if key != 'chancery'}
    hands = [
        (key, title, f'ss{i:02d}')
        for i, (key, title) in enumerate(zip(HANDS, TITLES, strict=True), 8)
    ]
    chars = set(CHARACTERS + MARKS + LATIN + EXTRA + string.punctuation + SIGNS)
    chars.update(ud.normalize('NFD', ACCENTED))
    return dict(
        hands=hands,
        styles=styles,
        bases={ch: base for ch, base in data['bases'].items() if base in LATIN},
        available=''.join(sorted(chars)),
    )


def selection(data):
    points = set(map(ord, data['available']))
    tags = set(TAGS)
    for _, text, features in cases(data):
        points.update(map(ord, text))
        tags.update(features)
    return points, sorted(tags)


def cases(data):
    past = ''.join(ud.normalize('NFKD' if ch in LIGATURES else 'NFD', ch) for ch in EXTRA)
    for key, _, tag in data['hands']:
        chancery = key == 'chancery'
        table = data['styles']['script' if chancery else key]
        letters = ''.join(table.get(c, c) for c in LATIN)
        accented = ''.join(table.get(c, c) for c in past)
        for level in range(3):
            features = {tag: 1, 'ssty': level}
            yield 'en', LATIN, features
            yield 'en', EXTRA, features
            yield 'el', CHARACTERS, features
            # The 0.700 panel uses encoded Latin, including the original
            # Chancery override on Script. Keep both paths in the subset.
            historic = dict(features, ss01=1) if chancery else features
            yield 'en', letters, historic
            yield 'en', accented, historic


def sources(fonts):
    for italic, filename in VF.items():
        face = 'Italic' if italic else 'Roman'
        yield 'New' + face, Path(fonts) / 'variable' / filename
        path = HISTORY / f'Anodyne-{face}.ttf.bin'
        if sha(path) != json.loads((HISTORY / f'{face}.json').read_text())['sha256']:
            raise ValueError(f'The original {face} comparison font has changed')
        yield 'Old' + face, path


def inputs(root, fonts):
    """The interactive proof embeds both comparison faces and its control code."""
    files = (
        'OFL.txt',
        'assets/math-variants.json',
        'sources/specimen/alphabets.html',
        'sources/compare_alphabets.py',
        'review/0.700/Anodyne-Roman.ttf.bin',
        'review/0.700/Anodyne-Italic.ttf.bin',
    )
    return {name: sha(root / name) for name in files} | {
        'fonts/variable/' + name: sha(fonts / 'variable' / name) for name in VF.values()
    }


def prepare(source, path, data):
    """Record the source glyph ID corresponding to each glyph in the subset."""
    with TTFont(source, recalcTimestamp=False) as font:
        original = dict(font.getReverseGlyphMap())
        points, tags = selection(data)
        if missing := points.difference(font.getBestCmap()):
            raise ValueError(f'{source}: missing characters {sorted(missing)}')
        del font['MATH']
        options = subset.Options()
        options.layout_features = tags
        options.name_IDs = ['*']
        options.hinting = False
        options.notdef_outline = True
        selected = subset.Subsetter(options)
        selected.populate(unicodes=points)
        selected.subset(font)
        mapping = [original[name] for name in font.getGlyphOrder()]
        finalize_metrics(font, reset_clip=True)
        font.flavor = None
        font.save(path)
        return mapping


def validate(source, path, mapping, data):
    """Check all retained shapes and the actual Latin and Greek feature combinations."""
    desktop = open_font(source)
    web = open_font(path)
    if web.face.glyph_count != len(mapping):
        raise ValueError(f'{source}: incomplete subset')
    count = 0
    for point in GRID:
        for font in (desktop, web):
            font.set_variations(dict(zip(AXES, point, strict=True)))
        for i, gid in enumerate(mapping):
            if web.get_glyph_h_advance(i) != desktop.get_glyph_h_advance(gid) or outline(
                web, i
            ) != outline(desktop, gid):
                raise ValueError(f'{source}: glyph {gid} differs at {point}')
        for language, text, features in cases(data):
            full = sequence(desktop, language, text, features)
            part = sequence(web, language, text, features)
            if [(mapping[i], *values) for i, *values in part] != full:
                raise ValueError(
                    f'{source}: different {language} shaping with {features} at {point}'
                )
            count += 1
    return dict(
        sha256=sha(source),
        bytes=path.stat().st_size,
        outlines=len(mapping) * len(GRID),
        lines=count,
    )


def compose(template, data, files, licence):
    """Use inert data blocks so no font installation, network access or server is needed."""
    blocks = []
    for family, content in files.items():
        # Decode each TTF once. On WebKit, changing settings on an embedded
        # WOFF2 could cause a new decompressed copy for every master.
        packed = gzip.compress(content, compresslevel=9, mtime=0)
        encoded = base64.b64encode(packed).decode('ascii')
        blocks.append(
            f'<script type="application/octet-stream" data-face="{family}">{encoded}</script>'
        )
    payload = json.dumps(data, ensure_ascii=True).replace('<', r'\u003c')
    return (
        template.replace('@@VERSION@@', VERSION)
        .replace('@@LICENSE@@', escape(licence))
        .replace('@@JSON@@', payload)
        .replace('@@FONTS@@', '\n'.join(blocks))
    )


def render(fonts, destination):
    destination.parent.mkdir(exist_ok=True, parents=True)
    initial = inputs(ROOT, fonts)
    data = configuration()
    reports, files = {}, {}
    with TemporaryDirectory(dir=destination.parent) as temp:
        for family, source in sources(fonts):
            path = Path(temp) / f'{family}.ttf'
            version = VERSION if family.startswith('New') else '0.700'
            with TTFont(source, lazy=True) as f:
                if f['name'].getDebugName(5) != f'Version {version}':
                    raise ValueError(f'{family} needs Anodyne {version}')
            mapping = prepare(source, path, data)
            gc.collect()
            reports[family] = validate(source, path, mapping, data)
            files[family] = path.read_bytes()
            print(
                f'{family} · {len(mapping):,} glyphs · {reports[family]["lines"]:,} lines',
                flush=True,
            )
        output = Path(temp) / destination.name
        output.write_text(
            compose(
                TEMPLATE.read_text(encoding='utf-8'),
                data,
                files,
                (ROOT / 'OFL.txt').read_text(encoding='utf-8'),
            ),
            encoding='utf-8',
        )
        if inputs(ROOT, fonts) != initial:
            raise RuntimeError('A font or proof input changed during export')
        output.replace(destination)
    report = dict(sha256=sha(destination), faces=reports, settings=GRID, inputs=initial)
    destination.with_suffix('.json').write_text(json.dumps(report, indent=2) + '\n')
    print(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--out', type=Path, default=ROOT / 'build/dist/Anodyne-alphabets.html')
    args = parser.parse_args()
    render(args.fonts, args.out)
