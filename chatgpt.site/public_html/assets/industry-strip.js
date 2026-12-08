/* Visible-only CSS marquee. Pause controls and preference belong to motion.js. */
(() => {
  'use strict';
  const start = () => {
    const sections = [...document.querySelectorAll('.industry-strip')];
    if (!sections.length || document.documentElement.classList.contains('industry-strip-ready')) return;
    const root = document.documentElement;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    const visible = new Set();
    const refresh = () => {
      const allowed = root.dataset.motion !== 'paused' && !document.hidden && !reduced.matches;
      sections.forEach(section => section.classList.toggle('is-industry-running', allowed && visible.has(section)));
    };

    if ('IntersectionObserver' in window) {
      const observer = new IntersectionObserver(entries => {
        entries.forEach(entry => {
          if (entry.isIntersecting) visible.add(entry.target);
          else visible.delete(entry.target);
        });
        refresh();
      }, {threshold:0});
      sections.forEach(section => observer.observe(section));
    }
    // Without IntersectionObserver the original images stay static and visible.
    if (reduced.addEventListener) reduced.addEventListener('change', refresh);
    else if (reduced.addListener) reduced.addListener(refresh);
    document.addEventListener('labu:motion', refresh);
    document.addEventListener('visibilitychange', refresh);
    window.addEventListener('pageshow', refresh);
    new MutationObserver(refresh).observe(root, {attributes:true,attributeFilter:['data-motion']});
    root.classList.add('industry-strip-ready');
    refresh();
  };
  const boot = () => {
    try {start();}
    catch (_) {document.querySelectorAll('.industry-strip').forEach(section => section.classList.remove('is-industry-running'));}
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot, {once:true});
  else boot();
})();
