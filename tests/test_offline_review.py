"""Checks for packing the browser review without a file server."""

import base64
import gzip
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources'))
import offline_review as offline


class OfflineReviewTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_round_trip_across_block_boundaries(self):
        stream = BytesIO()
        inputs = []
        for n in (63, 64, 65, 192, 1):
            path = self.root / str(n)
            raw = bytes(range(n))
            path.write_bytes(raw)
            inputs.append((path.name, path, hashlib.sha256(raw).hexdigest()))
        with patch.object(offline, 'BLOCK', 64):
            records = offline.pack(stream, inputs)
        chunks = re.findall(rb'id="block(\d+)">([^<]+)</script>', stream.getvalue())
        parts = [gzip.decompress(base64.b64decode(blob, validate=True)) for _, blob in chunks]
        self.assertEqual(list(range(8)), [int(n) for n, _ in chunks])
        index = json.loads(re.search(rb'id="fileIndex">([^<]+)', stream.getvalue())[1])
        self.assertEqual(index, {'files': records, 'block': 64})
        for name, path, digest in inputs:
            entry = records[name]
            start = entry['first']
            self.assertEqual(entry['sha256'], digest)
            self.assertEqual(entry['length'], path.stat().st_size)
            self.assertEqual(
                b''.join(parts[start : start + (entry['length'] + 63) // 64]), path.read_bytes()
            )

    def test_stale_and_duplicate_inputs_stop_the_export(self):
        path = self.root / 'file'
        path.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'changed'):
            offline.pack(BytesIO(), [('file', path, 'wrong')])
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            offline.pack(BytesIO(), [('file', path, None)] * 2)

    def test_no_external_resources(self):
        latin = self.root / 'webfonts/anodyne-roman-latin.woff2'
        latin.parent.mkdir()
        latin.write_bytes(b'woff2')
        start, _ = offline.page(ROOT, self.root)
        self.assertNotIn(b'<link ', start)
        self.assertNotIn(b'<script src=', start)
        self.assertNotIn(b'href="../index.html"', start)
        self.assertIn(b'data:font/woff2;base64,d29mZjI=', start)


if __name__ == '__main__':
    unittest.main()
