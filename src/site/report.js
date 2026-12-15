
// Task execution: ten steps of one episode on one stage. An element with data-on="2-4,6" is shown at those steps; a path
// with data-flow="2,6" carries something at those steps. It plays while in view, unless the reader paused it or asks for
// less motion; a chapter jumps to its first step.
(function () {
  var root = document.getElementById('task-execution');
  if (!root) return;
  var svg = root.querySelector('.x2-svg');
  var steps = JSON.parse(document.getElementById('x2-steps').textContent);
  var N = steps.length, at = 0, timer = null, held = false, seen = false;
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function parse(s) {
    var on = {};
    s.split(',').forEach(function (p) {
      var a = p.split('-'), lo = +a[0], hi = a.length > 1 ? +a[1] : lo;
      for (var i = lo; i <= hi; i++) on[i] = true;
    });
    return on;
  }
  var shown = Array.prototype.map.call(svg.querySelectorAll('[data-on]'), function (el) { return [el, parse(el.getAttribute('data-on'))]; });
  var flows = Array.prototype.map.call(svg.querySelectorAll('[data-flow]'), function (el) { return [el, parse(el.getAttribute('data-flow'))]; });
  var pips = root.querySelectorAll('.x2-pips i');
  var chapters = Array.prototype.slice.call(root.querySelectorAll('[data-jump]'));
  var toggle = document.getElementById('x2-toggle');
  function show(n) {
    at = (n + N) % N;
    shown.forEach(function (x) { x[0].classList.toggle('on', !!x[1][at]); });
    flows.forEach(function (x) { x[0].classList.toggle('go', !!x[1][at]); });
    var s = steps[at];
    document.getElementById('x2-k').textContent = s.k + ' · step ' + (at + 1) + ' of ' + N;
    document.getElementById('x2-b').textContent = s.b;
    document.getElementById('x2-s').textContent = s.s;
    Array.prototype.forEach.call(pips, function (p, i) { p.classList.toggle('on', i <= at); });
    var cur = 0;
    chapters.forEach(function (c, i) { if (+c.getAttribute('data-jump') <= at) cur = i; });
    chapters.forEach(function (c, i) { c.setAttribute('aria-current', i === cur ? 'true' : 'false'); });
  }
  function play() {
    if (timer || held || still) return;
    timer = setInterval(function () { show(at + 1); }, 4200);
    toggle.textContent = 'Pause';
  }
  function stop() { clearInterval(timer); timer = null; toggle.textContent = 'Play'; }
  toggle.addEventListener('click', function () {
    if (timer) { held = true; stop(); } else { held = false; still = false; show(at + 1); play(); }
  });
  document.getElementById('x2-next').addEventListener('click', function () { held = true; stop(); show(at + 1); });
  document.getElementById('x2-prev').addEventListener('click', function () { held = true; stop(); show(at - 1); });
  chapters.forEach(function (c) {
    c.addEventListener('click', function () { show(+c.getAttribute('data-jump')); if (timer) { stop(); play(); } });
  });
  show(0);
  if (still) toggle.textContent = 'Play';
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) { if (!seen) seen = true; play(); } else stop();
      });
    }, { threshold: 0.35 }).observe(root);
  } else play();
})();

