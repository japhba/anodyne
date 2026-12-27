#!/usr/bin/env python3
"""Compare the outlines and advances of every WOFF2 glyph with its desktop source.

Subsets can lose glyph names. Check each encoded form by code point, including
the default substitutions of the feature fonts. Check the unencoded forms in
the order kept by the subsetter, without reusing a matching desktop glyph.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
import marshal
from pathlib import Path
from string import ascii_letters, digits

import uharfbuzz as hb
import unicodedata2 as ud

from build import VF, WEB_RANGES
from check import harfbuzz_font
from fontTools.ttLib import TTFont
from mathweb import adapter_specs, single_mapping
from proof_sheet import sha
from review import AXES, SAMPLES
from verify_instances import open_font, outline

ROOT = Path(__file__).resolve().parents[1]


def signatures(font, samples):
    """Keep only digests of the full point streams, avoiding a multi-GB cache.

    The serialization is used only for equality within this process. Each
    record consists of an integer advance and the expanded HarfBuzz path.
    Version 2 does not vary its encoding with Python's reference counts.
    """
    states = [hashlib.sha256() for _ in range(font.face.glyph_count)]
    for point in samples:
        font.set_variations(dict(zip(AXES, point, strict=True)))
        for gid, state in enumerate(states):
            state.update(marshal.dumps((font.get_glyph_h_advance(gid), outline(font, gid)), 2))
    return [s.digest() for s in states]


def subsets(italic):
    text = 'italic' if italic else 'roman'
    ending = '-italic.woff2' if italic else '.woff2'
    for part, _ in WEB_RANGES:
        yield f'webfonts/anodyne-{text}-{part}.woff2', None
    yield f'mathwebfonts/anodyne-math{ending}', None
    for spec in adapter_specs():
        yield f'mathwebfonts/anodyne-math-{spec["suffix"]}{ending}', spec['tag']


def encoded(web, desktop, substitutions):
    ids = {0: 0}

    def assign(cp, index, original):
        if index is None or original is None:
            raise ValueError(f'No corresponding glyph at U+{cp:04X}')
        if ids.setdefault(index, original) != original:
            raise ValueError(f'Inconsistent character map at U+{cp:04X}')

    for cp in web.face.unicodes:
        base = desktop.get_nominal_glyph(cp)
        assign(cp, web.get_nominal_glyph(cp), substitutions.get(base, base))
    count = 0
    for selector in web.face.variation_selectors:
        for cp in web.face.variation_unicodes(selector):
            assign(
                cp,
                web.get_variation_glyph(cp, selector),
                desktop.get_variation_glyph(cp, selector),
            )
            count += 1
    return ids, count


def compare(original, subset, known):
    """Walk both orders. Resolve identical outlines by their first available ID."""
    matches = defaultdict(list)
    for i, key in enumerate(original):
        matches[key].append(i)
    previous = -1
    for i, key in enumerate(subset):
        target = known.get(i)
        if target is None:
            target = next((j for j in matches[key] if j > previous), None)
            if target is None:
                raise ValueError(f'Unmatched glyph {i} after source ID {previous}')
        if target <= previous or original[target] != key:
            raise ValueError(f'Glyph {i} differs from source ID {target} or is out of order')
        previous = target
    if not subset or set(known).difference(range(len(subset))):
        raise ValueError('Missing glyphs in the web subset')


def latin_inputs(codepoints):
    """Include the styled letter and digit inputs of this particular subset."""
    letters = []
    for cp in sorted(codepoints):
        char = chr(cp)
        base = ud.normalize('NFD', char)
        if char in digits + 'ıȷĲĳﬀﬁﬂﬃﬄ' or (
            base[0] in ascii_letters and all(ud.category(c).startswith('M') for c in base[1:])
        ):
            letters.append(char)
    return ''.join(letters)


def decomposed_latin(text):
    """Keep HarfBuzz cluster indices comparable when one letter takes several scalars."""
    parts = []
    for char in text:
        spelling = ud.normalize('NFD', char)
        # Compare base + mark sequences. Keep singleton symbols such as
        # the Kelvin sign in the run as themselves on both sides.
        parts.append(spelling if len(spelling) > 1 else char)
    return ''.join(parts), [i for i, part in enumerate(parts) for _ in part]


def styled_latin(web, desktop, part, original, samples):
    """Compare styled letters, including their decomposed spellings.

    A subset can shape ệ correctly but stack the marks of e + dot below +
    circumflex differently. Compare both runs to the same desktop reference.
    """
    text = latin_inputs(web.face.unicodes)
    if not text:
        return 0
    forms = [(text, range(len(text)))]
    decomposed, clusters = decomposed_latin(text)
    if decomposed != text:
        forms.append((decomposed, clusters))

    def shape(font, signatures, features, run, indices):
        buf = hb.Buffer()
        buf.add_str(run)
        buf.guess_segment_properties()
        buf.language = 'en'
        hb.shape(font, buf, features)
        return [
            (indices[g.cluster], signatures[g.codepoint], p.x_advance, p.x_offset, p.y_offset)
            for g, p in zip(buf.glyph_infos, buf.glyph_positions, strict=True)
        ]

    count = 0
    for point in samples:
        for font in (web, desktop):
            font.set_variations(dict(zip(AXES, point, strict=True)))
        for number in range(8, 15):
            for level in range(3):
                features = {f'ss{number:02d}': 1, 'ssty': level}
                expected = shape(desktop, original, features, *forms[0])
                for run, indices in forms:
                    actual = shape(web, part, features, run, indices)
                    if actual != expected:
                        cluster = next((x[0] for x, y in zip(actual, expected) if x != y), -1)
                        spelling = 'decomposed' if run != text else 'encoded'
                        raise ValueError(
                            f'Latin shaping differs near {spelling} {text[cluster]!r} '
                            f'with {features} at {point}'
                        )
                    count += len(text)
    return count


def verify(folder, samples=SAMPLES):
    result = dict(fonts={}, samples=samples, web={}, comparisons=0)
    for italic, name in VF.items():
        ref = f'variable/{name}'
        source = folder / ref
        result['fonts'][ref] = sha(source)
        desktop = open_font(source)
        original = signatures(desktop, samples)
        with TTFont(source, lazy=True) as tt:
            lookup = tt.getReverseGlyphMap()
            replacements = {
                x['tag']: {lookup[a]: lookup[b] for a, b in single_mapping(tt, x['tag']).items()}
                for x in adapter_specs()
            }
        for rel, tag in subsets(italic):
            path = folder / rel
            result['fonts'][rel] = sha(path)
            web = harfbuzz_font(path)
            if web.face.upem != desktop.face.upem or not web.face.glyph_count:
                raise ValueError(f'Unexpected units or glyph count in {path}')
            try:
                ids, variation_pairs = encoded(web, desktop, replacements.get(tag, {}))
                part = signatures(web, samples)
                if tag is None and rel.startswith('mathwebfonts/') and original != part:
                    raise ValueError('The complete mathematical webfont differs from the TTF')
                compare(original, part, ids)
                latin = styled_latin(web, desktop, part, original, samples) if tag is None else 0
            except ValueError as exc:
                raise ValueError(f'{path.name} · {exc}') from exc
            result['web'][rel] = dict(
                source=ref,
                preset=tag,
                glyphs=len(part),
                codepoints=len(web.face.unicodes),
                variation_pairs=variation_pairs,
                comparisons=len(samples) * len(part),
                styled_latin=latin,
            )
            result['comparisons'] += len(samples) * len(part)
            print(f'{path.name} · {len(part)} glyphs · {len(samples)} settings', flush=True)
            del web
    for ref, digest in result['fonts'].items():
        if sha(folder / ref) != digest:
            raise ValueError(f'File changed during verification of {ref}')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--out', type=Path, default=ROOT / 'build/review/web.json')
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.unlink(missing_ok=True)
    result = verify(args.fonts)
    args.out.write_text(json.dumps(result, indent=2) + '\n')
    print(f"{len(result['web'])} webfonts · {result['comparisons']:,} comparisons")


if __name__ == '__main__':
    main()
