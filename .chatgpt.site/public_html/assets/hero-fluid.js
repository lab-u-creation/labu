/* LAB.U hero interaction. Numerical fluid simulation is provided by the
   official PavelDoGreat solver in vendor/pavel-fluid-engine.js (MIT). */
(() => {
  'use strict';

  function boot() {
    const hero = document.querySelector('.hero-with-fluid');
    const canvas = hero?.querySelector('[data-hero-fluid]');
    if (!hero || !canvas || hero.dataset.fluidInitialized) return;
    hero.dataset.fluidInitialized = 'true';

    const root = document.documentElement;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    const coarse = window.matchMedia('(pointer: coarse)');
    const palette = [
      { r:.018, g:.135, b:.54 },
      { r:.018, g:.30, b:.47 },
      { r:.15, g:.10, b:.48 },
      { r:.015, g:.22, b:.57 }
    ];
    let engine = null;
    let failed = false;
    let visible = true;
    let frame = 0;
    let lastTime = 0;
    let lastPaint = 0;
    let lastInteraction = 0;
    let elapsed = 0;
    let ambientAccumulator = 0;
    let resizePending = false;
    let initialized = false;
    let colorIndex = 0;
    const pointers = new Map();
    const pending = new Map();
    const clamp = (n, low, high) => Math.min(high, Math.max(low, n));
    const color = strength => {
      const base = palette[(colorIndex++) % palette.length];
      return { r:base.r * strength, g:base.g * strength, b:base.b * strength };
    };
    const enabled = () => !failed && visible && !document.hidden &&
      !reduced.matches && root.dataset.motion !== 'paused';

    function stop() {
      if (frame) cancelAnimationFrame(frame);
      frame = 0;
      lastTime = lastPaint = 0;
      pending.clear();
      pointers.clear();
    }

    function fallback(error) {
      failed = true;
      stop();
      hero.dataset.fluid = 'fallback';
      // Expose only a bounded technical failure reason for diagnostics; this
      // never changes the visible text or collects visitor information.
      if (error) hero.dataset.fluidError = String(error.message || error).slice(0,240);
    }

    function seed() {
      // A deliberate, asymmetric ribbon sits mainly behind Towa. These are
      // actual dye/velocity injections into the upstream solver.
      const points = coarse.matches
        ? [[.40,.39,85,170],[.64,.46,-100,100],[.79,.32,-80,-100],[.56,.23,100,90]]
        : [[.58,.18,90,190],[.68,.37,-100,120],[.79,.57,-135,35],[.90,.73,-110,-110],[.90,.31,-90,160],[.55,.65,100,-85]];
      points.forEach((p,i) => engine.splat(...p, color(i % 2 ? .8 : 1.3), .68));
      // A few solver steps soften the seeded ink without a long synchronous
      // GPU warm-up; the next visible frames continue the simulation.
      const warmupSteps=coarse.matches ? 3 : 4;
      for (let i=0;i<warmupSteps;i++) engine.advance(1/60);
    }

    function initialize() {
      if (engine || failed) return Boolean(engine);
      if (typeof window.LabuFluidEngine !== 'function') { fallback('Fluid engine script is unavailable'); return false; }
      try {
        const small = coarse.matches || window.innerWidth <= 700;
        engine = window.LabuFluidEngine(canvas, {
          simResolution: small ? 64 : 96,
          dyeResolution: small ? 320 : 640,
          pressureIterations: small ? 12 : 16,
          maxDpr: small ? 1 : 1.25
        });
        seed();
        initialized = true;
        return true;
      } catch (error) {
        fallback(error);
        return false;
      }
    }

    function refresh() {
      if (!enabled()) {
        stop();
        if (!failed) hero.dataset.fluid = initialized ? 'paused' : 'static';
        return;
      }
      if (!initialize()) return;
      hero.dataset.fluid = 'ready';
      if (!frame) frame = requestAnimationFrame(draw);
    }

    function ambient(dt, now) {
      ambientAccumulator += dt;
      if (now - lastInteraction < 1800 || ambientAccumulator < .15) return;
      ambientAccumulator = 0;
      const t = elapsed * .34;
      const x = coarse.matches ? .57 + .22*Math.cos(t) : .75 + .16*Math.cos(t);
      const y = coarse.matches ? .33 + .12*Math.sin(t*1.3) : .48 + .28*Math.sin(t*1.2);
      engine.splat(x,y,-Math.sin(t)*40,Math.cos(t*1.2)*48,color(.16),.34);
    }

    function draw(now) {
      frame = 0;
      if (!enabled()) { refresh(); return; }
      const interval = coarse.matches ? 1000/30 : 1000/60;
      if (lastPaint && now-lastPaint < interval-.8) {
        frame=requestAnimationFrame(draw);
        return;
      }
      const dt=lastTime ? clamp((now-lastTime)/1000,.001,.033) : 1/60;
      lastTime=lastPaint=now;
      elapsed+=dt;
      try {
        if (resizePending) { engine.resize(); resizePending=false; }
        pending.forEach(p => {
          engine.splat(p.x,p.y,p.dx,p.dy,p.color,coarse.matches ? .30 : .19);
        });
        pending.clear();
        ambient(dt,now);
        engine.advance(dt);
      } catch (error) { fallback(error); return; }
      frame=requestAnimationFrame(draw);
    }

    function point(event) {
      if (!enabled() || !engine || !event.isPrimary) return;
      if (event.pointerType==='touch' && event.type==='pointermove' && !pointers.has(event.pointerId)) return;
      const bounds=hero.getBoundingClientRect();
      if (!bounds.width || !bounds.height) return;
      const x=clamp((event.clientX-bounds.left)/bounds.width,0,1);
      const y=1-clamp((event.clientY-bounds.top)/bounds.height,0,1);
      const previous=pointers.get(event.pointerId);
      const aspect=bounds.width/bounds.height;
      pointers.set(event.pointerId,{x,y});
      if (!previous) {
        if (event.type==='pointerdown') {
          pending.set(event.pointerId,{x,y,dx:25,dy:35,color:color(.8)});
        }
        return;
      }
      const dx=clamp((x-previous.x)*(aspect<1?aspect:1),-.09,.09)*4200;
      const dy=clamp((y-previous.y)/(aspect>1?aspect:1),-.09,.09)*4200;
      if (Math.abs(dx)+Math.abs(dy)<.2) return;
      pending.set(event.pointerId,{x,y,dx,dy,color:color(.8)});
      lastInteraction=performance.now();
      hero.dataset.fluidTouched='true';
    }

    // Passive listeners on the section keep links, buttons, text selection and
    // normal touch scrolling available. The canvas itself receives no events.
    hero.addEventListener('pointerenter',point,{passive:true});
    hero.addEventListener('pointerdown',point,{passive:true});
    hero.addEventListener('pointermove',point,{passive:true});
    ['pointerleave','pointercancel','pointerup'].forEach(type => {
      hero.addEventListener(type,event => {
        pointers.delete(event.pointerId);
        if (type!=='pointerup') pending.delete(event.pointerId);
      },{passive:true});
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(entries => {
        visible=entries[0].isIntersecting;
        refresh();
      },{threshold:0}).observe(hero);
    }
    if ('ResizeObserver' in window) {
      new ResizeObserver(() => { resizePending=true; }).observe(hero);
    } else window.addEventListener('resize',() => { resizePending=true; },{passive:true});
    const mediaChange=query => {
      if (query.addEventListener) query.addEventListener('change',refresh);
      else query.addListener(refresh);
    };
    mediaChange(reduced);
    mediaChange(coarse);
    document.addEventListener('labu:motion',refresh);
    document.addEventListener('visibilitychange',refresh);
    new MutationObserver(refresh).observe(root,{attributes:true,attributeFilter:['data-motion']});
    window.addEventListener('pagehide',stop);
    window.addEventListener('pageshow',refresh);
    canvas.addEventListener('webglcontextlost',event => { event.preventDefault(); fallback('WebGL context was lost'); });
    canvas.addEventListener('webglcontextrestored',() => {
      engine=null; failed=false; initialized=false; refresh();
    });
    refresh();
  }
  if (document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot,{once:true});
  else boot();
})();
