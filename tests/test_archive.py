"""Prevent a new font archive from carrying reports from another build."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources'))
import archive
from build import VF


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.build = self.root / 'build'
        self.fonts = self.root / 'fonts'
        self.roman = self.fonts / 'variable' / VF[False]
        self.italic = self.fonts / 'variable' / VF[True]
        self.roman.parent.mkdir(parents=True)
        self.roman.write_bytes(b'Roman')
        self.italic.write_bytes(b'Italic')
        bind = patch.object(archive, 'ROOT', self.root)
        bind.start()
        self.addCleanup(bind.stop)

    def report(self, name, data):
        path = self.build / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
        return path

    def files(self):
        return {target for _, target in archive.matching_reports(self.fonts)}

    def test_desktop_specimens_and_impress_widths(self):
        from xml.etree import ElementTree
        from zipfile import ZipFile

        images = (
            'Anodyne-comparison.png', 'Anodyne-joins.png', 'Anodyne-proof.pdf',
            'Anodyne-masters.pdf', 'Anodyne-lowercase.pdf', 'Anodyne-office.odp', 'Anodyne-alphabets.svg',
            'Anodyne-alphabets.pdf',
        )
        sources = ('Anodyne-Impress.conf', 'Anodyne-example.tex')
        for name in images:
            path = self.root / 'images' / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(name.encode())
        for name in sources:
            path = Path('sources/specimen') / name
            (self.root / path.parent).mkdir(parents=True, exist_ok=True)
            (self.root / path).write_bytes((ROOT / path).read_bytes())
        (self.root / 'OFL.txt').write_text('test licence')
        package = self.root / 'desktop.zip'
        with patch.object(archive, 'desktop_files', return_value=[self.roman, self.italic]):
            archive.create_desktop(self.fonts, package)
        with ZipFile(package) as z:
            self.assertTrue(set(images + sources).issubset(z.namelist()))
            self.assertIn(b'Anodyne-Impress.conf', z.read('INSTALL.txt'))
            config = ElementTree.fromstring(z.read('Anodyne-Impress.conf'))
            patterns = config.findall('selectfont/rejectfont/pattern')
            self.assertEqual(len(patterns), 3)
            self.assertEqual(
                {(p.findtext('patelt[@name="family"]/string'),
                  float(p.findtext('patelt[@name="width"]/double'))) for p in patterns},
                {('Anodyne', value) for value in (62.5, 75.0, 87.5)},
            )

    def test_per_font_and_global(self):
        self.report('review/Roman-viewer.json', {'sha256': archive.sha(self.roman)})
        self.report('review/Italic-masters.json', {'sha256': archive.sha(self.italic)})
        self.report(
            'qa.json',
            {
                'files': [
                    {'file': str(f), 'sha256': archive.sha(f)} for f in (self.roman, self.italic)
                ]
            },
        )
        self.assertEqual(
            self.files(),
            {
                'validation/Roman-viewer.json',
                'validation/Italic-masters.json',
                'validation/qa.json',
            },
        )
        self.roman.write_bytes(b'A new version')
        self.assertEqual(self.files(), {'validation/Italic-masters.json'})

    def test_demo_measurements_follow_controls_and_fonts(self):
        from verify_demo import inputs
        for name in ('index.html', 'assets/math-variants.json', 'assets/anodyne-ui.woff2', 'assets/vendor/math.js',
                     'review/Roman.tsv', 'review/Italic.tsv', 'fonts/webfonts/test.css'):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name)
        data = {'inputs': inputs(self.root, self.fonts)}
        browsers = ('chromium', 'firefox', 'webkit')
        for browser in browsers:
            self.report(f'review/controls-{browser}.json', data)
        self.assertEqual(self.files(), {f'validation/controls-{b}.json' for b in browsers})
        for name in ('index.html', 'assets/vendor/math.js', 'assets/anodyne-ui.woff2',
                     'fonts/webfonts/test.css', self.italic):
            path = self.root / name
            original = path.read_bytes()
            path.write_bytes(b'changed')
            self.assertEqual(self.files(), set())
            path.write_bytes(original)

    def test_static_comparison_requires_six_matching_inputs(self):
        static = self.fonts / 'static'
        static.mkdir()
        for name in ('Regular', 'Bold', 'Italic', 'BoldItalic'):
            (static / (name + '.ttf')).write_bytes(name.encode())
        hashes = {
            f.relative_to(self.fonts).as_posix(): archive.sha(f)
            for f in self.fonts.glob('*/*.ttf')
        }
        self.report('review/instances.json', {'fonts': hashes})
        self.assertEqual(self.files(), {'validation/instances.json'})
        (static / 'Bold.ttf').write_bytes(b'Another bold')
        self.assertEqual(self.files(), set())

    def test_web_comparison_tracks_the_variable_and_web_files(self):
        web = self.fonts / 'webfonts/example.woff2'
        web.parent.mkdir()
        web.write_bytes(b'Web')
        hashes = {
            f.relative_to(self.fonts).as_posix(): archive.sha(f)
            for f in (web, self.roman, self.italic)
        }
        self.report('review/web.json', {'fonts': hashes})
        self.assertEqual(self.files(), {'validation/web.json'})
        web.write_bytes(b'Changed')
        self.assertEqual(self.files(), set())

    def test_failed_or_replaced_bakery_report(self):
        path = self.report('fontbakery/variable.json', {'sections': []})
        row = {
            'fonts': {p.name: archive.sha(p) for p in (self.roman, self.italic)},
            'report_sha256': archive.sha(path),
        }
        self.report('fontbakery/summary.json', {'cohorts': {'variable': row}})
        self.assertEqual(
            self.files(),
            {'validation/fontbakery/summary.json', 'validation/fontbakery/variable.json'},
        )
        path.write_text('{}')
        self.assertFalse(self.files())
        path.unlink()
        self.assertFalse(self.files())

    def test_offline_alphabet_proof_tracks_old_and_new_fonts_and_template(self):
        from compare_alphabets import inputs

        for name in ('OFL.txt', 'assets/math-variants.json', 'sources/specimen/alphabets.html',
                     'sources/compare_alphabets.py', 'review/0.700/Anodyne-Roman.ttf.bin',
                     'review/0.700/Anodyne-Italic.ttf.bin'):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name)
        proof = self.build / 'dist/Anodyne-alphabets.html'
        proof.parent.mkdir(parents=True)
        proof.write_text('standalone')
        self.report('dist/Anodyne-alphabets.json', {
            'inputs': inputs(self.root, self.fonts), 'sha256': archive.sha(proof),
        })
        expected = {'proofs/Anodyne-alphabets.html', 'validation/Anodyne-alphabets.json'}
        self.assertEqual(self.files(), expected)
        for path in (proof, self.italic, self.root / 'sources/specimen/alphabets.html',
                     self.root / 'review/0.700/Anodyne-Roman.ttf.bin'):
            saved = path.read_bytes()
            path.write_bytes(b'changed')
            self.assertFalse(self.files())
            path.write_bytes(saved)
        path.unlink()
        self.assertFalse(self.files())

    def test_printable_proofs_match_both_faces_and_their_notes(self):
        static = self.fonts / 'static/Anodyne-Regular.ttf'
        static.parent.mkdir()
        static.write_bytes(b'labels')
        notes = self.root / 'review'
        notes.mkdir()
        expected = {}
        for file in ('Roman.tsv', 'Italic.tsv', 'Notes.tsv'):
            (notes / file).write_text(file)
            expected[file] = archive.sha(notes / file)
        (self.build / 'dist').mkdir(parents=True)
        (self.root / 'images').mkdir()
        for key in ('masters', 'glyphs'):
            path = self.build / f'dist/Anodyne-{key}.pdf'
            path.write_bytes(b'sheets')
            (self.root / 'images' / path.name).write_bytes(path.read_bytes())
            self.report(
                f'dist/Anodyne-{key}.json',
                {
                    'sources': {
                        'Roman': archive.sha(self.roman),
                        'Italic': archive.sha(self.italic),
                    },
                    'labels': archive.sha(static),
                    'sha256': archive.sha(path),
                    'inventory': expected,
                },
            )
        master = 'validation/Anodyne-masters.json'
        self.assertEqual(
            self.files(), {master, 'validation/Anodyne-glyphs.json', 'proofs/Anodyne-glyphs.pdf'}
        )
        (notes / 'Notes.tsv').write_text('revision')
        self.assertEqual(self.files(), {master})
        static.write_bytes(b'different labels')
        self.assertFalse(self.files())

    def test_formula_checks_only_travel_with_matching_proofs(self):
        rel = 'proofs/Thin/proof.pdf'
        pdf = self.build / rel
        pdf.parent.mkdir(parents=True)
        pdf.write_bytes(b'proof')
        self.report(
            'proofs/formula-checks.json',
            [
                {
                    'source_sha256': archive.sha(self.roman),
                    'pdf': rel,
                    'pdf_sha256': archive.sha(pdf),
                }
            ],
        )
        self.assertEqual(self.files(), {rel, 'validation/proofs/formula-checks.json'})
        self.roman.write_bytes(b'A new version')
        self.assertFalse(self.files())
        self.roman.write_bytes(b'Roman')
        pdf.write_bytes(b'Another proof')
        self.assertFalse(self.files())


if __name__ == '__main__':
    unittest.main()
