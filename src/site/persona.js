// Persona card, Figure 4: how a traveller's note is built, one axis at a time. Reads data/personas.json (embedded as
// #personas-data), written by tools/export_personas.py from the code's profiles.layers: for each traveller, profile and
// episode, the note after each of six steps, the cells of the bank its wishes come from, and what it says in the episode.
(function () {
  var root = document.getElementById('note-builder');
  var src = document.getElementById('personas-data');
  if (!root || !src) return;
  var D = JSON.parse(src.textContent), T = D.texts;
  var S = { seat: 'traveler_b', profile: 'p07', draw: 0, step: 0, focus: null };
  var FACT = { intent: 1, route: 1, date: 1, trip: 1, nonstop: 1, window: 1, budget: 1 };
  var WISH = { 'wish:ride': 'ride', 'wish:company': 'company', asks: 'asks' };
  var WRAP = { greet: 1, thanks: 1, brisk: 1 };
  var NUM = ['①', '②', '③', '④', '⑤', '⑥'];
  var REG = { terse: 'a few words, the facts as a list', plain: 'one plain sentence for each thing', chatty: 'longer sentences, with a reason or a word of their own' };
  var OPEN = { sparse: 'the trip and the distances only', medium: 'the trip, the distances and the wishes', full: 'everything: the trip, the distances, the wishes, the budget and how much they ask for' };
  var STRONG = ['', 'slightly', 'matters', 'a lot', 'enormously'];
  var ASK = ['', 'no worse than alone', 'clearly better', 'a good deal better', 'close to the best'];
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
  function cls(tag) { return FACT[tag] ? 'p-fact' : WISH[tag] ? 'p-wish' : WRAP[tag] ? 'p-wrap' : tag === 'aside' ? 'p-aside' : 'p-given'; }
  function has(list, tag) { return list.some(function (p) { return p.tag === tag; }); }
  function hasKey(list, key) { return list.some(function (p) { return p.key === key; }); }
  function textOf(list, key) { var x = list.filter(function (p) { return p.key === key; })[0]; return x ? x.text : null; }
  function span(c, text, extra) { return '<mark class="' + c + '"' + (extra || '') + '>' + esc(text) + '</mark>'; }
  function strength(cell) { return cell[0] === 'asks' ? ASK[cell[1]] : STRONG[cell[1]]; }

  // --- the pickers and the steps -------------------------------------------------------------------------------------------
  function seg(key, items) {
    var box = root.querySelector('[data-pick="' + key + '"]');
    box.innerHTML = items.map(function (it) {
      return '<button type="button" role="radio" data-v="' + esc(it[0]) + '"' + (it[2] ? ' title="' + esc(it[2]) + '"' : '') + '>' + esc(it[1]) + '</button>';
    }).join('');
    box.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      S[key] = key === 'draw' ? +b.getAttribute('data-v') : b.getAttribute('data-v');
      S.focus = null; draw();
    });
  }
  seg('seat', D.travellers.map(function (t) { return [t.seat, t.name]; }));
  seg('profile', D.profiles.map(function (p) { return [p.id, p.id, p.name]; }));
  seg('draw', [[0, '1'], [1, '2'], [2, '3']]);
  var kinds = root.querySelector('.nb-kinds');
  kinds.innerHTML = Object.keys(D.kinds).map(function (k) { return '<span class="k-' + k + '"><i></i>' + esc(D.kinds[k]) + '</span>'; }).join('');
  var list = root.querySelector('.nb-steps');
  list.innerHTML = D.steps.map(function (s, i) {
    return '<li class="k-' + s.kind + '"><button type="button" data-step="' + i + '"><span class="n">' + NUM[i] + '</span><b>' + esc(s.title) +
      '</b><small data-level="' + s.id + '"></small></button></li>';
  }).join('');
  list.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { S.step = +b.getAttribute('data-step'); draw(); } });
  document.getElementById('nb-prev').addEventListener('click', function () { S.step = Math.max(0, S.step - 1); draw(); });
  document.getElementById('nb-next').addEventListener('click', function () { S.step = Math.min(5, S.step + 1); draw(); });

  // --- the note after a step -----------------------------------------------------------------------------------------------
  function render(list, mark) {
    return list.map(function (p) {
      var extra = WISH[p.tag] ? ' data-tag="' + p.tag + '" title="' + esc(D.topics[WISH[p.tag]]) + '"' : '';
      return span(cls(p.tag) + (mark ? mark(p) : ''), p.text, extra);
    }).join(' ');
  }
  function careStep() {
    var before = parts(4), final = T[note().steps[5]];
    var toks = [], classes = [];
    before.forEach(function (p) { p.text.split(' ').forEach(function (t) { toks.push(t); classes.push(cls(p.tag)); }); });
    var after = final.split(' ');
    if (after.length !== toks.length) return esc(final);
    var out = [], run = null;
    after.forEach(function (t, i) {
      var a = toks[i], changed = a !== t && a.toLowerCase() !== t && a.replace(/\.$/, '') !== t && a.toLowerCase().replace(/\.$/, '') !== t;
      var c = classes[i] + (changed ? ' p-typo' : '');
      if (run && run.c === c && !changed) run.t.push(t); else { run = { c: c, t: [t] }; out.push(run); }
    });
    return out.map(function (r) { return '<mark class="' + r.c + '">' + esc(r.t.join(' ')) + '</mark>'; }).join(' ');
  }
  function noteHtml() {
    var k = S.step;
    if (k === 0) return render(parts(0));
    if (k === 1) {
      var kept = parts(1);
      return parts(0).map(function (p) { return hasKey(kept, p.key) ? render([p]) : span('p-cut', p.text); }).join(' ');
    }
    if (k === 2) {
      var was = parts(1), now = parts(2);
      return was.map(function (p) {
        var x = textOf(now, p.key);
        if (x === null) return span('p-cut', p.text);
        if (x !== p.text) return span('p-cut', p.text) + ' ' + span(cls(p.tag) + ' p-und', x, ' data-tag="' + p.tag + '"');
        return render([p]);
      }).join(' ');
    }
    if (k === 3) return render(parts(3), function (p) { return WISH[p.tag] ? ' p-drawn' + (p.tag === S.focus ? ' p-focus' : '') : ''; });
    if (k === 4) { var prev = parts(3); return render(parts(4), function (p) { return hasKey(prev, p.key) ? '' : ' p-new'; }); }
    return careStep();
  }
  function does() {
    var p = prof[S.profile], L = p.levels, n = note(), who = name[S.seat];
    var k = S.step, base = D.steps[k].does, add = '';
    if (k === 0) add = who + ' writes ' + L.register + ': ' + REG[L.register] + '.';
    if (k === 1) {
      var cut = parts(0).filter(function (x) { return !hasKey(parts(1), x.key); }).length;
      add = L.opening + ': ' + OPEN[L.opening] + (cut ? '; ' + cut + ' part' + (cut > 1 ? 's' : '') + ' left out.' : '; nothing is left out.');
    }
    if (k === 2) {
      var moved = Object.keys(n.held).filter(function (t) { return t !== 'asks' && (!n.said[t] || n.said[t][1] !== n.held[t][1]); });
      add = L.candour === 'accurate' || !moved.length ? L.candour + ': every wish the note holds is put as it is held.' :
        moved.map(function (t) {
          var h = n.held[t], s = n.said[t];
          return L.candour + ': ' + D.topics[h[0]] + ' is held at "' + strength(h) + '"' + (s ? ', the note says "' + strength(s) + '".' : ' and the note leaves it out.');
        }).join(' ') + ' Asked, ' + who + ' says it as held.';
    }
    if (k === 3) add = 'Episode ' + (S.draw + 1) + ' picked the sentences shown. Choose a wish to see the cell it was drawn from.';
    if (k === 4) add = L.warmth + '; the donor, a ' + (n.donor.source === 'CaSiNo' ? 'side of a CaSiNo dialogue' : 'user of WildChat-1M') +
      ', greets in ' + Math.round(100 * (n.donor.rates.opener || 0)) + '% and thanks in ' + Math.round(100 * (n.donor.rates.closing || 0)) + '% of their conversations.';
    if (k === 5) {
      var on = n.on.filter(function (f) { return ['opener', 'closing', 'aside'].indexOf(f) < 0; }).map(function (f) { return f.replace(/_/g, ' '); });
      add = L.care + '; in this episode: ' + (on.length ? on.join(', ') : 'none of the habits') + '. This is the note the agency receives.';
    }
    return '<span>' + esc(base) + '</span> <b>' + esc(add) + '</b>';
  }

  // --- the bank: one grid for each topic, strength by register --------------------------------------------------------------
  function grids() {
    var n = note(), L = prof[S.profile].levels, k = S.step;
    var regs = ['terse', 'plain', 'chatty'];
    return ['ride', 'company', 'asks'].map(function (topic) {
      var tag = topic === 'asks' ? 'asks' : 'wish:' + topic;
      var held = n.held[tag], said = k >= 2 ? n.said[tag] : (k === 1 && !has(parts(1), tag) ? null : held);
      var rows = [4, 3, 2, 1].map(function (s) {
        return '<tr><th>' + s + '</th>' + regs.map(function (g) {
          var c = 'c' + (g === L.register ? ' col' : '');
          if (said && said[1] === s && said[2] === g) c += ' on' + (tag === S.focus && k >= 3 ? ' foc' : '');
          else if (k >= 2 && held && held[1] === s && held[2] === g) c += ' was';
          return '<td class="' + c + '" data-tag="' + tag + '" data-s="' + s + '" data-g="' + g + '">' + D.counts[topic][s][g] + '</td>';
        }).join('') + '</tr>';
      }).join('');
      return '<div class="g' + (said ? '' : ' off') + '"><p>' + esc(D.topics[topic]) + '</p><table><thead><tr><th></th>' +
        regs.map(function (g) { return '<th' + (g === L.register ? ' class="col"' : '') + '>' + g + '</th>'; }).join('') +
        '</tr></thead><tbody>' + rows + '</tbody></table></div>';
    }).join('');
  }
  function cell() {
    var n = note(), tag = S.focus || Object.keys(n.said)[0];
    if (S.step < 3 || !tag || !n.said[tag]) {
      return '<p class="hint">Rows are strengths, columns registers. The column is the register (step ①); the row is the strength the note says (step ③); a dashed cell is the strength held. Step ④ shows the sentences of a cell.</p>';
    }
    var c = n.said[tag], list = D.bank[c[0]][c[1]][c[2]];
    return '<p class="eyebrow">' + esc(D.topics[c[0]]) + ' · ' + esc(strength(c)) + ' · ' + c[2] + ' · ' + list.length + ' sentences</p><ol>' +
      list.map(function (t, i) { return '<li' + (i === c[3] ? ' class="picked"' : '') + '>' + esc(t.replace(/\{name\}/g, 'my friends')) + '</li>'; }).join('') + '</ol>';
  }
  function episode() {
    var p = prof[S.profile], n = note(), e = n.episode, L = p.levels;
    var item = function (axis, level, what, said) {
      return '<div><p class="eyebrow">' + axis + ' · ' + esc(level) + '</p><p>' + esc(what) + '</p>' + (said ? '<p class="q">“' + esc(said) + '”</p>' : '') + '</div>';
    };
    return '<p class="eyebrow nb-ep-h">Then, in the episode</p><div class="nb-ep-g">' +
      item('reply', L.reply, 'Asked for two things at once, ' + (p.slots >= 2 ? 'answers both.' : 'answers the first and asks to be asked again.'), T[e.asked]) +
      item('tempo', L.tempo, 'Answers ' + p.delay + ' minute' + (p.delay > 1 ? 's' : '') + ' after a message reaches them.') +
      item('patience', L.patience, p.contacts ? 'Takes in ' + p.contacts + ' questions and requests at most; past that, silence.' : 'Takes in any number of questions and requests.') +
      item('voice', L.voice, 'Signing a plan they can merely live with:', T[e.willing]) + '</div>';
  }

  function draw() {
    ['seat', 'profile', 'draw'].forEach(function (key) {
      root.querySelectorAll('[data-pick="' + key + '"] button').forEach(function (b) {
        var on = String(S[key]) === b.getAttribute('data-v');
        b.setAttribute('aria-checked', on ? 'true' : 'false');
      });
    });
    var L = prof[S.profile].levels;
    root.querySelectorAll('[data-level]').forEach(function (el) {
      var id = el.getAttribute('data-level');
      el.textContent = id === 'draw' ? 'episode ' + (S.draw + 1) : L[id];
    });
    root.querySelectorAll('.nb-steps button').forEach(function (b, i) {
      b.setAttribute('aria-current', i === S.step ? 'step' : 'false');
      b.classList.toggle('done', i < S.step);
    });
    document.getElementById('nb-k').textContent = 'After step ' + NUM[S.step] + ' · ' + D.steps[S.step].title + ' · ' + name[S.seat] + ', ' + S.profile + ' ' + prof[S.profile].name;
    document.getElementById('nb-text').innerHTML = noteHtml();
    document.getElementById('nb-does').innerHTML = does();
    document.getElementById('nb-grids').innerHTML = grids();
    document.getElementById('nb-cell').innerHTML = cell();
    document.getElementById('nb-ep').innerHTML = episode();
    document.getElementById('nb-prev').disabled = S.step === 0;
    document.getElementById('nb-next').disabled = S.step === 5;
  }
  root.addEventListener('click', function (e) {
    var m = e.target.closest('[data-tag]');
    if (!m || !root.contains(m)) return;
    S.focus = m.getAttribute('data-tag');
    if (S.step < 3) S.step = 3;
    draw();
  });
  draw();
})();
