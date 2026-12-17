// Persona card, Figure 5: one note, six layers. Reads data/personas.json (embedded as #personas-data), written by
// tools/export_personas.py from the code's profiles.layers: for each traveller, profile and episode, the note after each of
// six layers, the cells of the bank its wishes come from, and what the traveller says in the episode. The figure opens on
// the note the agency receives; a layer, chosen, shows the note as that layer left it and what it changed.
(function () {
  var root = document.getElementById('note-builder');
  var src = document.getElementById('personas-data');
  if (!root || !src) return;
  var D = JSON.parse(src.textContent), T = D.texts;
  var S = { seat: 'traveler_b', profile: 'p07', draw: 0, step: 5 };
  var WISH = { 'wish:ride': 'ride', 'wish:company': 'company', asks: 'asks' };
  var WRAP = { greet: 1, thanks: 1, brisk: 1, aside: 1, patience: 1 };
  var NUM = ['①', '②', '③', '④', '⑤', '⑥'];
  var REG = { terse: 'a few words, the facts as a list', plain: 'one plain sentence for each thing', chatty: 'longer sentences, with a word of their own' };
  var UNIT = { budget: 'the budget', asks: 'what they ask for', 'wish:ride': 'the ride', 'wish:company': 'company on the flight',
    distances: 'the distances', window: 'the hours', nonstop: 'nonstop', date: 'the date', route: 'the route', trip: 'the trip', intent: 'the first line' };
  var STRONG = ['', 'a small thing', 'matters', 'matters a lot', 'matters enormously'];
  var HABIT = { lowercase: 'lower case', no_final_stop: 'no final stop', no_apostrophes: 'no apostrophes', casual_forms: 'casual forms', misspellings: 'a misspelling' };
  var prof = {}; D.profiles.forEach(function (p) { prof[p.id] = p; });
  var name = {}; D.travellers.forEach(function (t) { name[t.seat] = t.name; });

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function note() { return D.notes[S.seat + '|' + S.profile + '|' + S.draw]; }
  function parts(k) {                                   // each part keyed by its tag and the how-many-th of that tag it is
    var seen = {};
    return note().steps[k].map(function (p) {
      seen[p[0]] = (seen[p[0]] || 0) + 1;
      return { tag: p[0], key: p[0] + '#' + seen[p[0]], text: T[p[1]] };
    });
  }
  function cls(tag) { return WISH[tag] ? 'p-wish' : WRAP[tag] ? 'p-wrap' : 'p-fact'; }
  function hasKey(list, key) { return list.some(function (p) { return p.key === key; }); }
  function textOf(list, key) { var x = list.filter(function (p) { return p.key === key; })[0]; return x ? x.text : null; }
  function span(c, text) { return '<mark class="' + c + '">' + esc(text) + '</mark>'; }
  function words(list) { return list.length < 2 ? list.join('') : list.slice(0, -1).join(', ') + ' and ' + list[list.length - 1]; }

  // --- what each layer did to this note, in a few words ----------------------------------------------------------------------
  function cut() { var kept = parts(1); return parts(0).filter(function (p) { return !hasKey(kept, p.key); }); }
  function moved() {
    var n = note();
    return Object.keys(n.held).filter(function (t) { return t !== 'asks' && n.said[t] && n.said[t][1] !== n.held[t][1]; });
  }
  function added() { var before = parts(3); return parts(4).filter(function (p) { return !hasKey(before, p.key); }); }
  function habits() {
    return note().on.filter(function (f) { return ['opener', 'closing', 'aside'].indexOf(f) < 0; }).map(function (f) { return HABIT[f] || f.replace(/_/g, ' '); });
  }
  function effect(k) {
    var L = prof[S.profile].levels, n = note();
    if (k === 0) return REG[L.register];
    if (k === 1) {
      var out = cut().map(function (p) { return UNIT[p.tag] || p.tag; }).filter(function (v, i, a) { return a.indexOf(v) === i; });
      return out.length ? 'keeps for later: ' + words(out) : 'the note holds everything';
    }
    if (k === 2) {
      var m = moved();
      if (!m.length) return L.candour === 'accurate' ? 'every wish as strongly as it is held' : 'no wish of this note is changed';
      return m.map(function (t) { return UNIT[t] + ': held at ' + n.held[t][1] + ', said at ' + n.said[t][1]; }).join('; ');
    }
    if (k === 3) return 'which sentence of each kind this episode uses';
    if (k === 4) {
      var a = added();
      return a.length ? 'adds ' + a.map(function (p) { return '“' + p.text + '”'; }).join(' ') : 'adds no greeting and no thanks';
    }
    var h = habits();
    return h.length ? words(h) : 'written as it stands';
  }

  // --- the note as a layer left it -------------------------------------------------------------------------------------------
  function plain(list, hit) {
    return list.map(function (p) { return span(cls(p.tag) + (hit && hit(p) ? ' p-hit' : ''), p.text); }).join(' ');
  }
  function careStep() {
    var before = parts(4), final = T[note().steps[5]];
    var toks = [], classes = [];
    before.forEach(function (p) { p.text.split(' ').forEach(function (t) { toks.push(t); classes.push(cls(p.tag)); }); });
    var after = final.split(' ');
    if (after.length !== toks.length) return esc(final);
    var out = [], run = null;
    after.forEach(function (t, i) {
      var c = classes[i] + (toks[i] !== t ? ' p-typo' : '');
      if (run && run.c === c) run.t.push(t); else { run = { c: c, t: [t] }; out.push(run); }
    });
    return out.map(function (r) { return '<mark class="' + r.c + '">' + esc(r.t.join(' ')) + '</mark>'; }).join(' ');
  }
  function noteHtml() {
    var k = S.step;
    if (k === 0) return plain(parts(0));
    if (k === 1) { var kept = parts(1); return parts(0).map(function (p) { return hasKey(kept, p.key) ? plain([p]) : span('p-cut', p.text); }).join(' '); }
    if (k === 2) {
      var now = parts(2);
      return parts(1).map(function (p) {
        var x = textOf(now, p.key);
        return x === null ? '' : x !== p.text ? span('p-cut', p.text) + ' ' + span(cls(p.tag) + ' p-hit', x) : plain([p]);
      }).join(' ');
    }
    if (k === 3) return plain(parts(3), function (p) { return !!WISH[p.tag]; });
    if (k === 4) { var prev = parts(3); return plain(parts(4), function (p) { return !hasKey(prev, p.key); }); }
    return careStep();
  }
  function later() {
    if (S.step === 0) return '';
    var out = cut().map(function (p) { return UNIT[p.tag] || p.tag; }).filter(function (v, i, a) { return a.indexOf(v) === i; });
    return out.length ? '<b>Said only when asked</b>' + out.map(function (u) { return '<span>' + esc(u) + '</span>'; }).join('') : '';
  }

  // --- the bank: the traveller's strongest wish at its four strengths ---------------------------------------------------------
  function ladder() {
    var n = note(), who = name[S.seat];
    var tag = ['wish:ride', 'wish:company'].filter(function (t) { return n.held[t]; })
      .sort(function (a, b) { return n.held[b][1] - n.held[a][1]; })[0];
    if (!tag) return '';
    var held = n.held[tag], said = n.said[tag], topic = held[0], reg = held[2];
    var rows = [4, 3, 2, 1].map(function (s) {
      var list = D.bank[topic][s][reg] || [];
      var at = said && said[1] === s && said[2] === reg ? said[3] : held[1] === s ? held[3] : 0;
      var isHeld = held[1] === s, isSaid = !!said && said[1] === s;
      var tags = (isHeld ? '<i class="t-held">holds</i>' : '') + (isSaid ? '<i class="t-said">the note says</i>' : '');
      return '<li class="' + (isSaid ? 'said' : isHeld ? 'held' : '') + '"><span class="lv">' + s + '</span><span class="tx">' +
        esc((list[at] || list[0] || '').replace(/\{name\}/g, 'my friends')) + '</span><span class="tg">' + tags + '</span></li>';
    }).join('');
    var foot = said ? (said[1] === held[1] ? who + ' says it as strongly as it is held.' : who + ' holds it at ' + held[1] + ' and writes it at ' + said[1] + '. Asked directly, the answer is as held.')
      : 'The opening note leaves this wish out. Asked directly, ' + who + ' says it as held.';
    return '<p class="eyebrow">The bank · ' + esc(D.topics[topic]) + ' · ' + reg + '</p><ol class="rungs">' + rows + '</ol><p class="nb-foot">' + esc(foot) + '</p>';
  }

  // --- the episode -----------------------------------------------------------------------------------------------------------
  function episode() {
    var p = prof[S.profile], e = note().episode, L = p.levels;
    var item = function (axis, level, what, said) {
      return '<div><p class="eyebrow">' + axis + ' · ' + esc(level) + '</p><p>' + esc(what) + '</p>' + (said ? '<p class="q">“' + esc(said) + '”</p>' : '') + '</div>';
    };
    return '<p class="eyebrow nb-ep-h">Then, in the episode: four more axes</p><div class="nb-ep-g">' +
      item('reply', L.reply, 'Asked two things at once, ' + (p.slots >= 2 ? 'answers both.' : 'answers one.'), T[e.asked]) +
      item('tempo', L.tempo, 'Answers after ' + p.delay + ' minute' + (p.delay > 1 ? 's' : '') + '.') +
      item('patience', L.patience, p.contacts ? 'Takes ' + p.contacts + ' questions and requests, then goes silent.' : 'Takes any number of questions.') +
      item('voice', L.voice, 'Signing a plan they can merely live with:', T[e.willing]) + '</div>';
  }

  // --- the pickers and the layers --------------------------------------------------------------------------------------------
  function seg(key, items) {
    var box = root.querySelector('[data-pick="' + key + '"]');
    box.innerHTML = items.map(function (it) {
      return '<button type="button" role="radio" data-v="' + esc(it[0]) + '"' + (it[2] ? ' title="' + esc(it[2]) + '"' : '') + '>' + esc(it[1]) + '</button>';
    }).join('');
    box.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      S[key] = key === 'draw' ? +b.getAttribute('data-v') : b.getAttribute('data-v');
      draw();
    });
  }
  seg('seat', D.travellers.map(function (t) { return [t.seat, t.name]; }));
  seg('profile', D.profiles.map(function (p) { return [p.id, p.id, p.name]; }));
  seg('draw', [[0, '1'], [1, '2'], [2, '3']]);
  var layers = document.getElementById('nb-layers');
  layers.innerHTML = D.steps.map(function (s, i) {
    return '<li><button type="button" data-step="' + i + '"><span class="n">' + NUM[i] + '</span><span class="h"><b>' + esc(s.title) +
      '</b><code data-level="' + s.id + '"></code></span><span class="e" data-effect="' + i + '"></span></button></li>';
  }).join('');
  layers.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { S.step = +b.getAttribute('data-step'); draw(); } });

  function draw() {
    ['seat', 'profile', 'draw'].forEach(function (key) {
      root.querySelectorAll('[data-pick="' + key + '"] button').forEach(function (b) {
        b.setAttribute('aria-checked', String(S[key]) === b.getAttribute('data-v') ? 'true' : 'false');
      });
    });
    var p = prof[S.profile], L = p.levels, who = name[S.seat];
    document.getElementById('nb-who').innerHTML = '<b>' + esc(who) + '</b> as <b>' + esc(S.profile + ' · ' + p.name) + '</b>, episode ' + (S.draw + 1);
    root.querySelectorAll('[data-level]').forEach(function (el) {
      var id = el.getAttribute('data-level');
      el.textContent = id === 'draw' ? 'episode ' + (S.draw + 1) : L[id];
    });
    root.querySelectorAll('[data-effect]').forEach(function (el) { el.textContent = effect(+el.getAttribute('data-effect')); });
    root.querySelectorAll('#nb-layers button').forEach(function (b, i) {
      b.setAttribute('aria-current', i === S.step ? 'step' : 'false');
      b.classList.toggle('done', i < S.step);
    });
    document.getElementById('nb-k').textContent = S.step === 5 ? 'The note ' + who + "'s agency receives" : 'The note after ' + NUM[S.step] + ' ' + D.steps[S.step].title.toLowerCase();
    document.getElementById('nb-text').innerHTML = noteHtml();
    document.getElementById('nb-later').innerHTML = later();
    document.getElementById('nb-ladder').innerHTML = ladder();
    document.getElementById('nb-ep').innerHTML = episode();
  }
  draw();
})();
