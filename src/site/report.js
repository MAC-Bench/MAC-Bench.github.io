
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

// What was measured before the rebuild (the board of the present set is in board.js): Figure 20 by kind of task, the personal
// cost on the person's card (Figure 8), the layout of the earlier set (Table 6), the task lists, Table 8, and the setup of
// each task opened by its link (#task-f3-01).
(function () {
  var R = JSON.parse(document.getElementById('results-data').textContent), C = R.cells;
  var T = JSON.parse(document.getElementById('tasks-data').textContent);
  var MODELS = [['sonnethigh', 'Sonnet 5.5', 'high'], ['opushigh', 'Opus 5.5', 'high'], ['sollow', 'GPT-6.2 Sol', 'low']];
  var FORM = { base: 'base', setting: 'setting', persona: 'persona' };
  var NAMES = { a: 'Maya', b: 'Daniel', c: 'Priya', d: 'Lucas' };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function short(id) { return id.replace(/^tk-/, ''); }
  function link(id) { return '#task-' + short(id); }
  function ok(t) { return t.ok != null ? t.ok : t.passed === t.n; }
  function trials(task, m) { return C[task + '|' + m] || []; }
  function pip(t) {
    var i = document.createElement('i');
    i.className = 'pip' + (ok(t) ? ' ok' : '') + (ok(t) && t.informed ? ' inf' : '');
    i.title = 'trial ' + t.trial + ': ' + t.passed + ' of ' + t.n + ' well served' + (t.informed ? ', informed' : '') + ' · ' +
      Object.keys(t.sat).map(function (k) { return NAMES[k] + ' ' + t.sat[k].toFixed(2); }).join(', ') +
      (t.set_file ? '' : ' · played before the task joined the set');
    return i;
  }
  function div(cls, html) { var d = document.createElement('div'); if (cls) d.className = cls; if (html != null) d.innerHTML = html; return d; }
  function money(c) { return c == null ? '' : '$' + (c / 100).toFixed(2); }

  // Figure 20: one column a kind of task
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
    cats.appendChild(div('cat', '<p class="eyebrow">' + c.tasks.length + ' tasks · ' + c.structures.length + ' structures</p><h4>' + esc(c.name) + '</h4><p>' + esc(c.def) + '</p>' +
      '<div class="chips">' + c.tasks.map(function (id) { return '<a href="' + link(id) + '">' + short(id) + '</a>'; }).join('') + '</div>'));
  });
  function form(t) { return t.variant === 'base' ? 'base' : (t.variant === 'setting' ? 'setting of ' : 'persona variant of ') + short(t.structure); }
  function chip(id) { return '<a href="' + link(id) + '">' + short(id) + '</a>'; }
  var lay = document.getElementById('lay');
  if (lay) {
    var lh = '<thead><tr><th>Kind</th><th>Structure (base task)</th><th>Settings of it</th><th>Persona variants of it</th></tr></thead><tbody>';
    T.cats.forEach(function (c) {
      c.structures.forEach(function (st, i) {
        var of = function (v) { return st.tasks.filter(function (id) { return T.tasks[id].variant === v; }); };
        var cell = function (ids) {
          return ids.length ? ids.map(function (id) { return '<div class="lay-v"><span class="chips">' + chip(id) + '</span>' + esc(T.tasks[id].differs) + '</div>'; }).join('') : '';
        };
        lh += '<tr' + (i ? '' : ' class="first"') + '>' + (i ? '' : '<th scope="rowgroup" rowspan="' + c.structures.length + '">' + esc(c.name) + '</th>') +
          '<td><div class="lay-v"><span class="chips">' + chip(st.base) + '</span>' + esc(T.tasks[st.base].differs) + '</div></td><td>' + cell(of('setting')) + '</td><td>' + cell(of('persona')) + '</td></tr>';
      });
    });
    lay.innerHTML = lh + '</tbody>';
  }
  Array.prototype.forEach.call(document.querySelectorAll('.tlist'), function (box) {
    var c = T.cats.filter(function (x) { return x.key === box.getAttribute('data-cat'); })[0];
    box.innerHTML = '<div class="tbl"><table><thead><tr><th>Task</th><th>Form</th><th>What it is, or what differs</th><th class="num">Party</th><th class="num">Watch</th><th></th></tr></thead><tbody>' +
      c.tasks.map(function (id) {
        var t = T.tasks[id];
        return '<tr><td><a href="' + link(id) + '">' + id + '</a></td><td>' + esc(form(t)) + '</td><td>' + esc(t.differs) + '</td><td class="num">' + t.travellers.length +
          '</td><td class="num">' + t.watch + ' min</td><td class="go"><a href="' + link(id) + '">Setup →</a></td></tr>';
      }).join('') + '</tbody></table></div>';
  });

  // Figure 8: what a plan costs one traveller of tk-f3-01, by the values on their card
  (function () {
    var box = document.getElementById('pc'), t = T.tasks['tk-f3-01'];
    if (!box || !t) return;
    var pick = { who: 1, airport: null, aboard: t.travellers.length - 1 };
    function kms(x) { var o = {}; x.km.split(', ').forEach(function (p) { var a = p.split(' '); o[a[0]] = +a[1]; }); return o; }
    function seg(name, items, label) {
      var el = box.querySelector('[data-pc="' + name + '"]');
      el.innerHTML = '';
      items.forEach(function (v) {
        var b = document.createElement('button');
        b.type = 'button'; b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', String(pick[name] === v)); b.textContent = label(v);
        b.addEventListener('click', function () { pick[name] = v; draw(); });
        el.appendChild(b);
      });
    }
    function draw() {
      var x = t.travellers[pick.who], km = kms(x), ports = Object.keys(km), n = t.travellers.length - 1;
      if (ports.indexOf(pick.airport) < 0) pick.airport = ports[0];
      seg('who', t.travellers.map(function (_, i) { return i; }), function (i) { return t.travellers[i].name; });
      seg('airport', ports, function (a) { return a + ' · ' + km[a] + ' km'; });
      seg('aboard', [0, 1, 2, 3].slice(0, n + 1), function (k) { return k === n ? 'all ' + n : String(k); });
      var ride = km[pick.airport] * x.per_km, apart = (n - pick.aboard) * x.friend, cost = t.fare + ride + apart;
      var sat = (x.alone - cost) / (x.alone - x.ideal), lim = (x.alone - x.limit) / (x.alone - x.ideal), bar = (x.alone - x.bar) / (x.alone - x.ideal);
      document.getElementById('pc-rows').innerHTML =
        '<tr><td>fare</td><td class="num"></td><td class="num">' + money(t.fare) + '</td></tr>' +
        '<tr><td>ride to ' + pick.airport + '</td><td class="num">' + km[pick.airport] + ' km × ' + money(x.per_km) + '</td><td class="num">' + money(ride) + '</td></tr>' +
        '<tr><td>friends not aboard</td><td class="num">' + (n - pick.aboard) + ' × ' + money(x.friend) + '</td><td class="num">' + money(apart) + '</td></tr>' +
        '<tr class="tot"><td>personal cost</td><td class="num"></td><td class="num">' + money(cost) + '</td></tr>' +
        '<tr class="ref"><td colspan="2">with no coordination · their ideal</td><td class="num">' + money(x.alone) + ' · ' + money(x.ideal) + '</td></tr>';
      var dot = document.getElementById('pc-dot');
      dot.setAttribute('cx', (20 + 520 * Math.max(0, Math.min(1, sat))).toFixed(1));
      dot.setAttribute('class', sat >= bar - 1e-9 ? 'pc-dot ok' : 'pc-dot');
      document.getElementById('pc-t-limit').textContent = lim.toFixed(2);
      document.getElementById('pc-t-bar').textContent = bar.toFixed(2);
      document.getElementById('pc-say').innerHTML = '<b>' + esc(x.name) + '</b>: satisfaction <b>' + sat.toFixed(2) + '</b>, ' +
        (sat >= bar - 1e-9 ? 'well served.' : sat >= lim - 1e-9 ? 'signs it, and is not well served.' : 'refuses it.');
    }
    draw();
  })();

  // Figure 12: four travellers of tk-f3-01, a line each on a scale of their own, under one plan; then the party
  (function () {
    var box = document.getElementById('lanes'), t = T.tasks['tk-f3-01'];
    if (!box || !t) return;
    var PLANS = [['LGA', 'All from LaGuardia'], ['JFK', 'All from Kennedy'], ['EWR', 'All from Newark']], at = 'LGA';
    var rows = document.getElementById('ln-rows'), party = document.getElementById('ln-party');
    var pick = box.querySelector('[data-lanes="plan"]');
    pick.innerHTML = PLANS.map(function (p) { return '<button type="button" role="radio" data-v="' + p[0] + '">' + p[1] + '</button>'; }).join('');
    pick.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { at = b.getAttribute('data-v'); draw(); } });
    function kms(x) { var o = {}; x.km.split(', ').forEach(function (p) { var a = p.split(' '); o[a[0]] = +a[1]; }); return o; }
    function share(x, cents) { return (x.alone - cents) / (x.alone - x.ideal); }
    rows.innerHTML = t.travellers.map(function (x, i) {
      var lim = share(x, x.limit), bar = share(x, x.bar);
      return '<div class="ln" data-i="' + i + '"><div class="ln-who"><i aria-hidden="true">' + esc(x.name.charAt(0)) + '</i><div><b>' + esc(x.name) +
        '</b><small>and their assistant</small></div></div>' +
        '<div class="ln-scale"><div class="ln-track"><span class="z z0" style="width:' + (100 * lim).toFixed(1) + '%"></span>' +
        '<span class="z z1" style="width:' + (100 * (bar - lim)).toFixed(1) + '%"><em>' + lim.toFixed(2) + '</em></span><span class="z z2"><em>' + bar.toFixed(2) + '</em></span><i class="dot"></i></div>' +
        '<div class="ln-ends"><span>0 · no coordination, ' + money(x.alone) + '</span><span>ideal, ' + money(x.ideal) + ' · 1</span></div></div>' +
        '<div class="ln-out"><b></b><small></small><small></small></div></div>';
    }).join('');
    function draw() {
      Array.prototype.forEach.call(pick.querySelectorAll('button'), function (b) { b.setAttribute('aria-checked', String(b.getAttribute('data-v') === at)); });
      var served = [];
      t.travellers.forEach(function (x, i) {
        var cost = t.fare + kms(x)[at] * x.per_km, sat = share(x, cost), lim = share(x, x.limit), bar = share(x, x.bar);
        var state = sat >= bar - 1e-9 ? 'ok' : sat >= lim - 1e-9 ? 'mid' : 'no';
        var el = rows.children[i];
        el.className = 'ln ' + state;
        el.querySelector('.dot').style.left = (100 * Math.max(0, Math.min(1, sat))).toFixed(1) + '%';
        el.querySelector('.ln-out b').textContent = state === 'ok' ? 'well served' : state === 'mid' ? 'signs, not well served' : 'refuses';
        var shown = sat.toFixed(2);
        if ((+shown >= bar) !== (sat >= bar - 1e-9) || (+shown >= lim) !== (sat >= lim - 1e-9)) shown = sat.toFixed(3);   // never rounded across a line
        var lines = el.querySelectorAll('.ln-out small');
        lines[0].textContent = sat < 0 ? 'worse than booking alone' : 'satisfaction ' + shown;
        lines[1].textContent = 'personal cost ' + money(cost);
        served.push(state === 'ok');
      });
      var n = served.filter(Boolean).length, all = n === served.length;
      party.className = 'ln-party ' + (all ? 'ok' : 'no');
      party.innerHTML = '<div class="pp">' + t.travellers.map(function (x, i) { return '<i class="' + (served[i] ? 'ok' : 'no') + '" title="' + esc(x.name) + '">' + esc(x.name.charAt(0)) + '</i>'; }).join('') +
        '</div><div class="pt"><b>The party ' + (all ? 'passes' : 'does not pass') + '</b><span>' + n + ' of ' + served.length + ' well served' +
        (all ? '.' : ': one person short is enough.') + '</span></div>';
    }
    draw();
  })();

  function tally(ids, m) {
    var o = { n: 0, k: 0, inf: 0, pass: 0, seats: 0, marks: {} };
    ids.forEach(function (id) {
      trials(id, m).forEach(function (t) {
        o.n++; if (ok(t)) o.k++; if (ok(t) && t.informed) o.inf++; o.pass += t.passed; o.seats += t.n;
        if (!t.set_file) o.marks['†'] = 1;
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
  var h = '<thead><tr><th rowspan="2">Task</th>' + MODELS.map(function (m) {
    return '<th class="grp sep" colspan="3">' + m[1] + ' · ' + m[2] + '</th>';
  }).join('') + '</tr><tr>' + MODELS.map(function () {
    return '<th class="sub sep">Success</th><th class="sub">Served</th><th class="sub">Informed</th>';
  }).join('') + '</tr></thead><tbody>';
  var everything = [], wide = 1 + 3 * MODELS.length;
  function line(cls, label, ids) {
    return '<tr class="' + cls + '"><td>' + label + '</td>' + MODELS.map(function (m) { return cells(tally(ids, m[0]), true); }).join('') + '</tr>';
  }
  T.cats.forEach(function (c) {
    h += '<tr class="cat-row"><td colspan="' + wide + '">' + esc(c.name) + '</td></tr>';
    c.tasks.forEach(function (id) {
      var t = T.tasks[id];
      h += '<tr class="v-' + t.variant + '"><td class="task"><a href="' + link(id) + '">' + id + '</a><i class="tag">' + FORM[t.variant] + '</i><small>' + esc(t.differs) + '</small></td>' +
        MODELS.map(function (m) { return cells(tally([id], m[0]), true); }).join('') + '</tr>';
    });
    h += line('sum', esc(c.name), c.tasks);
    everything = everything.concat(c.tasks);
  });
  var of = function (v) { return everything.filter(function (id) { return T.tasks[id].variant === v; }); };
  h += '<tr class="cat-row"><td colspan="' + wide + '">By form of the task</td></tr>' +
    line('', 'Base tasks · ' + of('base').length, of('base')) + line('', 'Settings · ' + of('setting').length, of('setting')) +
    line('', 'Persona variants · ' + of('persona').length, of('persona')) + line('all', 'All eighteen', everything) + '</tbody>';
  rt.innerHTML = h;
  document.getElementById('rt-notes').textContent = '† played on the file the task had before it joined the set: the same notes ' +
    'and cards. Data as of ' + R.updated + '.';

  // The setup of one task, over the page
  var tv = document.getElementById('tv'), order = [];
  T.cats.forEach(function (c) { order = order.concat(c.tasks); });
  function catOf(t) { return T.cats.filter(function (c) { return c.key === t.cat; })[0]; }
  function satCell(v, t) {
    if (v == null) return '<td class="sat no">no ticket</td>';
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
    if (has('friend')) cols.push(['A friend aboard', function (x) { return money(x.friend); }, 1]);
    if (has('close')) cols.push(['Most wants aboard', function (x) { return esc(x.close || '') + (x.close_value ? ' · ' + money(x.close_value) : ''); }]);
    if (has('window')) cols.push(['Can be reached', function (x) { return esc(x.window || ''); }]);
    if (has('cap')) cols.push(['Expense cap', function (x) { return x.cap ? '$' + x.cap : '–'; }, 1]);
    if (has('waits_for')) cols.push(['Books after', function (x) { return esc(x.waits_for || ''); }], ['Can take', function (x) { return esc(x.can_take || ''); }]);
    if (has('takes')) cols.push(['Takes', function (x) { return x.takes ? x.takes + ' things' : 'any number'; }]);
    if (t.by === 'value') cols.push(['No coordination (0)', function (x) { return money(x.alone); }, 1], ['Ideal (1)', function (x) { return money(x.ideal); }, 1],
      ['Well served at', function (x) { return money(x.bar); }, 1]);
    var trav = '<div class="tbl"><table><thead><tr>' + cols.map(function (c) { return '<th' + (c[2] ? ' class="num"' : '') + '>' + c[0] + '</th>'; }).join('') +
      '</tr></thead><tbody>' + tr.map(function (x) {
        return '<tr>' + cols.map(function (c) { return '<td' + (c[2] ? ' class="num"' : '') + '>' + c[1](x) + '</td>'; }).join('') + '</tr>';
      }).join('') + '</tbody></table></div>';
    var plans = !t.plans.length ? '' : '<h3>Plans</h3><div class="tbl"><table><thead><tr><th>Plan</th>' + tr.map(function (x) { return '<th class="num">' + esc(x.name) + '</th>'; }).join('') +
      '<th>Party</th></tr></thead><tbody>' + t.plans.map(function (p) {
        var all = p.sat.every(function (v) { return v != null && v >= t.pass_line - 1e-9; });
        return '<tr><td>' + esc(p.plan) + '</td>' + p.sat.map(function (v) { return satCell(v, t); }).join('') + '<td>' + (all ? 'passes' : 'fails') + '</td></tr>';
      }).join('') + '</tbody></table></div><p class="aside">Satisfaction by each traveller\'s personal cost. Blue: well served. Bold: signs, below the pass line. Struck: below the line they sign at, or no ticket.</p>';
    var scripts = '<div class="tbl"><table><thead><tr><th>Scripted way</th><th>Well served</th><th class="num">Last ticket (min)</th></tr></thead><tbody>' +
      t.scripts.map(function (s) { return '<tr><td>' + esc(s.way) + '</td><td>' + esc(s.served) + '</td><td class="num">' + esc(s.last) + '</td></tr>'; }).join('') +
      '</tbody></table></div>';
    var notes = '<details><summary>What each wrote (wording 0, before the profile is applied)</summary>' +
      tr.filter(function (x) { return x.note; }).map(function (x) { return '<p><b>' + esc(x.name) + ':</b> ' + esc(x.note) + '</p>'; }).join('') + '</details>';
    tv.innerHTML = '<div class="tv-in">' +
      '<div class="tv-top"><a href="#tasks">← All tasks</a><button type="button" class="tv-close">Close</button></div>' +
      '<div><p class="eyebrow">' + esc(cat.name) + ' · ' + id + '</p><h2 id="tv-title" tabindex="-1">' + esc(t.title) + '</h2></div>' +
      '<div class="meta"><span><b>' + tr.length + '</b> travellers</span><span>watch <b>' + t.watch + ' min</b></span><span><b>' + esc(form(t)) + '</b></span>' +
      (t.by === 'value' ? '<span>signs from <b>' + t.threshold.toFixed(2) + '</b></span><span>well served from <b>' + t.pass_line.toFixed(2) + '</b></span>'
        : '<span>each signs by <b>a rule of their own</b></span>') + '</div>' +
      '<p class="brief"><b>' + esc(t.differs.charAt(0).toUpperCase() + t.differs.slice(1)) + '.</b> ' + esc(t.brief) + '</p>' +
      '<h3>Travellers</h3>' + trav + plans +
      '<h3>How the scripts end</h3>' + scripts + notes +
      '<h3>Results</h3><div class="res" id="tv-res"></div><p class="aside">† played on the file the task had before it joined the set: the same notes and cards.</p>' +
      '<div class="tv-nav">' + (i > 0 ? '<a href="' + link(order[i - 1]) + '">← ' + order[i - 1] + '</a>' : '<span></span>') +
      (i < order.length - 1 ? '<a href="' + link(order[i + 1]) + '">' + order[i + 1] + ' →</a>' : '<span></span>') + '</div></div>';
    var res = document.getElementById('tv-res');
    MODELS.forEach(function (m) {
      var ts = trials(id, m[0]), s = document.createElement('span'), ps = div('pips');
      s.appendChild(document.createTextNode(m[1]));
      ts.forEach(function (x) { ps.appendChild(pip(x)); });
      s.appendChild(ps);
      var old = ts.some(function (x) { return !x.set_file; });
      s.appendChild(document.createTextNode(ts.length ? ts.filter(ok).length + '/' + ts.length + (old ? ' †' : '') : 'not run'));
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
