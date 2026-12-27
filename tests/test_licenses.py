"""Offline checks for the notices distributed with Anodyne and its inputs."""

import hashlib
import json
from pathlib import Path
import sys
import unittest

from fontTools.ttLib import TTFont, newTable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources'))
from build import OFL_URL, font_notices
from check import check_notices


class LicenseTests(unittest.TestCase):
    def test_complete_notices_without_source_cache(self):
        credits, terms = font_notices()
        self.assertEqual(
            credits + '\n\n' + terms, (ROOT / 'OFL.txt').read_text(encoding='utf-8').strip()
        )
        self.assertEqual(OFL_URL, 'https://openfontlicense.org')
        # Keep both Noto Math notices. Its binary and OFL file credit different holders.
        for credit in (
            'notofonts/latin-greek-cyrillic',
            'notofonts/symbols',
            'Copyright 2022 Google LLC. All Rights Reserved.',
            'notofonts/math',
            "Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'",
            'notofonts/bengali',
            'notofonts/thai',
            'Tim Gordon with Reserved Font Name "Lisnoti"',
            'B. Jackowski and J. M. Nowacki',
            'URW++ Nimbus Sans L',
            'B. Jackowski and J.M. Nowacki',
            'Han The Thanh',
            'The OverLyX authors',
        ):
            self.assertIn(credit, credits)
        # Complete OFL 1.1 terms from Lisnoti's Licence.txt, ignoring line wrapping.
        self.assertEqual(
            hashlib.sha256(' '.join(terms.split()).encode()).hexdigest(),
            'a6a755efe849cdba2270ae68af3d8905a4730966f268186850d909bf2afeef59',
        )

    def test_cached_source_notices(self):
        credits, _ = font_notices()
        lock = json.loads((ROOT / 'sources/source-lock.json').read_text())
        for item in lock['files']:
            path = ROOT / 'src' / item['path']
            if not path.exists():
                continue
            with self.subTest(source=item['path']):
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), item['sha256'])
                if path.suffix == '.ttf':
                    with TTFont(path, lazy=True) as font:
                        notices = {n.toUnicode() for n in font['name'].names if n.nameID == 0}
                else:
                    notices = {path.read_text(encoding='utf-8').split('\n\n', 1)[0]}
                self.assertTrue(notices)
                for notice in notices:
                    self.assertTrue(notice.strip())
                    for line in notice.splitlines():
                        self.assertIn(line, credits)

    def test_missing_truncated_and_conflicting_records(self):
        credits, terms = font_notices()
        records = {0: credits, 13: terms, 14: OFL_URL}
        for key, text in records.items():
            with self.subTest(name_id=key):
                names = newTable('name')
                for number, value in records.items():
                    names.setName(value, number, 3, 1, 0x409)
                self.assertEqual(check_notices(names), [])
                names.setName(text[:-1], key, 3, 1, 0x407)
                self.assertTrue(check_notices(names))
                names.getName(key, 3, 1, 0x407).string = b'\xd8\x00'  # unpaired UTF-16 surrogate
                self.assertTrue(check_notices(names))
                names.removeNames(nameID=key)
                self.assertTrue(check_notices(names))

    def test_reserved_names_allowed_in_credits_only(self):
        credits, terms = font_notices()
        names = newTable('name')
        for key, text in {
            0: credits,
            1: 'Anodyne',
            9: 'Tim Gordon (Lisnoti)',
            13: terms,
            14: OFL_URL,
        }.items():
            names.setName(text, key, 3, 1, 0x409)
        self.assertEqual(check_notices(names), [])
        for key in (1, 4, 6, 16, 18, 21, 25):
            for name in ('LISNOTI Regular', 'SourceSans-Bold'):
                with self.subTest(name_id=key, name=name):
                    names.setName(name, key, 3, 1, 0x407)
                    self.assertTrue(check_notices(names))
                    names.removeNames(nameID=key, langID=0x407)

    def test_heros_inputs_are_unmodified(self):
        # The vendored OpenType files are the originals from CTAN TeX Gyre 2.004.
        directory = ROOT / 'sources/heros/texgyreheros'
        expected = {
            'texgyreheros-bold.otf': 'b170162835f4efc288886dd4231406dc47e19b614cf4416836635599d44a7d60',
            'texgyreheros-bolditalic.otf': '166fc6d068d9c9974281555cb3d730365537a9b676ab269bb5163f5a75496505',
            'texgyreheros-italic.otf': '6473df7fa107b3fb4be38973710afe22b0640c2ac076d5337cf126bed9aa108c',
            'texgyreheros-regular.otf': '6ae1a09d5a940367b7aaaa91ee8bd8a2c333bfe193e7096e23f931357d62081f',
            'texgyreheroscn-bold.otf': 'ba3b1a5915994b4186d0debe81ed0a45f482fde1750a7bc59b4649f505e4c627',
            'texgyreheroscn-bolditalic.otf': 'af68d9d2e51c756a7b3ea05bbfc8501d561cbab7efd1c57da4202daf92b693e9',
            'texgyreheroscn-italic.otf': 'bbafd5028dd4631d5320ee8c3caafccf34548dff79496f5373596ef164ada288',
            'texgyreheroscn-regular.otf': '1ecf653e4245d8e95e913fa43e3cf7cc8f25e2ff03ba16df7db1a9e83a401a7a',
        }
        self.assertEqual(
            {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.glob('*.otf')},
            expected,
        )


if __name__ == '__main__':
    unittest.main()
