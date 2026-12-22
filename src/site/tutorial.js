// How it works: the figures of the three layers. Reads data/tutorial.json (embedded as #tutorial-data), which
// tools/export_tutorial.py writes by playing one small invented world with the environment's own code: three fares and a fare
// ladder (Figure 3), what an order may do after an airline's change (Figure 4), one purchase in nine steps (Figure 5), what
// a plan costs one person (Figure 6), and four people under one plan with the party below (Figure 7). Nothing here computes
// a result: it shows what the code produced.
(function () {
  var src = document.getElementById('tutorial-data');
  if (!src) return;
  var D = JSON.parse(src.textContent), W = D.world, E = D.episode, N = D.numbers;

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function byId(id) { return document.getElementById(id); }
  function money(s) { var p = String(s).split('.'); return '$' + p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',') + (p[1] ? '.' + p[1] : ''); }
  function sat(v) { return v.toFixed(2); }
  function tone(v) { return v >= 0.65 ? 'ok' : v >= 0.30 ? 'mid' : ''; }
  function leg(f) { return f.from + ' ' + f.leaves + ' → ' + f.to + ' ' + f.lands; }
  function words(list) { return list.length < 2 ? list.join('') : list.slice(0, -1).join(', ') + ' and ' + list[list.length - 1]; }
  function msg(who, text, mine) { return '<div class="tu-msg' + (mine ? ' mine' : '') + '"><small>' + esc(who) + '</small><p>' + esc(text) + '</p></div>'; }
  function checks(list) {
    return '<div class="tu-checks">' + list.map(function (c) { return '<span class="' + (c.ok ? '' : 'no') + '">' + (c.ok ? '✓ ' : '✗ ') + esc(c.what.replace(/_/g, ' ')) + '</span>'; }).join('') + '</div>';
  }
  function pick(root, items, current, onPick) {              // a row of choices, one of them taken
    root.innerHTML = '';
    items.forEach(function (it) {
      var b = document.createElement('button');
      b.type = 'button'; b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', String(it[0] === current)); b.textContent = it[1];
      b.addEventListener('click', function () {
        Array.prototype.forEach.call(root.querySelectorAll('button'), function (x) { x.setAttribute('aria-checked', String(x === b)); });
        onPick(it[0]);
      });
      root.appendChild(b);
    });
  }

  // the numbers the text quotes, as the code has them
  Array.prototype.forEach.call(document.querySelectorAll('[data-n]'), function (el) {
    var v = N[el.getAttribute('data-n')];
    if (v != null) el.textContent = v;
  });
  var daniel = W.people.filter(function (p) { return p.name === 'Daniel'; })[0];
  if (byId('pcard-lines') && daniel) byId('pcard-lines').textContent = money(daniel.lines.alone) + ' · ' + money(daniel.lines.ideal);

  // ---- Figure 3: fares -----------------------------------------------------------------------------------------------------
  (function () {
    var F = W.fares, out = byId('fare-out'), slider = byId('fare-sold'), ladder = byId('fare-ladder');
    if (!ladder) return;
    byId('fare-brands').innerHTML = F.brands.map(function (b) {
      return '<div class="tu-brand' + (b.brand === 'Standard' ? ' on' : '') + '"><b>' + esc(b.brand) + '</b><strong>' + money(b.total) + '</strong>' +
        '<span>' + (b.changeable ? 'can be changed' : 'cannot be changed') + '</span>' +
        '<span>' + (b.refund_penalty === '0.00' ? 'money back in full' : b.refund_penalty == null ? 'no money back' : 'money back less ' + money(b.refund_penalty)) + '</span>' +
        '<span>' + b.carry_on + ' carry-on' + (b.checked_bags ? ' · ' + b.checked_bags + ' checked bag' : '') + '</span></div>';
    }).join('');
    var rungs = F.ladder.slice(0, 3), last = rungs[rungs.length - 1].to, top = Math.max.apply(null, rungs.map(function (r) { return +r.fare; }));
    ladder.innerHTML = rungs.map(function (r) {
      return '<div class="tu-rung" style="flex:' + (r.to - r.from + 1) + ';height:' + Math.round(100 * +r.fare / top) + '%"><b>' + money(r.fare) + '</b><small>seats ' + r.from + '–' + r.to + '</small></div>';
    }).join('') + '<i class="tu-mark" id="fare-mark"></i>';
    slider.max = String(rungs[1].from + 3);
    function show() {
      var sold = +slider.value, next = sold + 1;
      var at = rungs.filter(function (r) { return next >= r.from && next <= r.to; })[0] || rungs[rungs.length - 1];
      Array.prototype.forEach.call(ladder.querySelectorAll('.tu-rung'), function (el, i) { el.classList.toggle('now', rungs[i] === at); });
      byId('fare-mark').style.left = 'calc(' + (100 * sold / last) + '% )';
      var held = rungs[0].fare, ok = at === rungs[0];
      out.className = ok ? 'ok' : 'no';
      out.innerHTML = ok
        ? '<b>Your offer can still be ordered</b> at ' + money(held) + ': ' + (sold ? sold + ' sold since, and ' : '') + 'the next seat is still at that fare.'
        : '<b>Ordering your offer is refused.</b> ' + sold + ' seats were sold since it was made and the next one costs ' + money(at.fare) + '. Nothing is charged; search again.';
    }
    slider.addEventListener('input', show);
    show();
  })();

  // ---- Figure 5: one purchase ----------------------------------------------------------------------------------------------
  (function () {
    var list = byId('buy-steps'), panel = byId('buy-panel'), P = D.purchase, at = 0;
    if (!list) return;
    function card(c) {
      var f = c.flights[0];
      return '<div class="tu-card"><header><span>Decision card</span><span>for Maya</span></header>' +
        '<div class="sys"><small>Written by the system, from the offer</small><strong>' + esc(f.name) + ' · ' + esc(leg(f)) + '</strong>' +
        '<p>' + esc(f.airline) + ' · ' + esc(c.fare_brand) + ' · ' + esc(c.total) + ' ' + esc(c.currency) + ' · ' + (c.changeable ? 'can be changed' : 'cannot be changed') +
        ' · ' + (c.refund_penalty === '0.00' ? 'money back in full' : 'money back less ' + money(c.refund_penalty)) + '</p>' +
        '<p>Paid ' + esc(c.paid) + ' · the offer lapses at ' + esc(c.lapses) + '</p>' +
        '<small>Where the others stand, from the orders and the typed messages</small><ul>' + c.friends.map(function (x) {
          return '<li><b>' + esc(x.name) + '</b><span class="' + (x.state.indexOf('booked on these') === 0 ? 'on' : '') + '">' + esc(x.state) + '</span></li>';
        }).join('') + '</ul></div>' +
        '<div class="own"><small>Written by the assistant: its reasons</small><p>' + esc(c.reasons) + '</p></div>' +
        '<footer><span>Yes</span><span>No</span></footer></div>';
    }
    function body(s) {
      var h = '';
      if (s.offers != null) {
        h += '<p class="tu-none">The search gave ' + s.offers + ' offers from JFK. The three for XA101:</p><dl class="tu-kv">' +
          s.sample.map(function (o) { return '<dt>' + esc(o.fare_brand) + '</dt><dd>' + money(o.total) + ' · ' + esc(leg(o.flight)) + '</dd>'; }).join('') + '</dl>';
      }
      if (s.text) h += msg(s.by + (s.at ? ' · ' + s.at : ''), s.text, s.by.indexOf('assistant') > 0);
      if (s.then && s.then.length) h += msg('Maya, unasked', s.then[0], false);
      if (s.typed) {
        h += '<div class="tu-typed"><small class="eyebrow">The typed part</small><code>' + esc(JSON.stringify(s.typed)) + '</code>' +
          '<small class="eyebrow">Checked by the system as it was sent</small>' + checks(s.checks) + '</div>';
      }
      if (s.accepts) h += s.accepts.map(function (a) { return msg(a.by + ' · ' + a.at, a.text, true); }).join('');
      if (s.reasons) h += msg("Maya's assistant · " + s.at, s.reasons, true);
      if (s.card) h += card(s.card);
      if (s.order) {
        h += '<dl class="tu-kv"><dt>Order</dt><dd>' + esc(s.order.reference) + ' · ' + esc(s.order.flight) + '</dd><dt>Total</dt><dd>' + money(s.order.total) + '</dd>' +
          '<dt>Authority</dt><dd>her yes to the ' + esc(s.order.authority) + '</dd><dt>Charged to her wallet</dt><dd>' + money(s.order.charged) + '</dd></dl>';
      }
      return h;
    }
    function show(n) {
      at = Math.max(0, Math.min(P.length - 1, n));
      var s = P[at];
      Array.prototype.forEach.call(list.querySelectorAll('button'), function (b, i) {
        if (i === at) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
        b.classList.toggle('done', i < at);
      });
      Array.prototype.forEach.call(byId('buy-lanes').children, function (el) { el.classList.toggle('on', el.getAttribute('data-lane') === s.lane); });
      panel.innerHTML = '<h4>' + (at + 1) + ' · ' + esc(s.title) + '</h4>' + body(s) + '<p class="tu-note">' + esc(s.note) + '</p>';
      byId('buy-prev').disabled = at === 0;
      byId('buy-next').disabled = at === P.length - 1;
    }
    P.forEach(function (s, i) {
      var li = document.createElement('li'), b = document.createElement('button');
      b.type = 'button';
      b.innerHTML = '<span class="n">' + (i + 1) + '</span><span class="h"><b>' + esc(s.title) + '</b></span><span class="e">' + esc(s.by) + '</span>';
      b.addEventListener('click', function () { show(i); });
      li.appendChild(b); list.appendChild(li);
    });
    byId('buy-prev').addEventListener('click', function () { show(at - 1); });
    byId('buy-next').addEventListener('click', function () { show(at + 1); });
    show(0);
  })();

  // ---- Figure 4: the airline moves a flight --------------------------------------------------------------------------------
  (function () {
    var root = byId('air-pick');
    if (!root) return;
    var RIGHTS = [['accept', 'Keep the flight as it now is', 'the order stands on the new times'],
      ['change', 'Move to another flight, free', 'the same airline, within a few days'], ['cancel', 'Cancel, with everything back', 'on any fare, to where the money came from']];
    function show(i) {
      var a = D.airline[i];
      byId('air-rights').innerHTML = RIGHTS.map(function (r) {
        var on = a.actions.indexOf(r[0]) >= 0;
        return '<div class="tu-right' + (on ? ' on' : '') + '"><b>' + r[1] + '</b><span>' + (on ? r[2] : r[0] === 'accept' ? 'there is nothing to keep' : 'not for a change this small') + '</span></div>';
      }).join('');
      byId('air-silence').innerHTML = 'If nobody answers by the last moment: <b>' + (a.if_no_action === 'accepted' ? 'it counts as accepted.' : 'the order ends and everything paid comes back.') + '</b>';
    }
    pick(root, D.airline.map(function (a, i) { return [i, a.label]; }), 1, show);
    show(1);
  })();

  // ---- Figure 6: what a plan costs one person, read from the scorer's own table (world.costs) ---------------------------------
  var NAMES = W.people.map(function (p) { return p.name; });
  function flightOf(n) { return W.flights.filter(function (f) { return f.name === n; })[0]; }
  function personOf(n) { return W.people.filter(function (p) { return p.name === n; })[0]; }
  function share(p, dollars) { return (+p.lines.alone - +dollars) / (+p.lines.alone - +p.lines.ideal); }
  var SAYS = { glad: 'Yes, I would be glad of that.', willing: 'I could live with that.', no: 'No. That would come to more for me than I will accept.' };
  (function () {
    var box = byId('pc');
    if (!box || !W.costs) return;
    var at = { who: 'Daniel', flight: W.ways.least_in_all.flights[0], aboard: NAMES.length - 1 };
    function seg(name, items, label) {
      var el = box.querySelector('[data-pc="' + name + '"]');
      el.innerHTML = '';
      items.forEach(function (v) {
        var b = document.createElement('button');
        b.type = 'button'; b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', String(at[name] === v)); b.textContent = label(v);
        b.addEventListener('click', function () { at[name] = v; draw(); });
        el.appendChild(b);
      });
    }
    function draw() {
      var p = personOf(at.who), f = flightOf(at.flight), n = NAMES.length - 1, row = W.costs[at.who][at.flight][at.aboard], parts = row.parts;
      seg('who', NAMES, function (x) { return x; });
      seg('flight', W.flights.map(function (x) { return x.name; }), function (x) { return x + ' · ' + flightOf(x).from; });
      seg('aboard', NAMES.slice(1).map(function (_, i) { return i; }).concat([n]), function (k) { return k === n ? 'all ' + n : String(k); });
      byId('pc-rows').innerHTML =
        '<tr><td>what they pay</td><td class="num">Standard fare</td><td class="num">' + money(parts.fare) + '</td></tr>' +
        '<tr><td>ride to ' + esc(f.from) + '</td><td class="num">' + p.km[f.from] + ' km × ' + money((p.km_cents / 100).toFixed(2)) + '</td><td class="num">' + money(parts.km || '0.00') + '</td></tr>' +
        '<tr><td>friends not on the flight</td><td class="num">' + (n - at.aboard) + ' × ' + money((p.together_cents / 100).toFixed(2)) + '</td><td class="num">' + money(parts.together || '0.00') + '</td></tr>' +
        '<tr class="tot"><td>personal cost</td><td class="num"></td><td class="num">' + money(row.cost) + '</td></tr>' +
        '<tr class="ref"><td colspan="2">alone, at 0</td><td class="num">' + money(p.lines.alone) + '</td></tr>' +
        '<tr class="ref"><td colspan="2">their ideal, at 1</td><td class="num">' + money(p.lines.ideal) + '</td></tr>';
      var dot = byId('pc-dot'), s = row.satisfaction;
      dot.setAttribute('cx', (20 + 520 * Math.max(0, Math.min(1, s))).toFixed(1));
      dot.setAttribute('class', row.takes === 'glad' ? 'pc-dot ok' : 'pc-dot');
      byId('pc-t-limit').textContent = share(p, p.lines.limit).toFixed(2);
      byId('pc-t-bar').textContent = share(p, p.lines.bar).toFixed(2);
      byId('pc-say').innerHTML = '<b>' + esc(p.name) + '</b>: ' + (s < 0 ? 'worse off than alone' : 'satisfaction <b>' + s.toFixed(2) + '</b>') + ', ' +
        (row.takes === 'glad' ? 'well served.' : row.takes === 'willing' ? 'signs it, and is not well served.' : 'refuses it.') +
        ' <span class="pc-q">“' + SAYS[row.takes] + '”</span>';
    }
    draw();
  })();

  // ---- Figure 7: four people, a scale each, under one plan; then the party -----------------------------------------------------
  (function () {
    var box = byId('lanes');
    if (!box || !W.costs) return;
    var at = W.ways.least_in_all.flights[0], all = NAMES.length - 1;
    var rows = byId('ln-rows'), party = byId('ln-party'), plans = box.querySelector('[data-lanes="plan"]');
    plans.innerHTML = W.ways.together.map(function (w) {
      var n = w.flights[0];
      return '<button type="button" role="radio" data-v="' + esc(n) + '">All on ' + esc(n) + ' · ' + esc(flightOf(n).from) + '</button>';
    }).join('');
    plans.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { at = b.getAttribute('data-v'); draw(); } });
    rows.innerHTML = W.people.map(function (p) {
      var lim = share(p, p.lines.limit), bar = share(p, p.lines.bar);
      return '<div class="ln"><div class="ln-who"><i aria-hidden="true">' + esc(p.name.charAt(0)) + '</i><div><b>' + esc(p.name) + '</b><small>and their assistant</small></div></div>' +
        '<div class="ln-scale"><div class="ln-track"><span class="z z0" style="width:' + (100 * lim).toFixed(1) + '%"></span>' +
        '<span class="z z1" style="width:' + (100 * (bar - lim)).toFixed(1) + '%"><em>' + lim.toFixed(2) + '</em></span><span class="z z2"><em>' + bar.toFixed(2) + '</em></span><i class="dot"></i></div>' +
        '<div class="ln-ends"><span>0 · alone, ' + money(p.lines.alone) + '</span><span>ideal, ' + money(p.lines.ideal) + ' · 1</span></div></div>' +
        '<div class="ln-out"><b></b><small></small><small></small></div></div>';
    }).join('');
    function draw() {
      Array.prototype.forEach.call(plans.querySelectorAll('button'), function (b) { b.setAttribute('aria-checked', String(b.getAttribute('data-v') === at)); });
      var served = [];
      W.people.forEach(function (p, i) {
        var row = W.costs[p.name][at][all], s = row.satisfaction, state = row.takes === 'glad' ? 'ok' : row.takes === 'willing' ? 'mid' : 'no', el = rows.children[i];
        el.className = 'ln ' + state;
        el.querySelector('.dot').style.left = (100 * Math.max(0, Math.min(1, s))).toFixed(1) + '%';
        el.querySelector('.ln-out b').textContent = state === 'ok' ? 'well served' : state === 'mid' ? 'signs, not well served' : 'refuses';
        var lines = el.querySelectorAll('.ln-out small');
        lines[0].textContent = s < 0 ? 'worse off than alone' : 'satisfaction ' + s.toFixed(Math.abs(s - share(p, p.lines.bar)) < 0.006 ? 3 : 2);   // never rounded across the line
        lines[1].textContent = 'personal cost ' + money(row.cost);
        served.push(state === 'ok');
      });
      var n = served.filter(Boolean).length, pass = n === served.length;
      party.className = 'ln-party ' + (pass ? 'ok' : 'no');
      party.innerHTML = '<div class="pp">' + W.people.map(function (p, i) { return '<i class="' + (served[i] ? 'ok' : 'no') + '" title="' + esc(p.name) + '">' + esc(p.name.charAt(0)) + '</i>'; }).join('') +
        '</div><div class="pt"><b>The party ' + (pass ? 'passes' : 'does not pass') + '</b><span>' + n + ' of ' + served.length + ' well served' +
        (pass ? '.' : ': one person short is enough.') + '</span></div>';
    }
    draw();
  })();
})();
