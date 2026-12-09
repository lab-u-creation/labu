/* LAB.U motion: progressive enhancement; navigation and filters stay in app.js. */
(() => {
  'use strict';

  const start = () => {
    const root = document.documentElement;
    if (root.classList.contains('motion-ready')) return;

    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)');
    const header = document.querySelector('.site-header');
    const buttons = [...document.querySelectorAll('[data-motion-toggle]')];
    const intro = [...document.querySelectorAll('.intro-animate')];
    const activeSections = [...document.querySelectorAll('.fusion-panel, .business-map-section, .approach-band, [data-scene-container]')];
    const parallax = [...document.querySelectorAll('[data-parallax]')];
    const tiltTargets = [...document.querySelectorAll('[data-tilt]')];
    const parallaxSet = new Set(parallax);
    const sectionSet = new Set(activeSections);
    const nearbyPhotos = new Set();
    const visibleSections = new Set();
    const staleTilts = new Set();
    const candidates = [...new Set(document.querySelectorAll([
      'main [data-reveal]',
      'main [data-reveal-group] > *',
      'main .section-heading',
      'main section h2',
      'main .business-map-copy',
      'main .business-card',
      'main .service-card',
      'main .article-card',
      'main .strength-item',
      'main .business-feature-visual',
      'main .business-feature-copy',
      'main .strengths-visual',
      'main .split-content > .prose',
      'main .approach-steps > *',
      'main .news-row'
    ].join(',')))];
    const candidateSet = new Set(candidates);
    // Animate one wrapper per piece of content, never nested wrappers together.
    const revealTargets = candidates.filter(element => {
      if (element.closest('.intro-animate')) return false;
      for (let parent = element.parentElement; parent; parent = parent.parentElement) {
        if (candidateSet.has(parent)) return false;
      }
      return true;
    });

    let preference = null;
    try {
      const saved = window.localStorage.getItem('labu-motion');
      if (saved === 'paused' || saved === 'running') preference = saved;
    } catch (_) { /* Storage can be unavailable in private or embedded contexts. */ }

    // A reduced-motion preference always starts the page quietly. The visible
    // control remains available for a deliberate choice during this visit.
    let paused = reduced.matches || preference === 'paused';
    let frame = 0;
    let activeTilt = null;
    let revealObserver = null;
    let viewportObserver = null;
    let deliveredReveal = false;
    let lastEffectivePause = null;
    let lastScrollProgress = '';
    let lastHeroShift = '';

    const clamp = (value, minimum, maximum) => Math.min(maximum, Math.max(minimum, value));
    const effectivePause = () => paused || document.hidden;
    const spatialMotion = () => !effectivePause() && !reduced.matches && finePointer.matches;

    function reveal(element) {
      element.classList.add('is-visible');
      revealObserver?.unobserve(element);
    }

    function revealEverything() {
      revealTargets.forEach(reveal);
      intro.forEach(reveal);
      revealObserver?.disconnect();
    }

    function resetTilt(element) {
      if (!element) return;
      element.style.setProperty('--tilt-x', '0deg');
      element.style.setProperty('--tilt-y', '0deg');
      element.style.setProperty('--pointer-x', '50%');
      element.style.setProperty('--pointer-y', '50%');
    }

    function resetSpatialMotion() {
      parallax.forEach(element => element.style.setProperty('--parallax-y', '0px'));
      tiltTargets.forEach(resetTilt);
      activeTilt = null;
      staleTilts.clear();
    }

    function updateActiveSections() {
      const enabled = !effectivePause() && !reduced.matches;
      activeSections.forEach(element => {
        element.classList.toggle('is-inview', enabled && visibleSections.has(element));
      });
    }

    function publishState(force = false) {
      const stopped = effectivePause();
      root.dataset.motion = stopped ? 'paused' : 'running';
      root.classList.toggle('motion-paused', stopped);
      buttons.forEach(button => {
        const label = paused ? '動きを再開' : '動きを止める';
        button.setAttribute('aria-pressed', String(paused));
        button.setAttribute('aria-label', label);
        const text = button.querySelector('[data-motion-label]');
        if (text) text.textContent = label;
      });
      updateActiveSections();
      if (force || stopped !== lastEffectivePause) {
        lastEffectivePause = stopped;
        document.dispatchEvent(new CustomEvent('labu:motion', { detail: { paused: stopped } }));
      }
    }

    function scheduleFrame() {
      if (frame || document.hidden) return;
      frame = window.requestAnimationFrame(renderFrame);
    }

    function renderFrame() {
      frame = 0;
      if (document.hidden) return;
      const y = Math.max(0, window.scrollY || root.scrollTop || 0);
      const viewportHeight = Math.max(1, window.innerHeight);
      const extent = Math.max(0, root.scrollHeight - viewportHeight);
      const progress = (extent ? clamp(y / extent, 0, 1) : 0).toFixed(5);
      const spatial = spatialMotion();
      const heroShift = (spatial ? Math.min(y * 0.075, 44) : 0).toFixed(2) + 'px';
      const photoUpdates = [];
      let tiltUpdate = null;

      // Read geometry first, then write styles; all targets were cached at boot.
      if (spatial) {
        nearbyPhotos.forEach(element => {
          if (element.hidden || !element.getClientRects().length) return;
          const bounds = element.getBoundingClientRect();
          const configured = Number.parseFloat(element.getAttribute('data-parallax'));
          const travel = Number.isFinite(configured) ? clamp(Math.abs(configured), 0, 18) : 12;
          const relative = clamp((viewportHeight / 2 - bounds.top - bounds.height / 2) / (viewportHeight / 2 + bounds.height / 2), -1, 1);
          photoUpdates.push([element, (relative * travel).toFixed(2) + 'px']);
        });
        if (activeTilt) {
          const bounds = activeTilt.element.getBoundingClientRect();
          if (bounds.width && bounds.height) {
            const x = clamp((activeTilt.x - bounds.left) / bounds.width, 0, 1);
            const yPosition = clamp((activeTilt.y - bounds.top) / bounds.height, 0, 1);
            tiltUpdate = { element: activeTilt.element, x, y: yPosition };
          }
        }
      }

      header?.classList.toggle('is-scrolled', y > 24);
      if (progress !== lastScrollProgress) {
        root.style.setProperty('--scroll-progress', progress);
        lastScrollProgress = progress;
      }
      if (heroShift !== lastHeroShift) {
        root.style.setProperty('--hero-shift', heroShift);
        lastHeroShift = heroShift;
      }
      photoUpdates.forEach(([element, shift]) => element.style.setProperty('--parallax-y', shift));
      staleTilts.forEach(resetTilt);
      staleTilts.clear();
      if (tiltUpdate) {
        const { element, x, y: yPosition } = tiltUpdate;
        element.style.setProperty('--tilt-x', ((0.5 - yPosition) * 5).toFixed(2) + 'deg');
        element.style.setProperty('--tilt-y', ((x - 0.5) * 6).toFixed(2) + 'deg');
        element.style.setProperty('--pointer-x', (x * 100).toFixed(2) + '%');
        element.style.setProperty('--pointer-y', (yPosition * 100).toFixed(2) + '%');
      }
    }

    function setPaused(value, persist = false) {
      paused = Boolean(value);
      if (persist) {
        preference = paused ? 'paused' : 'running';
        try { window.localStorage.setItem('labu-motion', preference); } catch (_) { /* Keep the in-memory choice. */ }
      }
      if (paused) revealEverything();
      if (!spatialMotion()) resetSpatialMotion();
      publishState();
      scheduleFrame();
    }

    buttons.forEach(button => button.addEventListener('click', event => {
      event.preventDefault();
      setPaused(!paused, true);
    }));
    window.addEventListener('scroll', scheduleFrame, { passive: true });
    window.addEventListener('resize', scheduleFrame, { passive: true });
    window.addEventListener('pageshow', () => { publishState(true); scheduleFrame(); });
    document.addEventListener('visibilitychange', () => {
      if (document.hidden && frame) { window.cancelAnimationFrame(frame); frame = 0; }
      if (document.hidden) resetSpatialMotion();
      publishState();
      scheduleFrame();
    });

    const listenMedia = (query, callback) => {
      if (query.addEventListener) query.addEventListener('change', callback);
      else if (query.addListener) query.addListener(callback);
    };
    listenMedia(reduced, () => setPaused(reduced.matches || preference === 'paused'));
    listenMedia(finePointer, () => {
      if (!spatialMotion()) resetSpatialMotion();
      scheduleFrame();
    });

    tiltTargets.forEach(element => {
      const point = event => {
        if (!spatialMotion() || event.pointerType === 'touch') return;
        if (activeTilt && activeTilt.element !== element) staleTilts.add(activeTilt.element);
        activeTilt = { element, x: event.clientX, y: event.clientY };
        scheduleFrame();
      };
      const leave = () => {
        if (activeTilt?.element === element) { activeTilt = null; staleTilts.add(element); scheduleFrame(); }
      };
      element.addEventListener('pointerenter', point, { passive: true });
      element.addEventListener('pointermove', point, { passive: true });
      element.addEventListener('pointerleave', leave, { passive: true });
      element.addEventListener('pointercancel', leave, { passive: true });
    });

    // A focused or anchor-targeted control must never wait for its reveal.
    const revealAncestors = element => {
      for (let node = element; node && node !== root; node = node.parentElement) {
        if (node.classList?.contains('motion-reveal')) reveal(node);
      }
    };
    document.addEventListener('focusin', event => revealAncestors(event.target));
    window.addEventListener('hashchange', () => {
      try { revealAncestors(document.getElementById(decodeURIComponent(window.location.hash.slice(1)))); } catch (_) { /* Ignore malformed fragments. */ }
      scheduleFrame();
    });

    try {
      if ('IntersectionObserver' in window) {
        viewportObserver = new IntersectionObserver(entries => {
          entries.forEach(entry => {
            const { target, isIntersecting } = entry;
            if (sectionSet.has(target)) {
              if (isIntersecting) visibleSections.add(target); else visibleSections.delete(target);
            }
            if (parallaxSet.has(target)) {
              if (isIntersecting) nearbyPhotos.add(target); else nearbyPhotos.delete(target);
            }
          });
          updateActiveSections();
          scheduleFrame();
        }, { threshold: 0 });
        [...new Set([...activeSections, ...parallax])].forEach(element => viewportObserver.observe(element));

        revealObserver = new IntersectionObserver(entries => {
          deliveredReveal = true;
          entries.forEach(entry => { if (entry.isIntersecting) reveal(entry.target); });
        }, { threshold: 0, rootMargin: '0px 0px 110px 0px' });
      }
    } catch (_) {
      viewportObserver?.disconnect();
      revealObserver?.disconnect();
      viewportObserver = null;
      revealObserver = null;
    }

    if (!viewportObserver) {
      // Without IO, entrance effects stay off and cached photos remain usable.
      parallax.forEach(element => nearbyPhotos.add(element));
    }

    // All handlers are ready before any opt-in class can conceal a target.
    publishState(true);
    root.classList.add('motion-ready');
    if (revealObserver && !paused && !reduced.matches) {
      try {
        const siblingCounts = new Map();
        revealTargets.forEach(element => {
          const index = siblingCounts.get(element.parentElement) || 0;
          siblingCounts.set(element.parentElement, index + 1);
          element.style.setProperty('--reveal-delay', Math.min(index * 35, 120) + 'ms');
          revealObserver.observe(element);
          element.classList.add('motion-reveal');
        });
        intro.forEach((element, index) => {
          element.style.setProperty('--reveal-delay', Math.min(index * 75, 300) + 'ms');
          element.classList.add('motion-reveal');
        });
        window.requestAnimationFrame(() => window.requestAnimationFrame(() => intro.forEach(reveal)));
        // Do not leave content hidden if an observer implementation fails.
        window.setTimeout(() => { if (!deliveredReveal) revealEverything(); }, 1500);
      } catch (_) { revealEverything(); }
    } else {
      revealEverything();
    }
    scheduleFrame();
  };

  const boot = () => {
    try { start(); }
    catch (_) {
      const root = document.documentElement;
      root.dataset.motion = 'paused';
      root.classList.remove('motion-ready');
      root.classList.add('motion-paused');
      document.querySelectorAll('.motion-reveal, .intro-animate').forEach(element => {
        element.classList.remove('motion-reveal');
        element.classList.add('is-visible');
      });
      document.dispatchEvent(new CustomEvent('labu:motion', { detail: { paused: true } }));
    }
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot, { once: true });
  else boot();
})();
