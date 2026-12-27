#!/usr/bin/env python3
"""Check pairs within and around each alternate alphabet after shaping in HarfBuzz.

Exercise every ordered pair of core Latin letters, Greek letters and symbols,
plus the digits of hands with a numeral set. Use --accents to include the
precomposed Greek characters and three-mark stacks in every pair position.
Use --neighbours to set each core letter on both sides of text, punctuation
and other math styles. Measure intersections on the actual curves.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import re
from string import ascii_letters, digits, punctuation

from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont
import numpy as np
import pathops
import uharfbuzz as hb
import unicodedata2 as ud

from greekstyles import BASE_CHARACTERS as GREEK, ACCENTED_CHARACTERS
from proof_sheet import encodings, sha
from review import AXES, SAMPLES

ROOT = Path(__file__).resolve().parents[1]
HANDS = (
    'script',
    'bold-script',
    'fraktur',
    'bold-fraktur',
    'double-struck',
    'monospace',
    'chancery',
)


def shape(font, text, features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features)
    return buf


@dataclass
class Alphabet:
    hand: str
    level: int
    labels: tuple[str, ...]
    pairs: str
    features: dict
    gids: list
    split: int = 0

    @property
    def comparisons(self):
        n = len(self.gids)
        return 2 * self.split * (n - self.split) if self.split else n * n

    def advance_matrix(self, advances):
        """Map shaped pairs into their rows and columns, ignoring untested pairs."""
        n, k = len(self.gids), self.split
        if not k:
            return advances.reshape(n, n)
        # Read core → neighbour and neighbour → core as two rectangles.
        forward, backward = np.split(advances, 2)
        matrix = np.full((n, n), np.inf)
        matrix[:k, k:] = forward.reshape(k, n - k)
        matrix[k:, :k] = backward.reshape(n - k, k)
        return matrix


def accented_letters(rows):
    """Add the same marks to Greek in every hand, keeping each stack together."""
    groups = {(hand, level): set() for hand in HANDS for level in range(3)}
    for row in rows:
        key = (row['hand'], int(row['level']))
        if key in groups and len(row['character']) > 1:
            groups[key].add(row['character'])
    stacks = next(iter(groups.values()))
    if len(stacks) != 32 or any(group != stacks for group in groups.values()):
        raise ValueError('Expected the same 32 Greek three-mark stacks in every hand and size')
    if any(len(ud.normalize('NFD', stack)) != 4 for stack in stacks):
        raise ValueError('Greek stack without three marks')
    return (*ACCENTED_CHARACTERS, *sorted(stacks))


def core_letters(hand, maps):
    latin = ascii_letters + (digits if hand in ('double-struck', 'monospace') else '')
    source = maps['script' if hand == 'chancery' else hand]
    return (*(source[c] for c in latin), *GREEK), (*latin, *GREEK)


def alphabets(font, maps, more=()):
    for number, hand in enumerate(HANDS, 8):
        chars, labels = core_letters(hand, maps)
        chars, labels = (*chars, *more), (*labels, *more)
        pairs = ''.join(a + b for a in chars for b in chars)
        for level in range(3):
            features = {f'ss{number:02d}': 1, 'ssty': level}
            if hand == 'chancery':
                features['ss01'] = 1
            single = shape(font, ''.join(chars), features)
            gids = [i.codepoint for i in single.glyph_infos]
            if not all(gids) or len(set(gids)) != len(chars) or len(gids) != len(chars):
                raise ValueError(f'{hand} level {level} has missing or repeated letters')
            # These letters have pair positioning but no contextual substitutions.
            # Verify that shaping the whole matrix preserves the expected order.
            expected = [g for a in gids for b in gids for g in (a, b)]
            run = shape(font, pairs, features)
            if [i.codepoint for i in run.glyph_infos] != expected:
                raise ValueError(f'Unexpected substitutions for {hand} level {level}')
            yield Alphabet(hand, level, labels, pairs, features, gids)


def neighbours(maps):
    """Ordinary type, punctuation, prices, operators and encoded math alphabets."""
    signs = (
        '–—´„“”‘’‹›«»‛‚‟′″‴⁗‵‶‷ȷ₹₨€£¥∖∥÷×±ˇ…‐‑‒―⁇⁈⁉ˈˌ⌈⌉⌊⌋⟨⟩⟦⟧¹²³⁰¼½¾©®ªº∙∎▪◦°'
        '·§¶†‡•−≠≤≥∓™¨˘˚˙˝˛¸¯¢¤₣₤₸₺₽∑∫∮∏∐⋂⋃⋀⋁∣∧∨∀∃∄¬⊕⊖⊗⊘⊙≈≡∝∼≃≅≟∪∩∈∉∋∌'
        '⊂⊆⊃⊇↦↔←→⇒⇔∴∵∞‖∅∗∘∶⋅√∛∜'
    )
    styles = (
        *(hand for hand in HANDS if hand != 'chancery'),
        'math-italic',
        'math-bold',
        'math-bolditalic',
        'math-upright',
        'double-struck-italic',
    )
    letters = ''.join(c for style in styles for c in maps[style].values())
    return ''.join(dict.fromkeys(ascii_letters + digits + punctuation + signs + letters))


def neighbour_runs(font, text, table):
    """Keep adjacent text in its ordinary face, including under ss08–ss14.

    Latin in the core is encoded mathematical Unicode. Only the neighbours
    use plain Latin. Limit the number of feature ranges per HarfBuzz buffer
    and split at whole pairs (here each side is a single Unicode scalar).
    """
    tag = f'ss{HANDS.index(table.hand) + 8:02d}'
    for i in range(0, len(text), 1024):
        chunk = text[i:i + 1024]
        ranges = [(*match.span(), 0) for match in re.finditer('[A-Za-z0-9ıȷ]', chunk)]
        features = table.features
        if ranges:
            features = {**features, tag: [(0, 0xFFFFFFFF, 1), *ranges]}
        yield shape(font, chunk, features)


def beside(font, table, maps, surrounding):
    chars, _ = core_letters(table.hand, maps)
    # Pairs inside the hand are already in the square matrix.
    other = tuple(c for c in surrounding if c not in chars)
    extra = [g.codepoint for run in neighbour_runs(font, ''.join(other), table) for g in run.glyph_infos]
    if len(extra) != len(other) or not all(extra):
        raise ValueError(f'Missing neighbour in {table.hand}, level {table.level}')
    k = len(chars)
    core = table.gids[:k]
    pairs = ''.join(
        a + b for first, last in ((chars, other), (other, chars)) for a in first for b in last
    )
    expected = [
        g
        for first, last in ((core, extra), (extra, core))
        for a in first
        for b in last
        for g in (a, b)
    ]
    actual = [g.codepoint for run in neighbour_runs(font, pairs, table) for g in run.glyph_infos]
    if actual != expected:
        raise ValueError(f'Unexpected neighbour substitution in {table.hand}, level {table.level}')
    return Alphabet(
        table.hand, table.level, (*chars, *other), pairs, table.features, core + extra, k
    )


def quadratic_segments(paths):
    """Include the closing line. A quadratic with the control at its start draws a line."""
    for i, p in enumerate(paths):
        for verb, points in p:
            if verb == pathops.PathVerb.MOVE:
                start = last = points[0]
            elif verb == pathops.PathVerb.CLOSE:
                if last != start:
                    yield i, *last, *last, *start
            elif verb == pathops.PathVerb.LINE:
                yield i, *last, *last, *points[0]
                last = points[0]
            elif verb == pathops.PathVerb.QUAD:
                yield i, *last, *points[0], *points[1]
                last = points[1]
            else:
                raise ValueError(f'Expected quadratic paths, got {verb}')


def spans(paths, step=6):
    """Conservative horizontal envelopes on a shared vertical grid.

    Subdivide each arc into quadratics whose control hulls are at most
    one strip high. The derivative in y is bounded by twice the larger
    control-point step. Include the whole hull in both strips it touches.
    """
    sub, x0, y0, x1, y1, x2, y2 = np.array(list(quadratic_segments(paths))).T
    slope = 2 * np.maximum(np.abs(y1 - y0), np.abs(y2 - y1))
    count = 1 + np.floor(slope / step).astype(int)
    ix = np.repeat(np.arange(len(count)), count)
    width = 1 / count[ix]
    t = (np.arange(len(ix)) - (count.cumsum() - count)[ix]) * width

    def limits(a, b, c):
        # The new control lies half the interval times the initial derivative
        # along the tangent from the first point of the subcurve.
        delta = (b - a)[ix]
        bend = (c - 2 * b + a)[ix]
        first = a[ix] + t * (2 * delta + t * bend)
        control = first + width * (delta + t * bend)
        last = 2 * control - first + width * width * bend
        return np.minimum.reduce((first, control, last)), np.maximum.reduce((first, control, last))

    left, right = limits(x0, x1, x2)
    bottom, top = limits(y0, y1, y2)
    low = np.floor(bottom / step).astype(int)
    high = np.floor(top / step).astype(int)
    if np.any(high - low > 1):
        raise ValueError('Subdivision skipped an intermediate strip')
    first = low.min()
    lo = np.full((len(paths), high.max() - first + 1), np.inf)
    hi = np.full_like(lo, -np.inf)
    indices = sub[ix].astype(int)
    for row in (low, high):
        np.minimum.at(lo, (indices, row - first), left)
        np.maximum.at(hi, (indices, row - first), right)
    return lo, hi


def collision_areas(paths, advances):
    """Yield the two letter indices and their area of shared ink in square units."""
    bounds = np.array([p.bounds for p in paths])
    gaps = advances + bounds[None, :, 0] - bounds[:, None, 2]
    i, j = np.where(gaps < 0)
    if not len(i):
        return
    lo, hi = spans(paths)
    # Bound temporary matrix size even for highly sloped or accented alphabets.
    possible = np.empty(len(i), dtype=bool)
    for start in range(0, len(i), 2048):
        chunk = slice(start, start + 2048)
        row, col = i[chunk], j[chunk]
        possible[chunk] = (lo[col] - hi[row]).min(axis=1) + advances[row, col] <= 0.001
    for a, b in zip(i[possible], j[possible]):
        second = paths[b].transform(1, 0, 0, 1, int(advances[a, b]), 0)
        shared = pathops.op(paths[a], second, pathops.PathOp.INTERSECTION)
        if shared.area > 0.025:
            yield int(a), int(b), float(shared.area)


def check(font, alphabet):
    if alphabet.split:
        pos = [p for run in neighbour_runs(font, alphabet.pairs, alphabet) for p in run.glyph_positions]
    else:
        pos = shape(font, alphabet.pairs, alphabet.features).glyph_positions
    if len(pos) != alphabet.comparisons * 2 or any(
        p.x_offset or p.y_offset or p.y_advance for p in pos
    ):
        raise ValueError(f'Unexpected positioning for {alphabet.hand} level {alphabet.level}')
    advances = alphabet.advance_matrix(np.array([p.x_advance for p in pos[::2]]))
    paths = []
    for gid in alphabet.gids:
        path = pathops.Path()
        font.draw_glyph_with_pen(gid, path.getPen())
        paths.append(path)
    for a, b, area in collision_areas(paths, advances):
        yield dict(
            pair=alphabet.labels[a] + alphabet.labels[b],
            hand=alphabet.hand,
            level=alphabet.level,
            first=font.glyph_to_string(alphabet.gids[a]),
            second=font.glyph_to_string(alphabet.gids[b]),
            area=area,
        )


def index_drawings(tt):
    """List each original, first index and second index in the ssty feature."""
    gsub = tt['GSUB'].table
    lookups = {
        index
        for rec in gsub.FeatureList.FeatureRecord
        if rec.FeatureTag == 'ssty'
        for index in rec.Feature.LookupListIndex
    }
    groups = {}
    for i in sorted(lookups):
        for wrapper in gsub.LookupList.Lookup[i].SubTable:
            sub = getattr(wrapper, 'ExtSubTable', wrapper)
            for name, alternates in sub.alternates.items():
                ids = tuple(tt.getGlyphID(n) for n in (name, *alternates))
                if len(ids) != 3 or groups.setdefault(name, ids) != ids:
                    raise ValueError(f'Inconsistent index drawings for {name}')
    if not groups:
        raise ValueError('Missing index drawings')
    return groups


def repeated_outlines(font, groups):
    """Test the expanded outlines. Different glyph IDs alone are insufficient."""

    def outline(gid):
        pen = RecordingPen()
        font.draw_glyph_with_pen(gid, pen)
        return pen.value

    for name, ids in groups.items():
        a, b, c = map(outline, ids)
        if name in ('uni2007', 'uni2007.tosf', 'uni2008'):
            # Both figure spaces and the punctuation space take successively
            # wider advances from their reference glyphs. All stay blank.
            widths = [font.get_glyph_h_advance(gid) for gid in ids]
            if a or b or c or not 0 < widths[0] < widths[1] < widths[2]:
                yield name
        elif a == b or a == c or b == c:
            yield name


def scan(path, dest, style, accents=False, include_neighbours=False):
    digest = sha(path)
    with TTFont(path, lazy=True) as tt:
        groups = index_drawings(tt)
    font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
    catalog = ROOT / 'review' / f'{style}.tsv'
    with catalog.open(encoding='utf-8') as file:
        rows = list(csv.DictReader(file, delimiter='\t', quoting=csv.QUOTE_NONE))
    more = accented_letters(rows) if accents else ()
    maps = encodings(catalog)
    tables = list(alphabets(font, maps, more))
    expected = {r['glyph']: (r['hand'], int(r['level']), r['character']) for r in rows}
    del rows
    for table in tables:
        for char, gid in zip(table.labels, table.gids, strict=True):
            actual = font.glyph_to_string(gid)
            if expected.get(actual) != (table.hand, table.level, char):
                raise ValueError(f'{table.hand} level {table.level} selected {actual} for {char}')
    surrounding = neighbours(maps) if include_neighbours else ''
    outside = [beside(font, t, maps, surrounding) for t in tables] if surrounding else []
    issues = []
    checks = boundary_checks = 0
    repeated = []
    for i, point in enumerate(SAMPLES, 1):
        font.set_variations(dict(zip(AXES, point)))
        for glyph in repeated_outlines(font, groups):
            if len(repeated) < 20:
                print(f'Repeated outline in {glyph} at {point}', flush=True)
            repeated.append(dict(glyph=glyph, location=point))
        for table in (*tables, *outside):
            for finding in check(font, table):
                if table.split:
                    finding['neighbour'] = True
                finding['location'] = point
                if len(issues) < 20:
                    print(finding, flush=True)
                issues.append(finding)
            if table.split:
                boundary_checks += table.comparisons
            else:
                checks += table.comparisons
        if not i % 5 or i == len(SAMPLES):
            print(
                f'{style} · {i}/{len(SAMPLES)} · {checks + boundary_checks} pairs · {len(issues)} contacts · {len(repeated)} repeated outlines',
                flush=True,
            )
    if sha(path) != digest:
        raise ValueError(f'Font changed during measurement of {path}')
    result = dict(
        file=path.name,
        sha256=digest,
        axes=AXES,
        samples=SAMPLES,
        accents=accents,
        alphabets={t.hand: t.labels for t in tables},
        levels=[0, 1, 2],
        comparisons=checks,
        neighbours=surrounding,
        neighbour_comparisons=boundary_checks,
        issues=issues,
        index_sets=len(groups),
        index_checks=len(groups) * len(SAMPLES),
        repeated_outlines=repeated,
    )
    dest.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    return len(issues) + len(repeated)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--out', type=Path, default=ROOT / 'build/review')
    parser.add_argument('--style', choices=('Roman', 'Italic'))
    parser.add_argument(
        '--accents', action='store_true', help='also pair every accented Greek form'
    )
    parser.add_argument(
        '--neighbours', action='store_true', help='also pair core letters with text and math signs'
    )
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    errors = 0
    for style in [args.style] if args.style else ['Roman', 'Italic']:
        suffix = '-Italic' if style == 'Italic' else ''
        (path,) = (args.fonts / 'variable').glob(f'Anodyne{suffix}[[]*.ttf')
        dest = args.out / f'{style}-pairs.json'
        dest.unlink(missing_ok=True)
        errors += scan(path, dest, style, args.accents, args.neighbours)
    raise SystemExit(bool(errors))


if __name__ == '__main__':
    main()
