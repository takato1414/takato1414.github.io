"""Regression tests for the common bibliography, independent of either site."""
import csv
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import bibtexparser

sys.path.insert(0,str(Path(__file__).resolve().parent))
import library as lib


class CatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index, cls.awards = lib.load()

    def setUp(self):
        self.row = dict(id='test-a',title='A paper',type='journal-papers',year=2025,
                        visibility='both',authors=['A', 'B'],venue='Journal',doi='10.1000/Test-A')
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.out = Path(self.temp.name)

    def test_validation(self):
        for update in (dict(visibility='typo'),dict(url='javascript:alert(1)'),dict(url='https://doi.org/10.1000/a'),
                       dict(year='2025'),dict(authors=[]),dict(doi='oops'),dict(details=42),dict(wrong=True)):
            with self.subTest(update=update), self.assertRaises(ValueError):
                lib.validate([{**self.row,**update}],[])
        with self.assertRaisesRegex(ValueError,'duplicate id'):
            lib.validate([self.row,self.row],[])
        with self.assertRaisesRegex(ValueError,'duplicate DOI'):
            lib.validate([self.row,dict(self.row,id='test-b',title='Other',doi='10.1000/test-a')],[])
        with self.assertRaisesRegex(ValueError,'duplicated entry'):
            lib.validate([self.row,dict(self.row,id='test-b',title='A PAPER.',doi='10.1000/another')],[])

    def test_yaml_key(self):
        path=self.out/'repeat.yaml'
        path.write_text("title: A\ntitle: B\n")
        with self.assertRaisesRegex(ValueError,'duplicate key'):
            lib.read(path)

    def test_presentation(self):
        talk=dict(id='event',type='international-proceedings',venue='Meeting',year=2026,
                  visibility='both',presentation_of=self.row['id'])
        with self.assertRaises(ValueError):
            lib.validate([talk],[])
        with self.assertRaises(ValueError):
            lib.validate([dict(self.row,visibility='ja'),talk],[])
        index=lib.validate([self.row,talk],[])
        for lang in lib.LANGS:
            a,b=lib.entries(index,[],lang)
            self.assertEqual(a['title'],b['title'])
            self.assertEqual(a['doi'],b['related_doi'])
            self.assertNotIn('doi',b)
            self.assertTrue(lib.to_bib(b).startswith('@misc'))

    def test_translation_and_scope(self):
        rows=[dict(self.row,visibility='ja', page={'date':'2025-10-10','ja':{'tags':[],'abstract':'概略'}})]
        index=lib.validate(rows,[])
        self.assertEqual(lib.entries(index,[],'en'),[])
        self.assertNotIn('page',lib.formatted(rows[0],'en',index,[]))
        self.assertEqual(lib.entries(index,[],'ja')[0]['page']['abstract'],'概略')
        with self.assertRaises(ValueError):
            lib.validate([dict(rows[0],visibility='both')],[])
        translated=dict(self.row,en={'venue':'English journal'})
        self.assertEqual(lib.formatted(translated,'en',{},[])['venue'],'English journal')
        self.assertEqual(lib.formatted(translated,'ja',{},[])['venue'],'Journal')

    def test_award_reference(self):
        prize=dict(date='2025.6',work='x',ja=dict(name='賞',by='会'),en=dict(name='Prize',by='Club'))
        with self.assertRaises(ValueError):
            lib.validate([self.row],[prize])
        prize['work']=self.row['id']
        self.assertEqual(lib.entries(lib.validate([self.row],[prize]),[prize],'en')[0]['award'],'Prize')

    def test_import(self):
        path=self.out/'add.bib'
        path.write_text('@article{An:Example,\n title={{Robots}},\n author={Horii, Takato and A. Other},\n'
                        ' year={2026},\n journal={Example},\n url={https://doi.org/10.1000/new}\n}\n')
        rows=lib.import_bib(path,'both')
        lib.validate(rows,[])
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['id'],'an-example')
        self.assertEqual(rows[0]['authors'],['Takato Horii','A. Other'])
        self.assertEqual(rows[0]['doi'],'10.1000/new')

    def test_exports(self):
        lib.exports(self.out,self.index,self.awards)
        def csv_rows(name):
            with (self.out/name).open(encoding='utf-8-sig',newline='') as f:
                return list(csv.reader(f))
        for lang in lib.LANGS:
            visible=lib.entries(self.index,self.awards,lang)
            want=[r['id'] for r in visible]
            csv_ids=[r[0] for r in csv_rows(f'works-{lang}.csv')[1:]]
            total=csv_rows(f'counts-{lang}.csv')
            self.assertEqual(int(total[-1][-1]),len(want))
            self.assertEqual(sum(int(y[-1]) for y in total[1:-1]),len(want))
            self.assertEqual(len(csv_rows(f'awards-{lang}.csv'))-1,len(self.awards))
            self.assertEqual(want,csv_ids)
            data=json.loads((self.out/f'works-{lang}.json').read_text(encoding='utf-8'))
            self.assertEqual(want,[r['id'] for r in data['works']])
            bib=bibtexparser.loads((self.out/f'works-{lang}.bib').read_text(encoding='utf-8'))
            self.assertEqual(want,[r['ID'] for r in bib.entries])
