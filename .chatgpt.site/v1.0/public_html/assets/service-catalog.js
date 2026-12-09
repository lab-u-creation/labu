/* Open the relevant native disclosure before following a product deep link. */
(() => {
  'use strict';
  const revealTarget = (hash, scroll = false) => {
    if (!/^#(?:catalog-|product-|plan-)/.test(hash)) return;
    let id;
    try { id = decodeURIComponent(hash.slice(1)); } catch { return; }
    const target = document.getElementById(id);
    if (!target) return;
    let node = target;
    while (node) {
      if (node.tagName === 'DETAILS') node.open = true;
      node = node.parentElement;
    }
    if (scroll) requestAnimationFrame(() => {
      target.scrollIntoView({block: 'start', behavior: 'instant'});
    });
  };
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href^="#"]');
    if (link) revealTarget(link.getAttribute('href'));
  });
  window.addEventListener('hashchange', () => revealTarget(location.hash, true));
  revealTarget(location.hash, true);
})();
