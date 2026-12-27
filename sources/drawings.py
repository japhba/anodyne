#!/usr/bin/env python3
"""Open the final quadratic masters in a UFO editor and bring edits back.

Export a small working set, one named glyph or the complete designspace.
Only edited glyphs are tracked. Unchanged drawings remain parametric.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import hashlib
from pathlib import Path
import string
import sys
import tempfile

from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.ttLib import TTFont
from fontTools.ufoLib import UFOFileStructure
from ufoLib2 import Font

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources/heros'))

from editing import EDITS, Drawing, Edits, master_id, style_name
from lattice import GRID, Masters
from masters import deterministic_zip
from build import VF
from postscript import production_name

KEY = 'com.overlyx.anodyne.drawings'
AXES = {'wght': 'Weight', 'wdth': 'Width', 'GRAD': 'Grade', 'opsz': 'Optical Size'}
TEXT = (
    string.ascii_letters
    + string.digits
    + 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρσςτυφχψωϵϑϰϕϱϖϴ∂∇'
    + 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдеёжзийклмнопрстуфхцчшщъыьэюя'
)


def checksum(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def design_axes(font):
    """Use design coordinates in UFO locations, including 705 for user weight 700."""
    axes = {a.axisTag: a for a in font['fvar'].axes}
    if axes.keys() != AXES.keys():
        raise ValueError('Use an Anodyne font with all four axes')
    for tag, name in AXES.items():
        a = axes[tag]

        def design_value(v):
            span = a.defaultValue - a.minValue if v < 0 else a.maxValue - a.defaultValue
            return round(a.defaultValue + v * span, 2)

        mapping = {}
        for u, v in font['avar'].segments[tag].items():
            if u > 0 and a.defaultValue == a.maxValue:
                continue
            if u < 0 and a.defaultValue == a.minValue:
                continue
            start, end = design_value(u), design_value(v)
            # Undo 2.14 quantization at the standard quarter-width steps.
            if abs(start - round(start * 4) / 4) < 0.02:
                start = round(start * 4) / 4
            if abs(end - round(end * 4) / 4) < 0.02:
                end = round(end * 4) / 4
            mapping[start] = end
        yield dict(
            tag=tag,
            name=name,
            minimum=a.minValue,
            default=a.defaultValue,
            maximum=a.maxValue,
            map=sorted(mapping.items()) if any(k != v for k, v in mapping.items()) else [],
        )


ALPHABET_FEATURES = (
    'locl',
    'dlig',
    'smcp',
    'c2sc',
    'ss01',
    'ss06',
    'ss07',
    'ss08',
    'ss09',
    'ss10',
    'ss11',
    'ss12',
    'ss13',
    'ss14',
    'ss15',
    'cv03',
    'cv04',
    'cv05',
    'cv06',
    'cv07',
    'cv08',
    'cv09',
    'dtls',
    'salt',
)


def include_features(font, use, tags, outputs=None):
    """Expand a working set through substitution lookups, in requested order.

    All languages and possible alternate choices are useful to an editor.
    Contextual actions include potential results for each selected base,
    even if its context lies outside the working set.
    """
    from fontTools.ttLib.tables.otTables import SubstLookupRecord

    table = font['GSUB'].table
    lookups = table.LookupList.Lookup
    by_tag = defaultdict(set)
    for record in table.FeatureList.FeatureRecord:
        by_tag[record.FeatureTag].update(record.Feature.LookupListIndex)
    if missing := set(tags) - by_tag.keys():
        raise ValueError(f'No GSUB features named {sorted(missing)}')

    def referenced(sub):
        for item in sub.iterSubTables():
            if isinstance(item.value, SubstLookupRecord):
                yield item.value.LookupListIndex
            else:
                yield from referenced(item.value)

    def add(targets):
        names = tuple(targets)
        use.update(names)
        if outputs is not None:
            outputs.update(names)

    def visit(index, stack=()):
        if index in stack:
            return
        before = use.copy()
        for sub in lookups[index].SubTable:
            sub = getattr(sub, 'ExtSubTable', sub)
            for n, target in getattr(sub, 'mapping', {}).items():
                if n in before:
                    add([target] if isinstance(target, str) else target)
            for n, targets in getattr(sub, 'alternates', {}).items():
                if n in before:
                    add(targets)
            for n, ligatures in getattr(sub, 'ligatures', {}).items():
                if n in before:
                    add(lig.LigGlyph for lig in ligatures if before.issuperset(lig.Component))
            if getattr(sub, 'LookupType', None) == 8:
                add(
                    target
                    for base, target in zip(sub.Coverage.glyphs, sub.Substitute)
                    if base in before
                )
            if getattr(sub, 'LookupType', None) in (5, 6):
                for nested in sorted(set(referenced(sub))):
                    visit(nested, stack + (index,))

    for tag in tags:
        for index in sorted(by_tag[tag]):
            visit(index)


def hand_glyphs(font, hands):
    """Select whole alphabets, including their unencoded and optical forms."""
    italic = bool(font['head'].macStyle & 2 or font['post'].italicAngle)
    path = ROOT / 'review' / f'{style_name(italic)}.tsv'
    by_hand = defaultdict(list)
    with path.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream, delimiter='\t', quoting=csv.QUOTE_NONE))
    if [row['glyph'] for row in rows] != font.getGlyphOrder():
        raise ValueError(f'Update {path.name} with make catalog for this glyph order')
    for row in rows:
        by_hand[row['hand']].append(row['glyph'])
    if missing := set(hands) - by_hand.keys():
        raise ValueError(
            f'Unknown hands {sorted(missing)}. Available names include {sorted(by_hand)}'
        )
    return {n for hand in hands for n in by_hand[hand]}


def choose(font, group=None, chars='', names=(), features=(), hands=()):
    cmap = font.getBestCmap()
    order = font.getGlyphOrder()
    if group == 'all':
        return order
    if group in ('text', 'alphabets') or not (chars or names or hands):
        chars += TEXT
    if group == 'alphabets':
        from greekstyles import BASE_CHARACTERS

        chars += BASE_CHARACTERS + 'ŊƒıȷℏϐϳͿЈǇǊﬀﬁﬂﬃﬄﬅﬆ'
    missing = [c for c in chars if ord(c) not in cmap]
    if missing:
        raise ValueError(f'No Anodyne mapping for {missing}')
    # Accept both the original design keys and the shorter names in the TTF.
    use = {cmap[ord(c)] for c in chars} | {production_name(n) for n in names}
    if hands:
        use.update(hand_glyphs(font, hands))
    if group == 'alphabets':
        use.update(
            n
            for cp, n in cmap.items()
            if (0x2100 <= cp <= 0x214F or 0x1D400 <= cp <= 0x1D7FF or 0x1EE00 <= cp <= 0x1EEFF)
        )
        tags = {fr.FeatureTag for fr in font['GSUB'].table.FeatureList.FeatureRecord}
        include_features(font, use, [tag for tag in ALPHABET_FEATURES if tag in tags])
    if features:
        include_features(font, use, features)
    if unknown := use - set(order):
        raise ValueError(f'No such glyphs: {sorted(unknown)}')
    todo = list(use)
    while todo:
        g = font['glyf'][todo.pop()]
        if g.isComposite():
            for component in g.components:
                if component.glyphName not in use:
                    use.add(component.glyphName)
                    todo.append(component.glyphName)
    return [n for n in order if n in use]


def master_sets(font, names):
    """Decode each glyph once, discarding expanded variation tuples as we go."""
    result = {}
    for n in names:
        g = font['glyf'][n]
        parts = ()
        if g.isComposite():
            if any(hasattr(c, 'transform') for c in g.components):
                raise ValueError(f'{n}: use a four-axis Anodyne 0.800 or later font')
            parts = tuple(c.glyphName for c in g.components)
        result[n] = (Masters.from_font(font, n), parts)
        font['gvar'].variations.pop(n, None)
    return result


def export(source, project, group=None, chars='', names=(), packed=False, features=(), hands=()):
    project = Path(project).resolve()
    if project.exists() and any(project.iterdir()):
        raise FileExistsError(f'Choose a new project directory to preserve edits in {project}')
    source = Path(source)
    with TTFont(source, lazy=True) as f:
        italic = bool(f['head'].macStyle & 2 or f['post'].italicAngle)
        style = style_name(italic)
        doc = DesignSpaceDocument()
        for axis in design_axes(f):
            doc.addAxisDescriptor(**axis)
        use = choose(f, group, chars, names, features, hands)
        unis = defaultdict(list)
        for u, n in f.getBestCmap().items():
            unis[n].append(u)
        doc.lib[KEY] = {'style': style, 'fontSHA256': checksum(source), 'glyphs': use}
        print(f'{style} · {len(use)} glyphs · {len(GRID)} sources', flush=True)
        sources = master_sets(f, use)
        project.mkdir(parents=True, exist_ok=True)
        for i, m in enumerate(GRID):
            stem = master_id(m)
            path = project / (stem + ('.ufoz' if packed else '.ufo'))
            location = dict(zip(AXES.values(), m))
            with Font() as ufo:
                info = ufo.info
                info.familyName = 'Anodyne'
                info.styleName = f'{style} {stem}'
                info.unitsPerEm = f['head'].unitsPerEm
                info.ascender = f['hhea'].ascent
                info.descender = f['hhea'].descent
                info.italicAngle = f['post'].italicAngle
                info.xHeight = (
                    int(sources['x'][0].coords[i, :, 1].max())
                    if 'x' in sources
                    else f['OS/2'].sxHeight
                )
                info.capHeight = (
                    int(sources['H'][0].coords[i, :, 1].max())
                    if 'H' in sources
                    else f['OS/2'].sCapHeight
                )
                for n, (master, parts) in sources.items():
                    glyph = ufo.newGlyph(n)
                    glyph.unicodes = unis[n]
                    Drawing.from_masters(master, i, parts).write(glyph)
                ufo.glyphOrder = use
                ufo.lib[KEY] = {'location': location}
                ufo.save(
                    path, structure=UFOFileStructure.ZIP if packed else UFOFileStructure.PACKAGE
                )
                if packed:
                    deterministic_zip(path)
                doc.addSourceDescriptor(
                    path=str(path),
                    name=stem,
                    familyName='Anodyne',
                    styleName=info.styleName,
                    location=location,
                    copyInfo=i == 0,
                    copyLib=i == 0,
                )
            if (i + 1) % 18 == 0:
                print(f'  Wrote {i + 1}/{len(GRID)} masters', flush=True)
    path = project / f'Anodyne-{style}.designspace'
    doc.write(path)
    return path


def collect(source, document, folder=EDITS, save=False):
    """Compare with the identified font and validate every change before writing."""
    doc = DesignSpaceDocument.fromfile(document)
    manifest = doc.lib[KEY]
    if manifest['fontSHA256'] != checksum(source):
        raise ValueError('Point --source to the exact variable TTF used to export this project')
    names = manifest['glyphs']
    style = manifest['style']
    italic = style == 'Italic'
    indices = {master_id(m): i for i, m in enumerate(GRID)}
    if len(doc.sources) != len(GRID) or {s.name for s in doc.sources} != indices.keys():
        raise ValueError('The project must contain every source location exactly once')
    with TTFont(source, lazy=True) as font:
        if style != style_name(bool(font['head'].macStyle & 2 or font['post'].italicAngle)):
            raise ValueError('The style in the project no longer matches the original font')
        if (
            not names
            or len(set(names)) != len(names)
            or not set(names) <= set(font.getGlyphOrder())
        ):
            raise ValueError('The project does not identify a valid set of glyphs')
        original = master_sets(font, names)
    existing = Edits.read(italic, folder)
    changes = Edits()
    changed = defaultdict(list)
    for s in doc.sources:
        i = indices[s.name]
        if s.location != dict(zip(AXES.values(), GRID[i])):
            raise ValueError(f'A master location changed in {s.name}')
        with Font.open(s.path) as ufo:
            if set(ufo.keys()) != set(names):
                raise ValueError(f'Keep the exported glyph set in {s.name}')
            for n in names:
                master, parts = original[n]
                before = Drawing.from_masters(master, i, parts)
                edited = Drawing.from_ufo(ufo[n])
                if edited == before:
                    continue
                previous = existing.by_name.get(n, {}).get(i)
                if previous is not None and previous not in (before, edited):
                    raise ValueError(f'{s.name}/{n} already has a different pending edit')
                changed[i].append(n)
                changes.by_name[n][i] = edited
                existing.by_name[n][i] = edited
    for n in changes.by_name:
        existing.apply(n, *original[n])
    result = {master_id(GRID[i]): value for i, value in changed.items()}
    if not save or not changed:
        return result
    root = Path(folder) / style
    root.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        staged = {}
        for i in sorted(changed):
            name = master_id(GRID[i]) + '.ufo'
            dest = Path(tmp) / name
            current = root / name
            with Font.open(current, lazy=False) if current.exists() else Font() as ufo:
                if not current.exists():
                    ufo.info.familyName = 'Anodyne'
                    ufo.info.styleName = style + ' ' + name[:-4]
                    ufo.info.unitsPerEm = 1000
                for n in changed[i]:
                    glyph = ufo[n] if n in ufo else ufo.newGlyph(n)
                    glyph.clearComponents()
                    glyph.clearContours()
                    changes.by_name[n][i].write(glyph)
                ufo.save(dest)
            staged[root / name] = dest
        replace_sources(staged, Path(tmp))
    return result


def replace_sources(staged, tmp):
    """If a rename fails, restore all the original UFOs in reverse order."""
    pending = []
    try:
        for path, candidate in staged.items():
            previous = tmp / ('before-' + path.name)
            if path.exists():
                path.replace(previous)
            pending.append((path, candidate, previous))
            candidate.replace(path)
    except BaseException:
        for path, candidate, previous in reversed(pending):
            if not candidate.exists():
                path.replace(candidate)
            if previous.exists():
                previous.replace(path)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['export', 'diff', 'apply'])
    parser.add_argument('--style', choices=['Roman', 'Italic'], default='Roman')
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--source', type=Path, help='Exact four-axis TTF to read')
    parser.add_argument('--project', type=Path, help='Defaults to build/drawings/<style>')
    parser.add_argument('--set', choices=['text', 'alphabets', 'all'], dest='group')
    parser.add_argument('--chars', default='', help='Characters and any required components')
    parser.add_argument(
        '--hand',
        nargs='+',
        default=[],
        metavar='NAME',
        help='Whole hands from the review, e.g. --hand script bold-script chancery. Includes accents and script sizes.',
    )
    parser.add_argument(
        '--glyphs', nargs='*', default=[], help='Production or source names, including unencoded alternates'
    )
    parser.add_argument(
        '--features',
        nargs='+',
        default=[],
        metavar='TAG',
        help='Also export alternate drawings, for example --features ss08 ssty',
    )
    parser.add_argument(
        '--packed', action='store_true', help='Use UFOZ sources instead of UFO directories'
    )
    args = parser.parse_args()
    source = args.source or args.fonts / 'variable' / VF[args.style == 'Italic']
    project = args.project or ROOT / 'build/drawings' / args.style
    if args.action == 'export':
        print(
            export(
                source,
                project,
                args.group,
                args.chars,
                args.glyphs,
                args.packed,
                args.features,
                args.hand,
            )
        )
    else:
        changes = collect(
            source, project / f'Anodyne-{args.style}.designspace', save=args.action == 'apply'
        )
        for loc, ns in changes.items():
            print(loc, ', '.join(ns))
        print(f'{sum(map(len, changes.values()))} edited drawings in {len(changes)} sources')


if __name__ == '__main__':
    main()
