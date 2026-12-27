"""Regression proofs for fixed and extensible vertical delimiters."""
from itertools import product
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

import pathops

HEROS = Path(__file__).resolve().parents[1] / "sources" / "heros"
sys.path.insert(0, str(HEROS))
import delimiters
from heros_anodyne import to_quadratic, tt_glyph


GRID = tuple(product((100, 400, 705, 900), (62.5, 100), (-100, 0, 150), (6, 14, 72)))
PROOFS = ((400, 100, 0, 14), (100, 62.5, -100, 72),
          (705, 100, 0, 14), (900, 62.5, 150, 6))


def constructions():
    """Supply the part slots of the two faces without relying on a font build."""
    groups = {}
    for name, parts in delimiters.ASSEMBLIES.items():
        assembly = SimpleNamespace(PartRecords=[SimpleNamespace() for p in parts])
        groups[name] = SimpleNamespace(GlyphAssembly=assembly)
    # Include the nine inherited sizes of each angle. These four fences
    # grow through fixed variants rather than assembly pieces.
    for sign in '⟨⟩⟪⟫':
        name = delimiters.base(sign)
        records = [SimpleNamespace(VariantGlyph=name+(f'.s{i:02}' if i else ''))
                   for i in range(9)]
        groups[name] = SimpleNamespace(GlyphAssembly=None,
                                       MathGlyphVariantRecord=records,
                                       VariantCount=len(records))
    variants = SimpleNamespace(VertGlyphCoverage=SimpleNamespace(glyphs=list(groups)),
                               VertGlyphConstruction=list(groups.values()))
    delimiters.adjust({"MATH": SimpleNamespace(table=SimpleNamespace(MathVariants=variants))})
    return groups


def assemblies():
    return {name: group.GlyphAssembly.PartRecords for name, group in constructions().items()
            if group.GlyphAssembly}


def repeat(parts, count):
    return [p for p in parts for i in range(count if p.PartFlags & 1 else 1)]


def ink(quadratic):
    p = pathops.Path()
    tt_glyph(quadratic).draw(p.getPen(), None)
    p.simplify(clockwise=True)
    return p


class DelimiterTests(unittest.TestCase):
    def test_angle_extensions_complete_both_sides(self):
        groups=constructions()
        for sign in '⟨⟩⟪⟫':
            name=delimiters.base(sign)
            group=groups[name]
            count=21 if sign in '⟨⟩' else 13
            self.assertEqual(group.VariantCount,count)
            added=group.MathGlyphVariantRecord[9:]
            self.assertEqual([r.VariantGlyph for r in added],
                             [f'{name}.s{i:02}' for i in range(9,count)])
            heights=[r.AdvanceMeasurement for r in added]
            self.assertEqual(heights,sorted(set(heights)))
            self.assertEqual(heights[-1],5652 if count==21 else 3768)

    def test_inventory_and_compatible_masters(self):
        names = delimiters.NAMES
        self.assertEqual(len(names), 932)
        self.assertEqual(len(delimiters.EXTRA), 12)
        self.assertEqual(len(delimiters.PARTS), 95)
        self.assertEqual(len(delimiters.ASSEMBLIES), 39)
        self.assertTrue(delimiters.EXTRA <= delimiters.PARTS.keys() <= names)
        for name in sorted(names):
            flags = [c.on for c in delimiters.draw(name, PROOFS[0]).contours]
            widths = {}
            for master in GRID:
                weight, width, grade, size = master
                glyph = delimiters.draw(name, master)
                self.assertEqual(flags, [c.on for c in glyph.contours], (name, master))
                other = widths.setdefault((weight, width, size), glyph.width)
                self.assertEqual(other, glyph.width, (name, master))

    def test_printed_components(self):
        counts = {
            (1, 1): "⟦⟧⟬⟭⦃⦄⦅⦆⦇⦈⦉⦊⦓⦔",
            (1, 2): "⦕⦖",
            (2, 0): "‖⟪⟫⦋⦌⦑⦒⧚⧛",
            (3, 0): "⦀",
        }
        expected = {delimiters.base(c): pair for pair, chars in counts.items() for c in chars}
        for name in sorted(delimiters.NAMES - delimiters.PARTS.keys()):
            n = name.split(".")[0]
            glyphs = [delimiters.draw(name, master) for master in PROOFS]
            for master, quadratic in zip(PROOFS, to_quadratic(glyphs)):
                contours = list(ink(quadratic).contours)
                parts = (sum(x.clockwise for x in contours),
                         sum(not x.clockwise for x in contours))
                self.assertEqual(parts, expected.get(n, (1, 0)), (name, master))
                self.assertGreater(min(x.area for x in contours), 150, (name, master))

    def channels(self, contour, low, high, label):
        clip = pathops.Path()
        clip.moveTo(-1000, low)
        clip.lineTo(-1000, high)
        clip.lineTo(5000, high)
        clip.lineTo(5000, low)
        clip.close()
        joint = pathops.op(contour, clip, pathops.PathOp.INTERSECTION)
        spans = []
        for c in joint.contours:
            l, b, r, t = c.bounds
            self.assertEqual((b, t), (low, high), label)
            self.assertAlmostEqual(c.area, (r-l)*(high-low), delta=.5, msg=label)
            spans.append((l, r))
        self.assertTrue(spans, label)
        return sorted(spans)

    def test_rounded_connectors(self):
        # Check the full rectangle of each connector, including both rails
        # of a hollow piece. An endpoint check alone would miss a taper.
        pieces = {}
        for name, (height, length, role) in delimiters.PARTS.items():
            glyphs = [delimiters.draw(name, master) for master in GRID]
            for m, g, q in zip(GRID, glyphs, to_quadratic(glyphs)):
                p = ink(q)
                self.assertEqual((p.bounds[1], p.bounds[3]), (0, height), (name, m))
                start = self.channels(p, 0, length, (name, m)) if role in "tmx" else None
                end = self.channels(p, height-length, height, (name, m)) if role in "bmx" else None
                pieces[name, m] = g.width, start, end

        for name, parts in assemblies().items():
            for m in GRID:
                last = delimiters.draw(name+".s12", m)
                self.assertEqual({pieces[p.glyph, m][0] for p in parts}, {last.width}, (name, m))
                for count in range(4):
                    line = repeat(parts, count)
                    for a, b in zip(line, line[1:]):
                        self.assertTrue(pieces[a.glyph, m][2])
                        self.assertEqual(pieces[a.glyph, m][2], pieces[b.glyph, m][1],
                                         (name, m, a.glyph, b.glyph))

    def test_reachable_heights(self):
        # A first assembly taller than the last single size plus one unit
        # would give a visible jump in the size of the equation.
        for name, parts in assemblies().items():
            limit = 3767 if name in ("uni23B0", "uni23B1") else 3768
            for count in range(40):
                line = repeat(parts, count)
                total = sum(p.FullAdvance for p in line)
                overlaps = [min(a.EndConnectorLength, b.StartConnectorLength)
                            for a, b in zip(line, line[1:])]
                self.assertTrue(all(x >= 100 for x in overlaps), (name, count))
                self.assertLessEqual(total - sum(overlaps), limit+1, (name, count))
                limit = max(limit, total - 100*len(overlaps))
                if limit >= 15000:
                    break
            self.assertGreaterEqual(limit, 15000, name)


if __name__ == "__main__":
    unittest.main()
