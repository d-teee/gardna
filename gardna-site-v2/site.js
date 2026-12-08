/* ============================================================
   GARDNA v2 · interactions
   Edit SITE below to change the batch, prices or where sign-ups go.
   ============================================================ */
const SITE = {
  batch: {
    number: 1,
    kits: 40,
    // 'waitlist' (not open yet) · 'priority' (48 h for the priority list) · 'open' · 'soldout' · 'making' · 'shipped'
    status: 'waitlist',
    note: 'opening soon'
  },
  kits: {
    3: {name: 'Trio', price: 105, nodes: 7, size: '39 × 39 cm', list: ['3 cork pods', '7 oak corner nodes, with screws and plugs', 'Card wall template', 'Plastic-free box'], layout: [[0, 0], [0, 1], [1, .5]]},
    5: {name: 'Five', price: 165, nodes: 12, size: '57 × 39 cm', list: ['5 cork pods', '12 oak corner nodes, with screws and plugs', 'Card wall template', 'Optional patch board for renters', 'Free UK delivery'], layout: [[0, 0], [0, 1], [1, .5], [2, 0], [2, 1]]},
    10: {name: 'Ten', price: 310, nodes: 20, size: '74 × 59 cm', list: ['10 cork pods', '20 oak corner nodes, with screws and plugs', 'Card wall template', 'Free UK delivery'], layout: [[0, 0], [0, 1], [0, 2], [1, .5], [1, 1.5], [2, 0], [2, 1], [2, 2], [3, .5], [3, 1.5]]}
  },
  // Sign-ups: set KIT_FORM_ID once the Kit account exists (Kit > Grow > Landing pages & forms > your form > the number in its URL).
  // Until then they go to the existing Formspree form, with the same fields, so nothing is lost.
  KIT_FORM_ID: '',
  FORMSPREE: 'https://formspree.io/f/xdajrvlk',
  LIVE_HOSTS: ['gardna.co', 'www.gardna.co']
};

