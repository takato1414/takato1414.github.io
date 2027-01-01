"""Create a separate content overlay for older, section-based Hugo pages."""
import argparse
from pathlib import Path

import yaml

import library as lib


def pages(root, lang, index, awards):
    records = lib.entries(index, awards, lang)
    for rel in ('publications/_index.md','experience.md'):
        source = root/'content'/lang/rel
        text = source.read_text(encoding='utf-8')
        lib.require(text.startswith('---\n'),f'Unsupported front matter: {source}')
        front,body = text[4:].split('\n---\n',1)
        meta = yaml.safe_load(front)
        blocks = {b.get('id'):b for b in meta['sections']}
        if rel.startswith('publications'):
            lib.require('journal-papers' in blocks,'Use scripts/prepare.py for the new site templates')
            for section in lib.SECTIONS:
                items = [r for r in records if r['type']==section]
                if section not in blocks:
                    if not items:
                        continue
                    blocks[section] = {'block':'markdown','id':section,'content':{'title':lib.label(section,lang)}}
                    meta['sections'].append(blocks[section])
                blocks[section]['content']['text'] = '\n'.join('1. '+lib.citation(r) for r in items)
        else:
            blocks['awards']['content']['text'] = lib.award_table(lang,index,awards)
        yield Path('content')/lang/rel,'---\n'+yaml.safe_dump(meta,sort_keys=False,allow_unicode=True,width=10000)+'---\n'+body


def overlay(root, out):
    index,awards = lib.load()
    products = dict(pair for lang in lib.LANGS for pair in pages(root,lang,index,awards))
    out.mkdir(parents=True,exist_ok=False)
    for path,text in products.items():
        target = out/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(text,encoding='utf-8')
        print(target)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path,help='Existing Hugo site with section-based content')
    parser.add_argument('out',type=Path,help='New output directory for review, separate from sources')
    args=parser.parse_args()
    overlay(args.root,args.out)
