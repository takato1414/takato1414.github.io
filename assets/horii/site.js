(() => {
  'use strict';
  const $ = selector => document.querySelector(selector);
  const ja = document.documentElement.lang === 'ja';
  const words = text => text.normalize('NFKC').toLowerCase().trim().split(/\s+/).filter(Boolean);
  const norm = text => text.normalize('NFKC').toLowerCase().replace(/[\s‐‑–—-]+/g,'');
  const message = n => ja ? n + '件' : n + (n === 1 ? ' result' : ' results');
  const toggle = $('.toggle');
  const nav = $('#nav');
  function setMenu(open) {
    nav.classList.toggle('open',open);
    toggle.setAttribute('aria-expanded', String(open));
  }
  // Keep the expanded menu next to its trigger in keyboard order.
  const tools = $('.tools');
  toggle.hidden = false;
  let desktop;
  function positionMenu() {
    const wide = getComputedStyle(toggle).display === 'none';
    if (wide === desktop) return;
    desktop = wide;
    setMenu(false);
    if (desktop) $('.dock').after(nav);
    else tools.after(nav);
  }
  positionMenu();
  // Keep keyboard navigation clear of the fixed controls on short displays.
  document.addEventListener('focusin',e => {
    const dock = $('.dock');
    if (dock.contains(e.target) || e.target.closest('dialog,header') ||
        getComputedStyle(dock).position !== 'fixed') return;
    requestAnimationFrame(() => {
      if (document.activeElement !== e.target) return;
      const rect = e.target.getBoundingClientRect();
      const room = dock.getBoundingClientRect().top - 12;
      if (rect.bottom > room && rect.height < room) window.scrollBy(0,rect.bottom-room);
    });
  });
  if (window.ResizeObserver) new ResizeObserver(positionMenu).observe(toggle);
  else window.addEventListener('resize',positionMenu);
  document.addEventListener('focusin',e => {
    if (!toggle.contains(e.target) && !nav.contains(e.target)) setMenu(false);
  });
  toggle.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && nav.classList.contains('open')) {
      setMenu(false);
      toggle.focus();
    }
  });
  document.addEventListener('click', e => {
    if (!toggle.contains(e.target)) setMenu(false);
  });
  document.documentElement.classList.add('js');

  // Native document links and every study remain available without scripting.
  const selector = $('.selector');
  if (selector) {
    const tabs = [...selector.querySelectorAll('[role="tab"]')];
    const language = $('.language');
    const panels = tabs.map(tab => document.getElementById(tab.getAttribute('aria-controls')));
    function select(i,focus=false,remember=false) {
      tabs.forEach((tab,j) => {
        tab.setAttribute('aria-selected',String(j === i));
        tab.tabIndex = j === i ? 0 : -1;
        panels[j].hidden = j !== i;
      });
      language.hash = i ? panels[i].id : '';
      if (focus) tabs[i].focus({preventScroll:true});
      if (remember && /^https?:$/.test(location.protocol)) {
        const dest = new URL(location.href);
        dest.hash = panels[i].id;
        history.replaceState(history.state,'',dest);
      }
    }
    function followHash() {
      const i = panels.findIndex(p => '#'+p.id === location.hash);
      if (i >= 0) select(i);
    }
    tabs.forEach((tab,i) => {
      const panel = panels[i];
      panel.setAttribute('role','tabpanel');
      panel.setAttribute('aria-labelledby',tab.id);
      panel.tabIndex = 0;
      tab.addEventListener('click',() => select(i,false,true));
      tab.addEventListener('keydown',e => {
        const actions = {ArrowLeft:(i+tabs.length-1)%tabs.length,ArrowRight:(i+1)%tabs.length,Home:0,End:tabs.length-1};
        if (!Object.hasOwn(actions,e.key)) return;
        e.preventDefault();
        select(actions[e.key],true,true);
      });
    });
    select(0);
    followHash();
    selector.hidden = false;
    window.addEventListener('hashchange',followHash);
  }

  const dialog = $('#search');
  const trigger = $('#open-search');
  if (dialog.showModal) {
    let index;
    const input = $('#query'), hits = $('#hits'), state = $('#search-state');
    function show() {
      if (!index) return;
      const terms = words(input.value).map(norm);
      hits.replaceChildren();
      if (!terms.length) {
        state.textContent = ja ? 'スペースで区切って複数の語を検索できます。' : 'Separate keywords with spaces.';
        return;
      }
      const matches = index.filter(p => terms.every(t => p.match.includes(t)));
      matches.sort((a,b) => Number(terms.every(t => norm(b.title).includes(t))) - Number(terms.every(t => norm(a.title).includes(t))));
      state.textContent = matches.length ? message(matches.length) : (ja ? '該当するページはありません。別の語で検索してください。' : 'No matches. Try a different keyword.');
      for (const p of matches) {
        const li = document.createElement('li'), a = document.createElement('a');
        a.href = p.url;
        if (p.url === document.body.dataset.root + 'publications/') a.href += '?q=' + encodeURIComponent(input.value.trim());
        a.textContent = p.title;
        a.addEventListener('click',() => dialog.close());
        li.append(a);
        hits.append(li);
      }
    }
    trigger.hidden = false;
    trigger.addEventListener('click', async () => {
      setMenu(false);
      dialog.showModal();
      input.focus();
      if (!index) {
        state.textContent = ja ? '読み込み中…' : 'Loading…';
        try {
          const response = await fetch(document.body.dataset.root + 'index.json');
          if (!response.ok) throw new Error('Search index unavailable');
          index = (await response.json()).map(p => ({...p,match:norm(p.title + ' ' + p.text)}));
        } catch {
          state.textContent = ja ? '検索データを取得できません。もう一度お試しください。' : 'Could not load the index. Please try again.';
          return;
        }
      }
      show();
    });
    input.addEventListener('input',show);
    dialog.addEventListener('close',() => trigger.focus());
    dialog.addEventListener('click', e => {
      if (e.target !== dialog) return;
      const box = dialog.getBoundingClientRect();
      if (e.clientX < box.left || e.clientX > box.right || e.clientY < box.top || e.clientY > box.bottom) dialog.close();
    });
  }

  if ($('.pubfilter')) {
    const search = $('#filter'), kind = $('#kind'), year = $('#year'), count = $('#count');
    const list = [...document.querySelectorAll('.bibliography')];
    const entries = [...document.querySelectorAll('.bibliography li')].map(node => {
      const visible = node.cloneNode(true);
      for (const link of visible.querySelectorAll('a')) link.replaceWith(' ');
      const dates = (visible.textContent.replace(/arXiv:\s*\d{4}\.\d+/gi,'').match(/\b(?:19|20)\d{2}\b/g) || []);
      return {node, section:node.closest('.bibliography').id, year:dates.at(-1),
        match:norm(node.textContent + ' ' + [...node.querySelectorAll('a')].map(a => a.href).join(' '))};
    });
    for (const y of [...new Set(entries.map(i=>i.year).filter(Boolean))].sort().reverse()) year.add(new Option(y,y));
    const url = new URL(location.href);
    search.value = url.searchParams.get('q') || '';
    for (const field of [kind,year]) {
      const val = url.searchParams.get(field.id);
      if (val && [...field.options].some(o=>o.value === val)) field.value = val;
    }
    function apply(changeURL) {
      const terms = words(search.value).map(norm);
      let n = 0;
      for (const entry of entries) {
        entry.node.hidden = !!((kind.value && entry.section !== kind.value) ||
          (year.value && entry.year !== year.value) || !terms.every(t=>entry.match.includes(t)));
        if (!entry.node.hidden) n++;
      }
      for (const section of list) section.hidden = !section.querySelector('li:not([hidden])');
      count.textContent = n ? (ja ? '全' + entries.length + '件中' + n + '件を表示' : n + ' of ' + entries.length + ' entries') :
        (ja ? '該当する業績がありません。条件を解除してお試しください。' : 'No matches. Try clearing the filters.');
      if (changeURL && /^https?:$/.test(location.protocol) && !document.body.dataset.preview) {
        const next = new URL(location.href);
        for (const [key,val] of [['q',search.value],['kind',kind.value],['year',year.value]]) {
          if (val) next.searchParams.set(key,val);
          else next.searchParams.delete(key);
        }
        next.hash = '';
        history.replaceState(null,'',next);
      }
    }
    for (const input of [search,kind,year]) input.addEventListener('input',()=>apply(true));
    $('#reset').addEventListener('click', () => {
      search.value = kind.value = year.value = '';
      apply(true);
      search.focus();
    });
    $('.pubfilter').hidden = false;
    apply(false);
  }

  const copy = $('#copy');
  if (copy && navigator.clipboard) {
    copy.hidden = false;
    copy.addEventListener('click',async () => {
      try {
        await navigator.clipboard.writeText($('.email').textContent.trim());
        $('#copy-result').textContent = ja ? 'コピーしました。' : 'Copied.';
      } catch {
        $('#copy-result').textContent = ja ? '上のアドレスを選択してコピーしてください。' : 'Please select and copy the address above.';
      }
    });
  }
})();
