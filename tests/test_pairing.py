"""Regression tests for the memory-bounded kerning merger."""

from copy import deepcopy
from pathlib import Path
import sys
from types import SimpleNamespace as Record
import unittest
from unittest.mock import patch

from fontTools.varLib.models import VariationModel
from fontTools.varLib.varStore import OnlineVarStoreBuilder, VarStoreInstancer

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'sources'))
import pairing


def master(advance, extended=False):
    """The actual threshold is 4096 cells. Use only a few nonzero values."""
    rows = []
    for i in range(64):
        records = [Record(Value1=Record(XAdvance=0)) for _ in range(64)]
        rows.append(Record(Class2Record=records))
    rows[1].Class2Record[2].Value1.XAdvance = advance
    rows[1].Class2Record[3].Value1.XAdvance = advance
    rows[5].Class2Record[7].Value1.XAdvance = 4
    sub = Record(
        LookupType=2,
        Format=2,
        ValueFormat1=4,
        ValueFormat2=0,
        Class1Count=64,
        Class2Count=64,
        Class1Record=rows,
        Coverage=Record(glyphs=['A', 'T']),
        ClassDef1=Record(classDefs={'A': 1, 'T': 5}),
        ClassDef2=Record(classDefs={'V': 2, 'W': 3, 'a': 7}),
    )
    if extended:
        sub = Record(ExtSubTable=sub, ExtensionLookupType=2)
    lookup = Record(LookupType=9 if extended else 2, SubTable=[sub], SubTableCount=1)
    gpos = Record(table=Record(LookupList=Record(Lookup=[lookup])))
    return {
        'GPOS': gpos,
        'GDEF': Record(table=Record(Version=0x10000)),
        'fvar': Record(axes=[Record(axisTag='wght')]),
    }


def lookup(font):
    return font['GPOS'].table.LookupList.Lookup[0]


def sub(font):
    return pairing.inners(lookup(font).SubTable)[0]


class File(dict):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def defer(fonts):
    doc = Record(sources=[Record(path=i) for i in range(len(fonts))])
    with patch.object(pairing, 'TTFont', side_effect=lambda i: File(deepcopy(fonts[i]))):
        pending = pairing.defer_classes(doc)
    return [s.font for s in doc.sources], pending


class PairMergerTests(unittest.TestCase):
    def test_uniform_rows_keep_their_device_fields_empty(self):
        for ext in (True, False):
            sources, pending = defer([master(-41, ext), master(-41, ext)])
            self.assertEqual(list(pending), [0])
            self.assertTrue(all(lookup(f).SubTableCount == 0 for f in sources))
            model = VariationModel([{}, {'wght': 1}])
            f = sources[0]
            pairing.merge_classes(f, model, pending)
            self.assertEqual(lookup(f).SubTableCount, 1)
            self.assertEqual(sub(f).ValueFormat1, 4)
            self.assertFalse(hasattr(f['GDEF'].table, 'VarStore'))
            self.assertEqual(sub(f).Class1Record[1].Class2Record[2].Value1.XAdvance, -41)

    def test_class_change_undoes_the_entire_deferral(self):
        fonts = [master(v) for v in [-20, -40, -80]]
        sub(fonts[2]).ClassDef2.classDefs['W'] = 2
        sources, pending = defer(fonts)
        self.assertEqual(pending, {})
        self.assertEqual([lookup(f) for f in sources], [lookup(f) for f in fonts])
        self.assertEqual(
            [sub(f).Class1Record[1].Class2Record[2].Value1.XAdvance for f in sources],
            [-20, -40, -80],
        )

    def test_sparse_or_non_horizontal_lookup_uses_the_general_merger(self):
        for field, value in [
            ('Format', 1),
            ('Class2Count', 3),
            ('ValueFormat1', 5),
            ('ValueFormat2', 4),
        ]:
            f = master(7)
            setattr(sub(f), field, value)
            self.assertIsNone(pairing.matrix(lookup(f)), field)

    def test_repeated_vector_and_existing_store(self):
        # The default deliberately comes second in the source list.
        model = VariationModel([{'wght': 1}, {}, {'wght': -1}])
        sources, pending = defer([master(v, True) for v in (-70, -40, -20)])
        f = sources[1]
        previous = OnlineVarStoreBuilder(['wght'])
        previous.setModel(model)
        _, original_index = previous.storeMasters([7, 0, -12])
        pairing.append_store(f, previous.finish())
        before = pairing.store_offset(f)
        self.assertGreater(before, 0)
        pairing.merge_classes(f, model, pending)
        self.assertEqual(sub(f).ValueFormat1, 0x44)
        rows = sub(f).Class1Record
        items = [rows[1].Class2Record[i].Value1 for i in (2, 3)]
        self.assertEqual([v.XAdvance for v in items], [-40, -40])
        self.assertFalse(hasattr(rows[5].Class2Record[7].Value1, 'XAdvDevice'))
        devices = [(v.XAdvDevice.StartSize << 16) | v.XAdvDevice.EndSize for v in items]
        self.assertGreaterEqual(devices[0], before)
        self.assertEqual(devices[0], devices[1])
        self.assertEqual(f['GDEF'].table.Version, 0x10003)
        for loc, expected, old in [(-1, -20, -12), (0, -40, 0), (0.5, -55, 3.5), (1, -70, 7)]:
            vs = VarStoreInstancer(f['GDEF'].table.VarStore, f['fvar'].axes, {'wght': loc})
            self.assertEqual(items[0].XAdvance + vs[devices[0]], expected)
            self.assertEqual(vs[original_index], old)


if __name__ == '__main__':
    unittest.main()
