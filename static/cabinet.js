/* CompePharma front page: the cabinet (100 tablets, area = sales), the runway dial and the medicine box. No libraries. */
(function () {
  'use strict';
  var $ = function (s) { return document.querySelector(s); }, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var GROUP = { 'Oncology': 'cancer', 'Immunology & inflammation': 'immune', 'Diabetes & obesity': 'metabolic', 'Cardiovascular & renal': 'heart', 'Neurology': 'brain', 'Infectious disease & HIV': 'infection', 'Vaccines': 'infection', 'Respiratory': 'lungs' };
  var COL = { cancer: '#ff6a55', immune: '#2c55f0', metabolic: '#ffc433', heart: '#d3173c', brain: '#b9a2ff', infection: '#2fbf9a', lungs: '#8fd0f5', other: '#ffffff' };
  var WHITE = { immune: 1, heart: 1 };

  function cabinet() {
    var cv = $('#cab'), el = $('#drugs-data'); if (!cv || !el) return;
    var ctx = cv.getContext('2d'), rows = JSON.parse(el.textContent).drugs, W = 0, H = 0, dpr = 1, k = 1, obs = [], year = 2025, area = '', pick = null, hover = null, drag = null, ptr = null, idle = 0, on = true, run = false;
    var N = rows.map(function (d, i) { return { d: d, g: GROUP[d.a] || 'other', x: 0, y: 0, vx: 0, vy: 0, r: 0, t: 0, i: i }; });
    function val(d) { return year === 2025 ? d.s : d.p.base[year - 2026]; }
    function target() { N.forEach(function (n) { n.t = Math.max(5, k * Math.sqrt(val(n.d))); }); }
    function size() {
      var b = cv.getBoundingClientRect(), first = !W; W = b.width; H = b.height; dpr = Math.min(2, devicePixelRatio || 1); cv.width = W * dpr; cv.height = H * dpr;
      obs = [].map.call(document.querySelectorAll('[data-solid]'), function (e) { var r = e.getBoundingClientRect(); return { l: r.left - b.left - 16, t: r.top - b.top - 12, r: r.right - b.left + 16, b: r.bottom - b.top + 12 }; }).filter(function (o) { return o.r > 0 && o.b > 0 && o.t < H && o.l < W; });
      var free = W * H - obs.reduce(function (s, o) { return s + Math.max(0, Math.min(W, o.r) - Math.max(0, o.l)) * Math.max(0, Math.min(H, o.b) - Math.max(0, o.t)); }, 0);
      var sum = rows.reduce(function (s, d) { return s + Math.max(d.s, d.p.base[5]); }, 0); k = Math.sqrt(free * (W > 800 ? 0.54 : 0.62) / sum / Math.PI);
      target();
      if (first) N.forEach(function (n, i) { n.r = n.t; n.x = W * (W > 800 ? 0.5 + 0.48 * ((i * 0.618) % 1) : (i * 0.618) % 1); n.y = calm ? H * ((i * 0.381) % 1) : -40 - i * 9; });
      wake();
    }
    function step() {
      var wide = W > 800, cx = wide ? W * 0.7 : W / 2, cy = H * 0.5, mv = 0, a, b, i, j, q;
      for (i = 0; i < 100; i++) {
        a = N[i]; a.r += (a.t - a.r) * 0.09; var sel = !area || a.g === area, pull = sel ? 0.0016 : 0.0002;
        a.vx += (cx - a.x) * pull * (wide ? 0.8 : 1.6); a.vy += (cy - a.y) * pull * 1.5;
        if (ptr && !drag) { var dx = a.x - ptr.x, dy = a.y - ptr.y, di = Math.hypot(dx, dy) || 1, rg = 46 + a.r; if (di < rg && a !== hover) { a.vx += dx / di * (rg - di) * 0.02; a.vy += dy / di * (rg - di) * 0.02; } }
        a.vx *= 0.9; a.vy *= 0.9; if (a === drag) { a.vx = (ptr.x - a.x) * 0.35; a.vy = (ptr.y - a.y) * 0.35; }
        a.x += a.vx; a.y += a.vy; mv = Math.max(mv, Math.abs(a.vx) + Math.abs(a.vy), Math.abs(a.t - a.r));
      }
      for (q = 0; q < 4; q++) {
        for (i = 0; i < 100; i++) { a = N[i]; for (j = i + 1; j < 100; j++) { b = N[j]; var x = b.x - a.x, y = b.y - a.y, m = a.r + b.r + 2.5; if (x > m || x < -m || y > m || y < -m) continue; var s = x * x + y * y; if (s < m * m) { s = Math.sqrt(s) || 0.01; var o = (m - s) / s / (a.r * a.r + b.r * b.r), wa = b.r * b.r * o, wb = a.r * a.r * o; a.x -= x * wa; a.y -= y * wa; b.x += x * wb; b.y += y * wb; } } }
        for (i = 0; i < 100; i++) {
          a = N[i]; a.x = Math.min(W - a.r - 3, Math.max(a.r + 3, a.x)); if (a.y > H - a.r - 3) a.y = H - a.r - 3; if (a.y < a.r + 3 && a.vy <= 0.4) a.y = a.r + 3;
          obs.forEach(function (o) { var nx = Math.max(o.l, Math.min(a.x, o.r)), ny = Math.max(o.t, Math.min(a.y, o.b)), ex = a.x - nx, ey = a.y - ny, e = Math.hypot(ex, ey); if (e >= a.r) return; if (e > 0.01) { a.x = nx + ex / e * a.r; a.y = ny + ey / e * a.r; } else { a.x = o.r + a.r; } });
        }
      }
      return mv;
    }
    function draw() {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      N.forEach(function (n) { ctx.globalAlpha = area && n.g !== area ? 0.25 : 1; ctx.fillStyle = 'rgba(19,26,43,.17)'; ctx.beginPath(); ctx.arc(n.x + n.r * 0.05, n.y + 3 + n.r * 0.09, n.r, 0, 7); ctx.fill(); });
      N.forEach(function (n) {
        var r = n.r, c = COL[n.g]; ctx.globalAlpha = area && n.g !== area ? 0.25 : 1;
        ctx.fillStyle = c; ctx.beginPath(); ctx.arc(n.x, n.y, r, 0, 7); ctx.fill();
        var g = ctx.createLinearGradient(n.x - r * 0.6, n.y - r, n.x + r * 0.5, n.y + r); g.addColorStop(0, 'rgba(255,255,255,.42)'); g.addColorStop(0.45, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(19,26,43,.16)'); ctx.fillStyle = g; ctx.fill();
        ctx.lineWidth = Math.max(1, r * 0.03); ctx.strokeStyle = 'rgba(19,26,43,.14)'; ctx.beginPath(); ctx.arc(n.x, n.y, r * 0.86, 0, 7); ctx.stroke(); ctx.strokeStyle = 'rgba(255,255,255,.5)'; ctx.beginPath(); ctx.arc(n.x, n.y + ctx.lineWidth, r * 0.86, 0.2, 2.9); ctx.stroke();
        var name = n.d.b.split(/[\/(+]/)[0].trim(), f = Math.min(r * 0.46, 30); ctx.font = '800 ' + f + 'px "Schibsted Grotesk",Arial,sans-serif'; var w = ctx.measureText(name).width, mx = r * 1.56; if (w > mx) { f *= mx / w; ctx.font = '800 ' + f + 'px "Schibsted Grotesk",Arial,sans-serif'; }
        if (f >= 8.5) { ctx.fillStyle = WHITE[n.g] ? '#fff' : '#131a2b'; var two = r > 44; ctx.fillText(name, n.x, n.y - (two ? f * 0.42 : 0)); if (two) { ctx.font = '600 ' + Math.min(f * 0.78, 17) + 'px "Schibsted Grotesk",Arial,sans-serif'; ctx.fillText('$' + val(n.d).toFixed(1) + 'bn', n.x, n.y + f * 0.62); } }
        else { ctx.strokeStyle = WHITE[n.g] ? 'rgba(255,255,255,.55)' : 'rgba(19,26,43,.28)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(n.x - r * 0.6, n.y); ctx.lineTo(n.x + r * 0.6, n.y); ctx.stroke(); }
        if (n === pick) { ctx.globalAlpha = 1; ctx.strokeStyle = '#131a2b'; ctx.lineWidth = 3.5; ctx.beginPath(); ctx.arc(n.x, n.y, r + 2, 0, 7); ctx.stroke(); }
      }); ctx.globalAlpha = 1;
    }
    function loop() { if (!on) { run = false; return; } var mv = step(); draw(); idle = mv < 0.12 && !drag ? idle + 1 : 0; if (idle > 25) { run = false; return; } requestAnimationFrame(loop); }
    function wake() { idle = 0; if (calm) { for (var i = 0; i < 420; i++) step(); N.forEach(function (n) { n.r = n.t; }); draw(); return; } if (!run) { run = true; requestAnimationFrame(loop); } }
    function at(x, y) { var best = null; N.forEach(function (n) { if (Math.hypot(n.x - x, n.y - y) < n.r + 2) best = n; }); return best; }
    function show(n) {
      pick = n; var d = n.d, v = val(d), b = year === 2025 ? d.q : d.s;
      $('#ro-n').textContent = d.b; $('#ro-c').textContent = d.i + ', ' + d.c; $('#ro-v').textContent = '$' + v.toFixed(1) + 'bn';
      $('#ro-y').textContent = year === 2025 ? 'sales in 2025, as reported' : 'in ' + year + ', our base scenario';
      var ch = b ? Math.round((v / b - 1) * 100) : null; $('#ro-d').textContent = ch === null ? 'Not reported for 2024' : (ch >= 0 ? 'Up ' : 'Down ') + Math.abs(ch) + '% on ' + (year === 2025 ? '2024' : '2025');
      $('#ro-l').textContent = d.l ? (d.l < 2026 ? 'US protection ended in ' + d.l : 'US protection ends about ' + d.l) : 'US protection lasts beyond 2031'; $('#ro').style.setProperty('--pc', COL[n.g]);
    }
    function pos(e) { var b = cv.getBoundingClientRect(); return { x: e.clientX - b.left, y: e.clientY - b.top }; }
    cv.addEventListener('pointermove', function (e) { var p = pos(e); if (e.pointerType !== 'mouse' && !drag) return; ptr = p; if (drag) { wake(); return; } var h = at(p.x, p.y); if (h && h !== hover) show(h); hover = h; cv.style.cursor = h ? 'grab' : ''; if (!calm) wake(); else draw(); });
    cv.addEventListener('pointerleave', function () { if (!drag) { ptr = null; hover = null; } });
    cv.addEventListener('pointerdown', function (e) { var p = pos(e), h = at(p.x, p.y); if (!h) return; show(h); if (e.pointerType === 'mouse' && !calm) { ptr = p; drag = h; cv.setPointerCapture(e.pointerId); cv.style.cursor = 'grabbing'; } wake(); });
    addEventListener('pointerup', function () { if (drag) { drag = null; cv.style.cursor = ''; wake(); } });
    cv.addEventListener('keydown', function (e) { var s = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (!s) return; e.preventDefault(); show(N[((pick ? pick.i : 0) + s + 100) % 100]); wake(); });
    document.querySelectorAll('[data-area]').forEach(function (b) { b.addEventListener('click', function () { area = b.dataset.area; document.querySelectorAll('[data-area]').forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); var f = N.filter(function (n) { return !area || n.g === area; }); show(f[0]); wake(); }); });
    var yr = $('#cab-y'); yr.addEventListener('input', function () { year = +yr.value; $('#cab-o').textContent = year === 2025 ? '2025, as reported' : year + ', our base scenario'; target(); show(pick); wake(); });
    new ResizeObserver(function () { size(); }).observe(cv);
    new IntersectionObserver(function (x) { on = x[0].isIntersecting; if (on) wake(); }).observe(cv);
    size(); show(N[0]); if (document.fonts) document.fonts.ready.then(function () { size(); });
  }

  function runway() {
    var c = $('#rw-c'), b = $('#rw-b'); if (!c) return;
    function go() { var m = +c.value / +b.value * 3; $('#rw-co').textContent = '$' + c.value + 'm'; $('#rw-bo').textContent = '$' + b.value + 'm'; $('#rw-m').textContent = m >= 60 ? 'More than 5 years' : Math.floor(m) + (Math.floor(m) === 1 ? ' month' : ' months'); $('#rw-f').style.width = Math.max(8, Math.min(100, m / 48 * 100)) + '%'; $('#rw-n').textContent = m < 12 ? 'Under a year. Expect the company to raise money soon.' : m < 24 ? 'One to two years. The next share offering is probably being planned.' : 'More than two years. Enough for most phase 2 trials.'; }
    c.addEventListener('input', go); b.addEventListener('input', go); go();
  }
  function box() { var b = $('.box3'), s = $('.offr'); if (!b || calm) return; s.addEventListener('pointermove', function (e) { var r = s.getBoundingClientRect(); b.style.transform = 'rotateX(' + (-8 - ((e.clientY - r.top) / r.height - 0.5) * 16) + 'deg) rotateY(' + (-30 + ((e.clientX - r.left) / r.width - 0.5) * 44) + 'deg)'; }); }
  function blister() { document.querySelectorAll('[data-day]').forEach(function (e) { var k = e.dataset.day, all = document.querySelectorAll('[data-day="' + k + '"]'); ['pointerenter', 'focusin'].forEach(function (v) { e.addEventListener(v, function () { all.forEach(function (x) { x.classList.add('hot'); }); }); }); ['pointerleave', 'focusout'].forEach(function (v) { e.addEventListener(v, function () { all.forEach(function (x) { x.classList.remove('hot'); }); }); }); }); }
  cabinet(); runway(); box(); blister();
})();
