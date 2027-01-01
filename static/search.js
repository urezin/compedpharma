/* Site search: suggestions while you type. Without JavaScript the form still works (/search). */
(function () {
  'use strict';
  var data = null, wait = null, ord = ['Stock', 'Medicine', 'News', 'Calculator', 'Guide', 'Company', 'FDA date', 'Page'];
  function load() { if (!wait) wait = fetch('/search.json').then(function (r) { return r.json(); }).then(function (d) { data = d; }).catch(function () { wait = null; }); return wait; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function find(q) {
    var w = q.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean); if (!w.length) return [];
    return data.map(function (i) { var t = i.t.toLowerCase(), a = (i.t + ' ' + i.s + ' ' + i.x).toLowerCase(); if (!w.every(function (x) { return a.indexOf(x) >= 0; })) return null; return [t.indexOf(q.toLowerCase()) === 0 ? 0 : w.every(function (x) { return t.indexOf(x) >= 0; }) ? 1 : 2, ord.indexOf(i.k), i]; })
      .filter(Boolean).sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }).map(function (x) { return x[2]; });
  }
  document.querySelectorAll('[data-search]').forEach(function (f, no) {
    var q = f.querySelector('input'), ul = document.createElement('ul'), at = -1; ul.className = 'sug'; ul.id = 'sug' + no; ul.hidden = true; ul.setAttribute('role', 'listbox'); f.appendChild(ul);
    q.setAttribute('role', 'combobox'); q.setAttribute('aria-expanded', 'false'); q.setAttribute('aria-controls', ul.id); q.setAttribute('aria-autocomplete', 'list');
    function close() { ul.hidden = true; at = -1; q.setAttribute('aria-expanded', 'false'); q.removeAttribute('aria-activedescendant'); }
    function mark() { [].forEach.call(ul.children, function (l, i) { var s = i === at; l.setAttribute('aria-selected', s); if (s) { q.setAttribute('aria-activedescendant', l.id); l.scrollIntoView({ block: 'nearest' }); } }); }
    function paint() {
      var t = q.value.trim(); if (!t || !data) { close(); return; }
      var r = find(t).slice(0, 7), h = r.map(function (i) { return [i.u, '<em>' + i.k + '</em><b>' + esc(i.t) + '</b><span>' + esc(i.s) + '</span>']; });
      h.push(['/market-analysis?q=' + encodeURIComponent(t) + '#catalogue', '<em>Report</em><b>Order a report on \u201c' + esc(t) + '\u201d</b><span>' + (r.length ? 'Look it up in the catalogue' : 'Nothing here matches. Look it up in the report catalogue') + '</span>']);
      ul.innerHTML = h.map(function (x, i) { return '<li role="option" id="' + ul.id + '-' + i + '" aria-selected="false"><a tabindex="-1" href="' + esc(x[0]) + '">' + x[1] + '</a></li>'; }).join(''); ul.hidden = false; at = -1; q.setAttribute('aria-expanded', 'true');
    }
    q.addEventListener('focus', function () { load().then(paint); }); q.addEventListener('input', function () { load().then(paint); });
    q.addEventListener('keydown', function (e) {
      var n = ul.children.length; if (e.key === 'Escape') { close(); return; } if (ul.hidden) return;
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); at = (at + (e.key === 'ArrowDown' ? 1 : -1) + n + (at < 0 && e.key === 'ArrowUp' ? 1 : 0)) % n; mark(); } else if (e.key === 'Enter' && at >= 0) { e.preventDefault(); location.href = ul.children[at].firstChild.href; }
    });
    document.addEventListener('pointerdown', function (e) { if (!f.contains(e.target)) close(); }); f.addEventListener('focusout', function (e) { if (e.relatedTarget && !f.contains(e.relatedTarget)) close(); });
  });
  document.addEventListener('pointerdown', function (e) { var m = document.querySelector('.mm[open]'); if (m && !m.contains(e.target)) m.removeAttribute('open'); });
})();
