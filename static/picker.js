/* Stock picker: the reader sets the weights, the page ranks. Data comes from #picker-data. */
(function () {
  'use strict';
  var el = document.getElementById('picker-data'); if (!el) return;
  var D = JSON.parse(el.textContent), K = ['g', 'safe', 'spread', 'out'];
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function pc(v, sign) { if (v === null) return 'n/a'; if (sign && Math.round(v) === 0) return 'flat'; return (sign && v >= 0 ? '+' : '') + v.toFixed(0) + '%'; }
  function all() { return [].slice.call(document.querySelectorAll('[data-picker]')); }
  function weights(box) { var w = {}; box.querySelectorAll('[data-w]').forEach(function (i) { w[i.dataset.w] = +i.value; }); return w; }
  function paint(box) {
    var w = weights(box), t = K.reduce(function (a, k) { return a + w[k]; }, 0) || 1, n = +box.dataset.n, full = n > 10;
    var L = D.map(function (c) { return [K.reduce(function (a, k) { return a + w[k] * c['p_' + k]; }, 0) / t, c]; }).sort(function (a, b) { return b[0] - a[0]; }).slice(0, n);
    box.querySelector('[data-list]').innerHTML = L.map(function (x, i) { var c = x[1]; return '<tr><td class="rk">' + (i + 1) + '</td><td><a href="' + c.u + '"><b>' + esc(c.n) + '</b></a><small>' + esc(c.t) + '</small></td><td class="sc"><i style="width:' + x[0].toFixed(0) + '%"></i><span>' + x[0].toFixed(0) + '</span></td>' + (full ? '<td class="n">' + pc(c.g, 1) + '</td><td class="n">' + pc(c.safe) + '</td><td class="n">' + pc(c.spread) + '</td><td class="n">' + pc(c.out, 1) + '</td>' : '') + '</tr>'; }).join('');
    try { sessionStorage.setItem('pick', K.map(function (k) { return w[k]; }).join(',')); } catch (e) {}
  }
  function set(box, vals) { box.querySelectorAll('[data-w]').forEach(function (i) { var v = vals[K.indexOf(i.dataset.w)]; if (v >= 0 && v <= 10) i.value = v; }); paint(box); }
  var saved = null; try { saved = (sessionStorage.getItem('pick') || '').split(',').map(Number); } catch (e) {}
  all().forEach(function (box) {
    box.querySelectorAll('[data-w]').forEach(function (i) { i.addEventListener('input', function () { paint(box); }); });
    box.querySelectorAll('[data-preset]').forEach(function (b) { b.addEventListener('click', function () { set(box, b.dataset.preset.split(',').map(Number)); }); });
    if (saved && saved.length === 4 && !saved.some(isNaN)) set(box, saved); else paint(box);
  });
})();
