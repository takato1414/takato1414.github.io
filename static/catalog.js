// Progressive enhancement: links, citations and full downloads work without scripts.
(() => {
  const form = document.querySelector('.pubfilter');
  if (!form) return;
  const $ = s => document.querySelector(s);
  const ja = document.documentElement.lang === 'ja';
  const byId = id => document.getElementById(id);
  const [query, kind, year, selected, status] = ['filter','kind','year','selected','count'].map(byId);
  const groups = [...document.querySelectorAll('.bibliography')];
  const normalize = s => s.normalize('NFKC').toLowerCase().replace(/[\s‐‑–—-]+/g,'');
  const records = [...document.querySelectorAll('.work')].map(node => ({
    node, kind:node.closest('section').id, year:node.dataset.year,
    selected:node.hasAttribute('data-selected'),
    search:normalize([...node.querySelectorAll('h3,p,.work-links')].map(n=>n.textContent).join(' ')+' '+
      [...node.querySelectorAll('a')].map(a=>a.href).join(' '))
  }));
  const downloads = [...document.querySelectorAll('[data-export]')];
  const output = $('#export-status');
  const summary = $('.pub-status');
  summary.after(output);
  let current = records;
  function redraw(update) {
    const terms=query.value.trim().split(/\s+/).map(normalize);
    const featured=selected.getAttribute('aria-pressed')==='true';
    current=records.filter(r=>{
      r.node.hidden=!!((featured&&!r.selected)||(year.value&&year.value!==r.year)||
        (kind.value&&kind.value!==r.kind)||!terms.every(t=>r.search.includes(t)));
      return !r.node.hidden;
    });
    for (const group of groups) {
      const n=group.querySelectorAll('.work:not([hidden])').length;
      group.hidden=n===0;
      group.querySelector('h2 span').textContent=n;
    }
    const n=current.length;
    status.textContent=n ? (ja?n===records.length?'全'+n+'件':n+'件 / 全'+records.length+'件':n+' of '+records.length+' entries')
      : (ja?'該当する業績はありません。':'No matching entries.');
    output.textContent='';
    for (const link of downloads) {
      const ext=link.dataset.export==='bib'?'BibTeX':'CSV';
      link.setAttribute('aria-label',ja?n+'件を'+ext+'で保存':'Download '+n+' entries as '+ext);
      link.title=link.getAttribute('aria-label');
      link.hidden=!n;
    }
    if (update) {
      const url=new URL(location.href);
      for(const [k,v] of Object.entries({q:query.value.trim(),kind:kind.value,year:year.value,featured:featured?'1':''})) {
        if (v) url.searchParams.set(k,v); else url.searchParams.delete(k);
      }
      url.hash='';
      history.replaceState(null,'',url);
    }
  }
  function restore(){
    const params=new URL(location.href).searchParams;
    query.value=params.get('q')||'';
    for(const field of [kind,year]) {
      const val=params.get(field.id);
      field.value=[...field.options].some(o=>o.value===val)?val:'';
    }
    selected.setAttribute('aria-pressed',String(params.get('featured')==='1'));
    redraw(false);
  }
  form.addEventListener('input',()=>redraw(true));
  form.addEventListener('submit',e=>{e.preventDefault();redraw(true)});
  form.addEventListener('reset',e=>{
    e.preventDefault(); query.value=kind.value=year.value='';
    selected.setAttribute('aria-pressed','false');redraw(true);query.focus();
  });
  selected.addEventListener('click',()=>{
    selected.setAttribute('aria-pressed',String(selected.getAttribute('aria-pressed')!=='true'));
    redraw(true);
  });
  addEventListener('popstate',restore);
  const download=(s,type,file)=>{
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([s],{type:type+';charset=utf-8'}));
    a.download=file; a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),15000);
  };
  function cell(value){
    let s=String(value??'');
    if(/^\s*[=+\-@]/.test(s))s="'"+s;
    return '"'+s.replaceAll('"','""')+'"';
  }
  for(const link of downloads) link.addEventListener('click',async e=>{
    if(current.length===records.length)return;
    e.preventDefault();
    const rows=current;
    if(link.dataset.export==='bib'){
      download(rows.map(r=>r.node.querySelector('pre').textContent.trim()).join('\n\n')+'\n','application/x-bibtex','horii.bib');
      return;
    }
    try {
      const res=await fetch(link.href.replace(/\.csv$/,'.json'));
      if(!res.ok) throw Error();
      const {columns,works}=await res.json();
      const lookup=new Map(works.map(w=>[w.id,w]));
      const csv=rows.map(r=>{
        const w=lookup.get(r.node.dataset.id);
        const item={...w,authors:w.authors.join('; '),topics:Object.keys(w.topics||{}).join('; '),
          url:w.url?new URL(w.url,'https://www.takatohorii.jp').href:'',featured:Number(!!w.featured),
          details:w.details.replace(/\[([^\]]+)\]\([^)]+\)/g,'$1').replaceAll('**','')};
        return columns.map(k=>item[k]);
      });
      download('\ufeff'+[columns,...csv].map(row=>row.map(cell).join(',')).join('\r\n')+'\r\n','text/csv','horii.csv');
    } catch {output.textContent=ja?'CSVを取得できませんでした。再度お試しください。':'Could not download the CSV. Please try again.'}
  });
  if(navigator.clipboard) for(const button of document.querySelectorAll('.copy-bib')){
    button.hidden=false;
    button.addEventListener('click', async ()=>{
      try{
        await navigator.clipboard.writeText(button.nextElementSibling.textContent.trim()+'\n');
        button.textContent=ja?'コピーしました':'Copied';
      }catch{button.textContent=ja?'下のテキストを選択してください':'Select the text below'}
      setTimeout(()=>{button.textContent=ja?'コピー':'Copy'},2500);
    });
  }
  form.hidden=selected.hidden=false;
  restore();
})();