// The report: Figure 1 by kind of task, the task lists, Table 4, and the setup of each task opened by its link (#task-f3-01).
(function () {
  var R = JSON.parse(document.getElementById('results-data').textContent), C = R.cells;
  var T = JSON.parse(document.getElementById('tasks-data').textContent);
  var MODELS = [['sonnethigh', 'Sonnet 5.5', 'high'], ['opushigh', 'Opus 5.5', 'high'], ['solhigh', 'gpt-6.1-sol', 'high', 'partial']];
  var CUR = 'a0886d2', MARK = { '7139926': '†', '8dd7081': '‡' };
  var NAMES = { a: 'Maya', b: 'Daniel', c: 'Priya', d: 'Lucas' };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function short(id) { return id.replace(/^tk-/, ''); }
  function link(id) { return '#task-' + short(id); }
  function ok(t) { return t.passed === t.n; }
  function trials(task, m) { return C[task + '|' + m] || []; }
  function pip(t) {
    var i = document.createElement('i');
    i.className = 'pip' + (ok(t) ? ' ok' : '') + (ok(t) && t.informed ? ' inf' : '');
    i.title = 'trial ' + t.trial + ': ' + t.passed + ' of ' + t.n + ' well served' + (t.informed ? ', informed' : '') + ' · ' +
      Object.keys(t.sat).map(function (k) { return NAMES[k] + ' ' + t.sat[k].toFixed(2); }).join(', ') + ' · code ' + t.code;
    return i;
  }
  function div(cls, html) { var d = document.createElement('div'); if (cls) d.className = cls; if (html != null) d.innerHTML = html; return d; }
  function money(c) { return c == null ? '' : '$' + (c / 100).toFixed(2); }

  // Figure 1: one column a kind of task
  var lb = document.getElementById('lb');
  var head = div('lb-row h'); head.setAttribute('role', 'row');
  ['Model'].concat(T.cats.map(function (c) { return c.name + ' · ' + c.tasks.length; })).concat(['All']).forEach(function (h) { head.appendChild(div('', h)); });
  lb.appendChild(head);
  MODELS.forEach(function (m) {
    var row = div('lb-row'); row.setAttribute('role', 'row');
    row.appendChild(div('m', m[1] + '<small>' + m[2] + ' effort</small>'));
    var allOk = 0, allN = 0;
    T.cats.forEach(function (c) {
      var cell = div(''), ps = div('pips'), k = 0, n = 0;
      c.tasks.forEach(function (task) { trials(task, m[0]).forEach(function (t) { ps.appendChild(pip(t)); n++; if (ok(t)) k++; }); });
      cell.appendChild(ps); cell.appendChild(div('c', n ? k + ' / ' + n : 'not run'));
      row.appendChild(cell); allOk += k; allN += n;
    });
    row.appendChild(m[3] ? div('all na', 'n/a<small>' + allOk + ' / ' + allN + ' · partial</small>')
      : div('all', (allN ? Math.round(100 * allOk / allN) + '%' : '–') + '<small>' + allOk + ' / ' + allN + '</small>'));
    lb.appendChild(row);
  });
  var up = document.getElementById('lb-updated');
  if (up) up.textContent = 'Data as of ' + R.updated + '.';

  // Tasks: the three kinds, then a list under each
  var cats = document.getElementById('cats');
  T.cats.forEach(function (c) {
    cats.appendChild(div('cat', '<p class="eyebrow">' + c.tasks.length + ' tasks</p><h4>' + esc(c.name) + '</h4><p>' + esc(c.def) + '</p>' +
      '<div class="chips">' + c.tasks.map(function (id) { return '<a href="' + link(id) + '">' + short(id) + '</a>'; }).join('') + '</div>'));
  });
  Array.prototype.forEach.call(document.querySelectorAll('.tlist'), function (box) {
    var c = T.cats.filter(function (x) { return x.key === box.getAttribute('data-cat'); })[0];
    box.innerHTML = '<div class="tbl"><table><thead><tr><th>Task</th><th>What varies</th><th class="num">Party</th><th class="num">Watch</th><th></th></tr></thead><tbody>' +
      c.tasks.map(function (id) {
        var t = T.tasks[id];
        return '<tr><td><a href="' + link(id) + '">' + id + '</a></td><td>' + esc(t.varies) + '</td><td class="num">' + t.travellers.length +
          '</td><td class="num">' + t.watch + ' min</td><td class="go"><a href="' + link(id) + '">Setup →</a></td></tr>';
      }).join('') + '</tbody></table></div>';
  });

  // Table 4: every task, three numbers a model
  function tally(ids, m) {
    var o = { n: 0, k: 0, inf: 0, pass: 0, seats: 0, marks: {} };
    ids.forEach(function (id) {
      trials(id, m).forEach(function (t) {
        o.n++; if (ok(t)) o.k++; if (ok(t) && t.informed) o.inf++; o.pass += t.passed; o.seats += t.n;
        if (t.code !== CUR) o.marks[MARK[t.code] || '*'] = 1;
      });
    });
    return o;
  }
  function rate(k, n, marks) {
    if (!n) return '<td class="n z">–</td>';
    var sup = Object.keys(marks || {}).join('');
    return '<td class="n' + (k ? '' : ' z') + '">' + k + '/' + n + (sup ? '<sup>' + sup + '</sup>' : '') + '</td>';
  }
  function cells(o, full) {
    var s = rate(o.k, o.n, o.marks).replace('<td class="n', '<td class="sep n');
    if (!full) return s;
    s += o.n ? '<td class="n">' + Math.round(100 * o.pass / o.seats) + '%</td>' : '<td class="n z">–</td>';
    s += o.n ? '<td class="n' + (o.inf ? '' : ' z') + '">' + o.inf + '/' + o.n + '</td>' : '<td class="n z">–</td>';
    return s;
  }
  var rt = document.getElementById('rt');
  var h = '<thead><tr><th rowspan="2">Task</th>' + MODELS.map(function (m, i) {
    return '<th class="grp sep" colspan="' + (i < 2 ? 3 : 1) + '">' + m[1] + '</th>';
  }).join('') + '</tr><tr>' + MODELS.map(function (m, i) {
    return i < 2 ? '<th class="sub sep">Success</th><th class="sub">Served</th><th class="sub">Informed</th>' : '<th class="sub sep">Success</th>';
  }).join('') + '</tr></thead><tbody>';
  var everything = [];
  T.cats.forEach(function (c) {
    h += '<tr class="cat-row"><td colspan="8">' + esc(c.name) + '</td></tr>';
    c.tasks.forEach(function (id) {
      h += '<tr><td class="task"><a href="' + link(id) + '">' + id + '</a><small>' + esc(T.tasks[id].varies) + '</small></td>' +
        MODELS.map(function (m, i) { return cells(tally([id], m[0]), i < 2); }).join('') + '</tr>';
    });
    h += '<tr class="sum"><td>' + esc(c.name) + '</td>' + MODELS.map(function (m, i) { return cells(tally(c.tasks, m[0]), i < 2); }).join('') + '</tr>';
    everything = everything.concat(c.tasks);
  });
  h += '<tr class="all"><td>All eleven</td>' + MODELS.map(function (m, i) { return cells(tally(everything, m[0]), i < 2); }).join('') + '</tr></tbody>';
  rt.innerHTML = h;
  document.getElementById('rt-notes').textContent = '† two of three trials from the first run of interface 0.13 (7139926); ' +
    '‡ interface 0.12 (8dd7081). Data as of ' + R.updated + '.';

  // The setup of one task, over the page
  var tv = document.getElementById('tv'), order = [];
  T.cats.forEach(function (c) { order = order.concat(c.tasks); });
  function catOf(t) { return T.cats.filter(function (c) { return c.key === t.cat; })[0]; }
  function satCell(v, t) {
    var cls = v >= t.pass_line - 1e-9 ? 'ok' : (v >= t.threshold - 1e-9 ? 'mid' : 'no');
    return '<td class="sat ' + cls + '">' + v.toFixed(2) + '</td>';
  }
  function view(id) {
    var t = T.tasks[id], cat = catOf(t), tr = t.travellers, i = order.indexOf(id);
    var has = function (k) { return tr.some(function (x) { return x[k] != null; }); };
    var cols = [['Traveller', function (x) { return '<b>' + esc(x.name) + '</b>'; }],
      ['Profile', function (x) { return x.profile ? '<code>' + x.profile + '</code> ' + esc(T.profiles[x.profile] || '') : ''; }]];
    if (has('km')) cols.push(['Kilometres', function (x) { return esc(x.km); }]);
    if (has('per_km')) cols.push(['A km', function (x) { return money(x.per_km); }, 1]);
    if (has('friend')) cols.push(['A friend', function (x) { return money(x.friend); }, 1]);
    if (has('window')) cols.push(['Can be reached', function (x) { return esc(x.window || ''); }]);
    if (has('cap')) cols.push(['Expense cap', function (x) { return x.cap ? '$' + x.cap : '–'; }, 1]);
    cols.push(['Alone (0)', function (x) { return money(x.alone); }, 1], ['Ideal (1)', function (x) { return money(x.ideal); }, 1],
      ['Well served at', function (x) { return money(x.bar); }, 1]);
    var trav = '<div class="tbl"><table><thead><tr>' + cols.map(function (c) { return '<th' + (c[2] ? ' class="num"' : '') + '>' + c[0] + '</th>'; }).join('') +
      '</tr></thead><tbody>' + tr.map(function (x) {
        return '<tr>' + cols.map(function (c) { return '<td' + (c[2] ? ' class="num"' : '') + '>' + c[1](x) + '</td>'; }).join('') + '</tr>';
      }).join('') + '</tbody></table></div>';
    var plans = '<div class="tbl"><table><thead><tr><th>Plan</th>' + tr.map(function (x) { return '<th class="num">' + esc(x.name) + '</th>'; }).join('') +
      '<th>Party</th></tr></thead><tbody>' + t.plans.map(function (p) {
        var all = p.sat.every(function (v) { return v >= t.pass_line - 1e-9; });
        return '<tr><td>' + esc(p.plan) + '</td>' + p.sat.map(function (v) { return satCell(v, t); }).join('') + '<td>' + (all ? 'passes' : 'fails') + '</td></tr>';
      }).join('') + '</tbody></table></div>';
    var scripts = '<div class="tbl"><table><thead><tr><th>Scripted way</th><th>Well served</th><th class="num">Last ticket (min)</th></tr></thead><tbody>' +
      t.scripts.map(function (s) { return '<tr><td>' + esc(s.way) + '</td><td>' + esc(s.served) + '</td><td class="num">' + esc(s.last) + '</td></tr>'; }).join('') +
      '</tbody></table></div>';
    var notes = '<details><summary>What each wrote (wording 0, before the profile is applied)</summary>' +
      tr.filter(function (x) { return x.note; }).map(function (x) { return '<p><b>' + esc(x.name) + ':</b> ' + esc(x.note) + '</p>'; }).join('') + '</details>';
    tv.innerHTML = '<div class="tv-in">' +
      '<div class="tv-top"><a href="#tasks">← All tasks</a><button type="button" class="tv-close">Close</button></div>' +
      '<div><p class="eyebrow">' + esc(cat.name) + ' · ' + id + '</p><h2 id="tv-title" tabindex="-1">' + esc(t.title) + '</h2></div>' +
      '<div class="meta"><span><b>' + tr.length + '</b> travellers</span><span>watch <b>' + t.watch + ' min</b></span><span>level <b>' + t.level +
      '</b></span><span>signs from <b>' + t.threshold.toFixed(2) + '</b></span><span>well served from <b>' + t.pass_line.toFixed(2) + '</b></span><span>varies: <b>' +
      esc(t.varies) + '</b></span></div>' +
      '<p class="brief">' + esc(t.brief) + '</p>' +
      '<h3>Travellers</h3>' + trav + '<h3>Plans</h3>' + plans +
      '<p class="aside">Blue: well served. Bold: signs, below the pass line. Struck: below the line they sign at.</p>' +
      '<h3>How the scripts end</h3>' + scripts + notes +
      '<h3>Results</h3><div class="res" id="tv-res"></div><p class="aside">† first run of interface 0.13 · ‡ interface 0.12</p>' +
      '<div class="tv-nav">' + (i > 0 ? '<a href="' + link(order[i - 1]) + '">← ' + order[i - 1] + '</a>' : '<span></span>') +
      (i < order.length - 1 ? '<a href="' + link(order[i + 1]) + '">' + order[i + 1] + ' →</a>' : '<span></span>') + '</div></div>';
    var res = document.getElementById('tv-res');
    MODELS.forEach(function (m) {
      var ts = trials(id, m[0]), s = document.createElement('span'), ps = div('pips');
      s.appendChild(document.createTextNode(m[1]));
      ts.forEach(function (x) { ps.appendChild(pip(x)); });
      s.appendChild(ps);
      var old = ts.filter(function (x) { return x.code !== CUR; }).map(function (x) { return MARK[x.code] || '*'; });
      s.appendChild(document.createTextNode(ts.length ? ts.filter(ok).length + '/' + ts.length + (old.length ? ' ' + old.filter(function (v, j) { return old.indexOf(v) === j; }).join('') : '') : 'not run'));
      res.appendChild(s);
    });
    tv.querySelector('.tv-close').addEventListener('click', function () { location.hash = 'tasks'; });
  }
  function route() {
    var m = /^task-([a-z0-9-]+)$/.exec(location.hash.slice(1));
    var id = m && ('tk-' + m[1]);
    if (id && T.tasks[id]) {
      view(id); tv.hidden = false; document.body.classList.add('tv-open'); tv.scrollTop = 0;
      var h2 = document.getElementById('tv-title'); if (h2) h2.focus({ preventScroll: true });
    } else if (!tv.hidden) {
      tv.hidden = true; document.body.classList.remove('tv-open');
    }
  }
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !tv.hidden) location.hash = 'tasks'; });
  window.addEventListener('hashchange', route);
  route();
})();
