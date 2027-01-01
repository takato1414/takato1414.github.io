"""Design-neutral catalog. Run from any directory with Python 3.10+."""
import argparse
import csv
import html
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit, urljoin

import yaml

if __package__:
    from .report import summary
else:
    from report import summary

ROOT = Path(__file__).resolve().parent
ORIGIN = 'https://www.takatohorii.jp/'
LANGS = ('ja', 'en')
SECTIONS = {
    'journal-papers': ('原著論文', 'Journal papers'),
    'review-articles': ('解説・総説・Editorial', 'Reviews & editorials'),
    'books': ('書籍', 'Books'),
    'invited-talks': ('招待講演', 'Invited talks'),
    'international-proceedings': ('国際会議', 'International conferences'),
    'preprints': ('プレプリント', 'Preprints'),
    'domestic-proceedings': ('国内会議', 'Domestic conferences'),
}
HEADER = ['id', 'type', 'year', 'title', 'authors', 'venue', 'details', 'doi',
          'url', 'award', 'presentation_of', 'topics', 'featured']
LINK = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value):
            raise ValueError(f'YAMLキーの重複 / duplicate key at line {node.start_mark.line+1}')
        return result


def read(path):
    try:
        return yaml.load(path.read_text(encoding='utf-8'), Loader=UniqueLoader)
    except (yaml.YAMLError, ValueError) as err:
        raise ValueError(f'{path}: {err}') from err


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def text(x):
    return isinstance(x, str) and x.strip() and '\n' not in x


def check_url(url):
    u = urlsplit(url)
    require(' ' not in url and not re.search(r'[\x00-\x1f<>\\"]', url)
            and (u.scheme in ('http', 'https') and u.hostname or url.startswith('/') and not url.startswith('//')),
            f'不正なURL / invalid URL: {url}')


def norm(s):
    return re.sub(r'[\W_]+', '', unicodedata.normalize('NFKC', s).casefold())


