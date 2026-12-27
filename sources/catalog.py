#!/usr/bin/env python3
"""Tie one review row per exported glyph to its source, notes and measurements.

A single observation can belong to a whole family of optical drawings. Use
the glyph name as the stable key. GIDs are specific to one face and release.
The binary and the re-created drawing plan must agree before we write the index.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
import csv
import json
import gzip
import hashlib
from pathlib import Path
import re
import shutil
import sys

from fontTools.ttLib import TTFont
import numpy as np
import unicodedata2 as ud

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources/heros'))

import assessments
import build
import devanagari
import drawings
import finishing
import greekstyles
from editing import style_name
from postscript import drawing_names, production_name
import review
import source_links

BASE_VERSION = '0.700'
BASE_REF = '12a0a72721bb052c6afa344551d18c0a28a408d9'


def read(path):
    with path.open(encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file, delimiter='\t', quoting=csv.QUOTE_NONE))


def write(path, rows):
    """Keep the text usable in the browser, git diff and a spreadsheet."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as file:
        fields = list(rows[0])
        writer = csv.DictWriter(
            file,
            fieldnames=fields,
            delimiter='\t',
            lineterminator='\n',
            quoting=csv.QUOTE_NONE,
            quotechar=None,
        )
        writer.writeheader()
        for row in rows:
            if any('\r' in str(value) for value in row.values()):
                raise ValueError(f'Cannot write {row}')
            writer.writerow(row)


