"""Generate the shared, localized input tree. Never modify an editor's Markdown."""
import html
import json
import os
import re
import sys
import shutil
from collections import defaultdict, Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from catalog import library as lib

SOURCE=ROOT/'content'
TARGET=ROOT/'generated'/'content'
EXPORT=ROOT/'static'/'exports'


def citation(r):
    title=r['title']
    if r['url']:
        title=f"[{title}]({r['url']})"
    s=f"{', '.join(r['authors'])}. {title}. *{r['venue']}*, {r['details']}"
    return s+(' **('+r['award']+')**' if r['award'] else '')


def markdown(p):
    meta,body=p.read_text(encoding='utf-8')[4:].split('\n---\n',1)
    return yaml.safe_load(meta),body


def write(p,meta,body=''):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text('---\n'+yaml.safe_dump(meta,sort_keys=False,allow_unicode=True,width=10000)+'---\n'+body,encoding='utf-8')


def cv(lang,rows,awards,profile):
    """A standalone, printable CV and full publication list, with no client script."""
    e=html.escape
    ja=lang=='ja'
    me=lib.read(ROOT/'data/authors/me.yaml')
    if not ja:
        me.update(lib.read(ROOT/'data/en/authors/me.yaml'))
    name=me['name']['display']
    title='経歴・研究業績' if ja else 'Curriculum vitae and publications'
    parts=[f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(name)} | {title}</title>',
           '<link rel="stylesheet" href="/catalog-print.css"></head><body><main>',
           f'<a href="/{"" if ja else "en/"}publications/">{"研究業績に戻る" if ja else "Back to publications"}</a>',
           f'<h1>{e(name)}</h1><p>{e(me["role"])} · {e(me["affiliations"][0]["name"])}</p>']
    for col,heading in [('experience','職歴' if ja else 'Appointments'),('education','学歴' if ja else 'Education')]:
        parts.append(f'<h2>{heading}</h2><ul>')
        for x in me[col]:
            period=str(x['start'])[:7]+' – '+(str(x['end'])[:7] if x.get('end') else ('現在' if ja else 'Present'))
            parts.append('<li>'+e('　'.join([period,x.get('role') or x['degree'],x.get('org') or x['institution']]))+'</li>')
        parts.append('</ul>')
    parts.append('<h2>'+('受賞歴' if ja else 'Awards')+'</h2><ul>')
    for a in awards:
        parts.append('<li>'+e('　'.join([str(a['date']),a[lang]['name'],a[lang]['by']]))+'</li>')
    parts.append('</ul><h2>'+('研究費' if ja else 'Funding')+'</h2><ul>')
    for f in profile.get('funding',[]):
        parts.append('<li>'+e('　'.join(str(f[k]) for k in ('period','title','agency','role','number') if f.get(k)))+'</li>')
    parts.append('</ul>')
    for kind in lib.SECTIONS:
        group=[r for r in rows if r['type']==kind]
        if not group:
            continue
        parts.append('<h2>'+lib.label(kind,lang)+'</h2><ol>')
        for r in group:
            title=e(r['title'])
            if r['url']:
                title=f'<a href="{e(lib.urljoin(lib.ORIGIN,r["url"]))}">{title}</a>'
            doi=' doi:'+r['doi'] if r.get('doi') else ''
            parts.append('<li>'+e(', '.join(r['authors']))+'. '+title+'. <i>'+e(r['venue'])+'</i>, '+
                         e(lib.clean(r['details'])+doi+' '+r['award'])+'</li>')
        parts.append('</ol>')
    parts.append('</main></body></html>')
    (EXPORT/f'cv-{lang}.html').write_text('\n'.join(parts),encoding='utf-8')


