"""Build the HugoBlox content overlay, leaving editorial Markdown and media intact."""
import re
from collections import defaultdict
from pathlib import Path

import yaml

if __package__:
    from . import library as lib
else:
    import library as lib

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/'generated/content'


def split_page(source):
    raw = source.read_text(encoding='utf-8')
    lib.require(raw.startswith('---\n'), f'{source}: expected YAML front matter')
    header, body = raw[4:].split('\n---\n', 1)
    return yaml.load(header, Loader=lib.UniqueLoader), body


def page(meta, body=''):
    front = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=10000)
    return '---\n' + front + '---\n' + body


def capitalize_word(title, word):
    # The existing paper cards capitalize a few prepositions differently.
    return re.sub(r'(?<!\w)' + re.escape(word) + r'(?!\w)', word.capitalize(), title, count=1)


def reference(r, lang, style, topic=False):
    """Keep the published quotation, emphasis and short citation conventions."""
    title = r['title'].removesuffix(' (in Japanese)')
    translated = ' (in Japanese)' if r['title'] != title else ''
    authors = r['authors']
    details = r['details']
    ja = lang == 'ja'
    book = r['type'] == 'books'
    japanese_title = bool(re.search(r'[一-龯ぁ-んァ-ヴ]',title))
    if topic:
        if ja:
            names = style.get('ref_names_ja', {})
            authors = [names.get(a,a) for a in authors]
            if 'ref_capital_ja' in style:
                title = capitalize_word(title,style['ref_capital_ja'])
            if 'ref_detail_ja' in style:
                details = style['ref_detail_ja'].replace('{year}',str(r['year']))
        elif style.get('ref_title_case_en'):
            title = lib.title_case(title)
        if style.get('ref_no_pages'):
            details = re.sub(r'^pp\. [\d–-]+, ', '', details)
    if style.get('year_only') or (topic and style.get('ref_year_only')):
        details = str(r['year']) + '.'
    if book and r.get('doi'):
        details = details.replace(str(r['year'])+'.',str(r['year'])+'. DOI: '+r['doi']+'.',1)
    elif r['url'] and style.get('ref_link' if topic else 'list_link', True):
        title = f"[{title}]({r['url']})"
    quotes = ('『』' if book else '「」') if japanese_title else ('**' if book else '""')
    venue = r['venue']
    emphasize = (topic or r['type'] not in ('books','domestic-proceedings','invited-talks')
              or (not ja and r['type']=='invited-talks'))
    if style.get('italic_venue', emphasize):
        venue = '*'+venue+'*'
    tail = '.' if topic and r['type']=='preprints' else ', '+details
    if r['award'] and not topic:
        tail += ' **('+r['award']+')**'
    return ', '.join(authors)+'. '+quotes[0]+title+quotes[1]+translated+'. '+venue+tail


def paper_page(r, lang, style):
    p = r['page']
    title = r['title']
    if 'page_capital' in style:
        title = capitalize_word(title,style['page_capital'])
    locator = re.sub(r'(?:, )?'+str(r['year'])+r'\.$', '', r['details'])
    locator = re.sub(r'^Vol\. (\d+), No\. (\d+)',r'\1(\2)',locator)
    locator = re.sub(r'^(?:Vol\. )?', '',locator).replace('pp. ','')
    publication = '*'+r['venue']+'*'+(', '+locator if locator else '')
    authors = ['**'+a+'**' if a in ('Takato Horii','堀井 隆斗','堀井隆斗') else a for a in r['authors']]
    links = [{'type':'pdf','url':r['url'],'label':'論文' if lang=='ja' else 'Paper'}] if r['url'] else []
    return dict(title=title,authors=['me'],paper_authors=authors,date=p['date']+'T00:00:00Z',
                publication_types=['article-journal'],publication=publication,links=links,
                abstract=p['abstract'],featured=r.get('featured',False),tags=p['tags'])


def section_map(meta):
    return {block['id']:block for block in meta['sections'] if 'id' in block}


def render(content, lang, index, awards):
    root = content/lang
    result, groups, topics = {}, defaultdict(list), defaultdict(dict)
    # The original lists contain separate conference series. Preserve editorial order.
    for key, raw in index.items():
        listed = lib.visible(raw,lang)
        cited = listed or raw['visibility']=='research' or (lang=='en' and 'en' in raw)
        if not cited:
            continue
        r = lib.formatted(raw,lang,index,awards)
        style = raw.get('style',{})
        if listed:
            groups[r['type']].append('1. '+reference(r,lang,style))
            if 'page' in r:
                rel = Path('publications')/key/'index.md'
                body = ''
                if (root/rel).is_file():
                    meta,body = split_page(root/rel)
                    lib.require(meta=={'work':key},f'{root/rel}: edit publication metadata in catalog')
                result[rel] = page(paper_page(r,lang,style),body)
        if style.get('ref_original_title'):
            r = dict(r,title=raw['title'])
        for slug,order in r.get('topics',{}).items():
            lib.require(order not in topics[slug], f'{lang}/{slug}: duplicate citation order {order}')
            topics[slug][order] = '- '+reference(r,lang,style,topic=True)
    for item in (root/'publications').glob('*/index.md'):
        lib.require(item.relative_to(root) in result,f'{item}: no matching published paper')
    rel = Path('publications/_index.md')
    meta,body = split_page(root/rel)
    sections = section_map(meta)
    for kind in lib.SECTIONS:
        if kind not in sections:
            if not groups[kind]:
                continue
            sections[kind] = dict(block='markdown',id=kind,content=dict(title=lib.label(kind,lang)))
            meta['sections'].append(sections[kind])
        block = sections[kind]['content']
        lib.require(not block.get('text'),f'{root/rel}: edit {kind} in catalog/records')
        block['text'] = '\n'.join(groups[kind]) + '\n'
    result[rel] = page(meta,body)
    rel = Path('experience.md')
    meta,body = split_page(root/rel)
    block = section_map(meta)['awards']['content']
    lib.require(not block.get('text'), f'{root/rel}: edit awards in catalog/awards.yaml')
    block['text'] = lib.award_table(lang,index,awards)+'\n'
    result[rel] = page(meta,body)
    heading = '関連論文：' if lang=='ja' else 'Related papers:'
    for slug,items in topics.items():
        rel = Path('research')/slug/'index.md'
        lib.require((root/rel).is_file(), f'{lang}: unknown research topic {slug}')
        text = (root/rel).read_text(encoding='utf-8').rstrip()
        lib.require('\n'+heading+'\n' not in text, f'{root/rel}: duplicated reference list')
        result[rel] = text+'\n\n'+heading+'\n'+'\n'.join(items[n] for n in sorted(items))+'\n'
    return result


def build():
    index,awards = lib.load()
    products = {}
    for lang in lib.LANGS:
        pages = render(ROOT/'content',lang,index,awards)
        products.update({OUTPUT/lang/path:text for path,text in pages.items()})
        print(lang,len(lib.entries(index,awards,lang)),'entries,',len(awards),'awards,',len(pages),'pages')
    # All input has been validated before writing. Never clean the source content.
    for dest,text in products.items():
        dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists() or dest.read_text(encoding='utf-8')!=text:
            dest.write_text(text,encoding='utf-8')
    for stale in OUTPUT.rglob('*.md'):
        if stale not in products:
            stale.unlink()


if __name__=='__main__':
    build()
