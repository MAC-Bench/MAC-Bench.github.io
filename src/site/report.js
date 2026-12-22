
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

// The set written before the rebuild (the board of the present set is in board.js): its three kinds, its layout (Table 2),
// the task lists, and the setup of each task opened by its link (#task-f3-01).
(function () {
  var T = JSON.parse(document.getElementById('tasks-data').textContent);
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function short(id) { return id.replace(/^tk-/, ''); }
  function link(id) { return '#task-' + short(id); }
  function div(cls, html) { var d = document.createElement('div'); if (cls) d.className = cls; if (html != null) d.innerHTML = html; return d; }
  function money(c) { return c == null ? '' : '$' + (c / 100).toFixed(2); }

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
      '<div class="tv-nav">' + (i > 0 ? '<a href="' + link(order[i - 1]) + '">← ' + order[i - 1] + '</a>' : '<span></span>') +
      (i < order.length - 1 ? '<a href="' + link(order[i + 1]) + '">' + order[i + 1] + ' →</a>' : '<span></span>') + '</div></div>';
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