def render(lang,index,awards):
    ja=lang=='ja'
    src=TARGET/lang
    rows=lib.entries(index,awards,lang)
    allrows={key:lib.formatted(r,lang,index,awards) for key,r in index.items()}
    groups=[]
    topics=defaultdict(list)
    for key,r in allrows.items():
        for topic, order in r.get('topics',{}).items():
            if lib.visible(index[key],lang) or index[key]['visibility']=='research' or (not ja and 'en' in index[key]):
                topics[topic].append((order,key))
    for topic,refs in topics.items():
        p=src/'research'/topic/'index.md'
        lib.require(p.exists(),f'Unknown research topic {topic}: {lang}')
        with p.open('a',encoding='utf-8') as f:
            f.write('\n## '+('関連論文' if ja else 'Related publications')+'\n\n')
            for order,key in sorted(refs):
                f.write('- '+citation(allrows[key])+'\n')
    for r in rows:
        r['bib']=lib.to_bib(r)
        r['citation']=lib.clean(citation(r)).replace('*','')
        r['topics']=[{'slug':t,'title':markdown(src/'research'/t/'index.md')[0]['title']} for t in r.get('topics',{})]
        r['extra']=[{'label':a,'url':b} for a,b in lib.LINK.findall(r['details'])]+[
                    {'label':a,'url':b} for a,b in r.get('links',{}).items()]
        r['display']=lib.LINK.sub('',r['details']).strip(' —').replace('関連プレプリント  (arXiv:', '関連プレプリント (arXiv:')
        if r.get('page'):
            path=src/'publications'/r['id']/'index.md'
            body=''
            if path.is_file():
                meta,body=markdown(path)
                lib.require(meta=={'work':r['id']},f'{path}: detail metadata belongs in catalog/')
            page=r['page']
            write(path,{'title':r['title'],'date':page['date'],'authors':['me'],
                         'paper_authors':['**'+a+'**' if a in ('Takato Horii','堀井 隆斗') else a for a in r['authors']],
                         'featured':r.get('featured', False), 'abstract':page['abstract'], 'tags':page['tags'],
                         'publication_types':['article-journal'], 'publication':f"*{r['venue']}*, {r['display']}",
                         'links':[{'type':'pdf','label':'論文' if ja else 'Paper','url':r['url']}] if r['url'] else []},body)
    for p in (src/'publications').glob('*/index.md'):
        lib.require('work' not in markdown(p)[0],f'{p}: missing catalog record or translation')
    for kind in lib.SECTIONS:
        group=[r for r in rows if r['type']==kind]
        if group:
            groups.append({'id':kind,'name':lib.label(kind,lang),'rows':group})
    home,body=markdown(src/'_index.md')
    for case in home['cases']:
        r=allrows[case['work']]
        lib.require(r['url'] and lib.visible(index[case['work']],lang),f"Missing home record {case['work']}")
        authors=', '.join(r['authors'])
        case.update(paper=r['url'],citation=index[case['work']].get('byline_ja',authors) if ja else authors,
                    paper_title=r['title'],year=r['year'],venue=r['venue'])
    write(src/'_index.md',home,body)
    profile,body=markdown(src/'experience.md')
    target=next(s['content'] for s in profile['sections'] if s.get('id')=='awards')
    target['text']=lib.award_table(lang,index,awards)
    write(src/'experience.md',profile,body)
    cv(lang,rows,awards,profile)
    years=Counter(r['year'] for r in rows)
    return {'groups':groups,'years':[{'year':y,'count':years[y]} for y in sorted(years,reverse=True)],
            'total':len(rows),'selected':[r for r in rows if r.get('featured')],'search':' '.join(r['citation'] for r in rows)}


if __name__=='__main__':
    catalog=Path(os.environ.get('CATALOG_DIR', ROOT/'catalog'))
    index,awards=lib.load(catalog)
    if TARGET.exists():
        shutil.rmtree(TARGET)
    shutil.copytree(SOURCE,TARGET)
    lib.exports(EXPORT,index,awards)
    output={lang:render(lang,index,awards) for lang in lib.LANGS}
    (ROOT/'data/library.json').write_text(json.dumps(output,ensure_ascii=False),encoding='utf-8')
