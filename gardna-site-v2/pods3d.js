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
  const serrate = (teeth = 9) => {   // toothed, egg-shaped leaflet (strawberry); +Y is its length
    const s = new T.Shape(), R = [], n = teeth * 2;
    for (let i = 0; i <= n; i++) { const t = i / n, w = Math.pow(Math.sin(Math.PI * Math.min(1, t * 1.08)), .75) * .5 * (i % 2 ? 1.1 : .9); R.push([w, t]); }
    s.moveTo(0, 0); R.forEach(([x, y]) => s.lineTo(x, y)); R.slice().reverse().forEach(([x, y]) => s.lineTo(-x, y)); s.lineTo(0, 0); return s;
  };
  const bend = (g, len, wid, curl, cup) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i), x = p.getX(i); p.setXYZ(i, x * wid, y * len, curl * y * y * len + cup * Math.abs(x) * wid); } g.computeVertexNormals(); return g; };
  function berryGeo() {   // strawberry: rounded shoulders, pointed tip, hangs along -Y
    const pts = [[0, -1], [.16, -.93], [.3, -.78], [.42, -.55], [.5, -.3], [.52, -.1], [.47, .03], [.34, .1], [.16, .13], [0, .12]].map(([x, y]) => new T.Vector2(x, y));
    return new T.LatheGeometry(pts, 20);
  }
  function berryTex() {
    const c = document.createElement('canvas'); c.width = 128; c.height = 128; const g = c.getContext('2d');
    const gr = g.createLinearGradient(0, 0, 0, 128); gr.addColorStop(0, '#9e1a17'); gr.addColorStop(.6, '#d8352a'); gr.addColorStop(1, '#e8502f'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    for (let r = 0; r < 12; r++) for (let k = 0; k < 10; k++) { const x = (k + (r % 2) * .5) * 12.8, y = 6 + r * 10; g.fillStyle = '#f4d35e'; g.beginPath(); g.ellipse(x, y, 1.4, 2, 0, 0, 7); g.fill(); g.fillStyle = 'rgba(90,10,10,.35)'; g.beginPath(); g.ellipse(x, y + 1.6, 2.2, 1.2, 0, 0, 7); g.fill(); }
    const t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; t.wrapS = T.RepeatWrapping; return t;
  }
  function calyxGeo() {   // green star of sepals that sits on the berry's shoulders
    const s = new T.Shape(); for (let i = 0; i <= 12; i++) { const a = i / 12 * Math.PI * 2, r = i % 2 ? .22 : .62; i ? s.lineTo(r * Math.cos(a), r * Math.sin(a)) : s.moveTo(r, 0); }
    const g = new T.ShapeGeometry(s); g.rotateX(-Math.PI / 2); const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const r = Math.hypot(p.getX(i), p.getZ(i)); p.setY(i, -.18 * r * r); } g.computeVertexNormals(); return g;
  }
  const GEO = {leaf: leafGeo(1, .5, .25), herb: bend(new T.ShapeGeometry((() => { const s = new T.Shape(); s.moveTo(0, 0); s.bezierCurveTo(.62, .12, .5, .8, 0, 1); s.bezierCurveTo(-.5, .8, -.62, .12, 0, 0); return s; })(), 10), 1, 1, .12, .38),
    heart: leafGeo(1, .9, .1, 'heart'), fern: leafGeo(1, .28, .15), straw: bend(new T.ShapeGeometry(serrate()), 1, .95, .1, .22),
    petal: bend(new T.ShapeGeometry((() => { const s = new T.Shape(); s.moveTo(0, 0); s.bezierCurveTo(.55, .1, .6, .95, 0, 1); s.bezierCurveTo(-.6, .95, -.55, .1, 0, 0); return s; })(), 6), 1, 1, .05, .1),
    berry: berryGeo(), calyx: calyxGeo(), dot: new T.SphereGeometry(.5, 10, 8)};
  const leafMat = new T.MeshStandardMaterial({roughness: .55, side: T.DoubleSide, vertexColors: false});
  const berryMat = new T.MeshStandardMaterial({roughness: .32, map: berryTex()});
  const unripeMat = new T.MeshStandardMaterial({roughness: .45, color: col('#d9e2a6')});
  const dotMat = new T.MeshStandardMaterial({roughness: .6});
  const stemMat = new T.MeshStandardMaterial({color: col('#557a35'), roughness: .8});

  /* --- plant styles: instances placed along each socket's axis --- */
  const Y = new T.Vector3(0, 1, 0), UP = new T.Vector3(0, 1, 0), tmpQ = new T.Quaternion(), twistQ = new T.Quaternion(), S = new T.Vector3();
  function put(list, p, dir, twist, len, color) { tmpQ.setFromUnitVectors(Y, dir.clone().normalize()); twistQ.setFromAxisAngle(dir.clone().normalize(), twist); tmpQ.premultiply(twistQ); S.set(len, len, len); list.push({m: new T.Matrix4().compose(p.clone(), tmpQ.clone(), S.clone()), c: col(color)}); }
  // place a leaf by its length direction and the way its face should point
  function face(list, p, dir, nrm, len, color, wid = 1) {
    const yv = dir.clone().normalize(), xv = new T.Vector3().crossVectors(yv, nrm).normalize(); if (xv.lengthSq() < 1e-6) xv.set(1, 0, 0);
    const zv = new T.Vector3().crossVectors(xv, yv).normalize(), m = new T.Matrix4().makeBasis(xv.multiplyScalar(len * wid), yv.multiplyScalar(len), zv.multiplyScalar(len)); m.setPosition(p);
    list.push({m, c: col(color)});
  }
  function curve(a, b, c2) { return new T.QuadraticBezierCurve3(a, b, c2); }
  function mergeTubes(curves, r) {   // one mesh for all stems, so a Ten stays quick on phones
    const parts = curves.map(cv => new T.TubeGeometry(cv, 10, r, 5));
    let nv = 0, ni = 0; parts.forEach(g => { nv += g.attributes.position.count; ni += g.index.count; });
    const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), idx = new Uint32Array(ni); let ov = 0, oi = 0;
    parts.forEach(g => { pos.set(g.attributes.position.array, ov * 3); nor.set(g.attributes.normal.array, ov * 3); const ix = g.index.array; for (let i = 0; i < ix.length; i++) idx[oi + i] = ix[i] + ov; ov += g.attributes.position.count; oi += ix.length; g.dispose(); });
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.BufferAttribute(nor, 3)); g.setIndex(new T.BufferAttribute(idx, 1));
    const m = new T.Mesh(g, stemMat); m.castShadow = true; return m;
  }
  const greens = ['#2f6e2c', '#3d8236', '#255f27', '#4f9440', '#2e6a33'], basil = ['#3f8f3a', '#4c9e42', '#5aac4a', '#459a3d'], strawG = ['#2f7a2c', '#38862f', '#2a6d27', '#3f8c33'];
  function plantsFor(style, pods, sockets) {
    seed = 11;
    const L = {leaf: [], herb: [], heart: [], fern: [], straw: [], petal: [], berry: [], unripe: [], calyx: [], dot: []}, stems = [], stemsThin = [];
    pods.forEach(([px, py]) => sockets.forEach(s => {
      const c = new T.Vector3(px + s.c[0], py + s.c[1], s.c[2]).multiplyScalar(MM), o = new T.Vector3(...s.o);
      const side = new T.Vector3().crossVectors(o, new T.Vector3(0, 0, 1)).normalize();
      if (style === 'herbs') for (let st = 0; st < 3; st++) {   // basil: upright stems with pairs of cupped leaves
        const a = (st / 3) * Math.PI * 2 + rnd(), lean = side.clone().multiplyScalar(Math.cos(a) * .55).add(o.clone().multiplyScalar(.5 + Math.sin(a) * .2));
        const base = c.clone().add(side.clone().multiplyScalar(Math.cos(a) * .005)), h = .034 + rnd() * .016;
        const top = base.clone().add(UP.clone().multiplyScalar(h)).add(lean.clone().multiplyScalar(h * .6)), mid = base.clone().add(UP.clone().multiplyScalar(h * .5)).add(lean.clone().multiplyScalar(h * .15));
        const cv = curve(base, mid, top); stems.push(cv);
        const pairs = 3;
        for (let k = 1; k <= pairs; k++) {
          const t = k / (pairs + .3), p = cv.getPoint(t), tan = cv.getTangent(t), rot = k * Math.PI / 2 + a;
          const out = new T.Vector3().crossVectors(tan, UP).normalize(); if (out.lengthSq() < 1e-6) out.copy(side);
          const ax = out.clone().applyAxisAngle(tan, rot), len = (.05 - k * .008) * (.85 + rnd() * .3);
          [-1, 1].forEach(sg => { const d = ax.clone().multiplyScalar(sg).add(tan.clone().multiplyScalar(.3)).add(UP.clone().multiplyScalar(-.1)).normalize(); face(L.herb, p, d, UP.clone().add(o.clone().multiplyScalar(.5)).normalize(), len, basil[(rnd() * 4) | 0], .8); });
        }
        const tip = cv.getPoint(1); for (let k = 0; k < 4; k++) { const d = side.clone().applyAxisAngle(UP, k * Math.PI / 2 + a).add(UP.clone().multiplyScalar(1.4)).normalize(); face(L.herb, tip, d, o, .018, '#62b452', .75); }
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
        stemsThin.push(new T.CatmullRomCurve3(pts));
      }
      if (style === 'strawberries') {
        const crown = c.clone().add(o.clone().multiplyScalar(.004));
        for (let i = 0; i < 5; i++) {   // trifoliate leaves on arching stalks
          const a = (i / 5) * Math.PI * 2 + rnd() * .6, spread = side.clone().multiplyScalar(Math.cos(a) * .75), rise = .35 + Math.sin(a) * .35;
          const dir = o.clone().multiplyScalar(.75).add(spread).add(UP.clone().multiplyScalar(rise)).normalize(), len = .045 + rnd() * .02;
          const end = crown.clone().add(dir.clone().multiplyScalar(len)).add(UP.clone().multiplyScalar(len * .25)), mid = crown.clone().add(dir.clone().multiplyScalar(len * .45)).add(UP.clone().multiplyScalar(len * .45));
          const cv = curve(crown, mid, end); stemsThin.push(cv);
          const tan = cv.getTangent(1), nrm = UP.clone().multiplyScalar(.8).add(o.clone().multiplyScalar(.6)).normalize(), across = new T.Vector3().crossVectors(nrm, tan).normalize(), sz = .024 + rnd() * .006;
          face(L.straw, end, tan.clone().add(UP.clone().multiplyScalar(.15)).normalize(), nrm, sz, strawG[(rnd() * 4) | 0], .75);
          [-1, 1].forEach(sg => face(L.straw, end, tan.clone().multiplyScalar(.35).add(across.clone().multiplyScalar(sg)).normalize(), nrm, sz * .88, strawG[(rnd() * 4) | 0], .75));
        }
        for (let b = 0; b < 3; b++) {   // berries hang over the lip on thin stalks
          const sx = (b - 1) * .55 + (rnd() - .5) * .3, out = o.clone().add(side.clone().multiplyScalar(sx)).normalize(), reach = .028 + rnd() * .012, drop = .018 + rnd() * .014;
          const top = crown.clone().add(out.clone().multiplyScalar(reach)).add(UP.clone().multiplyScalar(-drop)), mid = crown.clone().add(out.clone().multiplyScalar(reach * .75)).add(UP.clone().multiplyScalar(.01));
          stemsThin.push(curve(crown, mid, top));
          const tilt = new T.Quaternion().setFromAxisAngle(side, (rnd() - .5) * .5), sc = .024 + rnd() * .008, ripe = b !== 2 || rnd() < .5;
          (ripe ? L.berry : L.unripe).push({m: new T.Matrix4().compose(top.clone().add(UP.clone().multiplyScalar(-sc * .08)), tilt, new T.Vector3(sc * .82, sc, sc * .82))});
          L.calyx.push({m: new T.Matrix4().compose(top.clone().add(UP.clone().multiplyScalar(sc * .07)), tilt, new T.Vector3(sc * .7, sc * .7, sc * .7)), c: col('#3c7f2e')});
        }
        if (rnd() < .7) {   // a flower
          const dir = o.clone().add(side.clone().multiplyScalar((rnd() - .5) * 1.2)).add(UP.clone().multiplyScalar(.5)).normalize(), at = crown.clone().add(dir.clone().multiplyScalar(.04));
          stemsThin.push(curve(crown, crown.clone().add(dir.clone().multiplyScalar(.02)).add(UP.clone().multiplyScalar(.008)), at));
          const nrm = o.clone().add(UP.clone().multiplyScalar(.6)).normalize(), u = new T.Vector3().crossVectors(nrm, UP).normalize(); if (u.lengthSq() < 1e-6) u.copy(side);
          for (let k = 0; k < 5; k++) face(L.petal, at, u.clone().applyAxisAngle(nrm, k * Math.PI * 2 / 5), nrm, .008, '#fbf8ef', .9);
          L.dot.push({m: new T.Matrix4().compose(at.clone().add(nrm.clone().multiplyScalar(.0015)), new T.Quaternion(), new T.Vector3(.0055, .0035, .0055)), c: col('#f2c230')});
        }
      }
    }));
    const g = new T.Group(), mats = {berry: berryMat, unripe: unripeMat, calyx: leafMat, dot: dotMat};
    Object.entries(L).forEach(([k, list]) => {
      if (!list.length) return;
      const im = new T.InstancedMesh(GEO[k === 'unripe' ? 'berry' : k], mats[k] || leafMat, list.length);
      list.forEach((it, i) => { im.setMatrixAt(i, it.m); if (it.c) im.setColorAt(i, it.c); });
      im.castShadow = true; g.add(im);
    });
    if (stems.length) g.add(mergeTubes(stems, .0013));
    if (stemsThin.length) g.add(mergeTubes(stemsThin, .0007));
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
