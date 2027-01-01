/* CompePharma calculators. Everything runs in the reader's browser; nothing typed here is sent anywhere. */
(function (root) {
  'use strict';
  var C = {};
  // ---- dates (UTC, month ends clamped: 31 Aug + 6 months = 28/29 Feb) ----
  C.d = function (s) { var p = String(s || '').split('-').map(Number); return p.length === 3 && p[0] > 1900 ? new Date(Date.UTC(p[0], p[1] - 1, p[2])) : null; };
  C.addDays = function (d, n) { return new Date(d.getTime() + n * 864e5); };
  C.addMonths = function (d, n) {
    var y = d.getUTCFullYear(), m = d.getUTCMonth() + n, day = d.getUTCDate();
    var last = new Date(Date.UTC(y, m + 1, 0)).getUTCDate();
    return new Date(Date.UTC(y, m, Math.min(day, last)));
  };
  C.iso = function (d) { return d.toISOString().slice(0, 10); };
  C.pdufa = function (i) {
    var r = C.d(i.received); if (!r) return null;
    var filing = null, goal;
    if (i.type === 'nme') { filing = C.addDays(r, 60); goal = C.addMonths(filing, i.review === 'priority' ? 6 : 10); }
    else if (i.type === 'class1') goal = C.addMonths(r, 2);
    else if (i.type === 'class2') goal = C.addMonths(r, 6);
    else goal = C.addMonths(r, i.review === 'priority' ? 6 : 10);
    if (i.amend) goal = C.addMonths(goal, 3);
    return { filing: filing, goal: goal };
  };
  C.STAGES = ['p1', 'p2', 'p3', 'review'];
  C.rnpv = function (i) {
    var start = C.STAGES.indexOf(i.stage), r = i.rate / 100, t = 0, p = 1, cost = 0, costR = 0;
    for (var k = start; k < 4; k++) {
      var s = C.STAGES[k], mid = t + i.years[s] / 2, pv = i.cost[s] / Math.pow(1 + r, mid);
      cost += pv; costR += pv * p; p *= i.pos[s] / 100; t += i.years[s];
    }
    var rev = 0;
    for (var y = 1; y <= i.market; y++) {
      var sales = i.peak * Math.min(1, y / Math.max(1, i.ramp));
      rev += sales * i.margin / 100 / Math.pow(1 + r, t + y - 0.5);
    }
    return { pos: p, launch: t, npv: rev - cost, rnpv: rev * p - costR, pvRev: rev };
  };
  C.deal = function (i) {
    var r = i.rate / 100, head = i.upfront, pv = i.upfront;
    i.milestones.forEach(function (m) { head += m.amount; pv += m.amount * m.prob / 100 / Math.pow(1 + r, m.year); });
    var roy = 0;
    for (var y = 0; y < i.royYears; y++) roy += i.sales * i.royalty / 100 / Math.pow(1 + r, i.royStart + y);
    roy *= i.royProb / 100;
    return { headline: head, milestonesPV: pv - i.upfront, royaltyPV: roy, value: pv + roy, upfrontShare: head ? i.upfront / head : 0, ratio: head ? pv / head : 0 };
  };
  C.runway = function (i) {
    var cash = i.cash, burn = i.burn, out = [cash], months = null;
    for (var q = 1; q <= 24; q++) {
      if (i.raise && q === i.raiseQ) cash += i.raise;
      if (months === null && cash - burn <= 0) { months = (q - 1) * 3 + (burn > 0 ? 3 * Math.max(0, cash) / burn : 0); cash = 0; out.push(0); break; }
      cash -= burn; out.push(cash); burn *= 1 + i.growth / 100;
    }
    return { months: months, path: out };
  };
  C.offering = function (i) {
    var gross = i.newShares * i.price, net = gross * (1 - i.fees / 100), w = i.newShares * i.cover;
    var after = i.shares + i.newShares, full = after + w;
    var cap = i.float > 0 && i.float < 75 ? i.float / 3 : null;
    return { gross: gross, net: net, warrants: w, warrantCash: w * i.strike, own: i.shares / after, ownFull: i.shares / full,
      discount: i.last ? 1 - i.price / i.last : 0, cap: cap, over: cap !== null && gross > cap };
  };
  C.eu = function (i) {
    var ma = C.d(i.ma), app = C.d(i.app), pf = C.d(i.patent); if (!ma) return null;
    var neu = app && app >= C.d('2028-12-24'), ext = Math.min(neu ? 2 : 1, i.ext || 0);
    var o = { regime: neu ? 'new' : 'current', data: C.addMonths(ma, 96), market: C.addMonths(ma, 12 * ((neu ? 9 : 10) + ext)) };
    if (pf) {
      o.patent = C.addMonths(pf, 240);
      if (ma > pf) {
        var byFive = C.addMonths(pf, 300), byFifteen = C.addMonths(ma, 180);
        var s = byFive < byFifteen ? byFive : byFifteen;
        if (s > o.patent) o.spc = i.paed ? C.addMonths(s, 6) : s;
      }
    }
    o.last = [o.market, o.spc || o.patent].filter(Boolean).sort(function (a, b) { return b - a; })[0];
    return o;
  };
  C.us = function (i) {
    var a = C.d(i.approval); if (!a) return null;
    var ped = i.paed ? 6 : 0, rows = [];
    var yrs = { nce: 5, bio: 12, clin: 3 }[i.kind];
    rows.push({ k: { nce: 'New chemical entity exclusivity (5 years)', bio: 'Biologic reference exclusivity (12 years)', clin: 'New clinical investigation exclusivity (3 years)' }[i.kind], d: C.addMonths(a, yrs * 12 + ped) });
    if (i.orphan) rows.push({ k: 'Orphan drug exclusivity (7 years, for the orphan use)', d: C.addMonths(a, 84 + ped) });
    var pt = C.d(i.patent);
    if (pt) rows.push({ k: 'Latest relevant patent', d: i.kind === 'bio' ? pt : C.addMonths(pt, ped) });   // paediatric exclusivity does not attach to biologic patents
    return { rows: rows, filing: i.kind === 'clin' ? null : C.addMonths(a, 48), last: rows.slice().sort(function (x, y) { return y.d - x.d; })[0] };
  };
  C.loe = function (i) {
    var s = i.keep.map(function (k) { return i.sales * k / 100; });
    return { path: [i.sales].concat(s), lost: s.reduce(function (a, v) { return a + (i.sales - v); }, 0) };
  };
  C.gtn = function (i) {
    var rest = Math.max(0, 100 - i.medicaid - i.b340), w = (i.medicaid * i.medDisc + i.b340 * i.b340Disc + rest * i.rebate) / 100;
    var net = i.list * (1 - w / 100) * (1 - i.fees / 100) * (1 - i.copay / 100);
    return { net: net, gtn: 1 - net / i.list, avgRebate: w, rest: rest };
  };
  if (typeof module !== 'undefined' && module.exports) { module.exports = C; return; }

  // ---- page wiring ----
  var $ = function (s, e) { return (e || document).querySelector(s); }, $$ = function (s, e) { return [].slice.call((e || document).querySelectorAll(s)); };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function fd(d) { return d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }); }
  function n(f, k) { var v = parseFloat(f.elements[k] && f.elements[k].value); return isFinite(v) ? v : 0; }
  function m(v, dp) { var a = Math.abs(v); return (v < 0 ? '-' : '') + '$' + a.toLocaleString('en-US', { maximumFractionDigits: dp === undefined ? (a < 10 ? 2 : a < 100 ? 1 : 0) : dp }) + 'm'; }
  function pc(v) { return (v * 100).toLocaleString('en-US', { maximumFractionDigits: 1 }) + '%'; }
  function out(big, label, rows, note) {
    return '<p class="ans-l">' + label + '</p><p class="ans">' + big + '</p>' + (rows && rows.length ? '<dl>' + rows.map(function (r) { return '<div><dt>' + r[0] + '</dt><dd>' + r[1] + '</dd></div>'; }).join('') + '</dl>' : '') + (note ? '<p class="ans-n">' + note + '</p>' : '');
  }
  function bars(vals, labels) {
    var mx = Math.max.apply(null, vals.concat([1e-9]));
    return '<div class="minibars" role="img" aria-label="' + esc(vals.map(function (v, i) { return labels[i] + ' ' + m(v); }).join(', ')) + '">' + vals.map(function (v, i) { return '<span><i style="height:' + Math.max(1, v / mx * 105).toFixed(1) + 'px"></i><b>' + esc(labels[i]) + '</b></span>'; }).join('') + '</div>';
  }
  var R = {
    pdufa: function (f) {
      var r = C.pdufa({ received: f.elements.received.value, type: f.elements.type.value, review: f.elements.review.value, amend: f.elements.amend.checked });
      if (!r) return out('Enter a date', 'FDA goal date');
      var days = Math.round((r.goal - new Date()) / 864e5);
      return out(fd(r.goal), 'FDA goal date', [r.filing ? ['60-day filing date', fd(r.filing)] : ['Clock starts', 'on receipt'], ['From today', days >= 0 ? days + ' days' : Math.abs(days) + ' days ago']], 'This is a target for FDA action, not a promise of approval. A date announced by the company always wins over this estimate.');
    },
    rnpv: function (f) {
      var g = function (p) { var o = {}; C.STAGES.forEach(function (s) { o[s] = n(f, p + s); }); return o; };
      var i = { stage: f.elements.stage.value, pos: g('pos_'), years: g('yr_'), cost: g('cost_'), peak: n(f, 'peak'), ramp: n(f, 'ramp'), market: Math.min(40, n(f, 'market')), margin: n(f, 'margin'), rate: n(f, 'rate') };
      var st = C.STAGES.indexOf(i.stage);
      C.STAGES.forEach(function (s, k) { var tr = $('[data-st=' + s + ']', f); if (tr) tr.classList.toggle('past', k < st); });
      var r = C.rnpv(i);
      return out(m(r.rnpv, 0), 'Risk-adjusted value today (rNPV)', [['Chance of reaching the market', pc(r.pos)], ['Years to launch', r.launch.toFixed(1)], ['Value if success were certain', m(r.npv, 0)], ['Present value of profits before risk', m(r.pvRev, 0)]], r.rnpv < 0 ? 'Negative: on these inputs the expected profit does not cover the remaining development cost.' : '');
    },
    deal: function (f) {
      var ms = [1, 2, 3, 4].map(function (k) { return { amount: n(f, 'm' + k), prob: n(f, 'p' + k), year: n(f, 'y' + k) }; });
      var r = C.deal({ upfront: n(f, 'upfront'), milestones: ms, rate: n(f, 'rate'), sales: n(f, 'sales'), royalty: n(f, 'royalty'), royStart: n(f, 'roystart'), royYears: Math.min(40, n(f, 'royyears')), royProb: n(f, 'royprob') });
      return out(m(r.value, 0), 'Risk-adjusted value today, royalties included', [['Headline ("up to") value', m(r.headline, 0)], ['Paid at signing', m(n(f, 'upfront'), 0) + ' (' + pc(r.upfrontShare) + ' of the headline)'], ['Milestones, risk-adjusted', m(r.milestonesPV, 0)], ['Royalties, risk-adjusted', m(r.royaltyPV, 0)]], 'Without royalties, each headline dollar is worth about ' + Math.round(r.ratio * 100) + ' cents today on these inputs.');
    },
    runway: function (f) {
      var r = C.runway({ cash: n(f, 'cash'), burn: n(f, 'burn'), growth: n(f, 'growth'), raise: n(f, 'raise'), raiseQ: n(f, 'raiseq') });
      var mo = r.months, when = mo === null ? null : C.addMonths(new Date(), Math.floor(mo));
      return out(mo === null ? 'More than 6 years' : Math.floor(mo) + ' months', 'Cash lasts about', when ? [['Runs out around', when.toLocaleDateString('en-GB', { month: 'long', year: 'numeric', timeZone: 'UTC' })]] : [], mo !== null && mo < 12 ? 'Under 12 months. This is the range in which US companies must consider a going-concern warning.' : 'Count from the date of the balance sheet, not from the date of the press release.') + bars(r.path.slice(0, 13), r.path.slice(0, 13).map(function (_, k) { return k === 0 ? 'Now' : 'Q' + k; }));
    },
    offering: function (f) {
      var r = C.offering({ shares: n(f, 'shares'), last: n(f, 'last'), newShares: n(f, 'newshares'), price: n(f, 'price'), cover: n(f, 'cover') / 100, strike: n(f, 'strike'), fees: n(f, 'fees'), float: n(f, 'float') });
      return out(pc(1 - r.own), 'Ownership given up by existing holders', [['If all warrants are exercised', pc(1 - r.ownFull)], ['Gross / net proceeds', m(r.gross) + ' / ' + m(r.net)], ['Discount to last price', pc(r.discount)], ['Extra cash if warrants are exercised', m(r.warrantCash)], ['Baby-shelf limit (12 months)', r.cap === null ? 'does not apply' : m(r.cap)]], r.over ? 'This raise is larger than one third of the public float. A company under the baby-shelf rule could not sell it all on Form S-3.' : '');
    },
    eu: function (f) {
      var r = C.eu({ app: f.elements.app.value, ma: f.elements.ma.value, ext: n(f, 'ext'), patent: f.elements.patent.value, paed: f.elements.paed.checked });
      if (!r) return out('Enter a date', 'Generic or biosimilar entry');
      var rows = [['Generic application possible from', fd(r.data)], ['Market protection ends', fd(r.market)]];
      if (r.patent) rows.push(['Basic patent expires', fd(r.patent)]);
      if (r.spc) rows.push(['SPC expires', fd(r.spc)]); else if (r.patent) rows.push(['SPC', 'none on these dates']);
      return out(fd(r.last), 'Last of these protections ends', rows, r.regime === 'new' ? 'Uses the new rules (8 + 1 years, up to two extra years).' : 'Uses the current 8 + 2 + 1 rules, which stay in place for applications filed before 24 December 2028.');
    },
    us: function (f) {
      var r = C.us({ approval: f.elements.approval.value, kind: f.elements.kind.value, orphan: f.elements.orphan.checked, paed: f.elements.paed.checked, patent: f.elements.patent.value });
      if (!r) return out('Enter a date', 'Last protection ends');
      var rows = r.rows.map(function (x) { return [x.k, fd(x.d)]; });
      if (r.filing) rows.unshift([f.elements.kind.value === 'bio' ? 'Biosimilar application possible from' : 'Generic application with a patent challenge possible from', fd(r.filing)]);
      return out(fd(r.last.d), 'Last of these protections ends', rows, 'Settlements, patent challenges and launches at risk often move real entry to another date.');
    },
    loe: function (f) {
      var r = C.loe({ sales: n(f, 'sales'), keep: [1, 2, 3, 4, 5].map(function (k) { return n(f, 'k' + k); }) });
      return out(m(r.lost, 0), 'Sales lost over five years', [['Sales in year 5', m(r.path[5], 0)], ['Drop in the first year', m(r.path[0] - r.path[1], 0)]], 'Compared with sales staying at the last protected level.') + bars(r.path, ['Last', 'Y1', 'Y2', 'Y3', 'Y4', 'Y5']);
    },
    gtn: function (f) {
      var r = C.gtn({ list: n(f, 'list'), rebate: n(f, 'rebate'), medicaid: n(f, 'medicaid'), medDisc: n(f, 'meddisc'), b340: n(f, 'b340'), b340Disc: n(f, 'b340disc'), fees: n(f, 'fees'), copay: n(f, 'copay') });
      return out('$' + r.net.toLocaleString('en-US', { maximumFractionDigits: 0 }), 'Average net price', [['Gross-to-net discount', pc(r.gtn)], ['Average rebate across channels', r.avgRebate.toFixed(1) + '%'], ['Volume outside Medicaid and 340B', r.rest + '%']], n(f, 'medicaid') + n(f, 'b340') > 100 ? 'The Medicaid and 340B shares add up to more than 100%.' : '');
    }
  };
  $$('form[data-calc]').forEach(function (f) {
    var o = $('.result', f.parentNode), run = function () { o.innerHTML = R[f.dataset.calc](f); };
    f.addEventListener('input', run); f.addEventListener('change', run); f.addEventListener('submit', function (e) { e.preventDefault(); run(); });
    var k = f.elements.type_loe; if (k) k.addEventListener('change', function () { var v = { small: [60, 28, 17, 12, 10], bio: [85, 62, 48, 40, 34] }[k.value]; v.forEach(function (x, i) { f.elements['k' + (i + 1)].value = x; }); run(); });
    run();
  });

  // ---- drug sales explorer ----
  var X = $('#drugs-data');
  if (X) {
    var D = JSON.parse(X.textContent), YR = D.years, rows = D.drugs;
    var bn = function (v) { return '$' + v.toFixed(v < 10 ? 2 : 1) + 'bn'; };
    var val = function (d, y, sc) { return y === 2025 ? d.s : d.p[sc][YR.indexOf(y)]; };
    var race = $('#race');
    if (race) {
      var sl = $('#race-y'), lab = $('#race-l'), N = 10, TOP = Math.max.apply(null, rows.map(function (d) { return Math.max(d.s, Math.max.apply(null, d.p.base)); }));
      var draw = function () {
        var y = +sl.value, top = rows.slice().sort(function (a, b) { return val(b, y, 'base') - val(a, y, 'base'); }).slice(0, N), mx = TOP;
        lab.textContent = y === 2025 ? '2025, reported sales' : y + ', our base scenario';
        race.innerHTML = top.map(function (d) { var v = val(d, y, 'base'); return [d, v]; }).map(function (x) { return '<li><span class="rn">' + esc(x[0].b) + '<small>' + esc(x[0].c) + '</small></span><span class="rb"><i style="width:' + (x[1] / mx * 100).toFixed(1) + '%"></i></span><span class="rv">' + bn(x[1]) + '</span></li>'; }).join('');
      };
      sl.addEventListener('input', draw); draw();
    }
    var tb = $('#dx-body');
    if (tb) {
      var q = $('#dx-q'), ar = $('#dx-a'), co = $('#dx-c'), yr = $('#dx-y'), sc = $('#dx-s'), so = $('#dx-o'), sum = $('#dx-sum');
      var paint = function () {
        var t = q.value.trim().toLowerCase(), y = +yr.value, s = sc.value;
        sc.disabled = y === 2025;
        var L = rows.filter(function (d) { return (!t || (d.b + ' ' + d.i + ' ' + d.c).toLowerCase().indexOf(t) >= 0) && (!ar.value || d.a === ar.value) && (!co.value || d.c.split(' / ').indexOf(co.value) >= 0); });
        L.sort({ sales: function (a, b) { return val(b, y, s) - val(a, y, s); }, gain: function (a, b) { return (val(b, y, s) - b.s) - (val(a, y, s) - a.s); }, loss: function (a, b) { return (val(a, y, s) - a.s) - (val(b, y, s) - b.s); }, loe: function (a, b) { return (a.l || 9999) - (b.l || 9999) || b.s - a.s; } }[so.value]);
        var tot = L.reduce(function (a, d) { return a + val(d, y, s); }, 0), t25 = L.reduce(function (a, d) { return a + d.s; }, 0), all = rows.reduce(function (a, d) { return a + d.s; }, 0);
        sum.innerHTML = L.length ? '<b>' + L.length + '</b> ' + (L.length === 1 ? 'medicine' : 'medicines') + ', <b>' + bn(tot) + '</b> in ' + y + (y === 2025 ? ', ' + (t25 / all * 100).toFixed(0) + '% of the top 100' : ' (' + (tot >= t25 ? '+' : '') + ((tot / t25 - 1) * 100).toFixed(0) + '% on 2025)') : 'Nothing matches. Clear a filter or search for a brand, an ingredient or a company.';
        var mx = Math.max.apply(null, rows.map(function (d) { return val(d, y, s); }));
        tb.innerHTML = L.map(function (d) { var v = val(d, y, s), g = v - d.s; return '<tr><td class="n">' + d.r + '</td><td><a href="' + esc(d.m) + '"><b>' + esc(d.b) + '</b></a><small>' + esc(d.i) + '</small></td><td>' + esc(d.c) + '</td><td>' + esc(d.a) + '</td><td class="n bar"><i style="width:calc((100% - 52px) * ' + (v / mx).toFixed(4) + ')"></i><span>' + v.toFixed(2) + '</span></td><td class="n">' + (y === 2025 ? (d.q ? ((d.s / d.q - 1) * 100 >= 0 ? '+' : '') + ((d.s / d.q - 1) * 100).toFixed(0) + '%' : 'n/a') : (g >= 0 ? '+' : '') + g.toFixed(2)) + '</td><td class="n">' + (d.l || '') + '</td><td>' + (d.u ? '<a href="' + esc(d.u) + '" target="_blank" rel="noopener">Source</a>' : '') + '</td></tr>'; }).join('');
        $('#dx-ch').textContent = y === 2025 ? 'On 2024' : 'Change, $bn'; $('#dx-sh').textContent = y + ', $bn';
      };
      [q, ar, co, yr, sc, so].forEach(function (e) { e.addEventListener('input', paint); e.addEventListener('change', paint); });
      var U = new URLSearchParams(location.search); if (U.get('q')) q.value = U.get('q'); if (U.get('company')) co.value = U.get('company'); if (co.selectedIndex < 0) co.value = '';
      paint();
    }
  }
})(this);
