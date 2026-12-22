
// The board: the set measured on the rebuilt environment. Figure 1 (the rows by pass@1, with pass^3 and pass@3; behind its
// tabs, pass@1 against what an episode costs and against the time it takes), Table 5 (the eighteen tasks), Figure 17 (how
// episodes end) and Table 7 (every task, row by row). All of it reads data/leaderboard.json, which
// tools/export_leaderboard.py writes. Three trials a task:
//   pass@1  the share of trials passed;
//   pass^3  the share of tasks passed in all three trials;
//   pass@3  the share of tasks passed in at least one.
(function () {
  var src = document.getElementById('board-data');
  if (!src) return;
  var B = JSON.parse(src.textContent), ROWS = B.rows, ALL = [];
  B.kinds.forEach(function (k) { ALL = ALL.concat(k.tasks); });
  var COMMON = ALL.filter(function (id) { return ROWS.every(function (r) { return r.cells[id]; }); });
  var WORD = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen',
    'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty'];
  function word(n) { return WORD[n] || String(n); }
  var SETS = { all: ALL, common: COMMON }, set = 'all', tab = 'pass';
  var TABS = [['pass', 'pass@1'], ['cost', 'Cost frontier'], ['time', 'Time frontier']];
  var ENDS = [['pass', 'passed', '#174bd2', '#fff'], ['process', 'everyone well served, the process reading fails', '#a7c0ff', '#171819'],
    ['short', 'everyone holds a ticket, someone is short', '#575b62', '#fff'], ['left', 'somebody is left without a ticket', '#93969c', '#171819'],
    ['none', 'nobody bought a ticket', '#dcdde0', '#171819']];
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function byId(id) { return document.getElementById(id); }
  function short(id) { return id.replace(/^tk-/, ''); }
  function name(r) { return r.short + ' · ' + r.effort; }
  function count(c) { return c.trials ? { k: c.trials.filter(function (t) { return t.pass; }).length, n: c.trials.length } : { k: c.k, n: c.of }; }
  function recorded(r, ids) { var out = []; ids.forEach(function (id) { var c = r.cells[id]; if (c && c.trials) out = out.concat(c.trials); }); return out; }
  function mean(xs, f) { return xs.length ? xs.reduce(function (s, x) { return s + f(x); }, 0) / xs.length : null; }
  function wilson(k, n) {
    if (!n) return [0, 0];
    var z = 1.96, p = k / n, d = 1 + z * z / n, c = (p + z * z / (2 * n)) / d, h = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d;
    return [Math.max(0, c - h), Math.min(1, c + h)];
  }
  function stats(r, ids) {
    var has = ids.filter(function (id) { return r.cells[id]; }), K = 0, N = 0, all3 = 0, any = 0;
    has.forEach(function (id) { var c = count(r.cells[id]); K += c.k; N += c.n; if (c.k === c.n) all3++; if (c.k) any++; });
    var tr = recorded(r, has);
    return { has: has, K: K, N: N, rate: N ? K / N : null, ci: wilson(K, N), all3: all3, any: any, episodes: tr.length,
      usd: mean(tr, function (t) { return t.usd; }), sec: mean(tr, function (t) { return t.sec; }) };
  }
  function rowsOf(ids) {                                                           // by pass@1; a row that did not play every task comes last
    var rows = ROWS.map(function (r) { return { r: r, s: stats(r, ids) }; }).filter(function (x) { return x.s.N; });
    rows.forEach(function (x) { x.full = x.s.has.length === ids.length; });
    return rows.sort(function (a, b) { return a.full !== b.full ? (a.full ? -1 : 1) : (b.s.rate - a.s.rate) || (b.s.all3 - a.s.all3); });
  }
  function pct(x) { return Math.round(100 * x) + '%'; }
  function money(x) { return '$' + x.toFixed(2); }
  function mins(sec) { return (sec / 60).toFixed(1); }

  // One small box that says what the mark under the pointer, or the one in focus, stands for
  var fig = byId('bd-fig'), tip = byId('bd-tip');
  function say(html, x, y) {
    if (!tip) return;
    tip.innerHTML = html; tip.hidden = false;
    tip.style.left = Math.max(0, Math.min(x + 14, fig.clientWidth - tip.offsetWidth - 4)) + 'px';
    tip.style.top = (y + 16) + 'px';
  }
  function hush() { if (tip) tip.hidden = true; }
  function hook(el, html) {
    el.addEventListener('mousemove', function (e) { var b = fig.getBoundingClientRect(); say(html, e.clientX - b.left, e.clientY - b.top); });
    el.addEventListener('mouseleave', hush);
    el.addEventListener('focus', function () { var b = fig.getBoundingClientRect(), r = el.getBoundingClientRect(); say(html, r.left - b.left + 24, r.bottom - b.top - 12); });
    el.addEventListener('blur', hush);
  }
  function card(x) {
    var s = x.s, n = s.has.length;
    return '<b>' + esc(name(x.r)) + '</b><span>pass@1<em>' + pct(s.rate) + ' · ' + s.K + '/' + s.N + '</em></span>' +
      '<span>95% interval<em>' + Math.round(100 * s.ci[0]) + ' to ' + Math.round(100 * s.ci[1]) + '%</em></span>' +
      '<span>pass^3<em>' + pct(s.all3 / n) + ' · ' + s.all3 + '/' + n + '</em></span><span>pass@3<em>' + pct(s.any / n) + ' · ' + s.any + '/' + n + '</em></span>' +
      (s.usd == null ? '' : '<span>cost / episode<em>' + money(s.usd) + '</em></span><span>time / episode<em>' + mins(s.sec) + ' min</em></span>' +
        (s.episodes < s.N ? '<span class="sub">cost and time: ' + s.episodes + ' of ' + s.N + ' episodes</span>' : ''));
  }

  // Figure 1, first tab: one bar a row
  function drawBars() {
    var board = byId('board'), ids = SETS[set], rows = rowsOf(ids);
    var h = '<div class="bd-row h" role="row"><div role="columnheader">Model</div><div role="columnheader">Effort</div>' +
      '<div role="columnheader" class="bd-legend"><span><i class="k-all"></i>pass^3</span><span><i class="k-any"></i>pass@3</span>' +
      '<span><i class="k-one"></i>pass@1 (95% interval)</span></div></div>';
    rows.forEach(function (x, i) {
      var r = x.r, s = x.s, n = s.has.length, one = 100 * s.rate, lo = 100 * s.ci[0], hi = 100 * s.ci[1], all = 100 * s.all3 / n, any = 100 * s.any / n;
      h += '<div class="bd-row" role="row" tabindex="0" data-i="' + i + '" aria-label="' + esc(name(r) + ': pass@1 ' + pct(s.rate) + ', pass^3 ' + pct(s.all3 / n) + ', pass@3 ' + pct(s.any / n)) + '">' +
        '<div class="bd-model" role="cell"><i class="bd-sw" style="background:' + r.color + '"></i><span>' + esc(r.model) +
        (x.full ? '' : '<small>' + n + ' of ' + ids.length + ' tasks</small>') + '</span></div><div class="bd-eff" role="cell">' + esc(r.effort) + '</div>' +
        '<div class="bd-bar" role="cell"><div class="bd-track"><i class="bd-any" style="width:' + any.toFixed(1) + '%;background:' + r.color + '"></i>' +
        '<i class="bd-all" style="width:' + all.toFixed(1) + '%;background:' + r.color + '"></i>' +
        '<i class="bd-ci" style="left:' + lo.toFixed(1) + '%;width:' + (hi - lo).toFixed(1) + '%"></i><i class="bd-dot" style="left:' + one.toFixed(1) + '%"></i>' +
        '<span class="bd-val" style="left:' + Math.max(any, hi).toFixed(1) + '%">' + Math.round(one) + '%</span></div></div></div>';
    });
    h += '<div class="bd-row ax" aria-hidden="true"><div></div><div></div><div class="bd-bar"><div class="bd-axis"><i style="left:0">0%</i><i style="left:25%">25%</i>' +
      '<i style="left:50%">50%</i><i style="left:75%">75%</i><i style="left:100%">100%</i></div></div></div>';
    board.innerHTML = h;
    Array.prototype.forEach.call(board.querySelectorAll('.bd-row[data-i]'), function (el) { hook(el, card(rows[+el.getAttribute('data-i')])); });
  }

  // Figure 1, the other tabs: pass@1 against what an episode costs, or takes, on a log scale, with the frontier
  function ticks125(lo, hi) {
    var all = [], d = Math.pow(10, Math.floor(Math.log10(lo)) - 1);
    for (; d <= hi * 10; d *= 10) [1, 2, 5].forEach(function (m) { all.push(+(m * d).toPrecision(1)); });
    var a = all.filter(function (v) { return v <= lo; }).pop(), b = all.filter(function (v) { return v >= hi; })[0];
    return all.filter(function (v) { return v >= a && v <= b; });
  }
  function drawFront() {
    var box = byId('bd-front'), ids = SETS[set], cost = tab === 'cost', what = cost ? 'cost' : 'time', rows = rowsOf(ids);
    var pts = rows.filter(function (x) { return x.s.usd != null; }).map(function (x) { return { x: x, v: cost ? x.s.usd : x.s.sec / 60, p: x.s.rate }; });
    var notes = rows.map(function (x) {
      var who = x.r.short + ' (' + x.r.effort + ')';
      return x.s.usd == null ? who + ': no ' + what + ' recorded.' : x.s.episodes < x.s.N ? who + ': ' + what + ' from ' + x.s.episodes + ' of its ' + x.s.N + ' episodes.' : '';
    }).filter(Boolean).join(' ');
    if (!pts.length) { box.innerHTML = '<p class="fr-note">No episode of these tasks recorded its ' + what + '.</p>'; return; }
    var W = Math.max(300, box.clientWidth || 760), H = W < 520 ? 300 : 370, L = 44, R = 26, T = 30, Bm = 56;
    var vs = pts.map(function (p) { return p.v; }), ticks = ticks125(Math.min.apply(null, vs) / 1.6, Math.max.apply(null, vs) * 1.6);
    var a = Math.log10(ticks[0]), b = Math.log10(ticks[ticks.length - 1]);
    function X(v) { return L + (Math.log10(v) - a) / (b - a) * (W - L - R); }
    function Y(p) { return T + (1 - p) * (H - T - Bm); }
    var g = '<text class="fr-yt" x="' + L + '" y="14">pass@1</text>', best = -1;
    [0, .25, .5, .75, 1].forEach(function (p) {
      g += '<line class="fr-grid" x1="' + L + '" y1="' + Y(p) + '" x2="' + (W - R) + '" y2="' + Y(p) + '"/><text class="fr-tick y" x="' + (L - 9) + '" y="' + (Y(p) + 4) + '">' + Math.round(100 * p) + '</text>';
    });
    g += '<line class="fr-axis" x1="' + L + '" y1="' + Y(0) + '" x2="' + (W - R) + '" y2="' + Y(0) + '"/>';
    ticks.forEach(function (v) {
      g += '<line class="fr-axis" x1="' + X(v) + '" y1="' + Y(0) + '" x2="' + X(v) + '" y2="' + (Y(0) + 5) + '"/><text class="fr-tick" x="' + X(v) + '" y="' + (Y(0) + 21) + '">' +
        (cost ? '$' + (v < 1 ? v.toFixed(2) : v) : v) + '</text>';
    });
    g += '<text class="fr-xt" x="' + (L + W - R) / 2 + '" y="' + (H - 8) + '">' + (cost ? 'Cost per episode (USD, log scale)' : 'Minutes per episode (log scale)') + '</text>';
    pts.sort(function (p, q) { return p.v - q.v; });
    pts.forEach(function (p) { p.front = p.p > best + 1e-9; if (p.front) best = p.p; });      // cheaper than every row that passes as much
    var line = pts.filter(function (p) { return p.front; }).map(function (p) { return X(p.v).toFixed(1) + ',' + Y(p.p).toFixed(1); });
    if (line.length > 1) g += '<polyline class="fr-line" points="' + line.join(' ') + '"/>';
    var last = pts.filter(function (p) { return p.front; }).pop();
    pts.forEach(function (p, i) {
      // a name sits right of its point; on the frontier, where the line leaves to the right, it sits left of it, or under it when there is no room
      var x = X(p.v), y = Y(p.p), r = p.x.r, room = 26 + 7.6 * (r.short.length + r.effort.length + 3), on = p.front && p !== last && line.length > 1;
      var left = on ? x - room > L : x + room > W - R, under = on && !left;
      g += '<g class="fr-pt' + (p.front ? '' : ' off') + '" tabindex="0" data-i="' + i + '" role="img" aria-label="' + esc(name(r) + ': pass@1 ' + pct(p.p) + ', ' +
        (cost ? money(p.v) : p.v.toFixed(1) + ' minutes') + ' an episode') + '"><circle class="hit" cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="20"/>' +
        '<circle class="ring" cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="11" style="stroke:' + r.color + '"/><circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="5" style="fill:' + r.color + '"/>' +
        '<text class="fr-name" x="' + (under ? x - 11 : x + (left ? -18 : 18)).toFixed(1) + '" y="' + (y + (under ? 31 : 5)).toFixed(1) + '"' + (left && !under ? ' text-anchor="end"' : '') + '>' + esc(r.short) +
        '<tspan> (' + esc(r.effort) + ')</tspan></text></g>';
    });
    box.innerHTML = '<svg class="fr-svg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="pass@1 against the ' + what + ' of an episode, by row">' + g + '</svg>' +
      (notes ? '<p class="fr-note">' + esc(notes) + '</p>' : '');
    Array.prototype.forEach.call(box.querySelectorAll('.fr-pt'), function (el) { hook(el, card(pts[+el.getAttribute('data-i')].x)); });
  }

  var tabs = byId('bd-tabs'), pick = byId('bd-set');
  if (tabs) {
    tabs.innerHTML = TABS.map(function (t) { return '<button type="button" role="tab" data-v="' + t[0] + '">' + t[1] + '</button>'; }).join('');
    tabs.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { tab = b.getAttribute('data-v'); draw(); } });
  }
  if (pick) {
    pick.innerHTML = '<button type="button" role="radio" data-v="all">All ' + word(ALL.length) + ' tasks</button>' +
      '<button type="button" role="radio" data-v="common">The ' + word(COMMON.length) + ' every row played</button>';
    pick.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { set = b.getAttribute('data-v'); draw(); } });
  }
  function draw() {
    if (!byId('board')) return;
    hush();
    if (tabs) Array.prototype.forEach.call(tabs.querySelectorAll('button'), function (b) { b.setAttribute('aria-selected', String(b.getAttribute('data-v') === tab)); });
    if (pick) Array.prototype.forEach.call(pick.querySelectorAll('button'), function (b) { b.setAttribute('aria-checked', String(b.getAttribute('data-v') === set)); });
    byId('board').hidden = tab !== 'pass'; byId('bd-front').hidden = tab === 'pass';
    if (tab === 'pass') drawBars(); else drawFront();
    var up = byId('bd-updated');
    if (up) up.textContent = 'Data as of ' + B.updated + '.';
  }
  var wait = null;
  window.addEventListener('resize', function () { clearTimeout(wait); wait = setTimeout(function () { if (tab !== 'pass') draw(); }, 150); });

  // A link to something inside a folded part opens the part
  function unfold() {
    var at = location.hash.length > 1 && byId(location.hash.slice(1));
    for (; at; at = at.parentElement) if (at.tagName === 'DETAILS') at.open = true;
  }
  window.addEventListener('hashchange', unfold);
  unfold();
  draw();

  // Table 5: the eighteen tasks, a line each
  var tt = byId('b-tasks');
  if (tt) {
    var th = '<thead><tr><th>Task</th><th>Route</th><th class="num">Party</th><th class="num">Watch</th><th>What is hard</th></tr></thead><tbody>';
    B.kinds.forEach(function (k) {
      th += '<tr class="cat-row"><td colspan="5"><b>' + esc(k.name) + ' · ' + k.tasks.length + '</b><span>' + esc(k.def) + '</span></td></tr>';
      k.tasks.forEach(function (id) {
        var t = B.tasks[id];
        th += '<tr id="t-' + short(id) + '"><td class="tid">' + id + '</td><td>' + esc(t.route) + '</td><td class="num">' + t.party + '</td><td class="num">' + t.watch + ' min</td><td>' + esc(t.what) + '</td></tr>';
      });
    });
    tt.innerHTML = th + '</tbody>';
  }

  // Figure 17: how the episodes that have a record ended
  (function () {
    var box = byId('end-rows');
    if (!box) return;
    box.innerHTML = ROWS.map(function (r) {
      var tr = recorded(r, ALL), tasks = ALL.filter(function (id) { return r.cells[id] && r.cells[id].trials; }).length;
      if (!tr.length) return '';
      return '<div class="end-row"><div class="end-who"><b>' + esc(name(r)) + '</b><small>' + tr.length + ' episodes, ' + word(tasks) + ' tasks</small></div><div class="end-bar" role="img" aria-label="' +
        esc(ENDS.map(function (e) { return tr.filter(function (t) { return t.end === e[0]; }).length + ' ' + e[1]; }).join('; ')) + '">' +
        ENDS.map(function (e) {
          var n = tr.filter(function (t) { return t.end === e[0]; }).length, w = 100 * n / tr.length;
          return n ? '<i style="flex:' + n + ' 0 0;background:' + e[2] + ';color:' + e[3] + '" title="' + n + ' of ' + tr.length + ': ' + esc(e[1]) + '">' + (w >= 5 ? n : '') + '</i>' : '';
        }).join('') + '</div></div>';
    }).join('');
    var key = byId('end-key');
    if (key) key.innerHTML = ENDS.map(function (e) { return '<span><i class="bd-sw" style="background:' + e[2] + '"></i>' + esc(e[1]) + '</span>'; }).join('');
  })();

  // Table 7: every task in one line, a square a trial; the task's name leads to its line in Table 5
  (function () {
    var bt = byId('bt');
    if (!bt) return;
    function pips(c) {
      if (!c) return '<span class="na">–</span>';
      if (c.trials) return '<span class="pips">' + c.trials.map(function (t) {
        return '<i class="pip' + (t.ok ? ' ok' : '') + (t.pass ? ' inf' : '') + '" title="trial ' + t.t + ': ' + t.served + ' of ' + t.n + ' well served; ' +
          esc(ENDS.filter(function (e) { return e[0] === t.end; })[0][1]) + '"></i>';
      }).join('') + '</span>';
      var s = '';
      for (var i = 0; i < c.of; i++) s += '<i class="pip' + (i < c.k ? ' ok inf' : '') + '" title="' + c.k + ' of ' + c.of + ' trials passed"></i>';
      return '<span class="pips">' + s + '</span>';
    }
    function sum(r, ids) { var s = stats(r, ids); return s.N ? s.K + '/' + s.N : '–'; }
    var h = '<thead><tr><th>Task</th>' + ROWS.map(function (r) { return '<th>' + esc(r.short) + '<small>' + esc(r.effort) + '</small></th>'; }).join('') + '</tr></thead><tbody>';
    B.kinds.forEach(function (k) {
      h += '<tr class="cat-row"><td>' + esc(k.name) + '</td>' + ROWS.map(function (r) { return '<td>' + sum(r, k.tasks) + '</td>'; }).join('') + '</tr>';
      k.tasks.forEach(function (id) {
        h += '<tr><td class="tid"><a href="#t-' + short(id) + '" title="' + esc(B.tasks[id].what) + '">' + id + '</a></td>' + ROWS.map(function (r) { return '<td>' + pips(r.cells[id]) + '</td>'; }).join('') + '</tr>';
      });
    });
    h += '<tr class="all"><td>All ' + word(ALL.length) + '</td>' + ROWS.map(function (r) { return '<td>' + sum(r, ALL) + '</td>'; }).join('') + '</tr></tbody>';
    bt.innerHTML = h;
  })();
})();
