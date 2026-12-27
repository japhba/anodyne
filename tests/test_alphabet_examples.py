"""Ordinary text must stay editable and copyable in the alphabet examples."""

import re
import shutil
import subprocess
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / 'images'
TAGS = [f'ss{i:02d}' for i in range(8, 15)]


class AlphabetExamples(unittest.TestCase):
    def test_editable_svg(self):
        svg = ET.parse(IMAGES / 'Anodyne-alphabets.svg')
        samples = {
            'latin': 'Algebra',
            'greek': 'Θεώρημα',
            'level0': 'Aβ',
            'level1': 'Aβ',
            'level2': 'Aβ',
        }
        for suffix, word in samples.items():
            cells = [
                el for el in svg.findall('.//{*}text') if el.get('id', '').endswith('-' + suffix)
            ]
            self.assertEqual(len(cells), len(TAGS))
            for cell, tag in zip(cells, TAGS, strict=True):
                self.assertEqual(''.join(cell.itertext()), word)
                features = re.findall(r"'(ss\d\d|ssty)' (\d)", cell.get('style'))
                extra = [('ssty', suffix[-1])] if suffix in ('level1', 'level2') else []
                self.assertEqual(features, [(tag, '1'), *extra])

    def test_impress_columns_share_the_set(self):
        with ZipFile(IMAGES / 'Anodyne-office.odp') as slides:
            tree = ET.fromstring(slides.read('content.xml'))
        style = '{urn:oasis:names:tc:opendocument:xmlns:style:1.0}'
        text = '{urn:oasis:names:tc:opendocument:xmlns:text:1.0}'
        fo = '{urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0}'
        styles = {
            s.get(style + 'name'): s.find(style + 'text-properties')
            for s in tree.iter(style + 'style')
        }
        pages = tree.findall('.//{*}page')
        self.assertEqual(len(pages), 5)
        for slide, slant in zip(pages[1:3], ('normal', 'italic'), strict=True):
            for word in ('Ag Blue Wxyz', 'ΔΘΞ ἄλφα βγ φω'):
                spans = [s for s in slide.iter(text + 'span') if ''.join(s.itertext()) == word]
                self.assertEqual(len(spans), len(TAGS))
                for span, tag in zip(spans, TAGS, strict=True):
                    settings = styles[span.get(text + 'style-name')]
                    self.assertEqual(settings.get(style + 'font-name'), 'Anodyne:' + tag)
                    self.assertEqual(settings.get(fo + 'font-style'), slant)

    def test_latex_uses_both_input_methods(self):
        tex = (ROOT / 'sources/specimen/Anodyne-example.tex').read_text(encoding='utf-8')
        self.assertIn(r'$#2{A B C\,a b c}$', tex)
        self.assertIn(r'\addfontfeatures{StylisticSet=#3}ABC abc · ΔΘΞ αβ', tex)
        rows = re.findall(r'\\hand\{[^}]+\}\{\\(sym\w+)\}\{(\d+)\}', tex)
        self.assertEqual([f'ss{int(n):02d}' for _, n in rows], TAGS)
        self.assertIn(('symfrak', '10'), rows)

    @unittest.skipUnless(shutil.which('pdftotext'), 'PDF extraction needs pdftotext')
    def test_pdf_preserves_plain_letters(self):
        text = subprocess.check_output(
            ['pdftotext', '-enc', 'UTF-8', '-layout', IMAGES / 'Anodyne-alphabets.pdf', '-']
        ).decode('utf-8')
        self.assertNotIn('\ufffd', text)
        self.assertEqual(text.count('Algebra'), 7)
        self.assertEqual(text.count('Θεώρημα'), 7)
        self.assertEqual(text.count('Aβ'), 21)


if __name__ == '__main__':
    unittest.main()
