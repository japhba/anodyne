"""Glyph-name compatibility from 0.700 through the UFO editing workflow."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources'))
sys.path.insert(0, str(ROOT / 'sources/heros'))

from editing import Drawing, Edits
from postscript import drawing_names, production_name


class ProductionNames(unittest.TestCase):
    def test_feature_and_size_are_unambiguous(self):
        names = {
            'uni03B1.anodyne.grk.fraktur': 'uni03B1.ss10',
            'uni03B1030603140301.anodyne.grk.double-struck.ssty2': 'uni03B1030603140301.ss12.ssty2',
            'mark.0306.0314.0301.greek.double-struck.ssty2': 'mark.0306.0314.0301.ss12.ssty2',
            'uni03F3.anodyne.grk.bold-script.dtls.ssty1': 'uni03F3.ss09.dtls.ssty1',
            'uni222B.rtlm.s01.anodyne.upright': 'uni222B.rtlm.s01.upright',
            'iitalicDoubleStruckdotless.ssty2': 'iitalicDoubleStruck.dtls.ssty2',
            'uni03B1': 'uni03B1',
        }
        self.assertEqual(drawing_names(names), {v: k for k, v in names.items()})
        for name in names.values():
            self.assertEqual(production_name(name), name)

    def test_invalid_or_duplicate_names_do_not_escape(self):
        with self.assertRaisesRegex(ValueError, 'shared'):
            drawing_names(['uni03B1.anodyne.grk.script', 'uni03B1.ss08'])
        for name in ('-invalid', '0bad', 'j' * 32):
            with self.assertRaisesRegex(ValueError, 'Invalid'):
                drawing_names([name])

    def test_composite_edits_reach_source_components(self):
        base = 'uni03B1.anodyne.grk.bold-fraktur'
        accent = 'mark.0301.greek.bold-fraktur'
        alpha_tonos = 'uni03AC.anodyne.grk.bold-fraktur'
        names = drawing_names([base, accent, alpha_tonos])
        edits = Edits()
        item = Drawing(630, ((0, 0), (50, 200)), (), b'', ('uni03B1.ss11', 'mark.0301.ss11'))
        edits.by_name['uni03AC.ss11'][4] = item
        edits.bind(names)
        self.assertEqual(set(edits.by_name), {alpha_tonos})
        bound = edits.by_name[alpha_tonos][4]
        self.assertEqual(bound.components, (base, accent))
        self.assertEqual(bound.points, item.points)
        edits.by_name['uni03AC.ss11'][4] = item
        with self.assertRaisesRegex(ValueError, 'Conflicting aliases'):
            edits.bind(names)
