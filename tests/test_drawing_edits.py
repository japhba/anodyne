"""Final-master UFOs must roundtrip and actually feed the drawing pass."""

from dataclasses import replace
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.ttLib import TTFont
from fontTools.ufoLib import UFOFileStructure
import numpy as np
from ufoLib2 import Font

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))
sys.path.insert(0, str(ROOT / 'sources'))
import drawings
from alphabet import draw, Recipe
from editing import Drawing, Edits, master_id
from lattice import GRID, Masters
from postscript import drawing_names


class MasterEditTests(unittest.TestCase):
    def setUp(self):
        self.data = Masters.from_cubics([draw(Recipe('H'), m) for m in GRID])
        self.edits = Edits()

    def test_edit_is_isolated_and_requires_compatible_topology(self):
        m = self.data
        original = Drawing.from_masters(m, 0)
        points = list(original.points)
        points[1] = (points[1][0] + 2, points[1][1])
        self.edits.by_name['H'][0] = replace(original, points=tuple(points))
        changed = self.edits.apply('H', m)
        self.assertIsNot(changed, m)
        self.assertEqual(changed.coords[0, 1, 0], m.coords[0, 1, 0] + 2)
        np.testing.assert_array_equal(changed.coords[1:], m.coords[1:])
        self.assertIs(self.edits.apply('other', m), m)
        self.edits.by_name['H'][0] = replace(original, flags=b'')
        with self.assertRaisesRegex(ValueError, 'incompatible'):
            self.edits.apply('H', m)

    def test_grade_cannot_change_advances(self):
        original = Drawing.from_masters(self.data, 0)
        self.edits.by_name['H'][0] = replace(original, width=original.width + 5)
        with self.assertRaisesRegex(ValueError, 'Grade drift'):
            self.edits.apply('H', self.data)
        for i in (3, 6):
            row = Drawing.from_masters(self.data, i)
            self.edits.by_name['H'][i] = replace(row, width=row.width + 5)
        result = self.edits.apply('H', self.data)
        np.testing.assert_array_equal((result.width - self.data.width).nonzero()[0], [0, 3, 6])

    def test_composite_translation_and_order(self):
        parts = ('H', 'acutecomb')
        m = Masters(np.tile([[[0, 0], [22, 615]]], (len(GRID), 1, 1)), self.data.width, (), b'')
        row = Drawing.from_masters(m, 4, parts)
        self.edits.by_name['Hacute'][4] = replace(row, points=((0, 0), (26, 610)))
        result = self.edits.apply('Hacute', m, parts)
        self.assertEqual(tuple(result.coords[4, 1]), (26, 610))
        with self.assertRaisesRegex(ValueError, 'component'):
            self.edits.apply('Hacute', m, tuple(reversed(parts)))


