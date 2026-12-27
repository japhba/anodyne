"""The inventory should lead to the actual construction and the original review."""

from dataclasses import asdict
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'sources'))
from catalog import source_links as links
from alphabet import Recipe


def spec(*args):
    return asdict(Recipe(*args)), None


class SourceLinksTests(unittest.TestCase):
    def test_letter_specific_branches_and_placement(self):
        specs = {
            'a': spec('A', 'script'),
            'b': spec('B', 'script'),
            'beta': spec('β', 'script'),
            'a1': spec('A', 'double-struck'),
            'a2': spec('A', 'fraktur'),
            'acute': spec('A'),
            'comp': (spec('A')[0], dict(base='acute')),
            'space': (dict(style='spaces'), None),
        }
        paths = links.catalogue(specs, False)
        self.assertEqual(paths, links.catalogue(dict(reversed(list(specs.items()))), False))
        self.assertRegex(paths['a'], r'^roundhand_caps:\d+')
        self.assertNotEqual(paths['a'].split()[0], paths['b'].split()[0])
        self.assertRegex(paths['beta'], r'^roundhand_greek:\d+')
        self.assertRegex(paths['a1'], r'^blackboard_caps:\d+')
        self.assertRegex(paths['a2'], r'^blackletter:\d+')
        self.assertTrue(paths['comp'].startswith(paths['acute'] + ' placement:'))
        self.assertRegex(paths['space'], r'^controls:\d+')
        for sites in paths.values():
            for site in sites.split():
                module, line = site.split(':')
                src = links.HEROS / f'{module}.py'
                self.assertTrue(src.read_text(encoding='utf-8').splitlines()[int(line) - 1].strip())

    def test_shared_and_independent_fraktur_shapes(self):
        sites = links.blackletter_sites()
        self.assertEqual(set(sites), set(links.blackletter.LETTERS))
        self.assertEqual(sites['A'], sites['Α'])
        self.assertNotEqual(sites['B'], sites['A'])
        self.assertNotEqual(sites['i'], sites['ı'])
        self.assertNotEqual(sites['ϕ'], sites['φ'])

    def test_drawing_error_restores_the_tracer(self):
        before = sys.gettrace()
        with self.assertRaises(ZeroDivisionError):
            links.executed(lambda: 1 / 0)
        self.assertIs(sys.gettrace(), before)
