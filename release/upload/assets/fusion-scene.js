/* LAB.U — dependency-free, progressively enhanced 3D brand sculpture.
 * Contract: canvas[data-fusion-scene] inside [data-scene-container].
 * Optional data-scene-theme="dark|light" on either element.
 * Keep an image[data-scene-fallback] in the container for non-WebGL clients.
 * Motion control: documentElement.dataset.motion and `labu:motion` events.
 */
(() => {
  'use strict';
  const TAU = Math.PI * 2;
  const reducedQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  const fineQuery = window.matchMedia('(hover: hover) and (pointer: fine)');
  const sceneInstances = [];
  let meshCache;

  const vertexSource = `
    precision highp float;
    attribute vec3 aPosition;
    attribute vec3 aNormal;
    attribute vec2 aUv;
    uniform mat4 uModel;
    uniform mat4 uViewProjection;
    varying mediump vec3 vPosition;
    varying mediump vec3 vNormal;
    varying mediump vec2 vUv;
    void main() {
      vec4 world = uModel * vec4(aPosition, 1.0);
      vPosition = world.xyz;
      vNormal = mat3(uModel) * aNormal;
      vUv = aUv;
      gl_Position = uViewProjection * world;
    }
  `;

  const fragmentSource = `
    precision mediump float;
    uniform vec3 uCamera;
    uniform float uTime;
    uniform float uDark;
    uniform float uMaterial;
    varying mediump vec3 vPosition;
    varying mediump vec3 vNormal;
    varying mediump vec2 vUv;

    vec3 studioEnvironment(vec3 r) {
      float sky = smoothstep(-0.52, 0.88, r.y);
      vec3 lower = mix(vec3(0.032, 0.060, 0.15), vec3(0.012, 0.026, 0.08), uDark);
      vec3 upper = mix(vec3(0.65, 0.79, 0.98), vec3(0.48, 0.67, 0.96), uDark);
      vec3 env = mix(lower, upper, sky);
      float panelDistance = (r.x + 0.33 * r.y - 0.31) * 12.0;
      float panel = exp(-panelDistance * panelDistance);
      float softbox = smoothstep(0.49, 0.57, r.y) * (1.0 - smoothstep(0.72, 0.85, r.y));
      float sideDistance = (r.x - 0.88) * 10.0;
      float side = exp(-sideDistance * sideDistance);
      env += vec3(0.85, 0.92, 1.0) * panel * 0.78;
      env += vec3(0.82, 0.89, 1.0) * softbox * 0.52;
      env += vec3(0.22, 0.45, 1.0) * side * 0.42;
      return env;
    }

    void main() {
      vec3 n = normalize(vNormal);
      if (!gl_FrontFacing) n = -n;
      vec3 v = normalize(uCamera - vPosition);
      vec3 l1 = normalize(vec3(-2.7 + sin(uTime * 0.13) * 0.14, 3.6, 4.4));
      vec3 l2 = normalize(vec3(3.2, 0.6, 2.3));
      vec3 l3 = normalize(vec3(-1.9, -2.0, -3.0));
      float nv = clamp(dot(n, v), 0.0, 1.0);
      float fresnel = pow(1.0 - nv, 4.0);
      float edge = pow(abs(cos(vUv.y * 6.2831853)), 7.0);
      float variation = 0.5 + 0.5 * sin(vUv.x * 6.2831853 + 0.7);

      vec3 cobalt = mix(vec3(0.006, 0.036, 0.31), vec3(0.008, 0.075, 0.48), variation);
      cobalt *= mix(1.0, 1.18, uDark);
      vec3 metal = vec3(0.16, 0.25, 0.43);
      vec3 base = mix(cobalt, metal, edge * 0.56);
      base = mix(base, vec3(0.23, 0.36, 0.57), uMaterial);
      float diffuse = 0.34 + max(dot(n, l1), 0.0) * 0.84 + max(dot(n, l2), 0.0) * 0.28;
      vec3 environment = studioEnvironment(reflect(-v, n));

      float keySpec = pow(max(dot(n, normalize(l1 + v)), 0.0), 86.0);
      float fillSpec = pow(max(dot(n, normalize(l2 + v)), 0.0), 54.0);
      float backSpec = pow(max(dot(n, normalize(l3 + v)), 0.0), 44.0);
      float reflection = 0.15 + fresnel * 0.56 + edge * 0.15;
      reflection = mix(reflection, 0.75 + fresnel * 0.25, uMaterial);

      vec3 color = base * diffuse;
      color += environment * reflection * mix(vec3(0.40, 0.58, 1.0), vec3(0.85, 0.93, 1.0), uMaterial);
      color += vec3(0.94, 0.98, 1.0) * keySpec * 1.45;
      color += vec3(0.53, 0.72, 1.0) * fillSpec * 0.80;
      color += vec3(0.10, 0.35, 1.0) * backSpec * 0.60;
      color += vec3(0.035, 0.12, 0.41) * fresnel * mix(0.32, 0.82, uDark);

      // A small filmic shoulder preserves bright, broad studio reflections.
      color = (color * (2.51 * color + 0.03)) / (color * (2.43 * color + 0.59) + 0.14);
      color = pow(clamp(color, 0.0, 1.0), vec3(0.454545));
      gl_FragColor = vec4(color, 1.0);
    }
  `;

  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const normalize = a => {
    const length = Math.hypot(a[0], a[1], a[2]) || 1;
    return [a[0] / length, a[1] / length, a[2] / length];
  };

  function knotFrame(t) {
    const c = Math.cos(2 * t), s = Math.sin(2 * t);
    const r = 1 + 0.42 * Math.cos(3 * t);
    const dr = -1.26 * Math.sin(3 * t), ddr = -3.78 * Math.cos(3 * t);
    const center = [r * c, r * s, 0.54 * Math.sin(3 * t)];
    const tangent = normalize([dr * c - 2 * r * s, dr * s + 2 * r * c, 1.62 * Math.cos(3 * t)]);
    const acceleration = [ddr * c - 4 * dr * s - 4 * r * c, ddr * s + 4 * dr * c - 4 * r * s, -4.86 * Math.sin(3 * t)];
    const projection = acceleration[0] * tangent[0] + acceleration[1] * tangent[1] + acceleration[2] * tangent[2];
    const normal = normalize(acceleration.map((x, i) => x - tangent[i] * projection));
    const binormal = normalize(cross(tangent, normal));
    const twist = 0.36 + 0.27 * Math.sin(3 * t);
    const ct = Math.cos(twist), st = Math.sin(twist);
    return {
      center,
      wide: normal.map((n, i) => n * ct + binormal[i] * st),
      thin: normal.map((n, i) => -n * st + binormal[i] * ct)
    };
  }

  function createKnotMesh(strand) {
    const rows = strand ? 312 : 384;
    const columns = strand ? 10 : 24;
    const positions = new Float32Array(rows * columns * 3);
    const exponent = 2 / 2.9;
    for (let i = 0; i < rows; i++) {
      const t = i / rows * TAU;
      const frame = knotFrame(t);
      const width = strand ? 0.019 : 0.19 + 0.025 * Math.cos(3 * t);
      const thickness = strand ? 0.019 : 0.078;
      for (let j = 0; j < columns; j++) {
        const angle = j / columns * TAU;
        const c = Math.cos(angle), s = Math.sin(angle);
        const x = strand ? c * width + 0.251 : Math.sign(c) * Math.pow(Math.abs(c), exponent) * width;
        const y = strand ? s * thickness + 0.008 : Math.sign(s) * Math.pow(Math.abs(s), exponent) * thickness;
        const offset = (i * columns + j) * 3;
        for (let k = 0; k < 3; k++) positions[offset + k] = frame.center[k] + frame.wide[k] * x + frame.thin[k] * y;
      }
    }
    const point = (i, j) => {
      const index = (((i + rows) % rows) * columns + (j + columns) % columns) * 3;
      return [positions[index], positions[index + 1], positions[index + 2]];
    };
    const vertices = new Float32Array((rows + 1) * (columns + 1) * 8);
    for (let i = 0; i <= rows; i++) {
      for (let j = 0; j <= columns; j++) {
        const p = point(i, j), nextRow = point(i + 1, j), previousRow = point(i - 1, j);
        const nextColumn = point(i, j + 1), previousColumn = point(i, j - 1);
        const dt = nextRow.map((x, k) => x - previousRow[k]);
        const da = nextColumn.map((x, k) => x - previousColumn[k]);
        const n = normalize(cross(da, dt));
        vertices.set([...p, ...n, i / rows, j / columns], (i * (columns + 1) + j) * 8);
      }
    }
    const indices = new Uint16Array(rows * columns * 6);
    let cursor = 0;
    for (let i = 0; i < rows; i++) {
      for (let j = 0; j < columns; j++) {
        const a = i * (columns + 1) + j, b = a + columns + 1, c = a + 1, d = b + 1;
        indices.set([a, c, b, c, d, b], cursor);
        cursor += 6;
      }
    }
    return { vertices, indices };
  }

  function multiply(a, b) {
    const out = new Float32Array(16);
    for (let column = 0; column < 4; column++) {
      for (let row = 0; row < 4; row++) {
        out[column * 4 + row] = a[row] * b[column * 4] + a[4 + row] * b[column * 4 + 1] + a[8 + row] * b[column * 4 + 2] + a[12 + row] * b[column * 4 + 3];
      }
    }
    return out;
  }

  function rotationMatrix(x, y, z) {
    const cx = Math.cos(x), sx = Math.sin(x), cy = Math.cos(y), sy = Math.sin(y), cz = Math.cos(z), sz = Math.sin(z);
    const rx = [1, 0, 0, 0, 0, cx, sx, 0, 0, -sx, cx, 0, 0, 0, 0, 1];
    const ry = [cy, 0, -sy, 0, 0, 1, 0, 0, sy, 0, cy, 0, 0, 0, 0, 1];
    const rz = [cz, sz, 0, 0, -sz, cz, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
    return multiply(multiply(rx, ry), rz);
  }

  function viewProjection(aspect, distance) {
    const f = 1 / Math.tan(0.64 / 2), near = 0.1, far = 50;
    const projection = new Float32Array([f / aspect, 0, 0, 0, 0, f, 0, 0, 0, 0, (far + near) / (near - far), -1, 0, 0, 2 * far * near / (near - far), 0]);
    const view = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, -0.02, -distance, 1];
    return multiply(projection, view);
  }

  class FusionScene {
    constructor(canvas, index) {
      this.canvas = canvas;
      this.container = canvas.closest('[data-scene-container]') || canvas.parentElement;
      this.dark = (canvas.dataset.sceneTheme || this.container.dataset.sceneTheme) === 'dark';
      this.userPaused = document.documentElement.dataset.motion === 'paused';
      this.reduced = reducedQuery.matches;
      this.phase = index * 0.72;
      this.lastTime = 0;
      this.lastDraw = 0;
      this.raf = 0;
      this.ready = false;
      this.failed = false;
      this.contextLost = false;
      this.pointer = [0, 0];
      this.pointerTarget = [0, 0];
      this.width = 0;
      this.height = 0;
      this.onFrame = this.onFrame.bind(this);
      this.canvas.setAttribute('aria-hidden', 'true');
      this.setState('loading');
      const box = this.container.getBoundingClientRect();
      this.visible = box.bottom > 0 && box.top < window.innerHeight && box.right > 0 && box.left < window.innerWidth;
      try {
        this.gl = canvas.getContext('webgl', { alpha: true, antialias: true, depth: true, stencil: false, premultipliedAlpha: false, powerPreference: 'low-power' });
        if (!this.gl) throw new Error('WebGL unavailable: getContext returned null');
        this.createResources();
      } catch (error) {
        this.fail(error);
        return;
      }
      this.bindEvents();
      this.resize();
      this.requestFrame();
    }

    setState(state) {
      if (this.container.dataset.sceneState !== state) this.container.dataset.sceneState = state;
    }

    fail(error) {
      this.failed = true;
      this.ready = false;
      this.stop();
      this.container.classList.remove('scene-ready');
      // Local QA diagnostic only: no telemetry, page data or visitor details.
      const reason = error instanceof Error ? error.message : String(error || 'Renderer unavailable');
      this.container.dataset.sceneError = reason.replace(/[\r\n\t]+/g, ' ').replace(/\s+/g, ' ').slice(0, 400);
      this.setState('fallback');
    }

    compile(type, source) {
      const gl = this.gl, shader = gl.createShader(type);
      gl.shaderSource(shader, source);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
        const reason = (gl.getShaderInfoLog(shader) || 'No compiler message').trim();
        gl.deleteShader(shader);
        throw new Error((type === gl.VERTEX_SHADER ? 'Vertex' : 'Fragment') + ' shader compile: ' + reason);
      }
      return shader;
    }

    createResources() {
      const gl = this.gl;
      const vertex = this.compile(gl.VERTEX_SHADER, vertexSource), fragment = this.compile(gl.FRAGMENT_SHADER, fragmentSource);
      const program = gl.createProgram();
      gl.attachShader(program, vertex);
      gl.attachShader(program, fragment);
      gl.linkProgram(program);
      gl.deleteShader(vertex);
      gl.deleteShader(fragment);
      if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
        const reason = (gl.getProgramInfoLog(program) || 'No linker message').trim();
        gl.deleteProgram(program);
        throw new Error('Shader link: ' + reason);
      }
      this.program = program;
      this.attributes = Object.fromEntries(['aPosition', 'aNormal', 'aUv'].map(name => [name, gl.getAttribLocation(program, name)]));
      this.uniforms = Object.fromEntries(['uModel', 'uViewProjection', 'uCamera', 'uTime', 'uDark', 'uMaterial'].map(name => [name, gl.getUniformLocation(program, name)]));
      if (!meshCache) meshCache = [createKnotMesh(false), createKnotMesh(true)];
      this.meshes = meshCache.map(mesh => {
        const vertices = gl.createBuffer(), indices = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, vertices);
        gl.bufferData(gl.ARRAY_BUFFER, mesh.vertices, gl.STATIC_DRAW);
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, indices);
        gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, mesh.indices, gl.STATIC_DRAW);
        return { vertices, indices, count: mesh.indices.length };
      });
      gl.enable(gl.DEPTH_TEST);
      gl.depthFunc(gl.LEQUAL);
      gl.disable(gl.CULL_FACE);
      gl.disable(gl.BLEND);
      gl.clearColor(0, 0, 0, 0);
      this.failed = false;
      this.ready = false;
      this.contextLost = false;
      delete this.container.dataset.sceneError;
    }

    bindEvents() {
      if ('ResizeObserver' in window) {
        this.resizeObserver = new ResizeObserver(() => this.resize());
        this.resizeObserver.observe(this.container);
      } else window.addEventListener('resize', () => this.resize(), { passive: true });

      if ('IntersectionObserver' in window) {
        this.intersectionObserver = new IntersectionObserver(entries => {
          this.visible = entries[0].isIntersecting;
          this.lastTime = 0;
          if (this.visible) this.requestFrame(); else this.stop();
        }, { threshold: 0.01 });
        this.intersectionObserver.observe(this.container);
      } else {
        // Older clients still stop offscreen and can reveal a later canvas.
        const updateVisibility = () => {
          const box = this.container.getBoundingClientRect();
          const visible = box.bottom > 0 && box.top < window.innerHeight && box.right > 0 && box.left < window.innerWidth;
          if (visible === this.visible) return;
          this.visible = visible;
          this.lastTime = 0;
          if (visible) this.requestFrame(); else this.stop();
        };
        window.addEventListener('scroll', updateVisibility, { passive: true });
        window.addEventListener('resize', updateVisibility, { passive: true });
      }
      this.container.addEventListener('pointermove', event => {
        if (!fineQuery.matches || !this.shouldAnimate()) return;
        const rect = this.container.getBoundingClientRect();
        if (!rect.width || !rect.height) return;
        this.pointerTarget = [Math.max(-1, Math.min(1, (event.clientX - rect.left) / rect.width * 2 - 1)), Math.max(-1, Math.min(1, (event.clientY - rect.top) / rect.height * 2 - 1))];
      }, { passive: true });
      this.container.addEventListener('pointerleave', () => { this.pointerTarget = [0, 0]; }, { passive: true });
      this.canvas.addEventListener('webglcontextlost', event => {
        event.preventDefault();
        this.contextLost = true;
        this.ready = false;
        this.stop();
        this.container.classList.remove('scene-ready');
        this.container.dataset.sceneError = 'WebGL context lost';
        this.setState('context-lost');
      });
      this.canvas.addEventListener('webglcontextrestored', () => {
        try {
          this.createResources();
          this.width = this.height = 0;
          this.lastTime = 0;
          this.resize();
          this.requestFrame();
        } catch (error) { this.fail(error); }
      });
    }

    resize() {
      if (this.failed || this.contextLost) return;
      const box = this.canvas.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      const width = Math.max(1, Math.round(box.width * dpr)), height = Math.max(1, Math.round(box.height * dpr));
      if (width === this.width && height === this.height) return;
      this.width = width;
      this.height = height;
      this.canvas.width = width;
      this.canvas.height = height;
      this.gl.viewport(0, 0, width, height);
      this.aspect = width / height;
      this.cameraDistance = 5.5 * Math.max(1, 0.99 / this.aspect);
      this.projection = viewProjection(this.aspect, this.cameraDistance);
      this.requestFrame();
    }

    canRender() {
      return !this.failed && !this.contextLost && this.visible && !document.hidden && this.width > 1 && this.height > 1;
    }

    shouldAnimate() {
      return this.canRender() && !this.userPaused && !this.reduced;
    }

    requestFrame() {
      if (!this.raf && this.canRender()) this.raf = requestAnimationFrame(this.onFrame);
    }

    stop() {
      if (this.raf) cancelAnimationFrame(this.raf);
      this.raf = 0;
      this.lastTime = 0;
      if (this.ready) this.setState('paused');
    }

    syncMotion(paused) {
      if (this.ready && this.userPaused === paused && this.reduced === reducedQuery.matches) return;
      this.userPaused = paused;
      this.reduced = reducedQuery.matches;
      this.stop();
      this.requestFrame();
    }

    onFrame(timestamp) {
      this.raf = 0;
      if (!this.canRender()) return;
      const animated = this.shouldAnimate();
      const frameInterval = fineQuery.matches && window.innerWidth > 700 ? 1000 / 60 : 1000 / 30;
      if (animated && this.ready && timestamp - this.lastDraw < frameInterval - 0.5) {
        this.requestFrame();
        return;
      }
      const dt = this.lastTime ? Math.min(0.06, Math.max(0, timestamp - this.lastTime) / 1000) : 0;
      this.lastTime = timestamp;
      this.lastDraw = timestamp;
      if (animated) {
        this.phase += dt;
        const easing = 1 - Math.exp(-dt * 4.5);
        this.pointer[0] += (this.pointerTarget[0] - this.pointer[0]) * easing;
        this.pointer[1] += (this.pointerTarget[1] - this.pointer[1]) * easing;
      }
      try { this.draw(); } catch (error) { this.fail(error); return; }
      if (!this.ready) {
        if (this.gl.isContextLost()) { this.fail(new Error('WebGL context lost during first draw')); return; }
        const renderError = this.gl.getError();
        if (renderError !== this.gl.NO_ERROR) { this.fail(new Error('WebGL first draw error: 0x' + renderError.toString(16))); return; }
        this.ready = true;
        this.container.classList.add('scene-ready');
      }
      this.setState(animated ? 'running' : 'paused');
      if (animated) this.requestFrame();
    }

    draw() {
      const gl = this.gl, u = this.uniforms, t = this.phase;
      const model = rotationMatrix(0.42 + Math.sin(t * 0.19) * 0.13 + this.pointer[1] * 0.12, -0.35 + t * 0.115 + this.pointer[0] * 0.22, -0.22 + Math.sin(t * 0.14) * 0.075);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.useProgram(this.program);
      gl.uniformMatrix4fv(u.uModel, false, model);
      gl.uniformMatrix4fv(u.uViewProjection, false, this.projection);
      gl.uniform3f(u.uCamera, 0, 0.02, this.cameraDistance);
      gl.uniform1f(u.uTime, t);
      gl.uniform1f(u.uDark, this.dark ? 1 : 0);
      for (let i = 0; i < this.meshes.length; i++) {
        const mesh = this.meshes[i];
        gl.bindBuffer(gl.ARRAY_BUFFER, mesh.vertices);
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mesh.indices);
        gl.enableVertexAttribArray(this.attributes.aPosition);
        gl.vertexAttribPointer(this.attributes.aPosition, 3, gl.FLOAT, false, 32, 0);
        gl.enableVertexAttribArray(this.attributes.aNormal);
        gl.vertexAttribPointer(this.attributes.aNormal, 3, gl.FLOAT, false, 32, 12);
        gl.enableVertexAttribArray(this.attributes.aUv);
        gl.vertexAttribPointer(this.attributes.aUv, 2, gl.FLOAT, false, 32, 24);
        gl.uniform1f(u.uMaterial, i === 1 ? 1 : 0);
        gl.drawElements(gl.TRIANGLES, mesh.count, gl.UNSIGNED_SHORT, 0);
      }
    }
  }

  function syncAll(event) {
    const paused = event && typeof event.detail?.paused === 'boolean' ? event.detail.paused : document.documentElement.dataset.motion === 'paused';
    for (const scene of sceneInstances) scene.syncMotion(paused);
  }

  function start() {
    document.querySelectorAll('canvas[data-fusion-scene]').forEach((canvas, index) => {
      if (canvas.dataset.sceneInitialized) return;
      canvas.dataset.sceneInitialized = 'true';
      sceneInstances.push(new FusionScene(canvas, index));
    });
    document.addEventListener('labu:motion', syncAll);
    window.addEventListener('labu:motion', syncAll);
    document.addEventListener('visibilitychange', () => {
      for (const scene of sceneInstances) {
        if (document.hidden) scene.stop(); else scene.requestFrame();
      }
    });
    if (reducedQuery.addEventListener) reducedQuery.addEventListener('change', syncAll);
    else if (reducedQuery.addListener) reducedQuery.addListener(syncAll);
    const resetPointer = () => {
      if (!fineQuery.matches) for (const scene of sceneInstances) scene.pointerTarget = [0, 0];
    };
    if (fineQuery.addEventListener) fineQuery.addEventListener('change', resetPointer);
    else if (fineQuery.addListener) fineQuery.addListener(resetPointer);
    const motionObserver = new MutationObserver(() => syncAll());
    motionObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['data-motion'] });
    window.addEventListener('pagehide', () => sceneInstances.forEach(scene => scene.stop()));
    window.addEventListener('pageshow', () => sceneInstances.forEach(scene => scene.requestFrame()));
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true });
  else start();
})();
