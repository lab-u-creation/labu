"""Prepare Pavel Dobryakov's official fluid solver for LAB.U's hero.

The immutable upstream source is kept alongside this reproducible adapter.
No download is needed when building the site.
"""
from pathlib import Path
import hashlib
import re

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'scripts/vendor/pavel-fluid/script.upstream.js'
TARGET = ROOT / 'dist/assets/vendor/pavel-fluid-engine.js'
EXPECTED_SHA256 = '291d86de38ea23b8fb63d1879afeea77e9a4556900bbd67e13bc1d5ea007ce4e'
raw = SOURCE.read_bytes()
assert hashlib.sha256(raw).hexdigest() == EXPECTED_SHA256, 'Unexpected upstream source'
source = raw.decode('utf-8')
license_text = source[:source.index("'use strict';")]

# Retain the official WebGL numerical solver, GLSL shaders and framebuffer
# implementation. The demo UI, promo links, analytics, screenshot download,
# global input handlers and self-owned requestAnimationFrame loop are omitted.
core = source[source.index('function getWebGLContext (canvas)'):]
start = core.index('function startGUI ()')
end = core.index('class Material')
core = core[:start] + core[end:]
start = core.index('updateKeywords();\ninitFramebuffers();')
end = core.index('function step (dt)')
core = core[:start] + core[end:]
start = core.index("canvas.addEventListener('mousedown'")
end = core.index('function getResolution (resolution)')
core = core[:start] + core[end:]

# Scope this engine to the supplied canvas and degrade cleanly on unsupported
# hardware. These changes affect setup, not the fluid equations or shaders.
core = core.replace('preserveDrawingBuffer: false }',
                    "preserveDrawingBuffer: false, powerPreference: 'low-power' }")
core = core.replace('    let halfFloat;\n',
                    "    if (!gl) throw new Error('WebGL is unavailable');\n\n    let halfFloat;\n")
core = core.replace("halfFloat = gl.getExtension('OES_texture_half_float');",
                    "halfFloat = gl.getExtension('OES_texture_half_float');\n        if (!halfFloat) throw new Error('Half-float textures are unavailable');")
core = re.sub(r"    ga\('send', 'event', isWebGL2[^\n]+\n", '', core)
core = core.replace('    return {\n        gl,',
                    "    if (!formatRGBA || !formatRG || !formatR) throw new Error('Float framebuffers are unavailable');\n\n    return {\n        gl,")
core = core.replace('    return status == gl.FRAMEBUFFER_COMPLETE;',
                    '    gl.deleteTexture(texture);\n    gl.deleteFramebuffer(fbo);\n    return status == gl.FRAMEBUFFER_COMPLETE;')
core = core.replace('        console.trace(gl.getProgramInfoLog(program));',
                    "        throw new Error(gl.getProgramInfoLog(program) || 'Fluid shader link failed');")
core = core.replace('        console.trace(gl.getShaderInfoLog(shader));',
                    "        throw new Error(gl.getShaderInfoLog(shader) || 'Fluid shader compilation failed');")

# Bloom and sunrays are intentionally off for an editorial, transparent hero.
# They remain available in the source, but create no extra buffers or requests.
core = core.replace("let ditheringTexture = createTextureAsync('LDR_LLL1_0.png');",
                    'let ditheringTexture = null; // No bloom texture request in the site integration.')
core = core.replace('    initBloomFramebuffers();\n    initSunraysFramebuffers();',
                    '    if (config.BLOOM) initBloomFramebuffers();\n    if (config.SUNRAYS) initSunraysFramebuffers();')
core = core.replace('    divergence = createFBO',
                    '    releaseFBO(divergence);\n    releaseFBO(curl);\n    if (pressure) { releaseFBO(pressure.read); releaseFBO(pressure.write); }\n    divergence = createFBO', 1)
core = core.replace('    blit(newFBO);\n    return newFBO;',
                    '    blit(newFBO);\n    releaseFBO(target);\n    return newFBO;')
core = core.replace('    target.write = createFBO(w, h, internalFormat, format, type, param);',
                    '    releaseFBO(target.write);\n    target.write = createFBO(w, h, internalFormat, format, type, param);')

# The official demo paints a checkerboard for transparent output. Instead,
# clear the default framebuffer to alpha 0 so the site can composite its copy.
core = core.replace('    if (target == null && config.TRANSPARENT)\n        drawCheckerboard(target);',
                    '''    if (target == null && config.TRANSPARENT) {
        gl.bindFramebuffer(gl.FRAMEBUFFER, null);
        gl.clearColor(0, 0, 0, 0);
        gl.clear(gl.COLOR_BUFFER_BIT);
    }''')

# Remove unused random splats, the demo's pointer helpers and async textures.
start = core.index('function splatPointer (pointer)')
end = core.index('function splat (x, y, dx, dy, color)')
core = core[:start] + core[end:]
start = core.index('function createTextureAsync (url)')
end = core.index('function updateKeywords ()')
core = core[:start] + core[end:]

header = '''
/* LAB.U adapter of the official PavelDoGreat/WebGL-Fluid-Simulation.
 * Upstream commit: a2d292931f19d9b3b9f564e23e6c32729d2121c3
 * See LICENSE.pavel-fluid.txt and scripts/vendor/pavel-fluid/README.md.
 * Generated by scripts/build_fluid.py; do not edit this generated file.
 */
(() => {
  'use strict';
  window.LabuFluidEngine = function createFluidEngine(canvas, options = {}) {
    const config = {
      SIM_RESOLUTION: options.simResolution || 96,
      DYE_RESOLUTION: options.dyeResolution || 640,
      DENSITY_DISSIPATION: 0.92,
      VELOCITY_DISSIPATION: 0.34,
      PRESSURE: 0.8,
      PRESSURE_ITERATIONS: options.pressureIterations || 16,
      CURL: 22,
      SPLAT_RADIUS: 0.24,
      SHADING: true,
      TRANSPARENT: true,
      BLOOM: false,
      SUNRAYS: false
    };
    const maxDpr = options.maxDpr || 1.25;
    function resizeCanvas() {
      const ratio = Math.min(window.devicePixelRatio || 1, maxDpr);
      const width = Math.max(1, Math.floor(canvas.clientWidth * ratio));
      const height = Math.max(1, Math.floor(canvas.clientHeight * ratio));
      if (canvas.width === width && canvas.height === height) return false;
      canvas.width = width;
      canvas.height = height;
      return true;
    }
    resizeCanvas();
    const { gl, ext } = getWebGLContext(canvas);
    if (!ext.supportLinearFiltering) {
      config.DYE_RESOLUTION = Math.min(config.DYE_RESOLUTION, 384);
      config.SHADING = false;
    }
    function releaseFBO(target) {
      if (!target) return;
      gl.deleteTexture(target.texture);
      gl.deleteFramebuffer(target.fbo);
    }
'''
footer = '''
    updateKeywords();
    initFramebuffers();
    return {
      resize() {
        if (resizeCanvas()) initFramebuffers();
      },
      splat(x, y, dx, dy, color, radius = 0.24) {
        config.SPLAT_RADIUS = radius;
        splat(x, y, dx, dy, color);
      },
      advance(dt) {
        step(Math.min(Math.max(dt, 0.001), 0.033));
        render(null);
      },
      draw() { render(null); },
      get context() { return gl; }
    };
  };
})();
'''
TARGET.parent.mkdir(parents=True, exist_ok=True)
TARGET.write_text(license_text + header + core + footer, encoding='utf-8')
print(f'Built {TARGET.name} from verified upstream source ({len(raw)} bytes)')
