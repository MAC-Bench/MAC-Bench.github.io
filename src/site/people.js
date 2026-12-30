// The person: from the figures of a card to a first message (Figure 6), three messages through the four steps (Figure 7), and the
// eight kinds of typing (Figure 8). Reads data/people.json (embedded as #people-data), which tools/export_people.py writes with
// the code of the environment: every message, draft and objection below is as it was made.
(function () {
  var src = document.getElementById('people-data');
  if (!src) return;
  var D = JSON.parse(src.textContent), L = D.library, STRONG = ['', 'mild', 'plain', 'strong', 'very strong'];
  var SHORT = { 'Age bracket': 'age', 'Life stage': 'life', 'Employment status': 'work', 'Domain': 'field', 'Interpersonal Communion/Warmth': 'warmth', 'Patience': 'patience',
    'Attention span': 'attention', 'BFI-2 Extraversion': 'extraversion', 'Humor style': 'humour' };

  function byId(id) { return document.getElementById(id); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function face(name) { var t = byId('face-' + name.toLowerCase()); return t ? t.innerHTML : ''; }
  function person(name) { return D.people.filter(function (p) { return p.name === name; })[0]; }
  function bars(n) { return '<span class="pl-bars" role="img" aria-label="' + STRONG[n] + '">' + [1, 2, 3, 4].map(function (k) { return '<i' + (k <= n ? ' class="on"' : '') + '></i>'; }).join('') + '<em>' + STRONG[n] + '</em></span>'; }
  function pick(name, items, at, onPick) {                   // a row of choices, one of them taken: [value, label, picture]
    var root = document.querySelector('[data-pl="' + name + '"]');
    root.innerHTML = '';
    items.forEach(function (it) {
      var b = document.createElement('button');
      b.type = 'button'; b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', String(it[0] === at)); b.innerHTML = (it[2] || '') + '<span>' + esc(it[1]) + '</span>';
      b.addEventListener('click', function () {
        Array.prototype.forEach.call(root.children, function (x) { x.setAttribute('aria-checked', String(x === b)); });
        onPick(it[0]);
      });
      root.appendChild(b);
    });
  }
  function faces(name, at, onPick) { pick(name, D.people.map(function (p) { return [p.name, p.name, face(p.name)]; }), at, onPick); }

  Array.prototype.forEach.call(document.querySelectorAll('[data-p]'), function (el) {
    var key = el.getAttribute('data-p'), v = L[key];
    el.textContent = key === 'traits' ? v[0] + ' to ' + v[1] : String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  });

  // ---- Figure 6 ----------------------------------------------------------------------------------------------------------------
  (function () {
    if (!byId('pl-card')) return;
    var who = 'Daniel', n = 0;
    function openings() {
      pick('opening', person(who).openings.map(function (_, i) { return [i, String(i + 1)]; }), n, function (i) { n = i; draw(); });
    }
    function draw() {
      var p = person(who), o = p.openings[n];
      byId('pl-who').innerHTML = '<div class="pl-face">' + face(who) + '</div><div class="pl-about"><p><b>' + who + '</b> <span>is given the profile of one of the ' + L.people + ' people: ' + p.of + ' traits, such as</span></p>' +
        '<p class="pl-traits">' + p.traits.map(function (t) { return '<span><small>' + esc(SHORT[t[0]] || t[0]) + '</small> ' + esc(t[1].toLowerCase()) + '</span>'; }).join('') + '</p>' +
        '<p><b>Voice</b> <span>' + esc(p.voice.about) + '</span> <q>' + esc(p.voice.rules[0][1]) + '</q></p></div>';
      byId('pl-wishes').innerHTML = '<div class="pl-wr pl-wh"><span>On the card <em class="c">code</em></span><span>How strongly <em class="c">code</em></span><span>Note to the model <em class="c">code</em></span><span>In the message <em>model</em></span></div>' +
        p.wishes.map(function (w, i) {
          var said = [];
          o.messages.forEach(function (m) { m.forEach(function (x) { if (x[1] === i) said.push(x[0].trim()); }); });
          return '<div class="pl-wr"><div data-h="On the card"><b>' + esc(w.name) + '</b><span class="pl-fig">' + esc(w.figure) + '</span></div><div data-h="How strongly">' + bars(w.strength) + '</div>' +
            '<div data-h="Note to the model">' + (o.ways[i] ? esc(o.ways[i]).replace(/; the reason: /, '<br>the reason: ') : '<span class="pl-none">say it straight out</span>') + '</div>' +
            '<div data-h="In the message"><mark class="w' + i + '">' + esc(said.join(' … ')) + '</mark></div></div>';
        }).join('');
      byId('pl-chat').innerHTML = o.messages.map(function (m, k) {
        return '<div class="tu-msg">' + (k ? '' : '<small>' + who + ' to their assistant</small>') + '<p>' + m.map(function (x) { return x[1] === null ? esc(x[0]) : '<mark class="w' + x[1] + '">' + esc(x[0]) + '</mark>'; }).join('') + '</p></div>';
      }).join('');
    }
    faces('who', who, function (v) { who = v; n = 0; openings(); draw(); });
    openings(); draw();
  })();

  // ---- Figure 7 ----------------------------------------------------------------------------------------------------------------
  function why(s) {                                          // an objection in the words of a reader of the page
    var at = s.indexOf(' -- ');
    if (at > 0) {
      var rest = s.slice(at + 4), said = /^you said '([\s\S]*)': ([\s\S]*)$/.exec(rest);
      return rest === 'you left this out' ? 'left out: “' + point(s.slice(0, at)).text + '”' : said ? '“' + said[1] + '”: ' + said[2] : rest;
    }
    return s.replace(/^(\w+) was not given to you: no point names them, so say it without the name$/, 'names $1, and no point does').replace(/^nothing above asks you to say: ([\s\S]*)$/, 'nobody asked for: “$1”').replace(/^'([\s\S]*)' has been said before, word for word: put it another way$/, '“$1” has been said before, word for word')
      .replace(/^'([\s\S]*)': nothing above puts it before all the rest$/, '“$1”: nothing on the card puts it before the rest').replace(/^everybody writes '([\s\S]*)': find words of your own$/, 'everybody writes “$1”');
  }
  function point(s, kind) {
    var m = /^(LIMIT|SAY|WISH)(?:, (mild|strong|very strong))?: ([\s\S]*?)(?: \(show it by: ([\s\S]*)\))?$/.exec(s);
    return { kind: m[1] === 'LIMIT' ? 'limit' : m[1] === 'WISH' ? 'wish' : kind === 'view' ? 'the flight' : kind === 'leave' || kind === 'talk' ? 'behaviour' : 'fact', n: m[1] === 'WISH' ? STRONG.indexOf(m[2] || 'plain') : 0, text: m[3], shown: m[4] || '' };
  }
  (function () {
    if (!byId('pl-answer')) return;
    var who = 'Lucas', what = D.questions[0].id, MOST = 50000, SAYS = { glad: 'glad of it', willing: 'could live with it', no: 'no' };
    function money(c) { return '$' + (c / 100).toFixed(2); }
    function named(part, w) { return part === 'fare' ? 'ticket' : part === 'km' ? 'ride of ' + w.km + ' km' : w.missing === 1 ? 'one friend missing' : w.missing + ' friends missing'; }
    function bar(w) {                                        // what a flight comes to on the card, over the stretches in which they are glad of it, sign it and refuse
      var at = function (c) { return (100 * c / MOST).toFixed(2) + '%'; }, of = Object.keys(w.parts), wrong = function (k) { return w.wrong.indexOf(k) >= 0; };
      return '<div class="pl-weigh"><p><b>' + esc(w.flight) + '</b> <span>' + esc(w.leaves + ' from ' + w.origin) + '</span><strong>' + SAYS[w.answer] + '</strong></p>' +
        '<div class="pl-track" role="img" aria-label="' + esc(money(w.cost) + ' on the card; glad up to ' + money(w.glad) + ', signs up to ' + money(w.signs)) + '"><i class="z2" style="width:' + at(w.glad) + '"></i><i class="z1" style="width:' + at(w.signs - w.glad) + '"></i><i class="z0"></i><span>' +
        of.map(function (k) { return '<u class="p-' + k + (wrong(k) ? ' on' : '') + '" style="width:' + at(w.parts[k]) + '" title="' + esc(named(k, w) + ' ' + money(w.parts[k])) + '"></u>'; }).join('') + '</span></div>' +
        '<p class="pl-sum">' + of.map(function (k) { return (wrong(k) ? '<b>' : '') + esc(named(k, w)) + ' ' + money(w.parts[k]) + (wrong(k) ? '</b>' : ''); }).join(' + ') + ' = ' + money(w.cost) + '</p>' +
        '<p class="pl-sum">glad up to ' + money(w.glad) + ', signs up to ' + money(w.signs) + '</p></div>';
    }
    function objections(d) {                                 // names that nobody gave are one objection and not three
      var names = [], rest = [];
      d.wrong.map(why).forEach(function (x) { var m = /^names (\w+), and no point does$/.exec(x); if (m) names.push(m[1]); else rest.push(x); });
      return (names.length ? ['names ' + names.join(', ').replace(/, (\w+)$/, ' and $1') + ', and no point does'] : []).concat(rest);
    }
    function draw() {
      var a = person(who).answers[what], views = a.system.slice();
      byId('pl-asked').innerHTML = (a.before ? '<div class="tu-msg mine pl-asked before"><small>The assistant, one message earlier</small><p>' + esc(a.before) + '</p></div>' : '') +
        '<div class="tu-msg mine pl-asked"><small>The assistant asks ' + esc(who) + '</small><p>' + esc(a.asked) + '</p></div>';
      byId('pl-hears').innerHTML = '<ul class="pl-notes">' + a.heard.asks.map(function (x) { return '<li><small>question</small><span>“' + esc(x.quote) + '”</span></li>'; }).join('') +
        a.heard.plans.map(function (x) { return '<li><small>' + (x.choice ? 'which of two' : 'flight') + '</small><span>' + esc(x.flights.join(' or ')) + (x.names.length ? ' with ' + esc(x.names.join(', ')) : '') + (a.before ? '<i>named in the message before</i>' : '') + '</span></li>'; }).join('') + '</ul>';
      byId('pl-decides').innerHTML = a.weighed.map(bar).join('') + '<ul class="pl-notes">' + a.points.map(function (s, i) { return point(s, a.kinds[i]); }).map(function (x) {
        var system = x.kind === 'the flight' ? views.shift() : '';                // shown where the note has a reason that the system's sentence leaves out
        system = system && a.weighed.length === 1 && a.weighed[0].wrong.length ? system : '';
        return '<li><small>' + x.kind + '</small><span>' + esc(x.text) + (x.n ? bars(x.n) : '') + (x.shown ? '<i>' + esc(x.shown) + '</i>' : '') + (system ? '<i>in place of “' + esc(system.replace(/^The [^:]*(?::\d\d)?[^:]*: /, '')) + '”</i>' : '') + '</span></li>';
      }).join('') + '</ul>';
      var last = a.drafts.length - 1;
      byId('pl-drafts').innerHTML = a.drafts.map(function (d, i) {
        var wrong = objections(d), worn = d.worn.map(why), sent = i === last && !a.standard, ok = !wrong.length;
        return '<div class="pl-round' + (sent && ok ? ' sent' : '') + '"><div class="tu-msg"><small>' + esc(who) + (last ? ' · draft ' + (i + 1) : '') + '</small><p>' + esc(d.text) + '</p></div><ul class="pl-says">' +
          wrong.map(function (x) { return '<li class="no">' + esc(x) + '</li>'; }).join('') + worn.map(function (x) { return '<li class="re">' + esc(x) + '</li>'; }).join('') +
          (d.cut ? '<li class="ok">that sentence is cut out, and the rest is sent</li>' : sent ? '<li class="ok">nothing against it: sent</li>' : i < last ? '<li class="go">written again</li>' : '') + '</ul></div>';
      }).join('') + (a.standard ? '<div class="pl-round sent"><div class="tu-msg"><small>' + esc(who) + ' · the system’s own sentences</small><p>' + esc(a.said) + '</p></div><ul class="pl-says"><li class="ok">no draft held after three: these are sent</li></ul></div>' : '');
    }
    pick('asks', D.questions.map(function (q) { return [q.id, q.label]; }), what, function (v) { what = v; draw(); });
    faces('answers', who, function (v) { who = v; draw(); });
    draw();
  })();

  // ---- Figure 8 ----------------------------------------------------------------------------------------------------------------
  (function () {
    var box = byId('pl-kind-rows');
    if (!box) return;
    var kinds = L.kinds.slice().sort(function (a, b) { return b.real - a.real; }), most = kinds[0].real;
    box.innerHTML = kinds.map(function (k) {
      return '<div class="pl-kind"><p>' + esc(k.about) + '</p><div class="pl-share" title="' + k.real + ' of ' + L.real + ' users, ' + k.people + ' of the ' + L.people + ' people"><i style="width:' + (100 * k.real / most).toFixed(1) + '%"></i><b>' +
        Math.round(100 * k.real / L.real) + '%</b></div><q>' + esc(k.like) + '</q></div>';
    }).join('');
  })();
})();
