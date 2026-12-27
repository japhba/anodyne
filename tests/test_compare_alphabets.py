"""Coverage, feature access and self-contained output of the offline proof."""

import base64
import gzip
import json
from pathlib import Path
import re
import string
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources'))
import compare_alphabets as proof


class AlphabetProofTests(unittest.TestCase):
    def test_every_hand_and_level_has_matching_letters_and_features(self):
        data = proof.configuration()
        points, tags = proof.selection(data)
        self.assertEqual(len(data['hands']), 7)
        self.assertEqual({key for key, _, _ in data['hands']}, set(proof.HANDS))
        self.assertIn('ss01', tags)
        self.assertTrue(set(map(ord, proof.CHARACTERS)) <= points)
        examples = list(proof.cases(data))
        self.assertEqual(len(examples), 7 * 3 * 5)
        plain = [s for _, t, s in examples if t == proof.LATIN]
        self.assertEqual(len(plain), 7 * 3)
        self.assertEqual(len(proof.ACCENTED), 489)
        self.assertTrue(set('áǘưȷıḯąĲﬀ\u0328\u031b') <= set(data['available']))
        self.assertEqual(sum(t == proof.EXTRA for _, t, _ in examples), 7 * 3)
        self.assertFalse(any('ss01' in s for s in plain))
        for language, text, settings in examples:
            self.assertIn(language, ('el', 'en'))
            self.assertTrue(set(map(ord, text)) <= points)
            self.assertTrue(settings.keys() <= set(tags))
            self.assertIn(settings['ssty'], (0, 1, 2))

    def test_latin_coverage_and_reverse_mapping(self):
        data = proof.configuration()
        for hand, table in data['styles'].items():
            for ch in string.ascii_letters:
                self.assertEqual(data['bases'][table[ch]], ch)
            if hand in ('monospace', 'double-struck'):
                for ch in string.digits:
                    self.assertEqual(data['bases'][table[ch]], ch)

    def test_embedded_data_round_trip(self):
        files = {'NewRoman': b'\0abc', 'OldRoman': b'\xff\x80'}
        template = proof.TEMPLATE.read_text(encoding='utf-8')
        data = {'sample': '</script> Α & Β'}
        page = proof.compose(template, data, files, 'Credit <notice> & terms')
        self.assertNotIn('@@', page)
        self.assertIn('Credit &lt;notice&gt; &amp; terms', page)
        record = re.search(r'<script id="data"[^>]*>(.*?)</script>', page)
        self.assertEqual(json.loads(record.group(1)), data)
        embedded = re.findall(r'data-face="(\w+)">([^<]+)</script>', page)
        self.assertEqual(
            {name: gzip.decompress(base64.b64decode(raw)) for name, raw in embedded}, files
        )
        self.assertNotIn('<script src=', page)
        self.assertNotIn('<link rel="stylesheet"', page)


if __name__ == '__main__':
    unittest.main()