def save_json(path, meta):
    path.write_text(
        json.dumps(meta, sort_keys=True, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
    )


def flags(rows):
    return dict(Counter(flag for r in rows for flag in r['observations'].split(', ') if flag))


def access(font):
    """Record possible GSUB outputs and the sizes and parts supplied to MATH."""
    by_name = defaultdict(set)
    tags = {r.FeatureTag for r in font['GSUB'].table.FeatureList.FeatureRecord}
    all_names = set(font.getGlyphOrder())
    for tag in sorted(tags):
        outputs = set()
        drawings.include_features(font, all_names, (tag,), outputs)
        if tag in greekstyles.FEATURES:
            # Accented letters split before the final substitution. The
            # intermediate text base is useful for editing but cannot be
            # selected by this feature. A search for A + ss10 must find 𝔄.
            letters = greekstyles.single_mapping(font, tag)
            outputs.difference_update(letters.keys() - set(letters.values()))
        for name in outputs:
            by_name[name].add(tag)
    math = font['MATH'].table.MathVariants
    for direction in ('Vert', 'Horiz'):
        for family in getattr(math, direction + 'GlyphConstruction'):
            for var in family.MathGlyphVariantRecord:
                by_name[var.VariantGlyph].add('MATH')
            if family.GlyphAssembly:
                for part in family.GlyphAssembly.PartRecords:
                    by_name[part.glyph].add('MATH')
    for table in font['cmap'].tables:
        if table.format == 14:
            for selector, entries in table.uvsDict.items():
                for _, name in entries:
                    if name:
                        by_name[name].add(f'U+{selector:04X}')
    # An alphabet or alternate can be selected before the math script
    # size. Record both stages so a query for ss12 includes the indices.
    for name in list(by_name):
        if 'ssty' in by_name[name]:
            base = re.sub(r'\.ssty[12]$', '', name)
            by_name[name].update(by_name.get(base, ()))
    return by_name


def profiles(plan, order):
    """Expand references for the catalogue without retaining the bootstrap font."""
    enc = defaultdict(str)
    for code, name in sorted(plan.font.getBestCmap().items()):
        enc[name] += chr(code)
    specs = {}
    for name in order:
        comp = plan.composites.get(name)
        base = comp.base if comp else name
        spec = plan.plan.get(base)
        if spec is not None:
            data = asdict(spec)
        else:
            group = 'devanagari' if devanagari.belongs(name) else 'spaces'
            level = int(name[-1]) if name.endswith(('.ssty1', '.ssty2')) else 0
            data = dict(style=group, char=enc.get(name, ''), variant='', level=level, position='')
        specs[name] = (data, asdict(comp) if comp else None)
    return enc, specs


def book(comp):
    return (
        ' '.join(
            [production_name(comp['base'])]
            + [f'{production_name(name)}/{anchor}' for name, anchor in comp['marks']]
        )
        if comp
        else ''
    )


def placements(font):
    """Use the binary's actual default offsets, including native Devanagari."""
    glyf = font['glyf']
    return {
        name: [(c.glyphName, c.x, c.y) for c in glyf[name].components]
        for name in font.getGlyphOrder()
        if glyf[name].isComposite()
    }


def focus(name, spec, comp, encoded):
    """Text to use when searching a non-encoded alternate or decomposition."""
    char = spec['char']
    if comp:
        # The text cmap uses names such as iotadieresistonos. The hands
        # use uni0390, which is absent from that cmap. Retain the accents
        # in searches for the related drawings of each Greek character.
        if match := re.match(r'^uni([0-9A-F]{4})[.]anodyne[.]grk[.]', name):
            return chr(int(match[1], 16))
        if match := re.match(r'^uni((?:[0-9A-F]{4}){4})(?:[.]|$)', name):
            return ud.normalize(
                'NFC', ''.join(chr(int(v, 16)) for v in re.findall('....', match[1]))
            )
        return encoded.get(name.split('.')[0], comp['root'])
    if '.salt' in name and (base := encoded.get(name.split('.')[0])):
        return base[0]
    if spec['style'] in assessments.NAMED:
        char = assessments.base_character(name, encoded)
    if char == '∑' and spec['style'] == 'double-struck':
        return '⅀'
    if spec['style'] == 'special' and char.startswith('Eng.alt'):
        return 'Ŋ'
    if spec['style'] == 'special' and char == 'fhook.ss03':
        return 'ƒ'
    if spec['style'] == 'fraction':
        return encoded[name]
    if spec['style'] in ('spaces', 'control'):
        return ''
    if len(char) > 1 and char.isascii():
        if re.fullmatch(r'uni(?:[0-9A-F]{4})+', char):
            return ''.join(chr(int(v, 16)) for v in re.findall('....', char[3:]))
        return encoded.get(name, '')
    return char


def smallest_positive(areas):
    positive = areas[areas > 0]
    return round(float(positive.min())) if len(positive) else ''


def extrema(data, i):
    """First matching sample for each extreme, before rounding to display units."""

    def first_positive_minimum(values):
        positive = np.flatnonzero(values > 0)
        return int(positive[values[positive].argmin()]) if len(positive) else ''

    ink = data['ink'][i]
    return dict(
        minIslandAt=first_positive_minimum(data['min_blob'][i]),
        minCounterAt=first_positive_minimum(data['min_hole'][i]),
        minInkAt=int(ink.argmin()) if np.ptp(ink) else '',
        maxInkAt=int(ink.argmax()) if np.ptp(ink) else '',
        minLSBAt=int(data['xmin'][i].argmin()),
        minRSBAt=int((data['advance'][i] - data['xmax'][i]).argmin()),
    )


def index_row(
    name, specs, encoded, access_by_name, notes, numbers, measurements, i, offsets, sites
):
    spec, comp = specs[name]
    used = assessments.find(notes, encoded, name, spec, comp)
    if not used:
        raise ValueError(f'No drawing assessment for {name} in {spec["style"]}')
    children = [n for n, x, y in offsets]
    if comp and children != [comp['base']] + [m for m, _ in comp['marks']]:
        raise ValueError(f'The component order differs from the drawing plan in {name}')
    # Link even if the letter has an observation of its own or its
    # native components are outside the Latin/Greek positioning system.
    for child in children:
        for note in assessments.find(notes, encoded, child, *specs[child]):
            if note not in used:
                used.append(note)
    variant = [spec.get('variant', '')]
    if spec.get('mirror'):
        variant.append('mirrored')
    if spec.get('display'):
        variant.append('display')
    widths = measurements['advance'][i]
    return dict(
        hand=spec['style'],
        character=focus(name, spec, comp, encoded),
        variant=' '.join(filter(None, variant)),
        level=spec['level'],
        position=spec['position'],
        source=sites.split(':', 1)[0],
        sites=sites,
        sourceGlyph=name if name != production_name(name) else '',
        features=' '.join(sorted(access_by_name[production_name(name)])),
        parts=book(comp) if comp else ' '.join(map(production_name, children)),
        offsets=' '.join(f'{x},{y}' for n, x, y in offsets),
        minAdvance=int(widths.min()),
        maxAdvance=int(widths.max()),
        minIsland=smallest_positive(measurements['min_blob'][i]),
        minCounter=smallest_positive(measurements['min_hole'][i]),
        notes=' '.join(str(numbers[n]) for n in used),
        **extrema(measurements, i),
    )


def stats(path, rows, glyphs):
    return dict(
        sha256=drawings.checksum(path),
        file=path.name,
        glyphs=len(rows),
        codepoints=len(glyphs),
        observations=flags(rows),
        kinds=dict(Counter(r['type'] for r in rows)),
    )


def scan_data(folder, style, path):
    with np.load(folder / f'{style}.npz') as cache:
        if (
            str(cache['sha256']) != drawings.checksum(path)
            or not np.array_equal(cache['samples'], review.SAMPLES)
            or list(cache['fields']) != list(review.FIELDS)
        ):
            raise ValueError(f'Run review.py again for {path}')
        return review.describe(cache['data'])


def finding_locations(data, i, observations):
    """Match each 0.700 observation to a reproducible example and a count."""
    if not observations:
        return {'firstAt': '', 'occurrences': ''}
    islands, holes, cw = (data[key][i] for key in ('islands', 'counters', 'cw'))
    tests = {
        'islands separate': islands > islands[0],
        'islands merge': islands < islands[0],
        'counter closes': holes < holes[0],
        'extra counter': holes > holes[0],
        'winding changes': cw != cw[0],
        'outline arithmetic': data['error'][i] != 0,
        'constant ink area': np.ones(len(cw), dtype=bool),
    }
    starts, counts = [], []
    for reason in observations.split(', '):
        matches = np.flatnonzero(tests[reason])
        if not len(matches):
            raise ValueError(f'No location for {reason} at GID {i}')
        starts.append(str(matches[0]))
        counts.append(str(len(matches)))
    return {'firstAt': ' '.join(starts), 'occurrences': ' '.join(counts)}


def baseline(folder, fonts, out, style, italic):
    data = out / BASE_VERSION
    if not folder:
        meta = json.loads((data / f'{style}.json').read_text())
        if (
            meta['samples'] != len(review.SAMPLES)
            or meta['referenceSha256'] != drawings.checksum(data / meta['reference'])
            or meta['sha256'] != drawings.checksum(data / meta['variableReference'])
        ):
            raise ValueError(f'Check the {style} baseline and sample locations')
        return read(data / f'{style}.tsv'), meta
    path = fonts / 'variable' / build.VF[italic]
    rows = read(folder / f'{style}.tsv')
    with TTFont(path, lazy=True) as f:
        version = f['name'].getDebugName(5)
        if BASE_VERSION not in version:
            raise ValueError(f'Expected {BASE_VERSION}, found {version}')
        if f.getGlyphOrder() != [r['glyph'] for r in rows]:
            raise ValueError('Wrong baseline report')
        measurements = scan_data(folder, style, path)
        for i, row in enumerate(rows):
            widths = measurements['advance'][i]
            # Keep the original set of observations for 0.700. The current
            # scanner also reports small pieces and ink trends along axes.
            row['observations'] = ', '.join(
                flag for flag in row['observations'].split(', ')
                if flag not in ('tiny island', 'tiny counter')
                and not flag.startswith('ink decreases along ')
            )
            row.update(finding_locations(measurements, i, row['observations']))
            row.update(
                minIsland=smallest_positive(measurements['min_blob'][i]),
                minCounter=smallest_positive(measurements['min_hole'][i]),
                minAdvance=int(widths.min()),
                maxAdvance=int(widths.max()),
            )
        meta = stats(path, rows, f.getBestCmap())
        meta.update(version=BASE_VERSION, commit=BASE_REF, samples=len(review.SAMPLES))
    # The small static snapshot is enough to open the default view. Keep
    # the exact variable blob for matched comparisons and byte range reads.
    # The .bin suffix keeps it out of desktop font installation lists.
    variable = data / f'Anodyne-{style}.ttf.bin'
    data.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, variable)
    ps = 'Italic' if italic else 'Regular'
    static = fonts / 'static' / f'Anodyne-{ps}.ttf'
    with TTFont(static, lazy=True) as f:
        if f.getGlyphOrder() != [r['glyph'] for r in rows] or BASE_VERSION not in f[
            'name'
        ].getDebugName(5):
            raise ValueError(f'Wrong static reference {static}')
    write(data / f'{style}.tsv', rows)
    snapshot = data / (static.name + '.gz')
    with (
        snapshot.open("wb") as target,
        gzip.GzipFile(filename="", fileobj=target, mode='wb', mtime=0) as archive,
    ):
        archive.write(static.read_bytes())
    meta.update(
        reference=snapshot.name,
        variableReference=variable.name,
        variableBytes=variable.stat().st_size,
        referenceSha256=drawings.checksum(snapshot),
        staticSha256=drawings.checksum(static),
    )
    save_json(data / f'{style}.json', meta)
    return rows, meta


