"""Preserve first advances and overlapping pairs when pinning a TeX face."""

from io import BytesIO
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
import uharfbuzz as hb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'sources'))
import static_kerning as packing


def fixture(after="", extra=None):
    # A and V occur on both sides. One extra class has no spacing at all
    # after A. Class 0 contains, among other things, period and space.
    letters = ['A', 'V', 'o', 'period', 'space'] + [f'g{i}' for i in range(110)]
    glyphs = ['.notdef'] + letters
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(glyphs)
    fb.setupCharacterMap(
        dict(zip(map(ord, 'AVo. '), letters[:5]))
        | {0xE000 + i: n for i, n in enumerate(letters[5:])}
        | (extra or {})
    )
    fb.setupGlyf({name: TTGlyphPen(None).glyph() for name in glyphs})
    fb.setupHorizontalMetrics({name: (600, 0) for name in glyphs})
    fb.setupHorizontalHeader(ascent=800, descent=-200)
    fb.setupNameTable({'familyName': 'Sample', 'styleName': 'Regular'})
    fb.setupOS2()
    fb.setupPost()
    feature = '''
    @a = [A %s];
    @v = [V %s];
    feature kern {
        lookupflag IgnoreMarks;
        pos @a @v -55;
        pos @a @a 40;
        pos @v @a -45;
        pos @v [o] -26;
        %s
    } kern;
    ''' % (' '.join(letters[5:60]), ' '.join(letters[60:]), after)
    addOpenTypeFeaturesFromString(fb.font, feature)
    return fb.font


def encoded(font):
    buf = BytesIO()
    font.save(buf)
    return buf.getvalue()


def advances(data, text=None):
    face = hb.Font(hb.Face(data))
    text = text or 'AVAVo..VA AAV.A\ue06d\ue001V\ue000\ue06d\ue001'
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(face, buf, {'kern': True})
    return [p.x_advance for p in buf.glyph_positions]


