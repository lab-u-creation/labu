/* Focused LP motion. All content and inquiry anchors remain available without JS. */
(() => {
  'use strict';
  const page = document.querySelector('.service-landing');
  if (!page) return;
  const hero = page.querySelector('.lp-hero');
  const contact = page.querySelector('#lp-contact');
  const sticky = document.querySelector('.lp-sticky-cta');
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const reveals = Array.from(page.querySelectorAll('[data-lp-reveal]'));
  const jumpLinks = Array.from(page.querySelectorAll('.lp-jump-nav a'));
  let heroVisible = true;
  let contactVisible = false;

  function updateSticky() {
    if (!sticky) return;
    const hide = heroVisible || contactVisible || document.hidden;
    sticky.classList.toggle('is-hidden', hide);
    sticky.inert = hide;
    sticky.setAttribute('aria-hidden', String(hide));
  }

  function showAll() {
    reveals.forEach(element => element.classList.add('is-visible'));
  }

  if ('IntersectionObserver' in window) {
    const heroObserver = new IntersectionObserver(entries => {
      heroVisible = entries[0].isIntersecting;
      hero.classList.toggle('is-in-view', heroVisible && !document.hidden);
      updateSticky();
    }, { threshold: 0 });
    heroObserver.observe(hero);
    const contactObserver = new IntersectionObserver(entries => {
      contactVisible = entries[0].isIntersecting;
      updateSticky();
    }, { threshold: 0 });
    contactObserver.observe(contact);
    // An anchored contents bar shows which decision point is currently in view.
    const sectionObserver = new IntersectionObserver(entries => {
      const current = entries.find(entry => entry.isIntersecting);
      if (!current) return;
      jumpLinks.forEach(link => {
        const active = link.hash === '#' + current.target.id;
        link.classList.toggle('is-active', active);
        if (active) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      });
    }, { rootMargin: '-20% 0px -58% 0px', threshold: 0 });
    jumpLinks.forEach(link => {
      const section = page.querySelector(link.hash);
      if (section) sectionObserver.observe(section);
    });
    if (!reduced.matches) {
      document.documentElement.classList.add('lp-motion-ready');
      const revealObserver = new IntersectionObserver(entries => {
        entries.forEach(entry => {
          if (!entry.isIntersecting) return;
          entry.target.classList.add('is-visible');
          revealObserver.unobserve(entry.target);
        });
      }, { threshold: 0.06, rootMargin: '0px 0px -24px 0px' });
      reveals.forEach(element => revealObserver.observe(element));
    } else showAll();
  } else {
    showAll();
    hero.classList.add('is-in-view');
  }
  reduced.addEventListener('change', event => { if (event.matches) showAll(); });
  document.addEventListener('visibilitychange', () => {
    hero.classList.toggle('is-in-view', heroVisible && !document.hidden);
    updateSticky();
  });
  // Keep the fixed CTA out of the way during navigation to the inline form.
  document.querySelectorAll('a[href="#inquiry-start"]').forEach(link => {
    link.addEventListener('click', () => {
      if (sticky) {
        sticky.classList.add('is-hidden');
        sticky.inert = true;
        sticky.setAttribute('aria-hidden', 'true');
      }
    });
  });
})();
