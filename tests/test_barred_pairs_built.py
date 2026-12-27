"""Check the fit under projecting capitals and beside upright fences."""

import os
from pathlib import Path
import sys
import unittest

import pathops
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources'))
from review import AXES, SAMPLES

FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))
UNDER_BAR = {
    'el': 'Γαλλία Γιάννης Για Γραφή Γάλα Τιμή Τόπος Υπόθεση',
    'ru': 'Группа Город Тихо Украина',
    'uk': 'Ґрунт',
    'kk': 'Үміт',
}
WORDS = {
    **UNDER_BAR,
    'el': UNDER_BAR['el'] + ' Γλώσσα Γύρω Τίτλος Τώρα Υγεία',
    'ru': UNDER_BAR['ru'] + ' Тётя Го́род Гу́сь',
    'sr': 'Углед Управа Уторак Гг Гп Гт Го̑л Гу̏ска',
    'mk': 'Утро Управа Ѓорѓи',
    'bg': 'Гъ̀би Гъ́лъб Тъ̀жен',
    'vi': 'Tấm Tết Tối Tổ Tâm Tầm Tốc Tình Thật đế Tắm',
    'de': '[„Grüße“] („Töne“)',
    'en': '[“Why?”] (“Yes!”) {‘Time’}',
}


def shape(font, text, lang, kern=True):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = lang
    hb.shape(font, buf, {'kern': kern})
    return list(zip(buf.glyph_infos, buf.glyph_positions, strict=True))


def adjustment(font, text, lang):
    plain = shape(font, text, lang, kern=False)
    return shape(font, text, lang)[0][1].x_advance - plain[0][1].x_advance


class BarredPairTests(unittest.TestCase):
    def faces(self, kind):
        files = sorted((FONTS / kind).glob('*.ttf'))
        self.assertTrue(files, f'No {kind} fonts to test')
        for path in files:
            yield path.name, hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))

    def test_initial_pairs(self):
        for kind in ('variable', 'static'):
            for name, font in self.faces(kind):
                for lang, words in UNDER_BAR.items():
                    for word in words.split():
                        self.assertLess(adjustment(font, word, lang), 0, (name, word))
                # Tonos must leave more room than the bare vowel.
                self.assertGreater(
                    adjustment(font, 'Γάλα', 'el'), adjustment(font, 'Γαλλία', 'el'), name
                )
                if 'Italic' in name:
                    for lang in ('sr', 'mk'):
                        for pair in ('Гг', 'Гп', 'Гт'):
                            self.assertNotEqual(
                                shape(font, pair, lang)[1][0].codepoint,
                                shape(font, pair, 'ru')[1][0].codepoint,
                                (name, lang, pair),
                            )
                            self.assertGreater(
                                adjustment(font, pair, lang),
                                adjustment(font, pair, 'ru'),
                                (name, lang, pair),
                            )
                    for pair in ('[„', '(„', '”]', '”)'):
                        self.assertGreater(adjustment(font, pair, 'de'), 0, (name, pair))
                self.assertEqual(adjustment(font, '——', 'en'), 0, name)

    def test_stacked_accents(self):
        for name, font in self.faces('variable'):
            for loc in ((700, 62.5, 150, 14), (400, 100, 150, 6), (400, 62.5, 150, 6)):
                font.set_variations(dict(zip(AXES, loc)))
                for word in ('Tấm', 'Tết', 'Tối'):
                    first, second = shape(font, word, 'vi')[:2]
                    bar, vowel = pathops.Path(), pathops.Path()
                    font.draw_glyph_with_pen(first[0].codepoint, bar.getPen())
                    font.draw_glyph_with_pen(second[0].codepoint, vowel.getPen())
                    # The ink must still clear the bar with a 10-unit margin.
                    bar.stroke(20, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
                    bar.convertConicsToQuads(0.1)
                    x = first[1].x_advance + second[1].x_offset - first[1].x_offset
                    vowel = vowel.transform(1, 0, 0, 1, x, second[1].y_offset - first[1].y_offset)
                    area = pathops.op(bar, vowel, pathops.PathOp.INTERSECTION).area
                    self.assertLess(area, 0.025, (name, loc, word))

    def test_grade_and_clearance(self):
        for name, font in self.faces('variable'):
            advances = {}
            for loc in SAMPLES:
                w, d, _, o = loc
                font.set_variations(dict(zip(AXES, loc)))
                for lang, words in WORDS.items():
                    for word in words.split():
                        run = shape(font, word, lang)
                        key = w, d, o, lang, word
                        detail = name, loc, lang, word
                        widths = [p.x_advance for _, p in run]
                        self.assertEqual(widths, advances.setdefault(key, widths), detail)
                        self.check_clearance(font, run, detail)

    def check_clearance(self, font, run, detail):
        # A stress mark can reach the preceding capital
        # even when its own base clears the projecting bar.
        drawn = []
        x = 0
        for info, pos in run:
            self.assertNotEqual(info.codepoint, 0, detail)
            path = pathops.Path()
            font.draw_glyph_with_pen(info.codepoint, path.getPen())
            path = path.transform(1, 0, 0, 1, x + pos.x_offset, pos.y_offset)
            for cluster, prev in drawn:
                if cluster == info.cluster or prev.bounds[2] <= path.bounds[0]:
                    continue
                overlap = pathops.op(prev, path, pathops.PathOp.INTERSECTION)
                self.assertLess(overlap.area, 0.025, detail)
            drawn.append((info.cluster, path))
            x += pos.x_advance


if __name__ == '__main__':
    unittest.main()