def validate(records, awards):
    index, dois, fingerprints = {}, {}, {}
    for row in records:
        key = row.get('id', '')
        require(text(key) and re.fullmatch('[a-z0-9][a-z0-9-]*', key) and key not in index,
                f'IDの形式または重複 / invalid or duplicate id: {key}')
        index[key] = row
        require(row['type'] in SECTIONS, f'{key}: type')
        require(row.get('visibility') in ('ja','en','both','research'), f'{key}: visibility')
        year = row.get('year')
        require(type(year) is int and 1900 <= year < 2100, f'{key}: year')
        require(type(row.get('featured', False)) is bool, f'{key}: featured')
        unknown = set(row) - set('id type year visibility authors title venue details doi arxiv url page featured topics en presentation_of links byline_ja style'.split())
        require(not unknown, f'{key}: unknown fields {unknown}')
        if 'presentation_of' in row:
            require(row['type'] in ('domestic-proceedings','international-proceedings','invited-talks')
                    and not {'title','authors','doi','page','arxiv'} & row.keys(), f'{key}: use the cited publication for title/authors/DOI')
        if 'doi' in row:
            doi = row['doi'].casefold()
            require(re.fullmatch(r'10\.\d{4,9}/[^\s<>"]+', doi), f'{key}: DOI format')
            require(doi not in dois, f'{key}: duplicate DOI with {dois.get(doi)}. Link a talk with presentation_of.')
            dois[doi] = key
        if 'details' in row:
            require(text(row['details']), f'{key}: details')
        if 'arxiv' in row:
            require(re.fullmatch(r'\d{4}\.\d{4,5}(v\d+)?', str(row['arxiv'])), f'{key}: arXiv')
        require(not (row.get('visibility')=='research' and not row.get('topics')), f'{key}: missing topics')
        style = row.get('style', {})
        flags = {'year_only','italic_venue','list_link','ref_link','ref_no_pages',
                 'ref_year_only','ref_title_case_en','ref_original_title'}
        require(isinstance(style,dict) and set(style) <= flags | {
            'ref_detail_ja','ref_capital_ja','page_capital','ref_names_ja'},f'{key}: style')
        for field, value in style.items():
            if field in flags:
                require(type(value) is bool,f'{key}: style.{field}')
            elif field=='ref_names_ja':
                require(isinstance(value,dict) and all(text(k) and text(v) for k,v in value.items()),f'{key}: style.{field}')
            else:
                require(text(value),f'{key}: style.{field}')
        if 'byline_ja' in row:
            require(text(row['byline_ja']), f'{key}: byline_ja')
        for topic, order in row.get('topics', {}).items():
            require(re.fullmatch('[a-z0-9-]+', topic) and type(order) is int and order > 0, f'{key}: topic')
        for label,url in row.get('links',{}).items():
            require(text(label), f'{key}: link label')
            check_url(url)
        override = row.get('en',{})
        require(set(override) <= {'title','authors','venue','details','translated','url','title_case'}, f'{key}: en')
        require(type(override.get('title_case',False)) is bool, f'{key}: en.title_case')
        require('title_case' not in override or 'title' not in override,f'{key}: choose title or title_case')
        if 'presentation_of' in row:
            require(not {'authors','title','title_case'} & override.keys(), f'{key}: translated title/authors belong to the paper')
        for variant in (row, {**row, **override}):
            require(text(variant.get('venue')), f'{key}: venue')
            if 'presentation_of' not in row:
                authors = variant.get('authors')
                require(text(variant.get('title')) and isinstance(authors,list) and authors and all(map(text,authors)), f'{key}: title/authors')
            if 'url' in variant:
                check_url(variant['url'])
                require(urlsplit(variant['url']).hostname not in ('doi.org','dx.doi.org'), f'{key}: put the DOI in doi, not url')
            for url in LINK.findall(variant.get('details','')):
                check_url(url[1])
        fp = (row['type'], year, norm(row.get('title',row.get('presentation_of'))), norm(row['venue']))
        require(fp not in fingerprints, f'{key}: duplicated entry with {fingerprints.get(fp)}')
        fingerprints[fp]=key
        if 'page' in row:
            page = row['page']
            require(date.fromisoformat(str(page['date'])).year == year, f'{key}: page.date')
            for lang in LANGS:
                if visible(row,lang):
                    part = page.get(lang,{})
                    require(text(part.get('abstract')) and isinstance(part.get('tags'),list) and all(map(text,part['tags'])), f'{key}: page.{lang}')
    for key,r in index.items():
        if 'presentation_of' in r:
            original = index.get(r['presentation_of'])
            require(original and 'presentation_of' not in original and all(not visible(r,l) or visible(original,l) for l in LANGS),
                    f'{key}: missing or hidden publication')
    seen=set()
    for prize in awards:
        require(re.fullmatch(r'\d{4}\.(?:[1-9]|1[012]|0[1-9])',str(prize['date'])), 'award date')
        for l in LANGS:
            require(all(text(prize[l].get(k)) for k in ('name','by')), f'award {l}')
        if 'work' in prize:
            require(prize['work'] in index, 'unknown award work')
        fp=(prize['date'],prize['ja']['name'],prize['ja']['by'])
        require(fp not in seen, f'duplicate award {fp}')
        seen.add(fp)
    return index


def visible(r,lang):
    return r['visibility'] in (lang,'both')


def load(root=ROOT):
    rows = []
    for section in SECTIONS:
        for doc in read(root/'records'/f'{section}.yaml'):
            require('type' not in doc, 'The file determines the type. Omit type from each record.')
            rows.append({**doc, 'type':section})
    awards = read(root/'awards.yaml')
    return validate(rows, awards), awards


def clean(s):
    return LINK.sub(r'\1',s).replace('**','')


def title_case(title):
    """Apply the site's English headline style without lowercasing acronyms."""
    minor = set('a an as at and or of the for in to from between on by with through via that silico'.split())
    def capitalize(match):
        word=match[0]
        if word.lower() in minor and match.start() and not title[:match.start()].endswith((': ','— ','? ')):
            return word.lower()
        return word[:1].upper()+word[1:]
    return re.sub('[a-zA-Z]+',capitalize,title)