class StaticKerningTests(unittest.TestCase):
    def test_exhaustive_position_comparison(self):
        from verify_instances import compare_encoded

        def font(data):
            return hb.Font(hb.Face(encoded(data)))

        original = font(fixture())
        self.assertEqual(compare_encoded(original, font(fixture())), 115**2)
        with self.assertRaisesRegex(ValueError, r'U\+006F U\+002E'):
            compare_encoded(original, font(fixture('pos o period -50;')))
        with self.assertRaisesRegex(ValueError, 'encodings differ'):
            compare_encoded(original, font(fixture(extra={0xA0: 'space'})))

    def test_round_trip(self):
        for limit, kind in ((999999, 2), (0, 8)):
            f = fixture()
            before = advances(encoded(f))
            self.assertEqual(before[:5], [545, 555, 545, 574, 600])
            self.assertEqual(before[-3:], [545, 555, 600])
            with patch.object(packing, 'PAIR_LIMIT', limit):
                packing.pack(f)
            data = encoded(f)
            tt = TTFont(BytesIO(data))
            wrapper = tt['GPOS'].table.LookupList.Lookup[0].SubTable[0]
            self.assertEqual(wrapper.ExtensionLookupType, kind)
            self.assertEqual(wrapper.ExtSubTable.Format, 1 if kind == 2 else 2)
            self.assertEqual(advances(data), before)
            self.assertEqual(advances(encoded(tt)), before)

    def test_split_text_and_context(self):
        # The second rule points to a nested lookup after the original
        # classes. Inserting a PairPos shifts both indices.
        f = fixture("pos A' -12 V;")
        before = advances(encoded(f))
        self.assertEqual(before[:5], [533, 555, 533, 574, 600])
        with patch.object(packing, 'TEXT_LIMIT', 100):
            packing.pack(f)
        data = encoded(f)
        tt = TTFont(BytesIO(data))
        gpos = tt['GPOS'].table
        self.assertEqual(gpos.FeatureList.FeatureRecord[0].Feature.LookupListIndex, [0, 1, 2])
        parts = [l.SubTable[0] for l in gpos.LookupList.Lookup[:2]]
        self.assertEqual([s.ExtensionLookupType for s in parts], [8, 2])
        self.assertEqual(set(parts[1].ExtSubTable.Coverage.glyphs), {'A', 'V'})
        self.assertEqual(advances(data), before)
        self.assertEqual(advances(encoded(tt)), before)

    def test_overlapping_text_and_formula_sets(self):
        # The two direct sets share ASCII. Inside each set, exactly one
        # PairPos must apply. A mixed pair still needs the context lookup.
        codepoints = {'Α': 'g1', '𝒜': 'g2', '𝒱': 'g56', '\u00ad': 'g57', '\u200d': 'g58'}
        f = fixture(extra={ord(char): n for char, n in codepoints.items()})
        before = encoded(f)
        groups = 'AVΑ𝒜𝒱\ue005\ue042'
        pairs = ' '.join(
            x + mark + y for x in groups for y in groups for mark in ('', '\u00ad', '\u200d')
        )
        expected = advances(before, pairs)
        with patch.object(packing, 'TEXT_LIMIT', 0), patch.object(packing, 'PAIR_LIMIT', 0):
            packing.pack(f)
        after = encoded(f)
        self.assertEqual(advances(after, pairs), expected)
        lookups = TTFont(BytesIO(after))['GPOS'].table.LookupList.Lookup
        self.assertEqual([x.SubTable[0].ExtensionLookupType for x in lookups[:2]], [8, 2])
        guards = [s.ExtSubTable for s in lookups[0].SubTable if s.ExtSubTable.Format == 3]
        self.assertEqual(len(guards), 2)
        for rule in guards:
            self.assertEqual(rule.PosCount, 0)
            self.assertFalse(set(rule.LookAheadCoverage[0].glyphs) & {'g57', 'g58'})
        self.assertEqual(advances(after, 'A𝒱𝒜Α𝒱'), [545, 555, 640, 545, 600])

    def test_currencies_have_direct_pairs_in_text_and_math(self):
        # LuaTeX base mode reads PairPos but ignores the contextual rules.
        # Its simple lookups should cover €–€, ₣] and the same combinations
        # with other currencies, including ones outside the Latin blocks.
        amounts = '$£¥₣₸₹€₿'
        signs = ']–⌉Γ𝒱'
        extra = {ord(c): f'g{i}' for i, c in enumerate(amounts)}
        extra.update({ord(c): f'g{i + 55}' for i, c in enumerate(signs)})
        f = fixture(extra=extra)
        pairs = ' '.join(x + y + x for x in amounts for y in signs)
        expected = advances(encoded(f), pairs)
        self.assertEqual(expected[:3], [545, 555, 600])
        with patch.object(packing, 'TEXT_LIMIT', 0), patch.object(packing, 'PAIR_LIMIT', 0):
            packing.pack(f)
        self.assertEqual(advances(encoded(f), pairs), expected)
        gpos = f['GPOS'].table
        for record in gpos.FeatureList.FeatureRecord:
            if record.FeatureTag == 'kern':
                feature = record.Feature
                feature.LookupListIndex = [
                    i
                    for i in feature.LookupListIndex
                    if gpos.LookupList.Lookup[i].SubTable[0].ExtensionLookupType == 2
                ]
                feature.LookupCount = len(feature.LookupListIndex)
        self.assertEqual(advances(encoded(f), pairs), expected)

    def test_nested_lookup_is_not_split(self):
        font = fixture("pos A' -12 V;")
        gpos = font['GPOS'].table
        # A context can refer directly to the class lookup. It must remain
        # usable through a single lookup index when it is also in kern.
        gpos.LookupList.Lookup[1].SubTable[0].PosLookupRecord[0].LookupListIndex = 0
        self.assertNotIn(0, packing.text_lookups(gpos))
        before = advances(encoded(font))
        with patch.object(packing, 'TEXT_LIMIT', 100):
            packing.pack(font)
        self.assertEqual(len(gpos.LookupList.Lookup), 3)
        self.assertEqual(advances(encoded(font)), before)

    def test_class_zero_and_overlaps(self):
        part = fixture()['GPOS'].table.LookupList.Lookup[0].SubTable[0]
        self.assertTrue(packing.eligible([part]))
        self.assertFalse(packing.eligible([part, part]))
        from fontTools.otlLib.builder import buildValue

        part.Class1Record[0].Class2Record[0].Value1 = buildValue({'XAdvance': 12})
        self.assertFalse(packing.eligible([part]))

    def test_preserve_other_adjustments_and_flags(self):
        font = fixture()
        lookup = font['GPOS'].table.LookupList.Lookup[0]
        lookup.LookupFlag = 0
        packing.pack(font)
        self.assertEqual(lookup.LookupType, 2)
        lookup.LookupFlag = 8
        lookup.SubTable[0].ValueFormat2 = 4
        packing.pack(font)
        self.assertIs(font['GPOS'].table.LookupList.Lookup[0], lookup)


if __name__ == '__main__':
    unittest.main()
