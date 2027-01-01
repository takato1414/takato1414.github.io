"""Test the catalog-to-Hugo mapping without touching the source pages."""
import copy
import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0,str(Path(__file__).resolve().parent))
import hugo
import library as lib


class HugoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.works,cls.awards=lib.load()

    def pages(self,lang,works,awards):
        return hugo.render(hugo.ROOT/'content',lang,works,awards)

    def test_list_and_detail_coverage(self):
        for lang in lib.LANGS:
            pages=self.pages(lang,self.works,self.awards)
            sections=hugo.section_map(yaml.safe_load(pages[Path('publications/_index.md')].split('\n---\n')[0]))
            for kind in lib.SECTIONS:
                want=[w for w in self.works.values() if w['type']==kind and lib.visible(w,lang)]
                block=sections.get(kind,{}).get('content',{})
                self.assertEqual(sum(line.startswith('1. ') for line in block.get('text','').splitlines()),len(want))
            for work in self.works.values():
                if 'page' in work and lib.visible(work,lang):
                    path=Path('publications')/work['id']/'index.md'
                    self.assertIn(work['page'][lang]['abstract'],yaml.safe_load(pages[path].split('\n---\n')[0])['abstract'])

    def test_one_edit_updates_all_uses(self):
        works=copy.deepcopy(self.works)
        paper=works['lip-llm2025']
        paper['title']='Test publication for bilingual rendering'
        for lang in lib.LANGS:
            pages=self.pages(lang,works,self.awards)
            self.assertEqual(pages[Path('publications/_index.md')].count(paper['title']),2)
            self.assertIn(paper['title'],pages[Path('publications/lip-llm2025/index.md')])
            self.assertIn(paper['title'],pages[Path('research/llm-multi-robot-coordination/index.md')])

    def test_new_work_and_award(self):
        extra={'id':'test-paper','type':'journal-papers','visibility':'ja','authors':['Test Author'],
               'year':2026,'venue':'Example Journal','title':'テスト用論文'}
        prize={'date':'2026.12','work':extra['id'],'ja':{'name':'テスト賞','by':'テスト学会'},
               'en':{'name':'Award for testing','by':'Example Society'}}
        prizes=self.awards+[prize]
        works=lib.validate([*self.works.values(),extra],prizes)
        for lang in lib.LANGS:
            pages=self.pages(lang,works,prizes)
            listed=pages[Path('publications/_index.md')]
            self.assertEqual(extra['title'] in listed,lang=='ja')
            self.assertEqual(prize[lang]['name'] in listed,lang=='ja')
            self.assertIn(prize[lang]['name'],pages[Path('experience.md')])

    def test_bad_topic(self):
        works=copy.deepcopy(self.works)
        works['lip-llm2025']['topics']={'no-such-research-page':1}
        with self.assertRaisesRegex(ValueError,'unknown research topic'):
            self.pages('ja',works,self.awards)
