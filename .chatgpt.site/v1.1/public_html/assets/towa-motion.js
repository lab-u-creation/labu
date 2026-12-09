/* Towa portraits: whole-image motion, visible-only playback and gentle pointer
   depth. The existing motion.js owns the user's pause preference and reveals. */
(() => {
  'use strict';

  function start() {
    const root = document.documentElement;
    if (root.classList.contains('towa-motion-initialized')) return;
    const portraits = [...document.querySelectorAll('.hero-towa, .towa-note, .cta-towa-stage')];
    if (!portraits.length || !('IntersectionObserver' in window)) return;

    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)');
    let frame = 0;
    let previousTime = 0;
    const records = portraits.map(element => {
      const hero = element.classList.contains('hero-towa');
      const image = element.querySelector(hero ? '.hero-towa-portrait img' : '.towa-note-portrait img, .cta-towa-portrait img');
      return {
        element,
        image,
        stage: hero ? element.closest('.hero-with-towa') || element : element.closest('.contact-band-inner, .business-inquiry') || element,
        hero,
        visible: false,
        active: false,
        loaded: Boolean(image?.complete && image.naturalWidth),
        pointer: null,
        dirty: false,
        x: 0,
        y: 0,
        targetX: 0,
        targetY: 0,
      };
    }).filter(record => record.image);
    if (!records.length) return;

    const byElement = new Map(records.map(record => [record.element, record]));
    const enabled = () => root.dataset.motion !== 'paused' && !document.hidden && !reduced.matches;
    const spatial = () => enabled() && finePointer.matches;
    const clamp = (value, low, high) => Math.min(high, Math.max(low, value));

    function writePosition(record) {
      record.element.style.setProperty('--towa-pointer-x', record.x.toFixed(3) + 'px');
      record.element.style.setProperty('--towa-pointer-y', record.y.toFixed(3) + 'px');
    }

    function resetPointer(record) {
      record.pointer = null;
      record.dirty = false;
      record.x = record.y = record.targetX = record.targetY = 0;
      writePosition(record);
    }

    function cancelFrame() {
      if (frame) window.cancelAnimationFrame(frame);
      frame = 0;
      previousTime = 0;
    }

    function refreshState() {
      const running = enabled();
      records.forEach(record => {
        record.active = running && record.visible && record.loaded;
        record.element.classList.toggle('towa-is-active', record.active);
        if (!record.active || !finePointer.matches) resetPointer(record);
      });
      if (!spatial() || !records.some(record => record.active)) cancelFrame();
    }

    function scheduleFrame() {
      if (!frame && spatial()) frame = window.requestAnimationFrame(renderFrame);
    }

    function renderFrame(time) {
      frame = 0;
      if (!spatial()) { previousTime = 0; return; }
      const elapsed = previousTime ? clamp(time - previousTime, 1, 50) : 16.67;
      const smoothing = 1 - Math.exp(-elapsed / 115);
      previousTime = time;

      // Read geometry first. Pointer events are coalesced into one update per
      // frame, and no frame loop runs once the small movement has settled.
      records.forEach(record => {
        if (!record.active || !record.dirty || !record.pointer) return;
        const bounds = record.stage.getBoundingClientRect();
        if (bounds.width && bounds.height) {
          const x = clamp((record.pointer.x - bounds.left) / bounds.width * 2 - 1, -1, 1);
          const y = clamp((record.pointer.y - bounds.top) / bounds.height * 2 - 1, -1, 1);
          record.targetX = x * (record.hero ? 8 : 2.2);
          record.targetY = y * (record.hero ? 5 : 1.5);
        }
        record.dirty = false;
      });

      let unsettled = false;
      records.forEach(record => {
        if (!record.active) return;
        record.x += (record.targetX - record.x) * smoothing;
        record.y += (record.targetY - record.y) * smoothing;
        if (Math.abs(record.targetX - record.x) < .015) record.x = record.targetX;
        if (Math.abs(record.targetY - record.y) < .015) record.y = record.targetY;
        if (record.x !== record.targetX || record.y !== record.targetY) unsettled = true;
        writePosition(record);
      });
      if (unsettled) scheduleFrame();
      else previousTime = 0;
    }

    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        const record = byElement.get(entry.target);
        if (record) record.visible = entry.isIntersecting;
      });
      refreshState();
    }, { threshold: 0, rootMargin: '0px' });

    records.forEach(record => {
      record.element.classList.add('towa-motion-ready');
      observer.observe(record.element);
      record.image.addEventListener('load', () => { record.loaded = true; refreshState(); }, { once: true });
      record.image.addEventListener('error', () => { record.loaded = false; refreshState(); }, { once: true });

      const point = event => {
        if (!record.active || !spatial() || event.pointerType === 'touch') return;
        record.pointer = { x: event.clientX, y: event.clientY };
        record.dirty = true;
        scheduleFrame();
      };
      const leave = () => {
        record.pointer = null;
        record.dirty = false;
        record.targetX = record.targetY = 0;
        if (record.active) scheduleFrame();
      };
      record.stage.addEventListener('pointerenter', point, { passive: true });
      record.stage.addEventListener('pointermove', point, { passive: true });
      record.stage.addEventListener('pointerleave', leave, { passive: true });
      record.stage.addEventListener('pointercancel', leave, { passive: true });
    });

    const mediaChange = query => {
      if (query.addEventListener) query.addEventListener('change', refreshState);
      else if (query.addListener) query.addListener(refreshState);
    };
    mediaChange(reduced);
    mediaChange(finePointer);
    document.addEventListener('labu:motion', refreshState);
    document.addEventListener('visibilitychange', refreshState);
    window.addEventListener('pageshow', refreshState);
    window.addEventListener('blur', () => {
      records.forEach(resetPointer);
      cancelFrame();
    });
    // Also respect state changed directly on the root by future page controls.
    new MutationObserver(refreshState).observe(root, { attributes: true, attributeFilter: ['data-motion'] });
    root.classList.add('towa-motion-initialized');
    refreshState();
  }

  function boot() {
    try { start(); }
    catch (_) {
      // Motion is optional: every original portrait remains visible and usable.
      document.querySelectorAll('.towa-motion-ready').forEach(element => {
        element.classList.remove('towa-motion-ready', 'towa-is-active');
        element.style.removeProperty('--towa-pointer-x');
        element.style.removeProperty('--towa-pointer-y');
      });
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot, { once: true });
  else boot();
})();
