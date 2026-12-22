
// The board: the set measured on the rebuilt environment. Figure 1 (the rows ranked, with what an episode costs and takes),
// Table 5 (the eighteen tasks), Figure 17 (a task passed in k of k trials), Figure 18 (the two efforts on the tasks both
// played), Figure 19 (how episodes end) and Table 7 (every task, row by row). All of it reads data/leaderboard.json, which
// tools/export_leaderboard.py writes. A cell of a row is either the trials played here (with their time and cost) or a
// count reported by another operator (passes of three, nothing else).
(function () {
  var src = document.getElementById('board-data');
  if (!src) return;
  var B = JSON.parse(src.textContent), ROWS = B.rows, ALL = [];
  B.kinds.forEach(function (k) { ALL = ALL.concat(k.tasks); });
  var COMMON = ALL.filter(function (id) { return ROWS.every(function (r) { return r.cells[id]; }); });
  var WORD = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen',
    'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty'];
  function word(n) { return WORD[n] || String(n); }
  var SETS = { all: ALL, common: COMMON }, set = 'all';
  var ENDS = [['pass', 'passed', '#174bd2', '#fff'], ['process', 'everyone well served, the process reading fails', '#a7c0ff', '#171819'],
    ['short', 'everyone holds a ticket, someone is short', '#575b62', '#fff'], ['left', 'somebody is left without a ticket', '#93969c', '#171819'],
    ['none', 'nobody bought a ticket', '#dcdde0', '#171819']];
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function byId(id) { return document.getElementById(id); }
  function short(id) { return id.replace(/^tk-/, ''); }
  function name(r) { return r.short + ' · ' + r.effort; }
  function count(c) { return c.trials ? { k: c.trials.filter(function (t) { return t.pass; }).length, n: c.trials.length } : { k: c.k, n: c.of }; }
  function played(r, ids) { var out = []; ids.forEach(function (id) { var c = r.cells[id]; if (c && c.trials) out = out.concat(c.trials); }); return out; }
  function mean(xs, f) { return xs.length ? xs.reduce(function (s, x) { return s + f(x); }, 0) / xs.length : null; }
  function wilson(k, n) {
    if (!n) return [0, 0];
    var z = 1.96, p = k / n, d = 1 + z * z / n, c = (p + z * z / (2 * n)) / d, h = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d;
    return [Math.max(0, c - h), Math.min(1, c + h)];
  }
  function stats(r, ids) {
    var has = ids.filter(function (id) { return r.cells[id]; }), K = 0, N = 0, all3 = 0, any = 0, p = [0, 0, 0];
    has.forEach(function (id) {
      var c = count(r.cells[id]);
      K += c.k; N += c.n; if (c.k === c.n) all3++; if (c.k) any++;
      p[0] += c.k / 3; p[1] += c.k * (c.k - 1) / 6; p[2] += c.k === 3 ? 1 : 0;      // k of k trials drawn from the three
    });
    var tr = played(r, has);
    return { has: has, of: ids.length, K: K, N: N, rate: N ? K / N : null, ci: wilson(K, N), all3: all3, any: any,
      pk: p.map(function (x) { return has.length ? x / has.length : null; }), episodes: tr.length,
      usd: mean(tr, function (t) { return t.usd; }), sec: mean(tr, function (t) { return t.sec; }) };
  }
  function pct(x) { return Math.round(100 * x) + '%'; }
  function money(x) { return '$' + x.toFixed(2); }
  function mins(sec) { return (sec / 60).toFixed(1); }

  // Which tasks are counted: all of them, or those every row has
  var pick = byId('bd-set');
  if (pick) {
    pick.innerHTML = '<button type="button" role="radio" data-v="all">All ' + word(ALL.length) + ' tasks</button>' +
      '<button type="button" role="radio" data-v="common">The ' + word(COMMON.length) + ' every row played</button>';
    pick.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { set = b.getAttribute('data-v'); draw(); } });
  }

  // Figure 1: the rows, ranked
  function drawBoard() {
    var board = byId('board');
    if (!board) return;
    var ids = SETS[set], rows = ROWS.map(function (r) { return { r: r, s: stats(r, ids) }; }).filter(function (x) { return x.s.N; });
    rows.forEach(function (x) { x.full = x.s.has.length === ids.length; });
    rows.sort(function (a, b) { return a.full !== b.full ? (a.full ? -1 : 1) : (b.s.rate - a.s.rate) || (b.s.all3 - a.s.all3); });
    var h = '<div class="bd-row h" role="row"><div role="columnheader">#</div><div role="columnheader">Model</div>' +
      '<div role="columnheader" class="bd-bar"><span>Trials passed</span><div class="bd-scale" aria-hidden="true"><i style="left:0">0</i><i style="left:25%">25</i>' +
      '<i style="left:50%">50</i><i style="left:75%">75</i><i style="left:100%">100%</i></div></div>' +
      '<div role="columnheader" class="bd-num">All three trials</div><div role="columnheader" class="bd-num">Cost / episode</div>' +
      '<div role="columnheader" class="bd-num">Time / episode</div></div>';
    rows.forEach(function (x) {
      var r = x.r, s = x.s, v = 100 * s.rate, lo = 100 * s.ci[0], hi = 100 * s.ci[1];
      var rank = x.full ? 1 + rows.filter(function (y) { return y.full && y.s.rate > s.rate + 1e-9; }).length : '–';
      var some = s.episodes && s.episodes < s.N ? '<small>from ' + s.episodes + ' of ' + s.N + ' episodes</small>' : '';
      h += '<div class="bd-row' + (x.full ? '' : ' part') + '" role="row"><div class="bd-rank" role="cell">' + rank + '</div>' +
        '<div class="bd-model" role="cell"><i class="bd-sw" style="background:' + r.color + '"></i><div><b>' + esc(r.model) + '</b><span>' + esc(r.effort) + ' effort</span>' +
        (x.full ? '' : '<small>' + s.has.length + ' of ' + ids.length + ' tasks played</small>') + '</div></div>' +
        '<div class="bd-bar" role="cell" title="' + s.K + ' of ' + s.N + ' trials passed; 95% interval ' + Math.round(lo) + ' to ' + Math.round(hi) + '%">' +
        '<div class="bd-track"><i class="bd-fill" style="width:' + v.toFixed(1) + '%;background:' + r.color + '"></i>' +
        '<i class="bd-ci" style="left:' + lo.toFixed(1) + '%;width:' + (hi - lo).toFixed(1) + '%"></i>' +
        '<span class="bd-val" style="left:' + hi.toFixed(1) + '%"><b>' + Math.round(v) + '%</b> ' + s.K + '/' + s.N + '</span></div></div>' +
        '<div class="bd-num" role="cell" data-h="All three trials"><span><b>' + s.all3 + '</b> / ' + s.has.length + ' tasks</span><small>' + s.any + ' at least once</small></div>' +
        '<div class="bd-num" role="cell" data-h="Cost / episode">' + (s.usd == null ? '<span class="na">–</span><small>not recorded</small>' : '<span><b>' + money(s.usd) + '</b></span>' + some) + '</div>' +
        '<div class="bd-num" role="cell" data-h="Time / episode">' + (s.sec == null ? '<span class="na">–</span><small>not recorded</small>' : '<span><b>' + mins(s.sec) + '</b> min</span>' + some) + '</div></div>';
    });
    board.innerHTML = h;
    var up = byId('bd-updated');
    if (up) up.textContent = 'Data as of ' + B.updated + '.';
  }

  // Figure 17: the chance that k trials of a task, drawn from its three, all pass
  function drawPk() {
    var box = byId('pk-plot');
    if (!box) return;
    var tight = box.clientWidth > 0 && box.clientWidth < 430;
    var ids = SETS[set], W = tight ? 340 : 470, H = 280, L = 44, R = tight ? 52 : 168, T = 16, Bt = 46, x0 = L + 22, x1 = W - R - 8;
    function X(k) { return x0 + (k - 1) * (x1 - x0) / 2; }
    function Y(p) { return T + (1 - p) * (H - T - Bt); }
    var rows = ROWS.map(function (r) { return { r: r, s: stats(r, ids) }; }).filter(function (x) { return x.s.N; });
    var g = '';
    [0, .25, .5, .75, 1].forEach(function (p) {
      g += '<line class="pk-grid" x1="' + L + '" y1="' + Y(p) + '" x2="' + (x1 + 12) + '" y2="' + Y(p) + '"/><text class="pk-tick" x="' + (L - 8) + '" y="' + (Y(p) + 4) + '">' + pct(p) + '</text>';
    });
    [1, 2, 3].forEach(function (k) {
      g += '<line class="pk-cross" data-k="' + k + '" x1="' + X(k) + '" y1="' + T + '" x2="' + X(k) + '" y2="' + Y(0) + '"/>' +
        '<text class="pk-x" x="' + X(k) + '" y="' + (Y(0) + 20) + '">k = ' + k + '</text>';
    });
    g += '<text class="pk-xt" x="' + (x0 + x1) / 2 + '" y="' + (H - 6) + '">trials of a task that all have to pass</text>';
    var ends = rows.map(function (x) { return { x: x, y: Y(x.s.pk[2]), at: Y(x.s.pk[2]) }; }).sort(function (a, b) { return a.y - b.y; });
    var gap = tight ? 16 : 30;                                                  // two lines of text a label, one on a narrow screen
    for (var i = 1; i < ends.length; i++) if (ends[i].at - ends[i - 1].at < gap) ends[i].at = ends[i - 1].at + gap;
    for (i = ends.length - 1; i >= 0; i--) {
      var floor = Y(0) + 4 - (ends.length - 1 - i) * gap;
      if (ends[i].at > floor) ends[i].at = floor;
    }
    rows.forEach(function (x) {
      var pts = [1, 2, 3].map(function (k) { return X(k).toFixed(1) + ',' + Y(x.s.pk[k - 1]).toFixed(1); }).join(' ');
      g += '<polyline class="pk-line' + (x.s.has.length < ids.length ? ' part' : '') + '" points="' + pts + '" style="stroke:' + x.r.color + '"/>';
    });
    rows.forEach(function (x) {
      [1, 2, 3].forEach(function (k) { g += '<circle class="pk-dot" cx="' + X(k).toFixed(1) + '" cy="' + Y(x.s.pk[k - 1]).toFixed(1) + '" r="4.5" style="fill:' + x.r.color + '"/>'; });
    });
    ends.forEach(function (e) {
      var s = e.x.s, lx = x1 + (tight ? 18 : 22);
      if (Math.abs(e.at - e.y) > 3) g += '<line class="pk-lead" x1="' + (X(3) + 7) + '" y1="' + e.y.toFixed(1) + '" x2="' + (lx - 4) + '" y2="' + (e.at - 2).toFixed(1) + '"/>';
      g += '<text class="pk-name" x="' + lx + '" y="' + (e.at + (tight ? 4 : 1)).toFixed(1) + '"><tspan class="pk-v">' + pct(s.pk[2]) + '</tspan>' + (tight ? '' : ' ' + esc(name(e.x.r))) + '</text>' +
        (tight ? '' : '<text class="pk-sub" x="' + lx + '" y="' + (e.at + 14).toFixed(1) + '">' + s.all3 + ' of ' + s.has.length + ' tasks' + (s.has.length < ids.length ? ' played' : '') + '</text>');
    });
    [1, 2, 3].forEach(function (k) {
      var said = rows.map(function (x) { return name(x.r) + ' ' + pct(x.s.pk[k - 1]); }).join(', ');
      g += '<rect class="pk-hit" data-k="' + k + '" tabindex="0" role="img" aria-label="k = ' + k + ': ' + esc(said) + '" x="' + (X(k) - (x1 - x0) / 4).toFixed(1) + '" y="' + T + '" width="' + ((x1 - x0) / 2).toFixed(1) + '" height="' + (Y(0) - T) + '"/>';
    });
    box.innerHTML = '<svg class="fig-svg pk-svg' + (tight ? ' tight' : '') + '" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="The share of tasks passed in k of k trials, for k from one to three, by row">' + g + '</svg>' +
      '<div class="bd-tip" id="pk-tip" hidden></div>';
    var tip = byId('pk-tip'), svg = box.querySelector('svg');
    function show(k) {
      Array.prototype.forEach.call(svg.querySelectorAll('.pk-cross'), function (l) { l.classList.toggle('on', +l.getAttribute('data-k') === k); });
      if (!k) { tip.hidden = true; return; }
      var list = rows.slice().sort(function (a, b) { return b.s.pk[k - 1] - a.s.pk[k - 1]; });
      tip.innerHTML = '<b>' + (k === 1 ? 'One trial' : k === 2 ? 'Two trials of two' : 'Three trials of three') + '</b>' + list.map(function (x) {
        return '<span><i style="background:' + x.r.color + '"></i>' + esc(name(x.r)) + '<em>' + pct(x.s.pk[k - 1]) + '</em></span>';
      }).join('');
      tip.hidden = false;
      var scale = svg.getBoundingClientRect().width / W, left = X(k) * scale + 14;
      if (left + 200 > box.clientWidth) left = Math.max(0, X(k) * scale - 214);
      tip.style.left = left + 'px'; tip.style.top = (T * scale + 6) + 'px';
    }
    Array.prototype.forEach.call(svg.querySelectorAll('.pk-hit'), function (hit) {
      var k = +hit.getAttribute('data-k');
      hit.addEventListener('mouseenter', function () { show(k); });
      hit.addEventListener('focus', function () { show(k); });
      hit.addEventListener('mouseleave', function () { show(0); });
      hit.addEventListener('blur', function () { show(0); });
    });
    var key = byId('pk-key');
    if (key) key.innerHTML = rows.map(function (x) {
      return '<span><i class="bd-sw' + (x.s.has.length < ids.length ? ' part' : '') + '" style="background:' + x.r.color + '"></i>' + esc(name(x.r)) +
        (x.s.has.length < ids.length ? ' (' + x.s.has.length + ' of ' + ids.length + ' tasks)' : '') + '</span>';
    }).join('');
  }

  // A link to something inside a folded part opens the part
  function unfold() {
    var at = location.hash.length > 1 && byId(location.hash.slice(1));
    for (; at; at = at.parentElement) if (at.tagName === 'DETAILS') at.open = true;
  }
  window.addEventListener('hashchange', unfold);
  unfold();

  function draw() {
    if (pick) Array.prototype.forEach.call(pick.querySelectorAll('button'), function (b) { b.setAttribute('aria-checked', String(b.getAttribute('data-v') === set)); });
    drawBoard(); drawPk();
  }
  draw();

  // Table 5: the eighteen tasks
  var tt = byId('b-tasks');
  if (tt) {
    var th = '<thead><tr><th>Task</th><th>Route</th><th class="num">Party</th><th class="num">Watch</th><th>What is hard</th></tr></thead><tbody>';
    B.kinds.forEach(function (k) {
      th += '<tr class="cat-row"><td colspan="5"><b>' + esc(k.name) + ' · ' + k.tasks.length + '</b><span>' + esc(k.def) + '</span></td></tr>';
      k.tasks.forEach(function (id) {
        var t = B.tasks[id];
        th += '<tr><td class="tid">' + id + '</td><td>' + esc(t.route) + '</td><td class="num">' + t.party + '</td><td class="num">' + t.watch + ' min</td><td>' + esc(t.what) + '</td></tr>';
      });
    });
    tt.innerHTML = th + '</tbody>';
  }

  // Figure 18: the two efforts of one model, on the tasks both were played on here
  (function () {
    var box = byId('eff-grid');
    if (!box || !B.pair) return;
    var pair = B.pair.map(function (key) { return ROWS.filter(function (r) { return r.key === key; })[0]; });
    var ids = ALL.filter(function (id) { return pair.every(function (r) { return r.cells[id] && r.cells[id].trials; }); });
    if (!ids.length) return;
    var trs = pair.map(function (r) { return played(r, ids); });
    var panels = [
      ['Trials passed', function (tr) { return tr.filter(function (t) { return t.pass; }).length; }, function (v, tr) { return v + ' / ' + tr.length; }, function (tr) { return tr.length; }],
      ['Cost per episode', function (tr) { return mean(tr, function (t) { return t.usd; }); }, function (v) { return money(v); }],
      ['Minutes per episode', function (tr) { return mean(tr, function (t) { return t.sec; }) / 60; }, function (v) { return v.toFixed(1); }],
      ['Tokens written per call', function (tr) { return tr.reduce(function (s, t) { return s + t.out; }, 0) / tr.reduce(function (s, t) { return s + t.calls; }, 0); }, function (v) { return String(Math.round(v)); }]];
    box.innerHTML = panels.map(function (p) {
      var vals = trs.map(p[1]), top = p[3] ? p[3](trs[0]) : Math.max.apply(null, vals);
      return '<div class="eff"><p class="eyebrow">' + p[0] + '</p>' + pair.map(function (r, i) {
        return '<div class="eff-row" title="' + esc(name(r)) + ': ' + esc(p[2](vals[i], trs[i])) + '"><span>' + esc(r.effort) + '</span><div class="eff-track"><i style="width:' + (100 * vals[i] / top).toFixed(1) + '%;background:' + r.color + '"></i>' +
          '<b style="left:' + (100 * vals[i] / top).toFixed(1) + '%">' + p[2](vals[i], trs[i]) + '</b></div></div>';
      }).join('') + '</div>';
    }).join('');
    var fill = { 'eff-tasks': word(ids.length), 'eff-list': ids.map(short).join(', '), 'eff-model': pair[0].short,
      'eff-cost': (panels[1][1](trs[1]) / panels[1][1](trs[0])).toFixed(1), 'eff-time': (panels[2][1](trs[1]) / panels[2][1](trs[0])).toFixed(1) };
    Object.keys(fill).forEach(function (k) { Array.prototype.forEach.call(document.querySelectorAll('[data-b="' + k + '"]'), function (el) { el.textContent = fill[k]; }); });
  })();

  // Figure 19: how the episodes played here ended
  (function () {
    var box = byId('end-rows');
    if (!box) return;
    box.innerHTML = ROWS.map(function (r) {
      var tr = played(r, ALL), tasks = ALL.filter(function (id) { return r.cells[id] && r.cells[id].trials; }).length;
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

  // Table 7: every task, row by row
  (function () {
    var bt = byId('bt');
    if (!bt) return;
    var cols = ROWS.map(function (r) { return { r: r, here: Object.keys(r.cells).some(function (id) { return r.cells[id].trials; }) }; });
    function pips(c) {
      if (!c) return '<span class="na">not played</span>';
      if (c.trials) return '<span class="pips">' + c.trials.map(function (t) {
        return '<i class="pip' + (t.ok ? ' ok' : '') + (t.pass ? ' inf' : '') + '" title="trial ' + t.t + ': ' + t.served + ' of ' + t.n + ' well served; ' +
          esc(ENDS.filter(function (e) { return e[0] === t.end; })[0][1]) + '; ' + mins(t.sec) + ' min, ' + money(t.usd) + '"></i>';
      }).join('') + '</span>';
      var s = '';
      for (var i = 0; i < c.of; i++) s += '<i class="pip' + (i < c.k ? ' ok inf' : '') + '" title="reported: ' + c.k + ' of ' + c.of + ' trials passed"></i>';
      return '<span class="pips">' + s + '</span><sup>‡</sup>';
    }
    function cells(col, ids) {
      var s = stats(col.r, ids), c = ids.length === 1 ? col.r.cells[ids[0]] : null;
      var first = ids.length === 1 ? pips(c) : (s.N ? '<b>' + s.K + '/' + s.N + '</b>' : '<span class="na">–</span>');
      var out = '<td class="sep trials">' + first + '</td>';
      var some = s.episodes && s.episodes < s.N ? '<sup>*</sup>' : '';                // a mean over the episodes played here, not over all the row's trials
      if (col.here) out += '<td class="n' + (s.usd == null ? ' z' : '') + '">' + (s.usd == null ? '–' : money(s.usd) + some) + '</td><td class="n' + (s.sec == null ? ' z' : '') + '">' + (s.sec == null ? '–' : mins(s.sec) + some) + '</td>';
      return out;
    }
    var wide = 1 + cols.reduce(function (n, c) { return n + (c.here ? 3 : 1); }, 0);
    var h = '<thead><tr><th rowspan="2">Task</th>' + cols.map(function (c) {
      return '<th class="grp sep" colspan="' + (c.here ? 3 : 1) + '"><i class="bd-sw" style="background:' + c.r.color + '"></i>' + esc(name(c.r)) + '</th>';
    }).join('') + '</tr><tr>' + cols.map(function (c) {
      return '<th class="sub sep">Trials</th>' + (c.here ? '<th class="sub">$ / episode</th><th class="sub">Min</th>' : '');
    }).join('') + '</tr></thead><tbody>';
    B.kinds.forEach(function (k) {
      h += '<tr class="cat-row"><td colspan="' + wide + '">' + esc(k.name) + '</td></tr>';
      k.tasks.forEach(function (id) {
        h += '<tr><td class="task"><span class="tid">' + id + '</span><small>' + esc(B.tasks[id].what) + '</small></td>' + cols.map(function (c) { return cells(c, [id]); }).join('') + '</tr>';
      });
      h += '<tr class="sum"><td>' + esc(k.name) + '</td>' + cols.map(function (c) { return cells(c, k.tasks); }).join('') + '</tr>';
    });
    h += '<tr class="all"><td>All ' + word(ALL.length) + '</td>' + cols.map(function (c) { return cells(c, ALL); }).join('') + '</tr></tbody>';
    bt.innerHTML = h;
  })();
})();
