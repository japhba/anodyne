"""Recognise matching glyphs when the web font omits post names."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'sources'))

from verify_web import compare, decomposed_latin, latin_inputs, subsets


class WebComparisonTests(unittest.TestCase):
    def test_latin_set_inputs(self):
        ordinary = 'AZaz09ȷıĲĳﬀﬁﬂﬃﬄÁǘḯẼƠƯÅ'
        points = set(map(ord, ordinary + '∫𝔄𝔞αβÆØß₫€'))
        self.assertEqual(latin_inputs(points), ''.join(sorted(ordinary)))

    def test_decomposed_letters_retain_their_source_cluster(self):
        forms, clusters = decomposed_latin('AģệứÅKZ')
        self.assertEqual(forms, 'Ag\u0327e\u0323\u0302u\u031b\u0301A\u030aKZ')
        self.assertEqual(clusters, [0, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 5, 6])

    def test_equal_shapes_in_different_roles(self):
        # The second copy is encoded, the first is accessible by substitution.
        compare('AABCBDE', 'ABBDE', {0: 0, 2: 4, 4: 6})
        compare('AABB', 'AB', {0: 1, 1: 2})

    def test_cannot_borrow_a_form_or_drop_a_record(self):
        with self.assertRaisesRegex(ValueError, 'Unmatched glyph'):
            compare('ABCA', 'ABB', {0: 0})
        with self.assertRaisesRegex(ValueError, 'Missing glyphs'):
            compare('ABC', 'AB', {0: 0, 2: 2})

    def test_encoded_form_cannot_use_an_alias_elsewhere(self):
        with self.assertRaisesRegex(ValueError, 'differs'):
            compare('ABCD', 'AC', {0: 0, 1: 1})
        with self.assertRaisesRegex(ValueError, 'out of order'):
            compare('ABAC', 'ABA', {0: 0, 2: 0})

    def test_companions_select_the_same_features_in_both_slants(self):
        for italic in (False, True):
            rows = dict(subsets(italic))
            self.assertEqual(len(rows), 20)
            slant = 'italic' if italic else 'roman'
            for part in ('math-alpha', 'math-letters'):
                self.assertIsNone(rows[f'webfonts/anodyne-{slant}-{part}.woff2'])
            root = 'mathwebfonts/anodyne-math'
            end = '-italic.woff2' if italic else '.woff2'
            self.assertIsNone(rows[root + end])
            self.assertEqual(rows[root + '-chancery' + end], 'ss01')
            self.assertEqual(rows[root + '-upright' + end], 'ss02')
            self.assertEqual(rows[root + '-greek-chancery' + end], 'ss14')
