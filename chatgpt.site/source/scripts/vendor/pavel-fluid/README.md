# Official fluid source

Source: https://github.com/PavelDoGreat/WebGL-Fluid-Simulation

Pinned commit: `a2d292931f19d9b3b9f564e23e6c32729d2121c3` (2024-11-12)

Immutable upstream script:
https://raw.githubusercontent.com/PavelDoGreat/WebGL-Fluid-Simulation/a2d292931f19d9b3b9f564e23e6c32729d2121c3/script.js

SHA-256 of `script.upstream.js`:
`291d86de38ea23b8fb63d1879afeea77e9a4556900bbd67e13bc1d5ea007ce4e`

Author: Pavel Dobryakov. License: MIT. The original license is retained at the
start of both upstream and adapted JavaScript and in the published
`dist/assets/vendor/LICENSE.pavel-fluid.txt`.

Run `python3 scripts/build_fluid.py` to regenerate the site's scoped engine.
The original fluid equations, GLSL solver shaders and step sequence are retained.
The adapter removes the demo's GUI, promo links, analytics, screenshot controls,
input listeners and autonomous frame loop. It supplies a canvas-scoped factory,
transparent compositing, capped resolution, optional frame scheduling, early
capability checks, and framebuffer cleanup on resize. Bloom and sunrays are
disabled, so there are no external texture dependencies.

`dist/assets/hero-fluid.js` owns the site's pointer input, blue/cyan palette,
composition and visibility/motion-preference lifecycle. Pointer events are
passive and never suppress native touch scrolling. The existing `labu:motion`
event and `html[data-motion=paused]` control the animation. Reduced-motion and
unsupported-device users see the CSS backdrop without a continuously running
WebGL loop.
