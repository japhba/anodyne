"""Shape open, precomposed, localized and mathematical forms in the release."""

from itertools import product
import hashlib
import json
import os
from pathlib import Path
import sys
import unittest

from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
import pathops
import uharfbuzz as hb
import unicodedata2 as ud

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources'))
import greekstyles
from heros.postscript import production_name
from check import harfbuzz_font
from mathweb import adapter_specs

FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))


def run(font, text, language=None, **options):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    if language:
        buf.language = language
    hb.shape(font, buf, options)
    return [i.codepoint for i in buf.glyph_infos], [p.x_advance for p in buf.glyph_positions]


def stacks():
    for vowel, length, breathing, accent in product(
        'αιυ', '\u0304\u0306', '\u0313\u0314', '\u0300\u0301'
    ):
        yield vowel + length + breathing + accent
    for vowel, length, accent in product('ιυ', '\u0304\u0306', '\u0300\u0301'):
        yield vowel + '\u0308' + length + accent


def theta_gaps(font, gid):
    """Measure the two gaps beside a detached horizontal at its midline."""
    shape = pathops.Path()
    font.draw_glyph_with_pen(gid, shape.getPen())
    shape.simplify(clockwise=True)
    bar = min((c for c in shape.contours if c.clockwise), key=lambda c: c.area)
    _, lo, _, hi = bar.bounds
    y = (lo + hi) / 2
    strip = pathops.Path()
    strip.moveTo(-1000, y - 1)
    strip.lineTo(-1000, y + 1)
    strip.lineTo(2000, y + 1)
    strip.lineTo(2000, y - 1)
    strip.close()
    ink = pathops.op(shape, strip, pathops.PathOp.INTERSECTION)
    # The extra stem in the double-struck form lies to the left of the bowl.
    left, dash, right = sorted(c.bounds for c in ink.contours)[-3:]
    return dash[0] - left[2], right[0] - dash[2]


class Face:
    def __init__(self, path):
        self.path = path
        self.font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
        with TTFont(path, lazy=True) as tt:
            self.order = tt.getGlyphOrder()
            self.cmap = tt.getBestCmap()
            self.revision = tt['head'].fontRevision

    def shape(self, text, language=None, **options):
        gids, _ = run(self.font, text, language, **options)
        return [self.order[i] for i in gids]


class RedesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.faces = [Face(path) for path in sorted((FONTS / 'variable').glob('*.ttf'))]
        if not cls.faces:
            raise RuntimeError('No variable release to test')

    def test_fractional_joins(self):
        # A rounded screenshot can miss a tiny hole in the crossing of a
        # stem with the middle tilde of the superscript l or a rakar.
        cases = {
            'uniAB5E': (900, 87.5, 150, 14),
            'uni024A': (779.84, 65.17, -30.06, 13.02),
            'uni1D71': (800, 100, 0, 72),
            'uni1DD6': (800, 100, 150, 72),
            'uni1DD8': (600, 87.5, -33.333, 14),
            'uni2207.ss09': (800, 90.625, -25, 14),
            'uni0394.ss09': (800, 100, 0, 8),
            'uni03D6.ss14': (100, 71.875, -75, 72),
            'uni03D6.ss14.ssty2': (900, 100, -25, 72),
            'Zpalatalhook': (833.333, 100, 50, 6),
            'uni0291': (100, 75, -66.667, 72),
            'uni02A5': (100, 75, -66.667, 72),
            'uni02A3': (766.667, 62.5, 150, 72),
            'uni1D8B': (900, 62.5, -33.333, 52.667),
            'uni091A094D091B': (600, 100, 0, 72),
            'uni0915094D094D0930': (400, 62.5, -50, 14),
            'uni0958094D094D0930': (300, 62.5, 150, 14),
            'uni091A094D0930': (400, 100, -100, 10),
            'uni091A094D0930093C': (400, 100, -50, 72),
            'uni0939094D092E': (900, 75, 150, 72),
            'uni0932094D0930.MAR': (400, 100, 0, 12),
        }
        for face in self.faces:
            font = face.font
            try:
                for name, point in cases.items():
                    gid = face.order.index(name)
                    signatures = []
                    for loc in ((400, 100, 0, 14), point):
                        font.set_variations(dict(zip(('wght', 'wdth', 'GRAD', 'opsz'), loc)))
                        path = pathops.Path()
                        font.draw_glyph_with_pen(gid, path.getPen())
                        path.simplify(clockwise=True)
                        curves = list(path.contours)
                        self.assertGreater(min(c.area for c in curves), 25, (face.path, name, loc))
                        signatures.append(sorted(c.clockwise for c in curves))
                    self.assertEqual(*signatures, msg=(face.path, name, point))
            finally:
                font.set_variations({})

    def test_equal_coverage(self):
        self.assertEqual(len(self.faces), 2)
        a, b = self.faces
        self.assertEqual(a.cmap.keys(), b.cmap.keys())
        self.assertGreaterEqual(len(a.cmap), 5769)
        for f in self.faces:
            self.assertGreaterEqual(f.revision, 0.799)
            self.assertEqual(len(f.order), len(set(f.order)))
            self.assertLessEqual(max(map(len, f.order)), 31)

    def test_previous_alphabets_remain_addressable(self):
        def sequences(font):
            return {
                (base, selector)
                for table in font['cmap'].tables
                if table.format == 14
                for selector, entries in table.uvsDict.items()
                for base, _ in entries
            }

        archive = ROOT / 'review' / '0.700'
        for face in self.faces:
            style = 'Italic' if 'Italic' in face.path.name else 'Roman'
            previous = json.loads((archive / f'{style}.json').read_text())
            source = archive / previous['variableReference']
            with source.open('rb') as binary:
                self.assertEqual(
                    hashlib.file_digest(binary, 'sha256').hexdigest(), previous['sha256']
                )
            with TTFont(source, lazy=True) as old, TTFont(face.path, lazy=True) as current:
                old_names = [production_name(n) for n in old.getGlyphOrder()]
                self.assertEqual(len(old_names), len(set(old_names)))
                self.assertFalse(set(old_names) - set(face.order), style)
                self.assertFalse(old.getBestCmap().keys() - face.cmap.keys(), style)
                self.assertFalse(sequences(old) - sequences(current), style)
                from verify_pairs import index_drawings

                def tags(tt):
                    return {rec.FeatureTag for rec in tt['GSUB'].table.FeatureList.FeatureRecord}

                self.assertFalse(tags(old) - tags(current), style)
                previous_indices = {production_name(n) for n in index_drawings(old)}
                self.assertFalse(previous_indices - index_drawings(current).keys(), style)

    def test_math_index_outlines(self):
        from verify_pairs import index_drawings, repeated_outlines

        for face in self.faces:
            with TTFont(face.path, lazy=True) as tt:
                groups = index_drawings(tt)
            self.assertTrue(all(len(set(ids)) == 3 for ids in groups.values()))
            try:
                for coords in ({}, dict(wght=900, wdth=62.5, GRAD=150, opsz=6)):
                    face.font.set_variations(coords)
                    self.assertEqual(list(repeated_outlines(face.font, groups)), [], coords)
                    for name in ('aeturnedmod', 'uni02D4', 'uni02D5'):
                        advances = [face.font.get_glyph_h_advance(i) for i in groups[name]]
                        self.assertLess(advances[0], advances[1])
                        self.assertLess(advances[1], advances[2])
            finally:
                face.font.set_variations({})

    def test_mark_class_has_no_spacing_forms(self):
        for face in self.faces:
            with TTFont(face.path, lazy=True) as font:
                classes = font['GDEF'].table.GlyphClassDef.classDefs
                widths = font['hmtx'].metrics
                spacing = [n for n, k in classes.items() if k == 3 and widths[n][0]]
                self.assertEqual(spacing, [], face.path.name)
                for level in (1, 2):
                    suffix = f'.ssty{level}'
                    for n in ('uni1FBE', 'uni1FCD', 'uni1FED'):
                        self.assertEqual(classes[n + suffix], 1)
                        self.assertGreater(widths[n + suffix][0], 0)
                    self.assertEqual(classes['acutecomb' + suffix], 3)

    def test_variants_select_real_drawings(self):
        for f in self.faces:
            for tag, text in [
                ('ss15', 'IlÍĮľĺĲΙΊІЇӀӏꟷ'),
                ('cv03', 'JĴǇǊͿЈᴶ'),
                ('cv04', 'tťŧț'),
                ('cv06', 'ƒ'),
                ('cv07', 'aáàảặậãą'),
                ('cv08', 'φ'),
                ('cv09', 'ϐ'),
                ('hist', 'Ꞙ'),
            ]:
                for c in text:
                    with self.subTest(font=f.path.name, tag=tag, letter=c):
                        default, alt = f.shape(c), f.shape(c, **{tag: 1})
                        self.assertEqual(len(alt), 1)
                        self.assertNotEqual(default, alt)
                        self.assertNotIn('.notdef', alt)
            for tag in ('salt', 'cv05'):
                self.assertEqual(
                    [f.shape('Ŋ', **{tag: i}) for i in range(1, 4)],
                    [[f'Eng.alt{i}'] for i in range(1, 4)],
                )
            self.assertEqual(f.shape('j', smcp=1, salt=1), ['j_sc.salt'])
            self.assertEqual(f.shape('j', smcp=1, cv03=1), ['j.sc'])
            self.assertEqual(f.shape('ѓ', 'mk', smcp=1), f.shape('Ѓ', 'mk', c2sc=1))
            self.assertNotEqual(f.shape('f', 'ee') == f.shape('f'), '-Italic' in f.path.name)

    def test_rhotic_vowels(self):
        for f in self.faces:
            self.assertEqual(f.shape('ǝ˞'), f.shape('ɚ'))
            self.assertNotEqual(f.shape('ǝ'), f.shape('ə'))
            self.assertEqual(len(f.shape('ə˞', ccmp=0)), 2)
        paths = sorted((FONTS / 'static').glob('*.ttf'))
        paths.extend(sorted((FONTS / 'webfonts').glob('*-phonetic.woff2')))
        self.assertEqual(len(paths), 6)
        for path in [f.path for f in self.faces] + paths:
            with self.subTest(font=path.name):
                font = harfbuzz_font(path)
                for text, letter in [('ə˞', 'ɚ'), ('ɜ˞', 'ɝ')]:
                    self.assertIsNotNone(font.get_nominal_glyph(ord(letter)))
                    self.assertEqual(run(font, text), run(font, letter))
                    self.assertEqual(run(font, text + '́'), run(font, letter + '́'))
                self.assertEqual(len(run(font, 'ə ˞')[0]), 3)

    def test_ligatures_and_small_caps(self):
        for f in self.faces:
            for c in 'ﬀﬁﬂﬃﬄﬅﬆ':
                text = 'ſt' if c == 'ﬅ' else ud.normalize('NFKD', c)
                for language in ('en', 'ee'):
                    with self.subTest(font=f.path.name, language=language, letter=c):
                        self.assertEqual(f.shape(text, language, dlig=1), f.shape(c, language))
                        self.assertEqual(
                            f.shape(text, language, smcp=1), f.shape(c, language, smcp=1)
                        )
                        self.assertEqual(len(f.shape(c, language, smcp=1)), len(text))
                        self.assertEqual(len(f.shape(text, language)), len(text))
            self.assertEqual(f.shape('oﬃce', smcp=1), f.shape('OFFICE', c2sc=1))

    def test_contextual_fractions_and_figure_sets(self):
        for f in self.faces:
            self.assertEqual(
                f.shape('12 3/40 A/B', frac=1),
                [
                    'one',
                    'two',
                    'space',
                    'three.numr',
                    'fraction',
                    'four.dnom',
                    'zero.dnom',
                    'space',
                    'A',
                    'slash',
                    'B',
                ],
            )
            self.assertEqual(f.shape('123/4567', frac=1), f.shape('123⁄4567'))
            self.assertEqual(f.shape('1/2 4/5', frac=1, onum=1), f.shape('1⁄2 4⁄5'))
            self.assertEqual(f.shape('32 A/ 5/ B4', frac=1), f.shape('32 A/ 5/ B4'))
            for old, prop in product(range(2), repeat=2):
                opts = {'onum': old, 'pnum': prop}
                base = f.shape('0', **opts)[0]
                self.assertEqual(f.shape('0', **opts, zero=1), [base + '.slash'])
                self.assertEqual(run(f.font, '0', **opts, zero=1)[1], run(f.font, '0', **opts)[1])
            self.assertEqual(f.shape('0\ufe00'), f.shape('0', zero=1))

    def test_greek_length_marks_and_small_caps(self):
        self.assertEqual(len(set(stacks())), 32)
        for f in self.faces:
            for text in stacks():
                base = 'uni' + ''.join(f'{ord(c):04X}' for c in text)
                for seq in (text, ud.normalize('NFC', text)):
                    self.assertEqual(f.shape(seq, 'el'), [base])
                    self.assertEqual(f.shape(seq, 'el', smcp=1), [base + '.sc'])
                    self.assertEqual(f.shape(seq, 'el', smcp=1, ss06=1), [base + '.sc.ss06'])
                    for tag in greekstyles.FEATURES:
                        alt = base + '.' + tag
                        for level in (0, 1, 2):
                            expected = alt + (f'.ssty{level}' if level else '')
                            self.assertEqual(
                                f.shape(seq, 'el', **{tag: 1, 'ssty': level}), [expected]
                            )

    def test_greek_alphabets_keep_their_math_script_sizes(self):
        for f in self.faces:
            for tag in greekstyles.FEATURES:
                for c in greekstyles.ACCENTED_CHARACTERS:
                    for level in (0, 1, 2):
                        opts = {tag: 1, 'ssty': level}
                        views = []
                        for seq in (c, ud.normalize('NFD', c)):
                            # Tonos and oxia have separate Unicode entries
                            # with the same canonical decomposition.
                            selected = seq if len(seq) == 1 else ud.normalize("NFC", seq)
                            target = f'uni{ord(selected):04X}.{tag}'
                            expected = target + (f'.ssty{level}' if level else '')
                            self.assertEqual(f.shape(seq, 'el', **opts), [expected], (seq, opts))
                            ids, adv = run(f.font, seq, 'el', **opts)
                            views.append((adv, f.font.get_glyph_extents(ids[0])))
                        self.assertEqual(views[0], views[1], (c, opts))
                bare = f.shape('ϳ', 'el', dtls=1, **{tag: 1})
                self.assertNotEqual(bare, f.shape('ϳ', 'el', **{tag: 1}))
                self.assertEqual(f.shape('ϳ\u0302', 'el', **{tag: 1})[:1], bare)

    def test_chancery_lowercase_and_capitals(self):
        for f in self.faces:
            letters = [
                chr(u)
                for u in f.cmap
                if ud.name(chr(u), '').removeprefix('MATHEMATICAL ').startswith('SCRIPT ')
                and ud.decomposition(chr(u)).startswith('<font>')
                and chr(u) != 'ℓ'
            ]
            self.assertEqual(len(letters), 52)
            for c in letters:
                chosen = f.shape(c, ss01=1)
                self.assertNotEqual(f.shape(c), chosen, c)
                for j in (1, 2):
                    self.assertEqual(f.shape(c, ss01=1, ssty=j), [chosen[0] + f'.ssty{j}'])
            for c in '𝒾𝒿':
                self.assertEqual(f.shape(c + '\u0302', ss01=1)[:1], f.shape(c, ss01=1, dtls=1))

    def test_mathematical_stems_remain_distinct(self):
        for f in self.faces:
            self.assertEqual(f.shape('𝖨𝗅'), ['u1D5A8', 'u1D5C5'])
            for w, d in product((100, 400, 700, 900), (62.5, 100)):
                f.font.set_variations(dict(wght=w, wdth=d))
                for letters in ('𝖨𝗅', '𝐈𝐥', '𝐼𝑙', '𝑰𝒍'):
                    for level in range(3):
                        ids, _ = run(f.font, letters, ssty=level)
                        self.assertEqual(len(ids), 2)
                        a, b = map(f.font.get_glyph_extents, ids)
                        self.assertGreater(a.width, b.width)
                        self.assertLess(b.y_bearing + b.height, 0)
            f.font.set_variations({})

    def test_upright_math_in_italic_text(self):
        # Codes that used to borrow the sloping text drawing need independent
        # metrics and cuts. Compare both outlines and advance across slants.
        text = ''.join(chr(u) for u in (*range(0x1D5A0, 0x1D5D4), *range(0x1D7E2, 0x1D7EC)))

        def drawings(f, level):
            for gid in run(f.font, text, ssty=level)[0]:
                pen = RecordingPen()
                f.font.draw_glyph_with_pen(gid, pen)
                self.assertTrue(pen.value)
                yield f.font.get_glyph_h_advance(gid), pen.value

        a, b = self.faces
        try:
            for w, d, g, o in ((100, 62.5, -100, 72), (400, 100, 0, 14), (900, 62.5, 150, 6)):
                for f in (a, b):
                    f.font.set_variations(dict(wght=w, wdth=d, GRAD=g, opsz=o))
                    for c, tag in (('𝖩', 'cv03'), ('𝗍', 'cv04'), ('𝖺', 'cv07'), ('𝟢', 'zero')):
                        self.assertNotEqual(f.shape(c), f.shape(c, **{tag: 1}))
                    for c in '𝗂𝗃':
                        self.assertNotEqual(f.shape(c), f.shape(c, dtls=1))
                        self.assertEqual(f.shape(c + '\u0302')[:1], f.shape(c, dtls=1))
                for level in range(3):
                    self.assertEqual(len(run(a.font, text, ssty=level)[0]), 62)
                    for left, right in zip(drawings(a, level), drawings(b, level), strict=True):
                        self.assertEqual(left, right)
        finally:
            a.font.set_variations({})
            b.font.set_variations({})

    def test_capital_theta_stays_distinct_from_its_symbol(self):
        pairs = [('Θϴ', {}), ('Θϴ', {'c2sc': 1})]
        pairs.extend(('Θϴ', {tag: 1}) for tag in greekstyles.FEATURES)
        pairs.extend((s, {}) for s in ('𝚯𝚹', '𝛩𝛳', '𝜣𝜭', '𝝝𝝧', '𝞗𝞡'))
        for f in self.faces:
            try:
                for w, d, g, o in ((100, 62.5, -100, 72), (400, 100, 0, 14), (900, 62.5, 150, 6)):
                    f.font.set_variations(dict(wght=w, wdth=d, GRAD=g, opsz=o))
                    for text, options in pairs:
                        for level in range(3):
                            gids, _ = run(f.font, text, ssty=level, **options)
                            self.assertEqual(len(gids), 2)
                            for i, gid in enumerate(gids):
                                outline = pathops.Path()
                                f.font.draw_glyph_with_pen(gid, outline.getPen())
                                outline.simplify(clockwise=True)
                                count = sum(c.clockwise for c in outline.contours if c.area > 25)
                                self.assertEqual(
                                    count, 2 - i, (text, options, w, d, g, o, level, f.order[gid])
                                )
            finally:
                f.font.set_variations({})

    def test_free_theta_bar_keeps_space_at_both_ends(self):
        from review import AXES, SAMPLES

        for f in self.faces:
            try:
                for point in SAMPLES:
                    f.font.set_variations(dict(zip(AXES, point)))
                    for tag, minimum in [('ss12', 42), ('ss13', 35)]:
                        for level in range(3):
                            gids, _ = run(f.font, 'Θ', ssty=level, **{tag: 1})
                            gaps = theta_gaps(f.font, gids[0])
                            self.assertGreaterEqual(
                                min(gaps), minimum, (f.path.name, tag, level, point, gaps)
                            )
            finally:
                f.font.set_variations({})

    def test_mixed_math_in_plain_text(self):
        for f in self.faces:
            try:
                for w, d, g, o in product(
                    (100, 400, 700, 900), (62.5, 100), (-100, 0, 150), (6, 14, 72)
                ):
                    f.font.set_variations(dict(wght=w, wdth=d, GRAD=g, opsz=o))
                    for letters in (
                        '∑𝑗',
                        '∑𝚥',
                        '∑𝜒',
                        '𝜎∪',
                        '∪𝑟',
                        '𝑥∈',
                        '∈𝜆',
                        '𝑓𝑗',
                        '𝑓𝑓',
                        '𝔔𝚥',
                        '𝒻𝐯',
                    ):
                        gids, adv = run(f.font, letters)
                        self.assertEqual(len(gids), 2)
                        left, right = pathops.Path(), pathops.Path()
                        f.font.draw_glyph_with_pen(gids[0], left.getPen())
                        f.font.draw_glyph_with_pen(
                            gids[1], TransformPen(right.getPen(), (1, 0, 0, 1, adv[0], 0))
                        )
                        common = pathops.op(left, right, pathops.PathOp.INTERSECTION)
                        self.assertLess(common.area, 0.025, (letters, f.path.name, w, d, g, o))
                    for c in '𝑓𝒇':
                        ext = f.font.get_glyph_extents(f.font.get_nominal_glyph(ord(c)))
                        self.assertLess(ext.y_bearing + ext.height, -100)
            finally:
                f.font.set_variations({})

    def test_spacing_and_grade(self):
        for f in self.faces:
            try:
                for w, d, o in ((100, 62.5, 72), (400, 100, 14), (700, 75, 10), (900, 62.5, 6)):
                    for text, options in (
                        ('AVATAR Ångström 012 ⅔', {}),
                        ('IlɣǊЃѲ', {'ss15': 1, 'cv03': 1}),
                        ('𝒜ℋ𝓎𝒻(𝔑) 𝚾𝜆', {'ss01': 1}),
                        ('Ἀἕἄᾠἔᾄῴὑ', {'ss08': 1}),
                    ):
                        rows = []
                        for grade in (-100, 0, 150):
                            f.font.set_variations(dict(wght=w, wdth=d, opsz=o, GRAD=grade))
                            rows.append(run(f.font, text, **options))
                        self.assertEqual(rows[1], rows[0], (w, d, o, text))
                        self.assertEqual(rows[2], rows[0], (w, d, o, text))
                    monospace = '𝙰𝙱𝙸𝚓𝚖𝟶𝟷𝟻'
                    advances = run(f.font, monospace)[1] + run(f.font, 'ἌΊΪᾦω', ss13=1)[1]
                    self.assertEqual(len(set(advances)), 1, (w, d, o, advances))
                    for options in ({'tnum': 1}, {'tnum': 1, 'onum': 1}):
                        self.assertEqual(len(set(run(f.font, '0123456789', **options)[1])), 1)
            finally:
                f.font.set_variations({})

    def test_full_angle_sequences(self):
        for f in self.faces:
            for c in '⟨⟩⟪⟫':
                variants = f.font.get_math_glyph_variants(f.font.get_nominal_glyph(ord(c)), 'ttb')
                self.assertEqual(len(variants), 21 if c in '⟨⟩' else 13)
                sizes = [v.advance for v in variants]
                self.assertEqual(sorted(set(sizes)), sizes)
                self.assertEqual(sizes[-1], 5652 if c in '⟨⟩' else 3768)


class GreekAdapters(unittest.TestCase):
    def test_native_math_length_stacks(self):
        for spec in adapter_specs():
            if not spec.get('greek'):
                continue
            for suffix in ('', '-italic'):
                path = FONTS / 'mathwebfonts' / f'anodyne-math-{spec["suffix"]}{suffix}.woff2'
                font = harfbuzz_font(path)
                for text in stacks():
                    ids = run(font, text, 'el')[0]
                    self.assertEqual(len(ids), 1, (text, path.name))
                    self.assertNotIn(0, ids)
                    self.assertEqual(ids, run(font, ud.normalize('NFC', text), 'el')[0])
                    for j in (1, 2):
                        opt = run(font, text, 'el', ssty=j)[0]
                        self.assertEqual(len(opt), 1)
                        self.assertNotEqual(opt, ids)


if __name__ == '__main__':
    unittest.main()