(function () {
  'use strict';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];

  /* 1. Reveals ------------------------------------------------ */
  function reveals() {
    const els = $$('[data-reveal]');
    if (reduce || !('IntersectionObserver' in window)) { els.forEach(e => e.classList.add('in')); return; }
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), {threshold: .12, rootMargin: '0px 0px -6% 0px'});
    els.forEach(e => io.observe(e));
    // safety net: anything already on screen
    requestAnimationFrame(() => els.forEach(e => { if (e.getBoundingClientRect().top < innerHeight * .92) e.classList.add('in'); }));
  }

  /* 2. Parallax: scroll + pointer ------------------------------ */
  function parallax() {
    if (reduce) return;
    const layers = $$('[data-px]').map(el => ({el, d: +el.dataset.px || 0, mx: +(el.dataset.mx || 0), my: +(el.dataset.my || 0)}));
    let px = 0, py = 0, tx = 0, ty = 0;
    addEventListener('pointermove', e => { tx = (e.clientX / innerWidth - .5) * 2; ty = (e.clientY / innerHeight - .5) * 2; }, {passive: true});
    (function loop() {
      px += (tx - px) * .06; py += (ty - py) * .06;
      const sy = scrollY;
      for (const L of layers) {
        const r = L.el.parentElement.getBoundingClientRect();
        if (r.bottom < -200 || r.top > innerHeight + 200) continue;
        const rel = sy - (r.top + sy) + innerHeight * .5;
        L.el.style.transform = `translate3d(${(px * L.mx).toFixed(1)}px, ${(-rel * L.d * .12 + py * L.my).toFixed(1)}px, 0)`;
      }
      requestAnimationFrame(loop);
    })();
  }

  /* 3. Pod hotspots ---------------------------------------------- */
  function hotspots() {
    const hots = $$('.hot'), items = $$('.callouts li');
    hots.forEach((h, i) => h.style.setProperty('--i', i));
    const on = k => { hots.forEach(h => h.classList.toggle('on', h.dataset.hot === k)); items.forEach(li => li.classList.toggle('on', li.dataset.hot === k)); };
    hots.forEach(h => { h.addEventListener('mouseenter', () => on(h.dataset.hot)); h.addEventListener('click', () => on(h.dataset.hot)); });
    items.forEach(li => li.addEventListener('mouseenter', () => on(li.dataset.hot)));
    on('0');
    if (!reduce) { let k = 0; const t = setInterval(() => { k = (k + 1) % hots.length; on(String(k)); }, 3200); $('.pod').addEventListener('pointerenter', () => clearInterval(t), {once: true}); }
  }

  /* 4. Kit picker: draws the patch with its oak nodes ------------ */
  function kits() {
    const svg = $('#patch'); if (!svg) return;
    const hex = (cx, cy, r) => [0, 1, 2, 3, 4, 5].map(k => [cx + r * Math.cos(k * Math.PI / 3), cy - r * Math.sin(k * Math.PI / 3)]).map(p => p.map(v => v.toFixed(1)).join(',')).join(' ');
    function draw(n) {
      const K = SITE.kits[n];
      const R = {3: 128, 5: 108, 10: 84}[n], G = R * .09, D = 2 * R * Math.cos(Math.PI / 6) + G, RV = D / Math.sqrt(3);
      const cs = K.layout.map(([i, j]) => [i * D * Math.cos(Math.PI / 6), j * D]);
      const xs = cs.map(c => c[0]), ys = cs.map(c => c[1]);
      const ox = 400 - (Math.min(...xs) + Math.max(...xs)) / 2, oy = 320 - (Math.min(...ys) + Math.max(...ys)) / 2;
      // corner nodes: shared corners, plus enough outer ones that every pod is held at four
      const seen = new Map(), key = p => Math.round(p[0]) + ',' + Math.round(p[1]);
      cs.forEach(([x, y]) => { for (let k = 0; k < 6; k++) { const p = [x + ox + RV * Math.cos(k * Math.PI / 3), y + oy - RV * Math.sin(k * Math.PI / 3)]; const e = seen.get(key(p)) || {p, n: 0}; e.n++; seen.set(key(p), e); } });
      const nodes = [...seen.values()].filter(e => e.n > 1).map(e => e.p);
      cs.forEach(([x, y]) => {
        const corners = [0, 1, 2, 3, 4, 5].map(k => [x + ox + RV * Math.cos(k * Math.PI / 3), y + oy - RV * Math.sin(k * Math.PI / 3)]);
        const held = corners.map((c, k) => nodes.some(nd => Math.hypot(nd[0] - c[0], nd[1] - c[1]) < 2) ? k : -1).filter(k => k >= 0);
        while (held.length < 4) {
          const mx = held.reduce((a, k) => a + Math.cos(k * Math.PI / 3), 0), my = held.reduce((a, k) => a + Math.sin(k * Math.PI / 3), 0);
          let opp = (Math.round(Math.atan2(my, mx || 1e-9) / (Math.PI / 3)) + 3 + 6) % 6; if (held.includes(opp)) opp = (opp + 1) % 6;
          nodes.push(corners[opp]); held.push(opp);
        }
      });
      let s = '<g fill="#c99561">';
      cs.forEach(([x, y], i) => {
        const cx = x + ox, cy = y + oy;
        s += `<g class="kp" style="animation-delay:${i * 70}ms"><polygon points="${hex(cx, cy, R - 1)}"/><polygon points="${hex(cx, cy, R * .24)}" fill="#d9b88a"/>` +
          [90, 30, 150].map(a => `<circle cx="${(cx + R * .52 * Math.cos(a * Math.PI / 180)).toFixed(1)}" cy="${(cy - R * .52 * Math.sin(a * Math.PI / 180)).toFixed(1)}" r="${(R * .13).toFixed(1)}" fill="#8a5f36"/>` +
            [-34, 0, 34].map((t, j) => `<ellipse cx="${(cx + R * .52 * Math.cos(a * Math.PI / 180)).toFixed(1)}" cy="${(cy - R * .52 * Math.sin(a * Math.PI / 180) - R * .2).toFixed(1)}" rx="${(R * .08).toFixed(1)}" ry="${(R * .22).toFixed(1)}" fill="${['#2f8f4e', '#7cc46a', '#2f8f4e'][j]}" transform="rotate(${t + (a - 90) * .5} ${(cx + R * .52 * Math.cos(a * Math.PI / 180)).toFixed(1)} ${(cy - R * .52 * Math.sin(a * Math.PI / 180)).toFixed(1)})"/>`).join('')).join('') + '</g>';
      });
      s += '</g>' + nodes.map((p, i) => `<circle class="kn" cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="${(R * .13).toFixed(1)}" fill="#f6b530" stroke="#12392b" stroke-width="${(R * .04).toFixed(1)}" style="animation-delay:${300 + i * 45}ms"/>`).join('');
      svg.innerHTML = s;
      $('#kitName').textContent = K.name; $('#kitPrice').textContent = '£' + K.price;
      $('#kitList').innerHTML = K.list.map(t => `<li>${t}</li>`).join('');
      $('#patchCap').textContent = `${n} pods · ${nodes.length} oak nodes · about ${K.size}`;
      const cta = $('[data-kit-cta]'); cta.textContent = `Join the waitlist for a ${K.name}`; cta.dataset.kit = K.name.toLowerCase();
      $$('.seg [data-kit]').forEach(b => b.setAttribute('aria-selected', String(b.dataset.kit === String(n))));
    }
    $$('.seg [data-kit]').forEach(b => b.addEventListener('click', () => draw(+b.dataset.kit)));
    $('[data-kit-cta]').addEventListener('click', e => { const sel = $('#wl-kit'); if (sel) sel.value = e.currentTarget.dataset.kit || 'trio'; });
    draw(3);
  }

  /* 5. Batch tracker and wording, from SITE.batch ---------------- */
  function batch() {
    const B = SITE.batch, name = 'Batch ' + String(B.number).padStart(2, '0');
    const steps = {waitlist: 0, priority: 1, open: 2, soldout: 2, making: 3, shipped: 4}, now = steps[B.status] ?? 0;
    const status = {waitlist: 'Waitlist open', priority: 'Priority list: 48 hours', open: 'Open now', soldout: 'Sold out', making: 'Being pressed', shipped: 'On its way'}[B.status];
    $$('[data-batch-name]').forEach(e => e.textContent = name);
    $$('[data-batch-status]').forEach(e => e.textContent = status);
    $$('[data-batch-line]').forEach(e => e.textContent = `${name} · ${B.kits} kits · ${B.status === 'waitlist' ? B.note : status.toLowerCase()}`);
    $$('.tracker-steps li').forEach((li, i) => { li.classList.toggle('done', i < now); li.classList.toggle('now', i === now); });
    const bar = $('[data-batch-bar]');
    const io = new IntersectionObserver(es => { if (es[0].isIntersecting) { bar.style.width = ((now + .5) / 5 * 100) + '%'; io.disconnect(); } });
    io.observe(bar);
    if (B.status === 'soldout') {   // a sold-out batch turns the form into the priority list
      $('[data-join-kicker]').textContent = name + ' has sold out';
      $('[data-join-title]').textContent = 'Join the priority list for the next one.';
      $('.waitlist').dataset.source = 'priority';
    }
  }

  /* 6. Carousel: drag, flick, wheel, arrows, keys ---------------- */
  function carousel() {
    const car = $('.carousel'); if (!car) return;
    const track = $('.carousel-track', car), panels = $$('.panel', track), bar = $('.car-progress-bar'), count = $('.car-count');
    let x = 0, target = 0, min = 0, drag = false, sx = 0, st = 0, lx = 0, lt = 0, vel = 0, active = 0, moved = false;
    const measure = () => { min = Math.min(0, -(track.scrollWidth - (car.clientWidth - parseFloat(getComputedStyle(car).paddingLeft) * 2))); };
    const clamp = v => Math.max(min, Math.min(0, v));
    const off = i => -(panels[i].offsetLeft - track.offsetLeft);
    const nearest = v => panels.reduce((b, p, i) => Math.abs(off(i) - v) < Math.abs(off(b) - v) ? i : b, 0);
    const snap = i => { active = Math.max(0, Math.min(panels.length - 1, i)); target = clamp(off(active)); };
    function ui() {
      const i = nearest(x);
      if (bar) { bar.style.width = (100 / panels.length) + '%'; bar.style.left = (i / panels.length * 100) + '%'; }
      if (count) count.textContent = String(i + 1).padStart(2, '0') + ' / ' + String(panels.length).padStart(2, '0');
      panels.forEach((p, j) => p.style.opacity = j === i ? '1' : '.6');
    }
    (function render() { x += (target - x) * (reduce ? 1 : .12); if (Math.abs(target - x) < .4) x = target; track.style.transform = `translate3d(${x}px,0,0)`; ui(); requestAnimationFrame(render); })();
    car.addEventListener('pointerdown', e => { drag = true; moved = false; car.classList.add('dragging'); car.setPointerCapture(e.pointerId); sx = lx = e.clientX; st = x; lt = performance.now(); vel = 0; });
    car.addEventListener('pointermove', e => { if (!drag) return; const dx = e.clientX - sx; if (Math.abs(dx) > 4) moved = true; x = target = clamp(st + dx); const t = performance.now(); vel = (e.clientX - lx) / Math.max(1, t - lt); lx = e.clientX; lt = t; });
    const end = () => { if (!drag) return; drag = false; car.classList.remove('dragging'); snap(nearest(x + vel * 140)); };
    ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(ev => car.addEventListener(ev, end));
    car.addEventListener('wheel', e => { if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { e.preventDefault(); target = clamp(target - e.deltaX); clearTimeout(car._w); car._w = setTimeout(() => snap(nearest(target)), 140); } }, {passive: false});
    $('.car-prev').addEventListener('click', () => snap(active - 1));
    $('.car-next').addEventListener('click', () => snap(active + 1));
    addEventListener('keydown', e => { const r = car.getBoundingClientRect(); if (r.top < innerHeight * .7 && r.bottom > innerHeight * .3) { if (e.key === 'ArrowRight') snap(active + 1); if (e.key === 'ArrowLeft') snap(active - 1); } });
    addEventListener('resize', () => { measure(); snap(active); });
    measure(); snap(0);
  }

  /* 7. Waitlist: source + campaign tracking, Kit or Formspree ---- */
  function waitlist() {
    const form = $('.waitlist'); if (!form) return;
    const params = new URLSearchParams(location.search), btn = $('.wl-submit', form), label = $('.wl-label', form), msg = $('.wl-msg', form);
    // remember where a visitor came from (e.g. ?utm_source=instagram&utm_campaign=italy) for the whole visit
    const ref = ['utm_source', 'utm_medium', 'utm_campaign'].map(k => params.get(k)).filter(Boolean).join(' / ');
    try { if (ref) sessionStorage.setItem('gardna_ref', ref); } catch (e) {}
    let stored = ''; try { stored = sessionStorage.getItem('gardna_ref') || ''; } catch (e) {}
    const live = SITE.LIVE_HOSTS.includes(location.hostname);
    let busy = false;
    function done() {
      form.classList.add('done'); form.classList.remove('error');
      label.textContent = "You're on the list";
      msg.textContent = form.dataset.source === 'priority' ? "You're on the priority list: first dibs on the next batch." : "Lovely. We'll email you the moment " + ('Batch ' + String(SITE.batch.number).padStart(2, '0')) + ' opens.';
      if (!live) msg.textContent += ' (Preview: nothing was sent.)';
      confetti();
    }
    function fail(t) { form.classList.add('error'); msg.textContent = t; }
    form.addEventListener('submit', async e => {
      e.preventDefault();
      if (busy || form.classList.contains('done')) return;
      const email = $('#wl-email').value.trim();
      if (!email || !$('#wl-email').checkValidity()) { $('#wl-email').focus(); return fail('Pop in a valid email.'); }
      if (!$('#wl-consent').checked) return fail('Tick the box so we can email you.');
      const fields = {source: form.dataset.source || 'join', kit: $('#wl-kit').value, country: $('#wl-country').value, ref: stored || 'direct', batch: SITE.batch.number};
      if (!live) return done();   // preview builds never send
      busy = true; btn.disabled = true; label.textContent = 'Joining…'; msg.textContent = '';
      try {
        let res;
        if (SITE.KIT_FORM_ID) {
          const fd = new FormData(); fd.append('email_address', email);
          Object.entries(fields).forEach(([k, v]) => fd.append(`fields[${k}]`, v));
          res = await fetch(`https://app.kit.com/forms/${SITE.KIT_FORM_ID}/subscriptions`, {method: 'POST', headers: {Accept: 'application/json'}, body: fd});
        } else {
          const fd = new FormData(); fd.append('email', email); Object.entries(fields).forEach(([k, v]) => fd.append(k, v));
          res = await fetch(SITE.FORMSPREE, {method: 'POST', headers: {Accept: 'application/json'}, body: fd});
        }
        if (res.ok) done(); else fail(res.status === 429 ? 'Too many tries. Give it a minute.' : 'Something went wrong. Try again?');
      } catch (err) { fail('Check your connection and try again.'); }
      finally { busy = false; btn.disabled = false; if (!form.classList.contains('done')) label.textContent = 'Join the waitlist'; }
    });
  }
  /* 8. Bigger walls: installation enquiries go to the same Formspree form, tagged so they stand out */
  function enquiry() {
    const form = $('.enquiry'); if (!form) return;
    const btn = $('.enq-submit', form), label = $('.enq-label', form), msg = $('.enq-msg', form);
    const live = SITE.LIVE_HOSTS.includes(location.hostname);
    let busy = false;
    function fail(t, el) { form.classList.add('error'); msg.textContent = t; if (el) { el.classList.add('bad'); el.focus(); } }
    form.addEventListener('input', e => e.target.classList.remove('bad'));
    form.addEventListener('submit', async e => {
      e.preventDefault();
      if (busy || form.classList.contains('done')) return;
      const name = $('#eq-name'), email = $('#eq-email');
      if (!name.value.trim()) return fail('Pop your name in so we know who to reply to.', name);
      if (!email.value.trim() || !email.checkValidity()) return fail('Pop in a valid email.', email);
      form.classList.remove('error');
      let ref = ''; try { ref = sessionStorage.getItem('gardna_ref') || ''; } catch (err) {}
      const fd = new FormData(form), org = (fd.get('organisation') || '').toString().trim();
      fd.append('source', 'installation'); fd.append('ref', ref || 'direct');
      fd.append('_subject', 'Bigger wall enquiry' + (org ? ': ' + org : ': ' + fd.get('name')));
      const ok = () => {
        form.classList.add('done'); label.textContent = 'Enquiry sent';
        msg.textContent = `Thank you, ${name.value.trim().split(' ')[0]}. We'll be in touch soon about your wall.`;
        if (!live) msg.textContent += ' (Preview: nothing was sent.)';
        confetti(btn);
      };
      if (!live) return ok();
      busy = true; btn.disabled = true; label.textContent = 'Sending…'; msg.textContent = '';
      try {
        const res = await fetch(SITE.FORMSPREE, {method: 'POST', headers: {Accept: 'application/json'}, body: fd});
        if (res.ok) ok(); else fail(res.status === 429 ? 'Too many tries. Give it a minute.' : 'Something went wrong. Try again, or email us.');
      } catch (err) { fail('Check your connection and try again.'); }
      finally { busy = false; btn.disabled = false; if (!form.classList.contains('done')) label.textContent = 'Send enquiry'; }
    });
    // the waitlist's "a bigger wall" option points people here
    const kit = $('#wl-kit'), hint = $('.wl-big');
    if (kit && hint) kit.addEventListener('change', () => { hint.hidden = kit.value !== 'installation'; });
  }
  function confetti(src) {
    if (reduce) return;
    const r = (src || $('.wl-submit')).getBoundingClientRect(), cols = ['sun', 'paper', 'leaf', 'tomato'];
    for (let i = 0; i < 18; i++) {
      const c = document.createElement('i'); c.className = 'confetti';
      c.style.left = (r.left + r.width / 2) + 'px'; c.style.top = (r.top + r.height / 2) + 'px';
      c.style.backgroundImage = `url(assets/petal-${cols[i % 4]}.png)`;
      c.style.setProperty('--dx', (Math.random() * 360 - 180) + 'px'); c.style.setProperty('--dy', (Math.random() * -260 - 40) + 'px'); c.style.setProperty('--r', (Math.random() * 720 - 360) + 'deg');
      document.body.appendChild(c); setTimeout(() => c.remove(), 1700);
    }
  }

  function boot() { reveals(); parallax(); notes(); kits(); batch(); carousel(); waitlist(); enquiry(); }
  function notes() { $$('.callouts li').forEach(li => li.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); li.click(); } })); const first = $('.callouts li'); if (first) first.classList.add('on'); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
