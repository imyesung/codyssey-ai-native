"""Check that a ready cover can only show beside its own local AIGO edition."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
AIGO = ROOT / '4-A'


class Covers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        page = (AIGO / 'index.html').read_text(encoding='utf-8')
        manifest = re.search(r'const productionProof=(\{[\s\S]*?\n\});', page)
        if manifest is None:
            if 'const productionProof=' in page:
                raise ValueError('malformed optional 4-A cover manifest')
            raise unittest.SkipTest('Optional 4-A cover manifest is not published in this checkout')
        cls.entries = json.loads(manifest.group(1))
        cls.page = page

    def test_every_cover_matches_its_source(self):
        for day, art in self.entries.items():
            with self.subTest(day=day):
                record = json.loads((AIGO / 'editions' / (day + '.json')).read_text())
                self.assertEqual(record['day'], day)
                self.assertEqual(str(record['edition']['articleId']), art['id'])
                self.assertEqual(record['edition']['sourceUrl'], art['source'])
                self.assertTrue(art['alt'] and art['caption'])
                self.assertIn('match.id!==String(edition.articleId)', self.page)
                self.assertIn('match.source!==edition.sourceUrl', self.page)

    def test_web_copies_decode_header_and_are_small(self):
        dates = [f'2026-12-{i:02}' for i in range(16, 20)]
        for day in dates:
            path = self.entries[day]['path']
            self.assertEqual(path, f'./media/covers/{day}.webp')
            data = (AIGO / path).read_bytes()
            self.assertEqual((data[:4], data[8:12]), (b'RIFF', b'WEBP'))
            self.assertLess(len(data), 70_000)
        self.assertNotIn('2026-12-14', self.entries)
        self.assertNotIn('drive.google.com', json.dumps(self.entries))
        self.assertNotIn('docs.google.com', json.dumps(self.entries))


if __name__ == '__main__':
    unittest.main(verbosity=2)