class DrawingProjectTests(unittest.TestCase):
    def test_complete_alphabet_with_optical_and_combining_forms(self):
        for italic in (True, False):
            with TTFont(FONTS / 'variable' / drawings.VF[italic], lazy=True) as f:
                names = set(drawings.choose(f, hands=['script', 'chancery']))
                self.assertIn('u1D49C', names)
                self.assertIn('u1D49C.uv001.ssty2', names)
                self.assertIn('uni03B1.ss08.ssty1', names)
                self.assertIn('mark.0308.ss14.ssty2', names)
                self.assertNotIn('u1D504', names)
                self.assertNotIn('a', names)
                with self.assertRaisesRegex(ValueError, 'Unknown hands'):
                    drawings.choose(f, hands=['missing'])

    def test_selects_all_substitution_kinds(self):
        for italic in (True, False):
            with TTFont(FONTS / 'variable' / drawings.VF[italic], lazy=True) as f:
                choices = set(
                    drawings.choose(f, chars='fiﬀŊ45/', features=('dlig', 'smcp', 'cv05', 'frac'))
                )
                self.assertLessEqual(
                    {'fi', 'f_f', 'f.sc', 'i.sc', 'Eng.alt3', 'four.numr', 'five.dnom', 'fraction'},
                    choices,
                )
                self.assertNotIn('g', choices)
                greek = drawings.choose(f, chars='α', features=('ss08', 'ssty'))
                self.assertEqual(len(greek), 6)
                self.assertIn('uni03B1.ss08.ssty2', greek)
                mixed = drawings.choose(f, chars='ÁCα', features=('ss10', 'ssty'))
                self.assertLessEqual(
                    {'A', 'acutecomb', 'u1D504', 'u1D504.ssty1', 'uni212D.ssty2', 'uni03B1.ss10'},
                    set(mixed),
                )
                for name in ('uni03B1.anodyne.grk.script.ssty2', 'uni03B1.ss08.ssty2'):
                    self.assertEqual(drawings.choose(f, names=[name]), ['uni03B1.ss08.ssty2'])
                forms = drawings.choose(f, group='alphabets', chars='ﬀ')
                self.assertGreater(len(forms), 1700)
                self.assertIn('uni03F3.ss14', forms)
                with self.assertRaisesRegex(ValueError, 'GSUB features'):
                    drawings.choose(f, chars='A', features=('abcd',))

    def test_packed_project_preserves_mark_offsets(self):
        font = FONTS / 'variable' / drawings.VF[True]
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / 'working'
            edits = Path(directory) / 'edits'
            path = drawings.export(
                font, project, chars='αἄ', features=('ss08', 'ssty'), packed=True
            )
            self.assertEqual(len(list(project.glob('*.ufoz'))), 72)
            self.assertEqual(drawings.collect(font, path, folder=edits), {})
            doc = DesignSpaceDocument.fromfile(path)
            # Shift only the accent of the second index in one master.
            # Import the production names and rebuild using the design keys.
            name = 'uni1F04.ss08.ssty2'
            key = 'uni1F04.anodyne.grk.script.ssty2'
            components = ('uni03B1.anodyne.grk.script.ssty2', 'mark.0313.0301.greek.script.ssty2')
            index = 27
            with Font.open(doc.sources[index].path, lazy=False) as ufo:
                mark = ufo[name].components[1]
                mark.transformation = mark.transformation.translate(2, 0)
                ufo.save(overwrite=True, structure=UFOFileStructure.ZIP)
            changed = drawings.collect(font, path, folder=edits, save=True)
            self.assertEqual(changed, {master_id(GRID[index]): [name]})
            overrides = Edits.read(True, edits)
            overrides.bind(drawing_names([key, *components]))
            with TTFont(font, lazy=True) as f:
                baseline = Masters.from_font(f, name)
            recovered = overrides.apply(key, baseline, components)
            delta = recovered.coords - baseline.coords
            self.assertEqual(np.count_nonzero(delta), 1)
            self.assertEqual(delta[index, 1, 0], 2)
            doc.lib[drawings.KEY]['style'] = 'Roman'
            doc.write(path)
            wrong = Path(directory) / 'other-slant'
            with self.assertRaisesRegex(ValueError, 'style in the project'):
                drawings.collect(font, path, folder=wrong, save=True)
            self.assertFalse(wrong.exists())

    def test_rollback_restores_previously_saved_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            stage = root / 'stage'
            stage.mkdir()
            staged = {root / n: stage / n for n in ('existing.ufo', 'new.ufo', 'last.ufo')}
            for old, new in staged.items():
                if old.name != 'new.ufo':
                    old.mkdir()
                    (old / 'note').write_text('before')
                new.mkdir()
                (new / 'note').write_text('after')
            rename = Path.replace

            def reject_last(p, dest):
                if p == stage / 'last.ufo':
                    raise OSError('disk error')
                return rename(p, dest)

            with patch.object(Path, 'replace', reject_last), self.assertRaises(OSError):
                drawings.replace_sources(staged, stage)
            for path in staged:
                if path.name == 'new.ufo':
                    self.assertFalse(path.exists())
                else:
                    self.assertEqual((path / 'note').read_text(), 'before')

    def test_edited_ufo_becomes_a_verified_partial_source(self):
        font = FONTS / 'variable' / drawings.VF[False]
        if not font.is_file():
            self.skipTest('Build the release first')
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / 'working'
            edits = Path(directory) / 'source-edits'
            path = drawings.export(font, project, chars='Hö ', names=['I.serif'])
            doc = DesignSpaceDocument.fromfile(path)
            self.assertEqual(len(doc.sources), 72)
            self.assertEqual(doc.map_forward({'Weight': 700})['Weight'], 705)
            self.assertEqual(drawings.collect(font, path, folder=edits), {})
            with self.assertRaises(FileExistsError):
                drawings.export(font, project, chars='H')
            with TTFont(font) as f:
                masters = Masters.from_font(f, 'H')
            target = Path(doc.sources[0].path)
            with Font.open(target, lazy=False) as ufo:
                ufo['H'].contours[0].points[0].x += 2
                ufo.save(overwrite=True)
            result = drawings.collect(font, path, folder=edits)
            self.assertEqual(result, {master_id(GRID[0]): ['H']})
            self.assertFalse(edits.exists())
            drawings.collect(font, path, folder=edits, save=True)
            overrides = Edits.read(False, edits)
            data = overrides.apply('H', masters)
            self.assertEqual(data.coords[0, 0, 0], masters.coords[0, 0, 0] + 2)
            self.assertEqual(set(overrides.by_name), {'H'})
            np.testing.assert_array_equal(masters.coords[1:], data.coords[1:])
