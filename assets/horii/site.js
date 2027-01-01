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
  // Match the DOM tab order to the stacked navigation on small screens.
  const tools = $('.tools');
  toggle.hidden = false;
  let desktop;
  function positionMenu() {
    const wide = getComputedStyle(toggle).display === 'none';
    if (wide === desktop) return;
    desktop = wide;
    setMenu(false);
    if (desktop) tools.before(nav);
    else tools.after(nav);
  }
  positionMenu();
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

  // Manual, progressively enhanced gallery. The source lists all studies in reading order.
  const gallery = $('.stage');
  if (gallery) {
    const slides = [...gallery.querySelectorAll('.experiment')];
    const controls = gallery.querySelector('.controls');
    const buttons = controls.querySelectorAll('button');
    const counter = controls.querySelector('.counter');
    const status = controls.querySelector('[role="status"]');
    let position = 0;
    function showStudy(index, announce) {
      position = (index + slides.length) % slides.length;
      slides.forEach((slide, i) => { slide.toggleAttribute('inert', i !== position); });
      counter.textContent = [position + 1, slides.length].map(n => String(n).padStart(2,'0')).join(' / ');
      if (announce) status.textContent = counter.textContent + ' ' + slides[position].querySelector('h2').textContent;
    }
    if (slides.length > 1) {
      gallery.classList.add('interactive');
      controls.hidden = false;
      showStudy(0, false);
      buttons[0].addEventListener('click', () => showStudy(position - 1, true));
      buttons[1].addEventListener('click', () => showStudy(position + 1, true));
    }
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
