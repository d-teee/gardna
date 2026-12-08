/* ============================================================
   GARDNA v2 · 3D pod viewer
   One pod up close, or a Trio, Five or Ten on a wall; plant styles;
   x-ray of the water tank; "see it on your wall" photo overlay.
   Needs three.js r128 and OrbitControls loaded first.
   ============================================================ */
(function () {
  'use strict';
  const host = document.getElementById('pod3d');
  if (!host) return;
  const fallback = () => host.classList.add('no3d');
  if (!window.THREE || !THREE.OrbitControls) return fallback();
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const T = THREE, MM = 0.001;
  const col = h => new T.Color(h).convertSRGBToLinear();

  let renderer;
  try { renderer = new T.WebGLRenderer({antialias: true, alpha: false, preserveDrawingBuffer: false}); } catch (e) { return fallback(); }
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  renderer.outputEncoding = T.sRGBEncoding;
  renderer.toneMapping = T.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap;
  host.querySelector('.stage').appendChild(renderer.domElement);

  const scene = new T.Scene(); scene.background = col('#f1e6d3');
  const camera = new T.PerspectiveCamera(32, 1, 0.01, 20);
  const controls = new T.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.dampingFactor = .08; controls.enablePan = false;
  controls.autoRotateSpeed = 1.2;

  scene.add(new T.HemisphereLight('#fff6e8', '#8a6b4a', .75));
  const sun = new T.DirectionalLight('#fff1dc', 1.6); sun.position.set(-.9, 1.4, 1.6); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, {left: -.8, right: .8, top: .8, bottom: -.8, near: .1, far: 5}); sun.shadow.bias = -.0004; sun.shadow.radius = 4;
  scene.add(sun);
  const fill = new T.DirectionalLight('#ffe2c4', .45); fill.position.set(1.2, .2, 1); scene.add(fill);

  /* --- procedural textures ------------------------------------ */
  function canvasTex(w, h, paint, repeat) {
    const c = document.createElement('canvas'); c.width = w; c.height = h; paint(c.getContext('2d'), w, h);
    const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = renderer.capabilities.getMaxAnisotropy();
    if (repeat) t.repeat.set(repeat, repeat); t.encoding = T.sRGBEncoding; return t;
  }
  let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const cork = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#c4935a'; g.fillRect(0, 0, w, h);
    const pal = ['#a8773f', '#8a5d33', '#d8ad74', '#e6c088', '#b5844b', '#6f4a28'];
    for (let i = 0; i < 16000; i++) {
      g.fillStyle = pal[(rnd() * pal.length) | 0]; g.globalAlpha = .35 + rnd() * .55;
      const r = .6 + rnd() * rnd() * 3.4; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, r, r * (.5 + rnd() * .6), rnd() * 3, 0, 7); g.fill();
    }
    g.globalAlpha = 1;
  });
  const oak = canvasTex(256, 512, (g, w, h) => {
    g.fillStyle = '#c28c55'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 70; i++) {
      const x0 = rnd() * w, a = 2 + rnd() * 6, f = .005 + rnd() * .01; g.strokeStyle = rnd() < .5 ? '#a26f3d' : '#d6a46b'; g.globalAlpha = .25 + rnd() * .4; g.lineWidth = .6 + rnd() * 1.8;
      g.beginPath(); for (let y = 0; y <= h; y += 8) g.lineTo(x0 + Math.sin(y * f + i) * a, y); g.stroke();
    }
    g.globalAlpha = 1;
  });
  const plaster = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#efe6d8'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 3000; i++) { g.fillStyle = rnd() < .5 ? '#e4d9c7' : '#f7f0e4'; g.globalAlpha = .4; g.fillRect(rnd() * w, rnd() * h, 2, 2); }
    g.globalAlpha = 1;
  }, 6);
  const corkMat = new T.MeshStandardMaterial({map: cork, bumpMap: cork, bumpScale: .0012, roughness: .92, metalness: 0, transparent: false});
  const oakMat = new T.MeshStandardMaterial({map: oak, bumpMap: oak, bumpScale: .0004, roughness: .5});
  const wallMat = new T.MeshStandardMaterial({map: plaster, roughness: 1});
  const soilMat = new T.MeshStandardMaterial({color: col('#2e2118'), roughness: 1});

  /* --- geometry ------------------------------------------------ */
  async function loadBin(url) {
    const b64 = (await (await fetch(url)).json()).data, bin = atob(b64), u8 = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    const buf = u8.buffer, hdr = new Uint32Array(buf, 0, 2), nv = hdr[0], nf = hdr[1];
    let o = 8; const pos = new Float32Array(buf, o, nv * 3); o += nv * 12; const nor = new Float32Array(buf, o, nv * 3); o += nv * 12;
    const uv = new Float32Array(buf, o, nv * 2); o += nv * 8; const idx = new Uint32Array(buf, o, nf * 3);
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.BufferAttribute(nor, 3));
    g.setAttribute('uv', new T.BufferAttribute(uv, 2)); g.setIndex(new T.BufferAttribute(idx, 1)); return g;
  }
  const leafGeo = (len, wid, curl, shape) => {   // flat leaf shape, bent so it reads as 3D; +Y is the leaf's length
    const s = new T.Shape();
    if (shape === 'heart') { s.moveTo(0, 0); s.bezierCurveTo(.5, .1, .62, .75, .14, .92); s.quadraticCurveTo(0, .86, 0, .78); s.quadraticCurveTo(0, .86, -.14, .92); s.bezierCurveTo(-.62, .75, -.5, .1, 0, 0); }
    else if (shape === 'round') { s.moveTo(0, 0); s.bezierCurveTo(.55, .05, .6, .9, 0, 1); s.bezierCurveTo(-.6, .9, -.55, .05, 0, 0); }
    else { s.moveTo(0, 0); s.bezierCurveTo(.42, .2, .36, .74, 0, 1); s.bezierCurveTo(-.36, .74, -.42, .2, 0, 0); }
    const g = new T.ShapeGeometry(s, 8), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const y = p.getY(i), x = p.getX(i); p.setXYZ(i, x * wid, y * len, curl * y * y * len + Math.abs(x) * wid * .35); }
    g.computeVertexNormals(); return g;
  };
  const GEO = {leaf: leafGeo(1, .5, .25), herb: leafGeo(1, .58, .3, 'round'), heart: leafGeo(1, .9, .1, 'heart'), fern: leafGeo(1, .28, .15), straw: leafGeo(1, .8, .18, 'round'), berry: new T.SphereGeometry(.5, 12, 10)};
  const leafMat = new T.MeshStandardMaterial({roughness: .55, side: T.DoubleSide, vertexColors: false});
  const berryMat = new T.MeshStandardMaterial({roughness: .3, color: col('#c8261d')});

  /* --- plant styles: instances placed along each socket's axis --- */
  const Y = new T.Vector3(0, 1, 0), tmpM = new T.Matrix4(), tmpQ = new T.Quaternion(), twistQ = new T.Quaternion(), S = new T.Vector3();
  function put(list, p, dir, twist, len, color) { tmpQ.setFromUnitVectors(Y, dir.clone().normalize()); twistQ.setFromAxisAngle(dir.clone().normalize(), twist); tmpQ.premultiply(twistQ); S.set(len, len, len); list.push({m: new T.Matrix4().compose(p.clone(), tmpQ.clone(), S.clone()), c: col(color)}); }
  const greens = ['#2f6e2c', '#3d8236', '#255f27', '#4f9440', '#2e6a33'];
  function plantsFor(style, pods, sockets) {
    seed = 11;
    const L = {leaf: [], herb: [], heart: [], fern: [], straw: [], berry: []}, stems = [];
    pods.forEach(([px, py]) => sockets.forEach(s => {
      const c = new T.Vector3(px + s.c[0], py + s.c[1], s.c[2]).multiplyScalar(MM), o = new T.Vector3(...s.o);
      const side = new T.Vector3().crossVectors(o, new T.Vector3(0, 0, 1)).normalize();
      if (style === 'herbs') for (let i = 0; i < 12; i++) {
        const a = rnd() * Math.PI * 2, tilt = .25 + rnd() * .55, d = o.clone().add(side.clone().multiplyScalar(Math.cos(a) * tilt)).add(new T.Vector3(0, Math.sin(a) * tilt * .6 + .35, 0)).normalize();
        put(L.herb, c.clone().add(d.clone().multiplyScalar(.012 + rnd() * .02)), d, rnd() * 6, .034 + rnd() * .026, greens[(rnd() * 5) | 0]);
      }
      if (style === 'ferns') for (let f = 0; f < 4; f++) {
        const a = (f / 4) * Math.PI * 2 + rnd(), dir = o.clone().add(side.clone().multiplyScalar(Math.cos(a) * .7)).add(new T.Vector3(0, .5 + Math.sin(a) * .4, 0)).normalize();
        const flen = .09 + rnd() * .05, droop = new T.Vector3(0, -1, 0);
        let p = c.clone(), d = dir.clone();
        for (let k = 0; k < 14; k++) {
          const t = k / 14; d.lerp(droop, .07).normalize(); p = p.clone().add(d.clone().multiplyScalar(flen / 14));
          const lf = (1 - t) * .026 + .007, n = new T.Vector3().crossVectors(d, new T.Vector3(0, 0, 1)).normalize();
          put(L.fern, p, n.clone().add(d.clone().multiplyScalar(.6)).normalize(), 0, lf, '#3b7d34');
          put(L.fern, p, n.clone().multiplyScalar(-1).add(d.clone().multiplyScalar(.6)).normalize(), 0, lf, '#3b7d34');
        }
      }
      if (style === 'trailing') for (let st = 0; st < 3; st++) {
        let p = c.clone(), d = o.clone().add(side.clone().multiplyScalar((st - 1) * .6)).normalize(); const len = .14 + rnd() * .16;
        const pts = [p.clone()];
        for (let k = 0; k < 18; k++) {
          d.lerp(new T.Vector3(0, -1, .15), .16).normalize(); p = p.clone().add(d.clone().multiplyScalar(len / 18)); pts.push(p.clone());
          if (k % 2 === 0) put(L.heart, p, new T.Vector3((k % 4 ? 1 : -1) * .9, .3, .6).normalize(), rnd() * .6, .028 + rnd() * .012, greens[(rnd() * 5) | 0]);
        }
        stems.push(pts);
      }
      if (style === 'strawberries') {
        for (let i = 0; i < 5; i++) {
          const a = rnd() * Math.PI * 2, d = o.clone().add(side.clone().multiplyScalar(Math.cos(a) * .6)).add(new T.Vector3(0, .45 + Math.sin(a) * .3, 0)).normalize();
          const tip = c.clone().add(d.clone().multiplyScalar(.05 + rnd() * .02));
          [-.7, 0, .7].forEach(t => put(L.straw, tip, d.clone().add(side.clone().multiplyScalar(t)).normalize(), rnd(), .026, '#357a2e'));
        }
        for (let b = 0; b < 2; b++) { const p = c.clone().add(o.clone().multiplyScalar(.022)).add(side.clone().multiplyScalar((b - .5) * .026)).add(new T.Vector3(0, -.018 - rnd() * .01, 0)); L.berry.push({m: new T.Matrix4().compose(p, new T.Quaternion(), new T.Vector3(.013, .017, .013)), c: col('#c92a22')}); }
      }
    }));
    const g = new T.Group();
    Object.entries(L).forEach(([k, list]) => {
      if (!list.length) return;
      const im = new T.InstancedMesh(GEO[k], k === 'berry' ? berryMat : leafMat, list.length);
      list.forEach((it, i) => { im.setMatrixAt(i, it.m); if (k !== 'berry') im.setColorAt(i, it.c); });
      im.castShadow = true; g.add(im);
    });
    stems.forEach(pts => { const m = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts), 24, .0012, 5), new T.MeshStandardMaterial({color: col('#4c6b2f'), roughness: .8})); m.castShadow = true; g.add(m); });
    return g;
  }

  /* --- build the scene for a kit and plant style --------------- */
  let POD, NODE, LAY, world = new T.Group(), plants = new T.Group(), wall, state = {kit: 1, style: 'herbs', xray: false};
  scene.add(world);
  function build() {
    world.clear(); plants = new T.Group();
    const pods = state.kit === 1 ? [[0, 0]] : LAY.layouts[state.kit].pods;
    const nodes = state.kit === 1 ? [] : LAY.layouts[state.kit].nodes;
    corkMat.transparent = state.xray; corkMat.opacity = state.xray ? .28 : 1; corkMat.depthWrite = !state.xray; corkMat.needsUpdate = true;
    pods.forEach(([x, y]) => { const m = new T.Mesh(POD, corkMat); m.position.set(x * MM, y * MM, 0); m.castShadow = m.receiveShadow = true; world.add(m);
      LAY.sockets.forEach(s => { const soil = new T.Mesh(new T.CircleGeometry(.0125, 18), soilMat); const c = new T.Vector3(x + s.c[0], y + s.c[1], s.c[2]).multiplyScalar(MM), o = new T.Vector3(...s.o);
        soil.position.copy(c.clone().add(o.clone().multiplyScalar(-.006))); soil.quaternion.setFromUnitVectors(new T.Vector3(0, 0, 1), o); world.add(soil); });
      if (state.xray) { const water = new T.Mesh(new T.BoxGeometry(.074, .12, .036), new T.MeshStandardMaterial({color: col('#3a9bd6'), transparent: true, opacity: .8, roughness: .1})); water.position.set(x * MM, (y - 30) * MM, .04); world.add(water); }
    });
    nodes.forEach(([x, y, r]) => { const m = new T.Mesh(NODE, oakMat); m.position.set(x * MM, y * MM, 0); m.rotation.z = r * Math.PI / 180; m.castShadow = m.receiveShadow = true; world.add(m); });
    if (state.style !== 'none') { plants = plantsFor(state.style, pods, LAY.sockets); world.add(plants); }
    if (state.kit !== 1) { const L = LAY.layouts[state.kit]; wall = new T.Mesh(new T.PlaneGeometry(L.w * MM + 1.2, L.h * MM + 1), wallMat); wall.position.z = -.001; wall.receiveShadow = true; world.add(wall); }
    scene.background = col(state.kit === 1 ? '#f1e6d3' : '#efe6d8');
    frame();
  }
  function frame(view) {
    const big = state.kit === 1 ? .34 : Math.max(LAY.layouts[state.kit].w, LAY.layouts[state.kit].h * 1.2) * MM + .18;
    const dist = big / (2 * Math.tan(camera.fov * Math.PI / 360)) * 1.15;
    const tgt = new T.Vector3(0, state.kit === 1 ? .01 : 0, state.kit === 1 ? .05 : .05);
    const dirs = {front: [0, .05, 1], angle: [-.55, .25, 1], below: [.1, -.75, .8], close: [-.25, .2, .45], node: [.3, .15, .5]};
    const d = new T.Vector3(...(dirs[view] || dirs.angle)).normalize();
    camTo = tgt.clone().add(d.multiplyScalar(view === 'close' || view === 'node' ? dist * .5 : dist)); tgtTo = tgt; camT = reduce ? 1 : 0; camFrom = camera.position.clone(); tgtFrom = controls.target.clone();
    if (camera.position.lengthSq() === 0 || reduce) { camera.position.copy(camTo); controls.target.copy(tgtTo); camT = 1; }
    controls.minDistance = dist * .3; controls.maxDistance = dist * 2;
    controls.minAzimuthAngle = state.kit === 1 ? -Infinity : -1.1; controls.maxAzimuthAngle = state.kit === 1 ? Infinity : 1.1;
    controls.autoRotate = state.kit === 1 && !reduce && !userTouched;
  }
  let camTo, tgtTo, camFrom, tgtFrom, camT = 1, userTouched = false;
  controls.addEventListener('start', () => { userTouched = true; controls.autoRotate = false; camT = 1; });
  function size() { const r = host.querySelector('.stage').getBoundingClientRect(); renderer.setSize(r.width, r.height, false); camera.aspect = r.width / Math.max(1, r.height); camera.updateProjectionMatrix(); }
  new ResizeObserver(size).observe(host.querySelector('.stage'));
  let visible = true; new IntersectionObserver(e => visible = e[0].isIntersecting).observe(host);
  (function loop() {
    requestAnimationFrame(loop); if (!visible || !POD) return;
    if (camT < 1) { camT = Math.min(1, camT + .035); const e = 1 - Math.pow(1 - camT, 3); camera.position.lerpVectors(camFrom, camTo, e); controls.target.lerpVectors(tgtFrom, tgtTo, e); }
    controls.update(); renderer.render(scene, camera);
  })();

  /* --- controls in the page ------------------------------------- */
  const btns = sel => [...host.querySelectorAll(sel)];
  function setPressed(sel, attr, val) { btns(sel).forEach(b => b.setAttribute('aria-pressed', String(b.dataset[attr] === String(val)))); }
  btns('[data-view-kit]').forEach(b => b.addEventListener('click', () => { state.kit = +b.dataset.viewKit; state.xray = false; setPressed('[data-view-kit]', 'viewKit', state.kit); build(); }));
  btns('[data-style]').forEach(b => b.addEventListener('click', () => { state.style = b.dataset.style; setPressed('[data-style]', 'style', state.style); build(); }));
  // the "meet the pod" notes steer the camera
  const views = {0: ['close', 1, false], 1: ['angle', 1, true], 2: ['close', 1, false], 3: ['below', 1, false], 4: ['node', 3, false]};
  document.querySelectorAll('.callouts li').forEach(li => li.addEventListener('click', () => {
    const [v, kit, xr] = views[li.dataset.hot] || ['angle', 1, false];
    document.querySelectorAll('.callouts li').forEach(x => x.classList.toggle('on', x === li));
    if (state.kit !== kit || state.xray !== xr) { state.kit = kit; state.xray = xr; setPressed('[data-view-kit]', 'viewKit', kit); build(); }
    userTouched = true; controls.autoRotate = false; frame(v);
  }));

  /* --- see it on your wall: upload a photo, drag the kit onto it --- */
  const wallBtn = host.querySelector('[data-wall-photo]'), pane = document.getElementById('onwall');
  if (wallBtn && pane) {
    const file = pane.querySelector('input[type=file]'), photo = pane.querySelector('.ow-photo'), over = pane.querySelector('.ow-kit'), slider = pane.querySelector('input[type=range]'), close = pane.querySelector('[data-close]');
    wallBtn.addEventListener('click', () => { pane.hidden = false; if (!photo.src) file.click(); });
    close.addEventListener('click', () => { pane.hidden = true; });
    file.addEventListener('change', () => { const f = file.files && file.files[0]; if (!f || !LAY) return; photo.src = URL.createObjectURL(f); photo.onload = () => { over.src = snapshot(); place(); }; });
    pane.querySelectorAll('[data-ow-kit]').forEach(b => b.addEventListener('click', () => { if (!LAY) return; pane.querySelectorAll('[data-ow-kit]').forEach(x => x.setAttribute('aria-pressed', String(x === b))); owKit = +b.dataset.owKit; over.src = snapshot(); }));
    let owKit = 3, ox = .5, oy = .45;
    function place() { over.style.left = (ox * 100) + '%'; over.style.top = (oy * 100) + '%'; over.style.width = slider.value + '%'; }
    slider.addEventListener('input', place);
    let drag = null;
    over.addEventListener('pointerdown', e => { drag = {x: e.clientX, y: e.clientY, ox, oy}; over.setPointerCapture(e.pointerId); });
    over.addEventListener('pointermove', e => { if (!drag) return; const r = photo.getBoundingClientRect(); ox = Math.min(1, Math.max(0, drag.ox + (e.clientX - drag.x) / r.width)); oy = Math.min(1, Math.max(0, drag.oy + (e.clientY - drag.y) / r.height)); place(); });
    over.addEventListener('pointerup', () => drag = null); over.addEventListener('pointercancel', () => drag = null);
    function snapshot() {   // render the chosen kit straight on, with no wall, to a transparent image
      const keep = {...state}; state.kit = owKit; state.xray = false; build(); if (wall) wall.visible = false;
      const L = LAY.layouts[owKit], w = L.w * MM, h = L.h * MM, pad = .14;
      const cam = new T.OrthographicCamera(-w / 2 - pad, w / 2 + pad, h / 2 + pad + .06, -h / 2 - pad - .06, .01, 10); cam.position.set(0, 0, 2); cam.lookAt(0, 0, 0);
      const rr = new T.WebGLRenderer({antialias: true, alpha: true, preserveDrawingBuffer: true}); rr.outputEncoding = T.sRGBEncoding; rr.toneMapping = renderer.toneMapping; rr.shadowMap.enabled = true;
      const px = 1000; rr.setSize(px, Math.round(px * (h + 2 * pad + .12) / (w + 2 * pad)), false);
      const bg = scene.background; scene.background = null; rr.render(scene, cam); const url = rr.domElement.toDataURL('image/png'); scene.background = bg; rr.dispose();
      Object.assign(state, keep); build(); return url;
    }
  }

  Promise.all([loadBin('assets/3d/pod.json'), loadBin('assets/3d/node.json'), fetch('assets/3d/layout.json').then(r => r.json())])
    .then(([p, n, l]) => { POD = p; NODE = n; LAY = l; size(); build(); host.classList.add('ready'); })
    .catch(e => { console.error("[pods3d]", e && e.message); fallback(); });
})();
