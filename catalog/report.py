"""Write a portable annual summary with links to the filtered publications list."""
from collections import Counter
from html import escape
from urllib.parse import urlencode


def year_totals(rows, sections):
    counts = Counter((r['year'],r['type']) for r in rows)
    return [[year,*(counts[year,k] for k in sections)]
            for year in sorted({r['year'] for r in rows},reverse=True)]


def summary(out, lang, rows, sections, write_csv):
    ja = lang=='ja'
    t = lambda a,b: a if ja else b
    heading=t('研究業績の年別集計','Publications by year')
    root=('/' if ja else '/en/')+'publications/'
    labels=[t('年','Year'), *sections.values(), t('合計','Total')]
    data=year_totals(rows,sections)
    for line in data:
        line.append(sum(line[1:]))
    totals=[t('合計','Total'),*[sum(col) for col in list(zip(*data))[1:]]] if data else [t('合計','Total')]+[0]*(len(labels)-1)
    write_csv(out/f'counts-{lang}.csv',[labels,*data,totals])
    def link(n,year,kind):
        if n==0:
            return '<td>0</td>'
        query=urlencode({k:v for k,v in [('year',year),('kind',kind)] if v})
        href=root+('?' + escape(query) if query else '')
        return f'<td><a href="{href}">{n}</a></td>'
    def tr(values,year):
        cells=''.join(link(n,year,k) for n,k in zip(values[1:],[*sections,None]))
        return f'<tr><th scope="row">{values[0]}</th>{cells}</tr>'
    parts=[f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           f'<title>{heading} | Takato Horii</title><link rel="stylesheet" href="/catalog-print.css"></head>',
           '<body class="annual"><main>',
           f'<a href="{root}">← '+t('研究業績','Publications')+'</a>',
           '<h1>'+heading+'</h1>',
           '<p>'+t('このページの件数は日本語版の業績一覧に基づきます。同じ研究の論文と学会発表はそれぞれ1件と数えています。','Counts reflect the English list. Papers and presentations of the same work count separately.')+'</p>',
           '<p>'+t('件数を選ぶと、該当する業績を表示します。','Choose a count to see the corresponding entries.')+'</p>',
           f'<a class="csv" download href="counts-{lang}.csv">'+t('集計表をCSVで保存','Download counts as CSV')+' ↓</a>',
           f'<div class="matrix" role="region" aria-label="{heading}" tabindex="0"><table><thead><tr>',
           *['<th scope="col">'+escape(s)+'</th>' for s in labels],
           '</tr></thead><tbody>',*[tr(r,r[0]) for r in data],
           '</tbody><tfoot>',tr(totals,None),'</tfoot></table></div></main></body></html>']
    (out/f'counts-{lang}.html').write_text(''.join(parts),encoding='utf-8')
