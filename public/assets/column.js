(() => {
  'use strict';
  const library = document.querySelector('[data-column-library]');
  if (!library) return;
  const form = library.querySelector('[data-column-search]');
  const input = form?.querySelector('input[name="q"]');
  const grid = library.querySelector('[data-column-grid]');
  const count = library.querySelector('[data-column-count]');
  const pagination = library.querySelector('[data-column-pagination]');
  const empty = library.querySelector('[data-column-empty]');
  const reset = library.querySelector('.column-search-reset');
  const category = library.dataset.category || 'all';
  const size = Number(library.dataset.pageSize) || 12;
  if (!form || !input || !grid || !count || !pagination || !empty || !reset) return;
  let catalog;
  const route = (key = category, page = 1) => {
    const base = key === 'all' ? '/column/' : `/column/category/${key}/`;
    return page > 1 ? `${base}page/${page}/` : base;
  };
  const state = () => {
    const url = new URL(window.location.href);
    const raw = (url.searchParams.get('q') || '').slice(0, 120);
    const routePage = Number(url.pathname.match(/\/page\/(\d+)\//)?.[1]) || 1;
    const queryPage = Number(url.searchParams.get('page')) || 1;
    return { query: raw.trim(), page: Math.max(1, raw.trim() ? queryPage : routePage) };
  };
  const normal = text => String(text || '').normalize('NFKC').toLocaleLowerCase('ja');
  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };
  const urlFor = (key, query, page = 1) => {
    if (!query) return route(key, page);
    const url = new URL(route(key), window.location.origin);
    url.searchParams.set('q', query);
    if (page > 1) url.searchParams.set('page', String(page));
    return url.pathname + url.search;
  };
  function articleCard(article) {
    const card = el('article', `column-card column-card-${article.categoryKey}`);
    const imageLink = el('a', 'column-card-image' + (/\.svg$/i.test(article.coverImage) ? ' column-card-graphic' : ''));
    imageLink.href = article.route;
    imageLink.tabIndex = -1;
    imageLink.setAttribute('aria-hidden', 'true');
    const image = el('img');
    image.src = article.coverImage;
    image.alt = '';
    image.width = 800;
    image.height = 500;
    image.loading = 'lazy';
    image.decoding = 'async';
    imageLink.append(image);
    const copy = el('div', 'column-card-copy');
    const meta = el('div', 'column-card-meta');
    const label = catalog.categories[article.categoryKey]?.short || article.category;
    const time = el('time', '', article.publishedAt.replaceAll('-', '.'));
    time.dateTime = article.publishedAt;
    meta.append(el('span', '', label), time);
    const heading = el('h2');
    const link = el('a', '', article.title);
    link.href = article.route;
    heading.append(link);
    const read = el('a', 'column-card-read', '記事を読む');
    read.href = article.route;
    read.setAttribute('aria-label', article.title + 'を読む');
    copy.append(meta, heading, el('p', 'column-card-description', article.description), read);
    card.append(imageLink, copy);
    return card;
  }
  function pageLink(label, number, query, relation) {
    const link = el('a', '', label);
    link.href = urlFor(category, query, number);
    link.dataset.columnPage = String(number);
    link.setAttribute('aria-label', /^\d+$/.test(label) ? label + 'ページ目' : label);
    if (relation) link.rel = relation;
    return link;
  }
  function render(shouldFocus = false) {
    if (!catalog) return;
    const current = state();
    const words = normal(current.query).split(/\s+/).filter(Boolean);
    const matches = catalog.articles.filter(article => {
      if (category !== 'all' && article.categoryKey !== category) return false;
      const text = normal([article.title, article.description, article.keyword, article.category].join(' '));
      return words.every(word => text.includes(word));
    });
    const pages = Math.max(1, Math.ceil(matches.length / size));
    const page = Math.min(current.page, pages);
    input.value = current.query;
    if (page !== current.page) history.replaceState(null, '', urlFor(category, current.query, page));
    const first = matches.length ? (page - 1) * size + 1 : 0;
    const last = Math.min(page * size, matches.length);
    count.replaceChildren(el('strong', '', String(matches.length)), document.createTextNode('記事'), el('span', '', `／ ${first}–${last}件を表示`));
    grid.replaceChildren(...matches.slice((page - 1) * size, page * size).map(articleCard));
    empty.hidden = matches.length !== 0;
    reset.hidden = !current.query;
    reset.href = route(category);
    library.querySelectorAll('[data-column-category]').forEach(link => {
      link.href = urlFor(link.dataset.columnCategory, current.query);
    });
    pagination.replaceChildren();
    if (pages > 1) {
      if (page > 1) pagination.append(pageLink('前へ', page - 1, current.query, 'prev'));
      const numbers = [...new Set([1, pages, ...Array.from({length: Math.min(pages, page + 2) - Math.max(1, page - 2) + 1}, (_, i) => Math.max(1, page - 2) + i)])].sort((a,b) => a-b);
      let previous;
      for (const number of numbers) {
        if (previous && number > previous + 1) {
          const gap = el('span', 'column-pagination-gap', '…');
          gap.setAttribute('aria-hidden', 'true');
          pagination.append(gap);
        }
        if (number === page) {
          const marker = el('span', 'column-page-current');
          marker.setAttribute('aria-current', 'page');
          marker.append(el('span', 'sr-only', '現在のページ '), document.createTextNode(String(number)));
          pagination.append(marker);
        } else pagination.append(pageLink(String(number), number, current.query));
        previous = number;
      }
      if (page < pages) pagination.append(pageLink('次へ', page + 1, current.query, 'next'));
    }
    if (shouldFocus) library.querySelector('#column-results')?.focus({preventScroll:false});
  }
  form.addEventListener('submit', event => {
    event.preventDefault();
    const query = input.value.trim().slice(0,120);
    history.pushState(null, '', urlFor(category, query));
    render(true);
  });
  pagination.addEventListener('click', event => {
    const link = event.target.closest('a[data-column-page]');
    if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (!state().query) return; // Ordinary static pagination remains native.
    event.preventDefault();
    history.pushState(null, '', link.href);
    render(true);
  });
  window.addEventListener('popstate', () => render());
  fetch('/assets/column-index.json', {credentials:'same-origin'})
    .then(response => {if (!response.ok) throw new Error('Column index unavailable'); return response.json();})
    .then(data => {
      if (!Array.isArray(data.articles) || !data.categories) throw new Error('Invalid column index');
      catalog = data;
      form.hidden = false;
      render();
    })
    .catch(() => { /* Keep the complete static archive and navigation usable. */ });
})();