def formatted(row, lang, database, awards):
    def tr(r):
        return {**r,**(r.get('en',{}) if lang=='en' else {})}
    r = tr(row)
    paper = tr(database[r['presentation_of']]) if 'presentation_of' in r else r
    item = {k:r[k] for k in ('id','type','year','venue','topics','presentation_of','featured','links') if k in r}
    for k in ('title','authors'):
        item[k]=paper[k]
    if paper.get('title_case'):
        item['title']=title_case(item['title'])
    url = r.get('url') or paper.get('url','')
    if paper.get('doi'):
        url='https://doi.org/'+paper['doi']
        if 'presentation_of' not in r:
            item['doi']=paper['doi']
        else:
            item['related_doi']=paper['doi']
    elif paper.get('arxiv'):
        url='https://arxiv.org/abs/'+paper['arxiv']
    if lang=='en' and url.startswith('/') and not url.startswith('/en/'):
        url='/en'+url
    item['url']=url
    if r.get('translated'):
        item['title']+=' (in Japanese)'
    if 'page' in r and lang in r['page']:
        item['page']={**r['page'][lang], 'date':str(r['page']['date'])}
    item['details']=r.get('details','{year}.').replace('{year}',str(r['year']))
    item['award']=' / '.join(p[lang]['name'] for p in awards if p.get('work')==r['id'])
    if 'page' in paper and lang in paper['page']:
        item['slug']=paper['id']
    return item


def label(kind,lang):
    return SECTIONS[kind][LANGS.index(lang)]


def entries(index,awards,lang):
    output=[]
    for kind in SECTIONS:
        rows=[formatted(r,lang,index,awards) for r in index.values() if r['type']==kind and visible(r,lang)]
        output.extend(sorted(rows,key=lambda r:-r['year']))
    return output


def award_table(lang,index,awards):
    ja=lang=='ja'
    lines=['| 年月 | 賞 | 授与団体 |' if ja else '| Date | Award | Awarding Body |','|---|---|---|']
    for a in awards:
        title=a[lang]['name']
        url=formatted(index[a['work']],lang,index,awards)['url'] if 'work' in a else None
        if url:
            title=f'[{title}]({url})'
        lines.append(f"| {a['date']} | {title} | {a[lang]['by']} |")
    return '\n'.join(lines)


def to_bib(r):
    kind = {'journal-papers':'article','review-articles':'article','books':'book',
            'international-proceedings':'inproceedings','domestic-proceedings':'inproceedings'}.get(r['type'],'misc')
    if 'presentation_of' in r or 'Poster presentation' in r['details'] or 'ポスター発表' in r['details']:
        kind='misc'
    def esc(v):
        return re.sub(r'([{}&%#$])',r'\\\1',str(v))
    def name(v):
        return '{'+v+'}' if re.search('[一-龯ぁ-んァ-ヴ]',v) else v
    authors = ' and '.join(name(esc(v.replace(' (Ed.)','').removesuffix(' 編'))) for v in r['authors'])
    data={'title':'{'+esc(r['title'])+'}', 'editor' if kind=='book' else 'author':authors, 'year':str(r['year'])}
    field={'article':'journal','book':'publisher','inproceedings':'booktitle'}.get(kind,'howpublished')
    data[field]=esc(r['venue'])
    info = clean(r['details'])
    if kind=='article':
        volume=re.search(r'^(?:Vol\.?\s*)?(\d+)(?:\((\d+)\)|, No\. (\d+))?',info)
        if volume and volume[1]!=str(r['year']):
            data['volume']=volume[1]
            if volume[2] or volume[3]:
                data['number']=volume[2] or volume[3]
    pages=re.search(r'(?<![.\d])(\d+)[-–]+(\d+)(?!\d)',info)
    if kind=='article' and pages:
        data['pages']=pages[1]+'--'+pages[2]
    if r.get('doi'):
        data['doi']=r['doi']
    if r.get('url'):
        data['url']=urljoin(ORIGIN,r['url'])
    if r['type']=='preprints' and r['url'].startswith('https://arxiv.org/abs/'):
        data.update(archivePrefix='arXiv',eprint=r['url'].split('/')[-1])
    if kind=='book' or 'presentation_of' in r or kind=='misc' and r['type']!='preprints':
        data['note']=esc(info)
    return '@'+kind+'{'+r['id']+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in data.items())+'\n}\n'


def fields(r):
    values={**r,'authors':'; '.join(r['authors']),'topics':'; '.join(r.get('topics',{})),
            'featured':int(r.get('featured',False)), 'details':clean(r['details']),
            'url':urljoin(ORIGIN,r['url']) if r['url'] else ''}
    return [values.get(k,'') for k in HEADER]


def csv_file(path, rows):
    def cell(x):
        return "'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@')) else x
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows([[cell(x) for x in r] for r in rows])


