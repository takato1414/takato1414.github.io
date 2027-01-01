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
