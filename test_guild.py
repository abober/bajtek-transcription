"""Offline regression tests using fabricated lines in a temporary directory."""
import json
import os
from pathlib import Path
import tempfile
import unittest
import sqlite3

import guild


class Workflow(unittest.TestCase):
    def setUp(self):
        old = Path.cwd()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir,old)
        os.chdir(folder.name)
        guild.SOURCE.mkdir(parents=True)
        for i, words in enumerate([['Read 42', 'Advertisement'], ['10 PRINT 1', 'A caption']],1):
            p = dict(issue='issue', page=i, pages=2, sha256='demo',
                     blocks=[dict(order=n,text=s,confidence=.99) for n,s in enumerate(words,1)])
            (guild.SOURCE/f'{i:03}.json').write_text(json.dumps(p))
        guild.prepare()
        guild.PLAN.write_text('002.0001\tlesson\tcode\t10 PRINT 1\n'
                              '002.0002\tlesson\tcaption\tA caption\n'
                              '001.0001\tlesson\tbreak\tRead 42\n'
                              '001.0002\tad\tskip\tAdvertisement\n')

    def test_reverse_order_and_exclusions(self):
        guild.review()
        data,digest = guild.compare()
        self.assertNotIn('Advertisement',data['lesson'])
        with self.assertRaises(ValueError):
            guild.export('unreviewed')
        guild.export(digest)
        root = guild.ROOT/'editions'/digest
        self.assertEqual(json.loads((root/'routes.json').read_text())['articles'][0][2],[2,1])
        with sqlite3.connect(root/'index.sqlite') as db:
            self.assertEqual(db.execute("SELECT name FROM articles WHERE articles MATCH 'caption'").fetchall(),[('lesson',)])
        with self.assertRaises(FileExistsError):
            guild.export(digest)

    def test_missing_duplicate_and_stale_lines(self):
        valid = guild.PLAN.read_text()
        for bad in [valid.split('\n',1)[1], valid+valid, valid.replace('42','47')]:
            guild.PLAN.write_text(bad)
            with self.assertRaises(ValueError):
                guild.review()
        guild.PLAN.write_text(valid)
        guild.review()
        guild.PLAN.write_text(valid.replace('break','text'))
        with self.assertRaises(ValueError):
            guild.compare()

    def test_protected_lines_and_digit_review(self):
        guild.review()
        path = guild.ROOT/'edited.txt'
        original = path.read_text()
        _, old = guild.compare()
        for line in ['A caption','10 PRINT 1']:
            path.write_text(original.replace(line,'changed'))
            with self.assertRaises(ValueError):
                guild.compare()
        path.write_text(original.replace('42','45'))
        with self.assertRaises(ValueError):
            guild.export(old)
        self.assertIn('CHECK NUMBERS',(guild.ROOT/'changes.txt').read_text())


if __name__ == '__main__':
    unittest.main()
