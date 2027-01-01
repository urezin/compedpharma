/* CompePharma front page: the 40 best-selling medicines as tablets. Area = sales. Click or tap one to open it. */
(function () {
  'use strict';
  var $ = function (s) { return document.querySelector(s); }, calm = matchMedia('(prefers-reduced-motion: reduce)').matches, cv = $('#cab'), el = $('#tablets');
  document.querySelectorAll('[data-day]').forEach(function (e) { var all = document.querySelectorAll('[data-day="' + e.dataset.day + '"]'), f = function (on) { return function () { all.forEach(function (x) { x.classList.toggle('hot', on); }); }; }; e.addEventListener('pointerenter', f(true)); e.addEventListener('focusin', f(true)); e.addEventListener('pointerleave', f(false)); e.addEventListener('focusout', f(false)); });
  if (!cv || !el) return;
  var COL = { 'Oncology': '#ff7a66', 'Immunology & inflammation': '#2c55f0', 'Diabetes & obesity': '#ffc433', 'Cardiovascular & renal': '#d3173c' }, ctx = cv.getContext('2d'), tip = $('#tip'), W = 0, H = 0, dpr = 1, hover = null, idle = 0, age = 0, run = false;
  var N = JSON.parse(el.textContent).map(function (d, i) { return { d: d, i: i, c: COL[d.a] || '#ffffff', w: d.a === 'Immunology & inflammation' || d.a === 'Cardiovascular & renal', x: 0, y: 0, vx: 0, vy: 0, r: 0 }; }), M = N.length;
  function size() {
    var b = cv.getBoundingClientRect(), first = !W; if (!b.width) return; W = b.width; H = b.height; dpr = Math.min(2, devicePixelRatio || 1); cv.width = W * dpr; cv.height = H * dpr;
    var k = Math.sqrt(W * H * 0.56 / N.reduce(function (s, n) { return s + n.d.s; }, 0) / Math.PI); N.forEach(function (n) { n.r = k * Math.sqrt(n.d.s); });
    if (first) N.forEach(function (n) { n.x = W * (0.1 + 0.8 * ((n.i * 0.618) % 1)); n.y = calm ? H * ((n.i * 0.381) % 1) : -30 - n.i * 16; });
    wake();
  }
  function step() {
    age++; var mv = 0, i, j, q, a, b;
    for (i = 0; i < M; i++) { a = N[i]; a.vx = (a.vx + (W / 2 - a.x) * 0.0017 * Math.min(1, H / W)) * 0.9; a.vy = (a.vy + (H / 2 - a.y) * 0.0022 * Math.min(1, W / H)) * 0.9; a.x += a.vx; a.y += a.vy; mv = Math.max(mv, Math.abs(a.vx) + Math.abs(a.vy)); }
    for (q = 0; q < 5; q++) {
      for (i = 0; i < M; i++) { a = N[i]; for (j = i + 1; j < M; j++) { b = N[j]; var x = b.x - a.x, y = b.y - a.y, m = a.r + b.r + 3, s = x * x + y * y; if (s < m * m) { s = Math.sqrt(s) || 0.01; var o = (m - s) / s / (a.r * a.r + b.r * b.r), u = b.r * b.r * o, v = a.r * a.r * o; a.x -= x * u; a.y -= y * u; b.x += x * v; b.y += y * v; } } }
      for (i = 0; i < M; i++) { a = N[i]; a.x = Math.min(W - a.r - 4, Math.max(a.r + 4, a.x)); if (a.y > H - a.r - 8) a.y = H - a.r - 8; if (a.y < a.r + 4 && (age > 150 || a.vy <= 0.4)) a.y = a.r + 4; }
    } return mv;
  }
  function draw() {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    N.forEach(function (n) { ctx.fillStyle = 'rgba(19,26,43,.16)'; ctx.beginPath(); ctx.arc(n.x + n.r * 0.05, n.y + 3 + n.r * 0.08, n.r, 0, 7); ctx.fill(); });
    N.forEach(function (n) {
      var r = n === hover ? n.r + 4 : n.r, g = ctx.createLinearGradient(n.x - r * 0.6, n.y - r, n.x + r * 0.5, n.y + r); ctx.fillStyle = n.c; ctx.beginPath(); ctx.arc(n.x, n.y, r, 0, 7); ctx.fill();
      g.addColorStop(0, 'rgba(255,255,255,.4)'); g.addColorStop(0.45, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(19,26,43,.15)'); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = Math.max(1, r * 0.028); ctx.strokeStyle = 'rgba(19,26,43,.13)'; ctx.beginPath(); ctx.arc(n.x, n.y, r * 0.88, 0, 7); ctx.stroke();
      if (n === hover) { ctx.strokeStyle = '#131a2b'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(n.x, n.y, r, 0, 7); ctx.stroke(); }
      var f = Math.min(r * 0.46, 30), F = function (w, z) { ctx.font = w + ' ' + z + 'px "Schibsted Grotesk",Arial,sans-serif'; }; F(800, f); var w = ctx.measureText(n.d.b).width, mx = r * 1.62; if (w > mx) { f *= mx / w; F(800, f); }
      var two = r > 42; ctx.fillStyle = n.w ? '#fff' : '#131a2b'; ctx.fillText(n.d.b, n.x, n.y - (two ? f * 0.42 : 0)); if (two) { F(600, Math.min(Math.max(f * 0.72, 11), 17)); ctx.fillText('$' + n.d.s.toFixed(1) + 'bn', n.x, n.y + Math.max(f * 0.62, 11)); }
    });
  }
  function loop() { var mv = step(); draw(); idle = mv < 0.1 ? idle + 1 : 0; if (idle > 30) { run = false; return; } requestAnimationFrame(loop); }
  function wake() { if (!W) return; idle = 0; if (calm) { for (var i = 0; i < 500; i++) step(); draw(); } else if (!run) { run = true; requestAnimationFrame(loop); } }
  function at(e) { var b = cv.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top, h = null; N.forEach(function (n) { if (Math.hypot(n.x - x, n.y - y) < n.r + 2) h = n; }); return h; }
  function show(n) { hover = n; cv.style.cursor = n ? 'pointer' : ''; if (n) { tip.href = n.d.u; tip.innerHTML = '<b></b><span></span><em></em>'; tip.children[0].textContent = n.d.b; tip.children[1].textContent = '$' + n.d.s.toFixed(1) + 'bn in 2025, ' + n.d.c; tip.children[2].textContent = 'Open ' + n.d.b; } tip.classList.toggle('on', !!n); if (!run) draw(); }
  cv.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse') { var h = at(e); if (h !== hover) show(h); } });
  cv.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') show(null); });
  cv.addEventListener('click', function (e) { var h = at(e); if (!h) { show(null); return; } if (matchMedia('(hover: hover)').matches || h === hover) location.href = h.d.u; else show(h); });
  cv.addEventListener('keydown', function (e) { if (e.key === 'Enter' && hover) { location.href = hover.d.u; return; } var s = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (s) { e.preventDefault(); show(N[((hover ? hover.i : s > 0 ? -1 : 0) + s + M) % M]); } });
  size(); new ResizeObserver(size).observe(cv); addEventListener('pageshow', wake); if (document.fonts) document.fonts.ready.then(wake);
})();
