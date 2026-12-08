(() => {
  const filters = [...document.querySelectorAll('[data-filter]')];
  const cards = [...document.querySelectorAll('[data-category]')];
  function setFilter(value) {
    filters.forEach(b => { const active = b.dataset.filter === value; b.classList.toggle('active', active); b.setAttribute('aria-pressed', String(active)); });
    cards.forEach(c => { c.hidden = value !== 'all' && !c.dataset.category.split(' ').includes(value); });
    const count = document.querySelector('[data-result-count]');
    if (count) count.textContent = String(cards.filter(c => !c.hidden).length) + '件のサービス';
  }
  filters.forEach(b => b.addEventListener('click', () => { setFilter(b.dataset.filter); history.replaceState(null, '', '#' + b.dataset.filter); }));
  function applyFilterHash(scroll = true) {
    if (!filters.length) return;
    const raw = window.location.hash.slice(1);
    const key = raw === 'specialty' ? 'operations' : raw;
    const matched = filters.some(b => b.dataset.filter === key);
    setFilter(matched ? key : 'all');
    if (matched && scroll) document.querySelector('.filter-row')?.scrollIntoView({ block: 'start' });
  }
  applyFilterHash();
  window.addEventListener('hashchange', () => applyFilterHash());
  document.querySelectorAll('a[href^="#"]').forEach(a => a.addEventListener('click', event => {
    const id = a.getAttribute('href').slice(1);
    const target = document.getElementById(id);
    if (!target) return;
    event.preventDefault();
    target.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
    history.replaceState(null, '', '#' + id);
  }));
  const progress = document.createElement('div');
  progress.className = 'reading-progress';
  progress.setAttribute('aria-hidden', 'true');
  document.body.append(progress);
  const update = () => {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    progress.style.transform = `scaleX(${max > 0 ? window.scrollY / max : 0})`;
  };
  window.addEventListener('scroll', update, { passive: true });
  update();
})();
