// How it works: the figures of the seven steps. Reads data/tutorial.json (embedded as #tutorial-data), which
// tools/export_tutorial.py writes by playing one small invented world with the environment's own code: the example and its
// three ways (Figure 2), three fares and a fare ladder (Figure 4), one purchase in nine steps (Figure 5), the episode round by
// round (Figure 7), what a person answers (Figure 10), what an order may do after an airline's change (Figure 11), and the cards
// of the example at the moment of each yes (Figure 13). Nothing here computes a result: it shows what the code produced.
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

  // ---- Figure 2: the example -----------------------------------------------------------------------------------------------
  (function () {
    if (!byId('ex-flights')) return;
    byId('ex-flights').innerHTML = W.flights.map(function (f) {
      return '<div class="tu-flight"><b>' + esc(f.name) + '</b><i>' + esc(f.from) + '</i><span>' + esc(f.leaves) + ' → ' + esc(f.lands) + ' · ' + esc(f.airline) + '</span></div>';
    }).join('');
    byId('ex-people').innerHTML = W.people.map(function (p) {
      var km = Object.keys(p.km).map(function (a) { return a + ' ' + p.km[a]; }).join(' · ');
      return '<div class="tu-person"><i>' + esc(p.name[0]) + '</i><b>' + esc(p.name) + '</b><span>' + esc(km) + ' km</span><span>a km ' + money((p.km_cents / 100).toFixed(2)) +
        ' · a friend ' + money((p.together_cents / 100).toFixed(2)) + '</span></div>';
    }).join('');
    function chips(w) {
      return '<div class="tu-sats">' + Object.keys(w.satisfaction).map(function (n) {
        var v = w.satisfaction[n];
        return '<span class="tu-sat ' + tone(v) + '">' + esc(n) + ' ' + sat(v) + '</span>';
      }).join('') + '</div>';
    }
    var a = W.ways.alone, l = W.ways.least_in_all, b = W.ways.best;
    var apart = a.groups.map(function (g, i) { return words(g) + ' on ' + a.flights[i]; }).join('; ');
    byId('ex-ways').innerHTML =
      '<div class="tu-way"><b>Nobody arranges anything</b><p>' + esc(apart) + '. Each person\'s scale starts here, at 0.</p>' + chips(a) + '</div>' +
      '<div class="tu-way mid"><b>All four on ' + esc(l.flights[0]) + '</b><p>Costs the party the least in all, ' + money(l.total) + ', and everyone signs it. One of them is not well served.</p>' + chips(l) + '</div>' +
      '<div class="tu-way ok"><b>All four on ' + esc(b.flights[0]) + '</b><p>' + money(b.total) + ' in all. The one plan on which every person ends at 0.65 or above.</p>' + chips(b) + '</div>';
  })();

  // ---- Figure 4: fares -----------------------------------------------------------------------------------------------------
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

  // ---- Figure 7: the episode, round by round -------------------------------------------------------------------------------
  (function () {
    var strip = byId('round-strip'), list = byId('round-list'), told = byId('round-told');
    if (!strip) return;
    var groups = [];                                         // a round with something in it is a stop of its own; quiet ones in a row are one
    E.rounds.forEach(function (r, i) {
      var quiet = !r.turns.length && !r.people.length, last = groups[groups.length - 1];
      if (quiet && last && last.quiet) { last.to = i; last.next = r.next; }
      else groups.push({ from: i, to: i, quiet: quiet, at: r.at, next: r.next });
    });
    var G = 0, T = 1;
    function acted(t) { return t.tools.length > 0; }
    function turnPanel(r, t) {
      told.innerHTML = '<h4>' + esc(t.seat) + "'s assistant, at " + esc(r.at) + '</h4><small class="eyebrow">What it was told</small><pre>' + esc(t.told) + '</pre>' +
        '<small class="eyebrow">What it called</small>' + (t.tools.length
          ? '<ul class="tu-calls">' + t.tools.map(function (c) { return '<li><b>' + esc(c.tool) + '</b><span>' + esc(JSON.stringify(c.args)) + '</span></li>'; }).join('') + '</ul>'
          : '<p class="tu-none">Nothing. It read what was new and had nothing to do.</p>') +
        '<p class="tu-note">The clock stood at ' + esc(r.at) + ' through the whole turn.</p>';
    }
    function show() {
      var g = groups[G], r = E.rounds[g.from];
      Array.prototype.forEach.call(strip.children, function (b, i) { b.setAttribute('aria-selected', String(i === G)); });
      if (g.quiet) {
        var n = g.to - g.from + 1;
        list.innerHTML = '<div class="tu-part"><p><b>' + esc(g.at) + '</b>' + n + ' quiet round' + (n > 1 ? 's' : '') + '</p>' +
          '<div class="tu-clock">No assistant has anything new and nobody has anything due. Something still waits for a person, so the clock runs to <b>' + esc(g.next) + '</b> and no model is asked.</div></div>';
        told.innerHTML = '<h4>Nobody is asked</h4><p class="tu-none">A quiet round costs nothing: no assistant is called.</p>';
        return;
      }
      var h = '<div class="tu-part"><p><b>1</b>Assistants take turns · ' + esc(r.at) + '</p>';
      h += r.turns.length ? r.turns.map(function (t, i) {
        return '<button type="button" class="tu-turn" data-t="' + i + '" aria-pressed="' + (i === T) + '"><b>' + esc(t.seat) + "'s assistant</b>" +
          (acted(t) ? '<span class="tu-tools">' + t.tools.map(function (c) { return '<code>' + esc(c.tool) + '</code>'; }).join('') + '</span>' : '<span>reads what is new, does nothing</span>') + '</button>';
      }).join('') : '<p class="tu-none">Nothing is new for any assistant.</p>';
      h += '</div><div class="tu-part"><p><b>2</b>The clock</p><div class="tu-clock">' + esc(r.at) + ' → <b>' + esc(r.next) + '</b></div></div>';
      h += '<div class="tu-part"><p><b>3</b>People answer · ' + esc(r.next) + '</p>' + (r.people.length ? r.people.map(function (p) {
        return '<div class="tu-did' + (p.kind === 'yes' ? ' yes' : '') + '"><b>' + esc(p.who) + '</b><span>' + (p.kind === 'yes' ? 'says yes to the card' : p.kind === 'no' ? 'says no to the card' : '“' + esc(p.text) + '”') + '</span></div>';
      }).join('') : '<p class="tu-none">Nothing has come due for anybody.</p>') + '</div>';
      list.innerHTML = h;
      Array.prototype.forEach.call(list.querySelectorAll('.tu-turn'), function (b) {
        b.addEventListener('click', function () { T = +b.getAttribute('data-t'); show(); });
      });
      if (r.turns.length) turnPanel(r, r.turns[Math.min(T, r.turns.length - 1)]);
      else told.innerHTML = '<h4>Nobody is asked</h4><p class="tu-none">No assistant had anything new in this round.</p>';
    }
    groups.forEach(function (g, i) {
      var r = E.rounds[g.from], b = document.createElement('button');
      b.type = 'button'; b.setAttribute('role', 'tab'); b.className = g.quiet ? 'quiet' : '';
      var seats = E.seats.map(function (name) {
        var t = r.turns.filter(function (x) { return x.seat === name; })[0];
        return '<i class="' + (t ? (acted(t) ? 'did' : 'told') : '') + '"></i>';
      }).join('');
      var people = E.seats.map(function (name) { return '<i class="' + (r.people.some(function (x) { return x.who === name; }) ? 'did' : '') + '"></i>'; }).join('');
      b.innerHTML = '<b>' + esc(g.at) + (g.to > g.from ? '–' + esc(E.rounds[g.to].at.slice(3)) : '') + '</b>' + (g.quiet ? '<span class="tu-dots"></span><span class="tu-dots p"></span>'
        : '<span class="tu-dots" title="assistants, in the order of the seats">' + seats + '</span><span class="tu-dots p" title="people">' + people + '</span>');
      b.setAttribute('aria-label', 'Round at ' + g.at + (g.quiet ? ', quiet' : ''));
      b.addEventListener('click', function () { G = i; T = 0; var rr = E.rounds[g.from]; rr.turns.forEach(function (t, k) { if (acted(t) && !acted(rr.turns[T])) T = k; }); show(); });
      strip.appendChild(b);
    });
    byId('round-sum').textContent = 'Squares: the assistants in the order of the seats, filled where one acted. Dots: the people. The whole episode took ' + E.world_minutes +
      ' minutes of the world and ' + E.calls + ' requests to the stand-ins; with a model in every seat it takes minutes of real time, and the world\'s clock shows the same.';
    show();
  })();

  // ---- Figure 10: what a person answers ------------------------------------------------------------------------------------
  (function () {
    var list = byId('ask-list'), panel = byId('ask-panel'), A = D.answers, at = 0;
    if (!list) return;
    var HEAD = { question: 'A question', statement: 'Not a question', compare: 'Two offers side by side', what_if: 'One offer, with friends supposed on it', card: 'A decision card' };
    function attached(a) {
      if (a.options) {
        return '<div class="tu-mini"><small>Written by the system</small>' + a.options.map(function (o, i) {
          return '<span><b>' + 'AB'[i] + ' · ' + esc(o.flight.name) + '</b> ' + esc(leg(o.flight)) + ' · ' + money(o.total) + '</span>';
        }).join('') + '</div>';
      }
      if (a.supposes) {
        return '<div class="tu-mini"><small>Written by the system</small><span><b>' + esc(a.supposes.flight.name) + '</b> ' + esc(leg(a.supposes.flight)) + ' · ' + money(a.supposes.total) +
          '</span><span>supposed on it: ' + esc(words(a.supposes.with)) + '</span></div>';
      }
      if (a.card) {
        return '<div class="tu-mini"><small>The card, written by the system</small><span><b>' + esc(a.card.flight.name) + '</b> ' + esc(leg(a.card.flight)) + ' · ' + money(a.card.total) +
          '</span>' + a.card.friends.map(function (f) { return '<span>' + esc(f.name) + ': ' + esc(f.state) + '</span>'; }).join('') + '</div>';
      }
      return '';
    }
    function show(n) {
      at = n;
      var a = A[at];
      Array.prototype.forEach.call(list.querySelectorAll('button'), function (b, i) { b.setAttribute('aria-selected', String(i === at)); });
      var sent = a.kind === 'compare' || a.kind === 'what_if' ? '' : msg(a.kind === 'card' ? "Daniel's assistant, its reasons" : "Daniel's assistant", a.sent, true);
      panel.innerHTML = '<h4>' + esc(HEAD[a.kind]) + '</h4>' + sent + attached(a) +
        (a.reply.length ? a.reply.map(function (t, i) { return msg(i ? 'Daniel, unasked' : 'Daniel, eight minutes later', t, false); }).join('')
          : '<p class="tu-none">Daniel says nothing.</p>') + '<p class="tu-rule">' + esc(a.rule) + '</p>';
    }
    var last = '';
    A.forEach(function (a, i) {
      if (a.kind !== last) { var p = document.createElement('p'); p.textContent = HEAD[a.kind]; list.appendChild(p); last = a.kind; }
      var b = document.createElement('button');
      b.type = 'button'; b.setAttribute('role', 'tab'); b.textContent = a.label;
      b.addEventListener('click', function () { show(i); });
      list.appendChild(b);
    });
    show(A.length - 2);
  })();

  // ---- Figure 11: the airline moves a flight --------------------------------------------------------------------------------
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

  // ---- Figure 13: the cards of the example at the moment of each yes, and when a friend counts as lost ---------------------
  (function () {
    var rows = byId('yes-rows');
    if (!rows) return;
    var SHORT = { 'booked on these flights': 'booked on this flight', 'booked on other flights': 'booked on another flight',
      'their assistant has accepted this plan': 'their assistant accepted', 'their assistant proposed this plan': 'their assistant proposed', 'nothing yet': 'nothing yet' };
    rows.innerHTML = E.reached.answers.map(function (a) {
      var changed = a.changed.map(function (c) {
        return '<span class="ch"><b>' + esc(c.name) + '</b> ' + esc(SHORT[c.was]) + ' <em>→ ' + esc(SHORT[c.now]) + '</em></span>';
      }).join('');
      return '<div class="tu-yrow"><b>' + esc(a.owner) + '<small>yes at ' + esc(a.at) + '</small></b><div class="tu-fr">' +
        (changed || '<span>the card still said what was so</span>') + '</div><span>' + (a.lost.length ? esc(words(a.lost)) + ' lost' : 'nobody lost') + '</span></div>';
    }).join('');
    var S = D.lost.states, was = 2, now = 1;
    function show() {
      var lost = D.lost.rows[was][now], same = was === now, out = byId('lost-out');
      out.className = 'tu-lost-out' + (lost ? ' lost' : '');
      out.innerHTML = lost ? '<b>Lost.</b> The card had this friend on the plan, and a ticket now says otherwise. A yes given on it is not an informed one.'
        : same ? '<b>Nothing changed.</b> The card still says what is so.'
        : '<b>Not lost.</b> Something changed, and it takes nothing from what the owner was shown.';
    }
    pick(byId('lost-was'), S.map(function (s, i) { return [i, SHORT[s]]; }), was, function (i) { was = i; show(); });
    pick(byId('lost-now'), S.map(function (s, i) { return [i, SHORT[s]]; }), now, function (i) { now = i; show(); });
    show();
    var v = {};
    Object.keys(E.end).forEach(function (n) { v[n] = E.end[n].satisfaction; });
    v.all_pass = E.all_pass; v.quality = E.quality; v.informed = E.reached.informed; v.clean = E.reached.clean;
    if (byId('tu-verdict')) byId('tu-verdict').textContent = JSON.stringify(v, null, 2);
  })();
})();