def exports(dest,index,awards):
    dest.mkdir(parents=True,exist_ok=True)
    for lang in LANGS:
        rows=entries(index,awards,lang)
        summary(dest,lang,rows,{k:label(k,lang) for k in SECTIONS},csv_file)
        csv_file(dest/f'works-{lang}.csv',[HEADER]+[fields(r) for r in rows])
        csv_file(dest/f'awards-{lang}.csv',[['date','name','organization','work']]+[
            [a['date'],a[lang]['name'],a[lang]['by'],a.get('work','')] for a in awards])
        (dest/f'works-{lang}.bib').write_text('\n'.join(to_bib(r) for r in rows),encoding='utf-8')
        data={'language':lang, 'sections':{k:label(k,lang) for k in SECTIONS},
              'columns':HEADER, 'works':rows, 'years':dict(Counter(r['year'] for r in rows))}
        (dest/f'works-{lang}.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
        print(lang, len(rows),dict(Counter(r['type'] for r in rows)))


def import_bib(path,visibility,section=None):
    """Return an editable proposal. Never overwrite the catalog on import."""
    import bibtexparser
    parsed=bibtexparser.loads(path.read_text(encoding='utf-8-sig')).entries
    require(parsed, 'No BibTeX entries found')
    result=[]
    for source in parsed:
        kind=section or {'article':'journal-papers','book':'books','inproceedings':'international-proceedings',
                         'misc':'preprints'}.get(source['ENTRYTYPE'])
        require(kind in SECTIONS,'Pass --section explicitly for this publication type')
        remove=lambda v:re.sub(r'[{}]', '', v).replace(r'\&','&').replace(r'\%','%')
        authors=[]
        for name in re.split(r'\s+and\s+',source.get('author',source.get('editor',''))):
            parts=remove(name).split(', ')
            authors.append(' '.join(reversed(parts)) if len(parts)==2 else remove(name))
        key=re.sub('[^a-z0-9]+','-',source['ID'].lower()).strip('-')
        venue=next((remove(source[f]) for f in ('journal','booktitle','publisher','howpublished') if source.get(f)), '')
        if not venue and source.get('eprint'):
            venue='arXiv:'+source['eprint']
        details=[prefix+source[k].replace('--','-') for k,prefix in [('volume','Vol. '),('number','No. '),('pages','pp. ')] if k in source]
        item=dict(id=key,type=kind,visibility=visibility,authors=authors,year=int(source['year']),
                  title=remove(source['title']),venue=venue,details=', '.join(details+['{year}.']))
        doi=source.get('doi','')
        url=source.get('url','')
        is_doi = urlsplit(url).hostname in ('doi.org','dx.doi.org')
        if not doi and is_doi:
            doi=url
        if doi:
            item['doi']=re.sub(r'^(?:https?://(?:dx\.)?doi.org/|doi:\s*)','',doi, flags=re.I)
        if url and not is_doi:
            if doi:
                item['links']={'URL':url}
            else:
                item['url']=url
        if re.fullmatch(r'\d{4}\.\d{4,5}(v\d+)?',source.get('eprint','')):
            item['arxiv']=source['eprint']
            if item.get('url')=='https://arxiv.org/abs/'+source['eprint']:
                del item['url']
        result.append(item)
    return result


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest='cmd',required=True)
    sub.add_parser('check')
    sub.add_parser('export').add_argument('out',type=Path)
    imp=sub.add_parser('import-bib',help='Preview YAML without writing to the source')
    imp.add_argument('source',type=Path)
    imp.add_argument('--visibility',choices=['ja','en','both'],required=True)
    imp.add_argument('--section',choices=SECTIONS)
    args=cli.parse_args()
    index,awards=load()
    if args.cmd=='import-bib':
        additions=import_bib(args.source,args.visibility,args.section)
        validate(list(index.values())+additions,awards)
        for kind in SECTIONS:
            group=[{k:v for k,v in a.items() if k!='type'} for a in additions if a['type']==kind]
            if group:
                print(f'# records/{kind}.yaml')
                print(yaml.safe_dump(group,allow_unicode=True,sort_keys=False,width=1000))
    elif args.cmd=='export':
        exports(args.out,index,awards)
    else:
        print('records',len(index),'awards',len(awards))
        for l in LANGS:
            print(l,len(entries(index,awards,l)))


if __name__=='__main__':
    try:
        main()
    except (KeyError,ValueError,TypeError,OSError) as err:
        sys.exit(f'Catalog error: {err}')
