#!/usr/bin/env python3
"""Compare the static faces with their variable masters through HarfBuzz.

This also checks every fixed-size MATH variant and assembly part. A
nonspacing accent can have a zero text advance and a nonzero math span.
Read the extent in the direction of growth from the rendered glyph.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from string import ascii_letters, digits, punctuation

from fontTools.pens.recordingPen import RecordingPen
import uharfbuzz as hb
import unicodedata2 as ud

from build import VF
from proof_sheet import encodings, sha
from review import AXES, GRID, SAMPLES, master_coordinates
from verify_pairs import ACCENTED_CHARACTERS, GREEK, alphabets

ROOT = Path(__file__).resolve().parents[1]
DIRECTIONS = ('ltr', 'ttb')


def unique(text):
    return ''.join(dict.fromkeys(text))


def text_rows():
    """Common signs, stacked accents, regional Cyrillic forms and small caps."""
    plain = ascii_letters + digits
    extra = (
        'ÁÂÄÅÀÃÆÇÉÈÊËÍÌÎÏÐÓÒÔÖÕØÚÙÜÛÝÞßÿĸŒŠšŸŽžİıĆćĐđČčŁłŔŕŚśŹźŤťĽľŇňŘřĞğŞşŻżŃń'
        'ĚěĎďĲĳĿŀŐőŰűŊŋĀĂĄĒĖĘĮĪŌŪŲĄĂƏǍȘșȚțẤẾỐ'
    )
    latin = unique(plain + extra + extra.lower().replace('\u0307', '') + 'ẞ')
    greek = unique(GREEK + 'ΆΈΉΊΌΎΏΪΫάέήίόύώϊϋΐΰ')
    cyr = unique(
        ''.join(map(chr, range(0x410, 0x450))) + 'ЁёЇїЄєІіЍѝҐґЎўЃѓЉљЊњЋћЌќЇїЂђЏџЈјЗзЅѕӨөӘәҮүҚқҒғ'
    )
    signs = unique(
        plain + punctuation + '–—´„“”‘’‹›«»‛‚‟′″‴⁗‵‶‷ȷ₹₨€£¥∖∥÷×±ˇ…‐‑‒―⁇⁈⁉ˈˌ'
        '⌈⌉⌊⌋⟨⟩⟦⟧¹²³⁰¼½¾©®ªº∙∎▪◦°·§¶†‡•−≠≤≥∓™¨˘˚˙˝˛¸¯'
    )
    for level in range(3):
        yield 'en', signs, {'ssty': level}
    yield 'en', plain, {}
    yield 'en', latin, {}
    yield 'en', latin, dict(smcp=1, ss15=1)
    yield 'en', latin, dict(cv03=1, cv04=1, cv07=1, ss15=1)
    yield 'el', greek, {}
    yield 'el', greek, dict(smcp=1, ss06=1)
    yield 'el', greek, dict(cv08=1, cv09=1, ss15=1)
    yield 'el', GREEK + ACCENTED_CHARACTERS, {}
    for language in ('ru', 'bg', 'sr'):
        yield language, cyr, {}
        yield language, cyr, dict(smcp=1)


def text_pairs():
    for language, letters, features in text_rows():
        text = ''.join(a + b for a in letters for b in letters)
        yield language, text, features


def mixed_pairs(font):
    """Include pairs across hands, text, operators and other mathematical styles."""
    letters = ''.join(
        chr(u)
        for u in sorted(font.face.unicodes)
        if (
            0x20 <= u <= 0xFF
            or 0x2000 <= u <= 0x206F
            or 0x2100 <= u <= 0x22FF
            or 0x27C0 <= u <= 0x27EF
            or 0x1D400 <= u <= 0x1D7FF
            or 0x1EE00 <= u <= 0x1EEFF
        )
    )
    for i in range(0, len(letters), 12):
        text = ''.join(a + b for a in letters[i : i + 12] for b in letters)
        yield None, text, {}


def encoded_row(font, text):
    # Keep one script and direction for every row, even when the first
    # character is a mark, control, or right-to-left symbol. This compares
    # the static packing of kern pairs, separate from language-specific runs.
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction = 'ltr'
    buf.script = 'Latn'
    buf.language = 'en'
    hb.shape(font, buf, {'kern': 1, 'liga': 0, 'clig': 0, 'calt': 0})
    result = buf.serialize(font, flags=hb.BufferSerializeFlags.NO_GLYPH_NAMES)
    if not len(buf) or result.count('|') + 1 != len(buf) or not result.endswith(']'):
        raise ValueError('Incomplete HarfBuzz position data')
    return result


def compare_encoded(variable, static):
    """Compare every ordered pair in the cmap with a space between pairs."""
    codes = sorted(variable.face.unicodes)
    if not codes or codes != sorted(static.face.unicodes):
        raise ValueError('The static and variable encodings differ')
    letters = ''.join(map(chr, codes))
    for left in letters:
        text = ''.join(left + right + ' ' for right in letters)
        a = encoded_row(variable, text)
        b = encoded_row(static, text)
        if a != b:
            x, y = (row[1:-1].split('|') for row in (a, b))
            first = next(
                (i for i in range(min(len(x), len(y))) if x[i] != y[i]), min(len(x), len(y))
            )
            item = (x if first < len(x) else y)[first]
            cluster = int(item.split('=')[1].split('@')[0].split('+')[0])
            right = letters[cluster // 3]
            raise ValueError(
                f'Position differs near U+{ord(left):04X} U+{ord(right):04X}. '
                f'Variable {x[first : first + 2]}, static {y[first : first + 2]}'
            )
    return len(codes) ** 2


def control_sequences(font, extended):
    """Put invisible controls between letters that still need positioning."""
    codes = sorted(font.face.unicodes)
    controls = [chr(u) for u in codes if u == 0x034F or ud.category(chr(u)) == 'Cf']
    if '\u00ad' not in controls or '\u200d' not in controls:
        raise ValueError('Missing soft hyphen or zero-width joiner')
    cases = ('A█', 'KÅ', '𝒵∥', '𝒱¼', '𝒜∖', 'z↑', 'Γί', '𝔃𝔉', 'AV', 'To', '⁄ ', 'ℋ ')
    if extended:
        letters = [
            chr(u)
            for u in codes
            if ud.category(chr(u))[0] not in 'MCZ'
            and ud.bidirectional(chr(u)) not in ('R', 'AL', 'AN')
        ]
        cases = [a + ' ' for a in letters]
        for x in '+Az𝔤𝒴∖Φ~.α':
            cases.extend(a + x for a in letters)
            cases.extend(x + b for b in letters)
    for control in controls:
        for i in range(0, len(cases), 15000):
            chunk = cases[i : i + 15000]
            text = ' '.join(a + control + b for a, b in chunk)
            yield text, len(chunk)


def compare_controls(variable, static, extended):
    count = 0
    for text, n in control_sequences(variable, extended):
        features = {'kern': 1, 'liga': 0, 'clig': 0, 'calt': 0}
        a, b = (sequence(f, None, text, features) for f in (variable, static))
        if a != b:
            limit = min(len(a), len(b))
            index = next((i for i in range(limit) if a[i] != b[i]), limit)
            start = (a if len(a) > index else b)[index][1]
            context = text[max(0, start - 2) : start + 5]
            raise ValueError(f'Spacing with a control differs near {context!r}')
        count += n
    return count


def sequence(font, language, text, features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    if language:
        buf.language = language
    hb.shape(font, buf, features)
    glyphs = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions, strict=True):
        if not info.codepoint:
            raise ValueError(
                f'Missing glyph in {text[info.cluster : info.cluster + 2]!r} for {features}'
            )
        glyphs.append(
            (info.codepoint, info.cluster, pos.x_advance, pos.y_advance, pos.x_offset, pos.y_offset)
        )
    if not glyphs:
        raise ValueError('The pair list did not shape to any glyphs')
    return glyphs


def compare_shaping(variable, static, cases):
    count = 0
    for language, text, features in cases:
        a = sequence(variable, language, text, features)
        b = sequence(static, language, text, features)
        if a != b:
            index = next((i for i, t in enumerate(zip(a, b)) if t[0] != t[1]), min(len(a), len(b)))
            raise ValueError(
                f'Shaping differs at output {index} for {language or "math"} {features}. '
                f'Variable {a[index : index + 2]}, static {b[index : index + 2]}'
            )
        count += len(text) // 2
    return count


def outline(font, gid):
    pen = RecordingPen()
    font.draw_glyph_with_pen(gid, pen)
    return pen.value


def measurements(font, gid):
    return (
        font.get_glyph_h_advance(gid),
        font.get_math_glyph_top_accent_attachment(gid),
        font.get_math_glyph_italics_correction(gid),
        tuple(font.get_math_glyph_kernings(gid, side) for side in hb.OTMathKern),
        tuple(font.get_math_glyph_variants(gid, d) for d in DIRECTIONS),
        tuple(font.get_math_glyph_assembly(gid, d) for d in DIRECTIONS),
    )


def compare_glyphs(variable, static):
    n = variable.face.glyph_count
    if n != static.face.glyph_count or variable.face.upem != static.face.upem:
        raise ValueError('Different glyph counts or units per em')
    for key in hb.OTMathConstant:
        if variable.get_math_constant(key) != static.get_math_constant(key):
            raise ValueError(f'MATH constant {key.name} differs')
    for d in DIRECTIONS:
        if variable.get_math_min_connector_overlap(d) != static.get_math_min_connector_overlap(d):
            raise ValueError(f'Minimum connector overlap differs for {d}')
    for gid in range(n):
        name = variable.glyph_to_string(gid)
        if name != static.glyph_to_string(gid):
            raise ValueError(f'Different glyph at index {gid}, expected {name}')
        if outline(variable, gid) != outline(static, gid):
            raise ValueError(f'Outline differs for {name}')
        a, b = measurements(variable, gid), measurements(static, gid)
        if a != b:
            fields = (
                'advance',
                'top accent',
                'italic correction',
                'math kern',
                'variants',
                'assembly',
            )
            which = [k for k, x, y in zip(fields, a, b, strict=True) if x != y]
            raise ValueError(f'Metrics differ for {name} ({", ".join(which)})')
    return n


def math_sizes(font, knots):
    sizes = {}
    for direction in DIRECTIONS:
        for i in range(font.face.glyph_count):
            for v in font.get_math_glyph_variants(i, direction):
                sizes.setdefault(('variant', direction, v.glyph), set()).add(v.advance)
            for p in font.get_math_glyph_assembly(i, direction)[0]:
                sizes.setdefault(('part', direction, p.glyph), set()).add(p.full_advance)
    if {kind for kind, _, _ in sizes} != {'variant', 'part'}:
        raise ValueError('Missing MATH variants or assembly parts')
    for point in SAMPLES:
        if point in knots:
            font.set_var_coords_normalized(knots[point])
        else:
            font.set_variations(dict(zip(AXES, point, strict=True)))
        for (kind, direction, gid), expected in sizes.items():
            box = font.get_glyph_extents(gid)
            extent = box.width if direction == 'ltr' else -box.height
            if expected != {extent}:
                raise ValueError(
                    f'{kind} {font.glyph_to_string(gid)} at {point} measures {extent} '
                    f'along {direction}, recorded {sorted(expected)}'
                )
    return {
        'variants': sum(key[0] == 'variant' for key in sizes),
        'parts': sum(key[0] == 'part' for key in sizes),
        'checks': len(sizes) * len(SAMPLES),
    }


def open_font(path):
    return hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))


def verify(folder, mixed=False, encoded=False):
    report = dict(fonts={}, instances={}, constructions={}, samples=SAMPLES)
    for italic, filename in VF.items():
        style = 'Italic' if italic else 'Roman'
        ref = Path('variable') / filename
        source = folder / ref
        report['fonts'][ref.as_posix()] = sha(source)
        variable = open_font(source)
        knots = master_coordinates(source)
        if set(knots) != set(GRID):
            raise ValueError('Incomplete master grid')
        report['constructions'][style] = math_sizes(variable, knots)
        print(style, report['constructions'][style], flush=True)
        tables = list(alphabets(variable, encodings()))
        for weight in (400, 700):
            name = ('Bold' if weight == 700 else '') + ('Italic' if italic else '') or 'Regular'
            rel = Path('static') / f'Anodyne-{name}.ttf'
            path = folder / rel
            report['fonts'][rel.as_posix()] = sha(path)
            static = open_font(path)
            point = (weight, 100, 0, 14)
            variable.set_var_coords_normalized(knots[point])
            row = report['instances'][name] = dict(point=point)
            row['glyphs'] = compare_glyphs(variable, static)
            row['text_pairs'] = compare_shaping(variable, static, text_pairs())
            row['alphabet_pairs'] = compare_shaping(
                variable, static, ((None, t.pairs, t.features) for t in tables)
            )
            row['control_sequences'] = compare_controls(variable, static, mixed)
            if mixed:
                row['mixed_pairs'] = compare_shaping(variable, static, mixed_pairs(variable))
            if encoded:
                row['encoded_pairs'] = compare_encoded(variable, static)
            print(name, row, flush=True)
    for path, digest in report['fonts'].items():
        if sha(folder / path) != digest:
            raise ValueError(f'File changed during verification of {path}')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--out', type=Path, default=ROOT / 'build/review/instances.json')
    parser.add_argument(
        '--mixed',
        action='store_true',
        help='Include cross-alphabet pairs and extended control sequences',
    )
    parser.add_argument(
        '--encoded',
        action='store_true',
        help='Compare all ordered pairs in the cmap with fixed direction, script and language',
    )
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.unlink(missing_ok=True)
    result = verify(args.fonts, args.mixed, args.encoded)
    args.out.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