def make_style(args, italic, notes, numbers):
    style = style_name(italic)
    path = args.fonts / 'variable' / build.VF[italic]
    data = scan_data(args.reports, style, path)
    rows = read(args.reports / f'{style}.tsv')
    old, previous = baseline(args.baseline, args.originals, args.out, style, italic)
    before = {r['glyph'] for r in old}
    with TTFont(path, lazy=True) as font:
        if build.VERSION not in font['name'].getDebugName(5):
            raise ValueError(f'Expected {build.VERSION} in {path}')
        order = font.getGlyphOrder()
        if order != [r['glyph'] for r in rows] or len(rows) != len(data['advance']):
            raise ValueError('Different glyph orders or counts in report and export')
        meta = stats(path, rows, font.getBestCmap())
        meta.update(xHeight=font['OS/2'].sxHeight, capHeight=font['OS/2'].sCapHeight)
        access_by_name = access(font)
        positions = placements(font)
        with TTFont(args.compiled / build.RAW_VF[italic], recalcTimestamp=False) as raw:
            plan = finishing.prepare_plan(raw, italic)
            source_order = raw.getGlyphOrder()
            names = drawing_names(source_order)
            cmap = {u: production_name(n) for u, n in raw.getBestCmap().items()}
            if list(names) != order or cmap != font.getBestCmap():
                raise ValueError('Drawing sources and font differ')
            encoded, specs = profiles(plan, source_order)
    sites = source_links.catalogue(specs, italic)
    for i, r in enumerate(rows):
        if int(r['gid']) != i:
            raise ValueError(f'Incorrect GID at {i}')
        offsets = [(names[n], x, y) for n, x, y in positions.get(r['glyph'], [])]
        r.update(
            index_row(
                source_order[i],
                specs,
                encoded,
                access_by_name,
                notes,
                numbers,
                data,
                i,
                offsets,
                sites[source_order[i]],
            )
        )
    checked = json.loads((args.reports / f'{style}-masters.json').read_text())
    if (
        checked['sha256'] != meta['sha256']
        or checked['differences']
        or checked['checks'] != len(rows) * len(review.GRID)
    ):
        raise ValueError('Run verify_masters.py on the release before exporting the review')
    write(args.out / f'{style}.tsv', rows)
    meta.update(
        previous=previous,
        added=len(set(source_order) - before),
        removed=sorted(before - set(source_order)),
        aliases=sum(n != key for n, key in names.items()),
        bytes=path.stat().st_size,
        hands=dict(Counter(r['hand'] for r in rows)),
        sourceChecks=checked['checks'],
        sourceGroups=checked['groups'],
        settings=len(review.SAMPLES) * len(rows),
        linkedNotes=len({n for r in rows for n in r['notes'].split()}),
    )
    print(f"{style} · {len(rows):,} entries · {meta['linkedNotes']:,} linked observations")
    return meta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--out', type=Path, default=ROOT / 'review')
    parser.add_argument('--reports', type=Path, default=ROOT / 'build/review')
    parser.add_argument('--compiled', type=Path, default=ROOT / 'build/compiled')
    parser.add_argument('--baseline', type=Path, help='Import scans of 0.700 into the index')
    parser.add_argument('--originals', type=Path, default=ROOT / 'build/old')
    args = parser.parse_args()
    notes = assessments.load()
    ordered = sorted(set(notes.values()), key=lambda n: (n.source, n.line, n.focus, n.text))
    numbers = {n: i for i, n in enumerate(ordered, 1)}
    meta = dict(
        version=build.VERSION,
        axes=review.AXES,
        masters=len(review.GRID),
        samples=review.SAMPLES,
        threshold=review.THRESHOLD,
        notes=len(ordered),
        styles={},
    )
    for italic in (False, True):
        meta['styles'][style_name(italic)] = make_style(args, italic, notes, numbers)
    write(args.out / 'Notes.tsv', [dict(id=numbers[n], **asdict(n)) for n in ordered])
    # A local user may have edited the sources since the last export.
    # Record line-normalized hashes so the viewer can flag stale targets.
    files = {ROOT / 'sources' / n.source for n in ordered}
    files.update(source_links.HEROS.glob('*.py'))
    meta['sourceFiles'] = {
        file.relative_to(ROOT / 'sources').as_posix(): hashlib.sha256(
            file.read_text(encoding='utf-8').encode('utf-8')
        ).hexdigest()
        for file in files
    }
    save_json(args.out / 'summary.json', meta)


if __name__ == '__main__':
    main()
