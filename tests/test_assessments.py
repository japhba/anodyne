"""Notes in the glyph review must describe the drawing actually displayed."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'sources'), str(ROOT / 'sources' / 'heros')]
import assessments


class AssessmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notes = assessments.load()

    def linked(self, name, char, *, style='text', variant='', marks=None, root=None, aliases=None):
        comp = None if marks is None else dict(root=root or char, marks=marks)
        spec = dict(style=style, char=char, variant=variant)
        match = assessments.find(self.notes, aliases or {}, name, spec, comp)
        self.assertTrue(match, name)
        return ' '.join(n.text for n in match)

    def test_related_alphabet_and_ligature_notes(self):
        for name, char, style, text in (
            ('Eng', 'Ŋ', 'text', 'cv05'),
            ('uni0250', 'ɐ', 'text', 'turned a'),
            ('arrowdblup', '⇑', 'arrows', 'parallel shafts'),
            ('u1EEF0', '𞻰', 'arabicsigns', 'operator construction'),
            ('ayMatradeva', 'ꣿ', 'devanagari', 'zero advance'),
            ('f_f', 'ﬀ', 'text', 'Join the two f arms'),
        ):
            with self.subTest(name=name):
                self.assertIn(text, self.linked(name, char, style=style, aliases={name: char}))
        local = self.linked('f_f.ss02', 'ﬀ', variant='ewe')
        self.assertIn('gap between the tapered arms', local)
        self.assertNotIn('Join the two f arms', local)

    def test_select_the_visible_greek_signs(self):
        names = {'iotatonos': 'ί'}
        plain = self.linked(
            'iotatonos.sc', 'Ι', style='smallcaps', root='ι', marks=[], aliases=names
        )
        self.assertIn('drops the high signs', plain)
        self.assertNotIn('acute', plain)
        dia = self.linked(
            'uni1FD2.sc', 'Ι', style='smallcaps', root='ι', marks=[('mark.0308.narrow', 'above')]
        )
        self.assertIn('Retain the dots', dia)
        self.assertNotIn('grave', dia)
        below = self.linked('uni1F80.sc', 'Α', style='smallcaps', marks=[('uni0345', 'below')])
        self.assertIn('low iota under the small capital', below)
        self.assertNotIn('eye', below)
        ad = self.linked(
            'uni1F80.sc.ad.ss06',
            'Α',
            style='smallcaps',
            marks=[('uni0313', 'above'), ('uni1FBE', 'adscript')],
        )
        self.assertIn('ss06', ad)
        self.assertIn('Stand the iota', ad)
        self.assertNotIn('low iota', ad)
        upper = self.linked('uni1F88.ad', 'Α', marks=[('uni0313', 'left'), ('uni1FBE', 'adscript')])
        self.assertIn('left of the capital', upper)
        self.assertNotIn('between the feet', upper)
        fixed = self.linked(
            'uni1F88.anodyne.grk.monospace',
            'Α',
            style='monospace',
            marks=[('mark.0313.greek.monospace', 'above'), ('mark.0345.greek.monospace', 'below')],
        )
        self.assertIn('within the monospace advance', fixed)
        self.assertNotIn('Reserve space to the left', fixed)

    def test_dots_follow_the_alphabet(self):
        for style, shape in [
            ('script', 'round dots'),
            ('bold-script', 'round dots'),
            ('double-struck', 'solid round dots'),
            ('monospace', 'square dots'),
            ('fraktur', 'diamonds'),
            ('bold-fraktur', 'diamonds'),
            ('chancery', 'diamonds'),
        ]:
            for size in ('', '.ssty1', '.ssty2'):
                with self.subTest(style=style, size=size):
                    dot = self.linked(
                        f'mark.0308.greek.{style}{size}',
                        '\u0308',
                        style='mark',
                        variant='greek.' + style,
                    )
                    self.assertIn(shape, dot)
                    self.assertNotIn('square text dots', dot)
        self.assertIn(
            'comma-shaped caron',
            self.linked('caron.post', '\u0313', style='mark', variant='compact'),
        )

    def test_local_and_small_cap_forms(self):
        self.assertIn('Navajo', self.linked('Iogonek_loclNAV.salt', 'I', variant='serif'))
        self.assertIn('Marshallese', self.linked('uni013B.loclMAH', 'L'))
        self.assertIn('Turkish', self.linked('i.loclTRK.sc', 'I', style='smallcaps'))
        local = self.linked(
            'uni0453.loclMKD', 'г', variant='serbian', marks=[('acutecomb', 'above')]
        )
        self.assertIn('local г bar', local)
        self.assertNotIn('roof', local)
        alt = self.linked('uni04CF.salt', 'l', variant='tail')
        self.assertIn('curved foot', alt)
        self.assertNotIn('ss15', alt)
        self.assertIn('small capital', self.linked('parenleft.sc', '(', style='special'))
        self.assertNotIn(
            'small capital',
            self.linked('parenleft', 'parenleft', style='delimiters', aliases={'parenleft': '('}),
        )

    def test_different_reading_and_math_identifiers(self):
        self.assertIn('ss15', self.linked('I.serif', 'I', variant='serif'))
        math = self.linked('u1D5A8', 'I', variant='serif', style='math-upright')
        self.assertIn('both ends', math)
        self.assertNotIn('ss15', math)
        self.assertIn(
            'lower end',
            self.linked(
                'mark.0345.greek.chancery', '\u0345', variant='greek.chancery', style='mark'
            ),
        )


if __name__ == '__main__':
    unittest.main()
