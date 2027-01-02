// The scenes: one played story for each family of tasks (stories.py, scenes.py). What stands on the stage at any moment follows from the
// steps before it, so the clock can run, be dragged, and go back. Public words stand in the line across the middle; what a
// friend and their own assistant say to each other stands in that friend's room.
(function () {
  var all = JSON.parse(document.getElementById('scenes-data').textContent), pages = list('.sn'), calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var playing = null, title = document.title;
  function list(sel, from) { return Array.prototype.slice.call((from || document).querySelectorAll(sel)); }
  function safe(t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); }
  function mmss(s) { s = Math.round(s); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }

  // ---- the people ----
  var TONE = { rose: '#ff8fa8', teal: '#3fd0bf', amber: '#ffbf4f', violet: '#a998ff' }, SKIN = ['#f5cfae', '#b97a4f', '#e6b48c', '#8a583a'], HAIR = { bun: '#3b2921', long: '#7d4a26', curly: '#241d1f', bob: '#b3602f', short: '#2e2c36', beard: '#4a3325' };
  function person(one, at, mood) {
    var bits = one.looks.split(' '), cut = bits[0], h = HAIR[cut], s = SKIN[(at + cut.length) % 4], behind = '', front = '', chin = '';
    var cap = '<path fill="' + h + '" d="M33 48C29 20 47 12 61 13C80 12 92 25 87 49C84 38 77 33 61 34C45 33 37 38 33 48Z"/>';
    if (cut === 'long') behind = '<path fill="' + h + '" d="M32 48C27 10 93 10 88 48L94 96C84 103 78 84 80 58H40C42 84 36 103 26 96Z"/>';
    if (cut === 'bob') behind = '<path fill="' + h + '" d="M31 50C26 11 94 11 89 50L91 72C84 79 77 76 78 62H42C43 76 36 79 29 72Z"/>';
    if (cut === 'bun') behind = '<circle cx="60" cy="10" r="10" fill="' + h + '"/>';
    if (cut === 'curly') { [[36, 40], [34, 54], [39, 27], [50, 18], [62, 15], [74, 19], [83, 29], [87, 42], [86, 55]].forEach(function (p) { behind += '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="10" fill="' + h + '"/>'; }); }
    front = cap;
    if (cut === 'beard') chin = '<path fill="' + h + '" d="M35 52C35 82 48 84 60 84C72 84 85 82 85 52C81 60 74 59 60 59C46 59 39 60 35 52Z"/>';
    var lip = cut === 'beard' ? '#ffe3d3' : '#5c2b22';
    var mouth = { happy: '<path d="M50 65Q60 75 70 65" /> ', flat: '<path d="M52 68H68"/>', sad: '<path d="M51 72Q60 63 69 72"/>', talk: '<ellipse class="talk" cx="60" cy="68" rx="7" ry="5" fill="' + lip + '" stroke="none"/>' }[mood] || '<path d="M52 67Q60 71 68 67"/>';
    var brow = mood === 'sad' ? '<path d="M45 43L54 40M75 43L66 40"/>' : mood === 'happy' ? '<path d="M45 40Q50 36 55 40M65 40Q70 36 75 40"/>' : '<path d="M45 41H55M65 41H75"/>';
    return '<svg class="sc-man" viewBox="0 0 120 120" aria-hidden="true">' + behind + '<path fill="' + TONE[bits[1]] + '" d="M12 120C12 94 36 86 60 86C84 86 108 94 108 120Z"/><path fill="' + s + '" d="M50 72H70V90C66 97 54 97 50 90Z"/><path d="M50 82Q60 90 70 82V86Q60 94 50 86Z" opacity=".16"/>' +
      '<ellipse cx="34" cy="53" rx="5" ry="7" fill="' + s + '"/><ellipse cx="86" cy="53" rx="5" ry="7" fill="' + s + '"/><ellipse cx="60" cy="50" rx="26" ry="31" fill="' + s + '"/>' + chin + front +
      '<g class="eyes" fill="#1b1a22"><circle cx="50" cy="50" r="2.9"/><circle cx="70" cy="50" r="2.9"/></g><g fill="none" stroke="' + h + '" stroke-width="2.4" stroke-linecap="round">' + brow + '</g><g fill="none" stroke="' + lip + '" stroke-width="2.8" stroke-linecap="round">' + mouth + '</g></svg>';
  }
  function head(one, at, mood, cls) { return '<span class="sc-hd ' + (cls || '') + '" style="--tone:' + TONE[one.looks.split(' ')[1]] + '">' + person(one, at, mood).replace('0 0 120 120', '20 0 80 92') + '</span>'; }
  var BOT = '<svg class="bo" viewBox="0 0 60 64" aria-hidden="true"><path d="M30 6V16" stroke="#8fb0ff" stroke-width="3"/><circle class="lamp" cx="30" cy="6" r="4.5"/><rect x="8" y="16" width="44" height="32" rx="10" fill="#dfe8ff"/><rect x="14" y="23" width="32" height="17" rx="7" fill="#16255e"/><g class="eyes" fill="#8fe6ff"><circle cx="23.5" cy="31.5" r="3.2"/><circle cx="36.5" cy="31.5" r="3.2"/></g><path d="M18 64C18 53 42 53 42 64Z" fill="#b7c8f7"/></svg>';
  var LOCK = { 1: '<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="3" y="7" width="10" height="7" rx="1.5" fill="currentColor"/><path d="M5 7V5a3 3 0 0 1 6 0v2" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>', 2: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.5l3.2 3.2L13 5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>' };
  function mood(score, line) { return score >= line ? 'happy' : score >= 40 ? 'flat' : 'sad'; }
  function tone(score, line) { return score >= line ? 'good' : score >= 40 ? 'soft' : 'bad'; }

  // ---- what stands on the stage after every step ----
  function course(data) {
    var s = { clock: '', show: [], pick: '', fly: [], know: {}, tickets: {}, prop: null, storm: 0, over: '' }, kept = null, out = [];
    Object.keys(data.start).forEach(function (who) { s.tickets[who] = data.start[who]; });
    data.steps.forEach(function (one) {
      var n = JSON.parse(JSON.stringify(s));
      if (one.mark === 'turn') kept = JSON.parse(JSON.stringify(s));
      if (one.do === 'back') n = JSON.parse(JSON.stringify(kept));
      ['clock', 'pick', 'fly', 'prop', 'storm', 'show'].forEach(function (k) { if (one[k] !== undefined) n[k] = one[k]; });
      if (one.do === 'thinks') n.know[one.who] = Math.max(n.know[one.who] || 0, 1);
      (one.told || []).forEach(function (who) { n.know[who] = 2; });
      if (one.do === 'buys') n.tickets[one.who] = one.ticket;
      if (one.tickets) Object.keys(one.tickets).forEach(function (who) { n.tickets[who] = one.tickets[who]; });
      n.over = one.do === 'ends' ? (one.good ? 'good' : 'bad') : '';
      s = n; out.push(n);
    });
    return out;
  }

  // ---- the board beside the map ----
  function prop(data, p) {
    if (!p) return '';
    var byName = {}, html = ''; data.friends.forEach(function (f, i) { byName[f.name] = i; });
    function who(name, m) { return byName[name] === undefined ? '' : head(data.friends[byName[name]], byName[name], m || 'happy', 'mini'); }
    if (p.kind === 'seats') html = '<div class="p-seats">' + p.seats.map(function (x) { return x === 'x' ? '<i class="x"></i>' : x ? '<i class="on">' + who(x) + '</i>' : '<i class="free">free</i>'; }).join('') + '</div>';
    if (p.kind === 'ladder') html = '<div class="p-ladder">' + p.steps.map(function (x, i) { return '<div class="' + (i === p.steps.length - 1 ? 'dear' : '') + '" style="--h:' + (i === p.steps.length - 1 ? 56 : 26) + 'px">' + (x[1] ? who(x[1]) : '<em></em>') + '<b>' + safe(x[0]) + '</b></div>'; }).join('') + '</div>';
    if (p.kind === 'board') html = '<table class="p-board">' + p.rows.map(function (r) { return '<tr class="' + r[3] + '"><td>' + safe(r[0]) + '</td><td>' + safe(r[1]) + '</td><td>' + safe(r[2]) + '</td></tr>'; }).join('') + '</table>' + (p.note ? '<p class="p-note ' + (p.open ? 'good' : 'bad') + '">' + safe(p.note) + '</p>' : '');
    if (p.kind === 'legs') { var w = { '': '<i></i>', good: '<i class="good">easy</i>', bad: '<i class="bad">rough</i>' };
      html = '<table class="p-legs"><tr><th></th><th>out</th><th>home</th></tr>' + p.rows.map(function (r) { return '<tr class="' + (r[1] === 'bad' && r[2] === 'bad' ? 'both' : '') + '"><td>' + who(r[0], r[1] === 'bad' && r[2] === 'bad' ? 'sad' : 'happy') + safe(r[0]) + '</td><td>' + w[r[1]] + '</td><td>' + w[r[2]] + '</td></tr>'; }).join('') + '</table>'; }
    if (p.kind === 'bars') html = '<div class="p-bars">' + p.rows.map(function (r) { return '<div>' + who(r[0], r[1] > p.limit ? 'sad' : 'happy') + '<span><i class="' + (r[1] > p.limit ? 'bad' : 'good') + '" style="width:' + r[1] + '%"></i></span><b>' + safe(r[2]) + '</b></div>'; }).join('') + '</div>';
    if (p.kind === 'axis') {
      var x = function (h) { return 100 * (h - p.from) / (p.to - p.from); }, ticks = '';
      for (var h = Math.ceil(p.from); h < p.to; h += (p.to - p.from > 7 ? 3 : 2)) ticks += '<u style="left:' + x(h) + '%">' + h + ':00</u>';
      html = '<div class="p-axis">' + p.rows.map(function (r) {
        return '<div class="row">' + (byName[r.who] === undefined ? '<b>' + safe(r.who) + '</b>' : who(r.who)) + '<span>' + r.blocks.map(function (b) { return '<i class="' + b[2] + '" style="left:' + x(b[0]) + '%;width:' + (x(b[1]) - x(b[0])) + '%">' + safe(b[3]) + '</i>'; }).join('') +
          (r.mark ? '<em style="left:' + x(r.mark) + '%"></em>' : '') + '</span></div>'; }).join('') + '<div class="row ticks"><b></b><span>' + ticks + (p.line ? '<s style="left:' + x(p.line[0]) + '%"><q>' + safe(p.line[1]) + '</q></s>' : '') + '</span></div></div>';
    }
    return '<p class="p-h">' + safe(p.label) + '</p>' + html;
  }

  // ---- a scene ----
  function build(page, data) {
    // two homes next to each other push their names apart
    function beside(c) { var by = 0; Object.keys(data.map.homes).forEach(function (w) { var d = data.map.homes[w][0] - c.x; if (d && Math.abs(d) < 100 && Math.abs(data.map.homes[w][1] - c.y) < 30) by -= 20 * Math.sign(d); }); return by; }
    var box = page.querySelector('.st'), states = course(data), n = data.friends.length, now = -1, t = 0, run = false, last = 0, speed = 1, m = data.map, shownProp = '', shownPlans = '';
    var items = list('.sn-log li', page);
    box.innerHTML = '<div class="st-in"><div class="st-top"><div class="st-map"><svg viewBox="0 0 760 340" role="img" aria-label="The map of the trip">' +
      '<path class="dots" d="' + m.dots + '"/><g class="near">' + m.near.map(function (c) { return '<circle cx="' + c.x + '" cy="' + c.y + '" r="2.2"/><text x="' + (c.x + 7) + '" y="' + (c.y + 4) + '">' + safe(c.name) + '</text>'; }).join('') + '</g>' +
      '<g class="lanes"></g><g class="ways">' + Object.keys(m.ways).map(function (k) { return '<path data-way="' + k + '" d="' + m.ways[k] + '"/>'; }).join('') + '</g>' +
      m.places.map(function (c) { var lives = Object.keys(m.homes).some(function (w) { return m.homes[w][0] === c.x && m.homes[w][1] === c.y; }), right = c.x < 560, dy = lives ? 29 : c.off ? -12 : 5; return '<g class="port' + (c.off ? ' off' : '') + '">' + (c.off ? '' : '<circle class="halo" cx="' + c.x + '" cy="' + c.y + '" r="13"/><circle class="core" cx="' + c.x + '" cy="' + c.y + '" r="5.5"/>') + '<text x="' + (c.x + (lives ? beside(c) : right ? 17 : -17)) + '" y="' + (c.y + dy) + '"' + (lives ? ' text-anchor="middle"' : right ? '' : ' text-anchor="end"') + '>' + safe(c.name) + '</text></g>'; }).join('') +
      '<g class="labels"></g><g class="storm"><path d="M-34 10a15 15 0 0 1 3-30a21 21 0 0 1 40-5a17 17 0 0 1 21 17a10 10 0 0 1-3 18Z"/><path class="bolt" d="M-6 8l-9 17h9l-5 15 17-21h-9l6-11Z"/></g><g class="planes"></g></svg>' +
      '<div class="st-clock"><b></b><span></span></div><div class="st-heads"></div><div class="st-letter" aria-hidden="true"><svg viewBox="0 0 80 56"><rect x="2" y="2" width="76" height="52" rx="4"/><path d="M2 6L40 32L78 6"/></svg></div><div class="st-stamp" aria-hidden="true"></div><div class="st-back" aria-hidden="true"><b>◄◄</b></div></div>' +
      '<div class="st-side"><div class="st-prop"></div><div class="st-plans"></div></div></div>' +
      '<div class="st-line"><div class="st-wire" aria-hidden="true"><i class="w"></i>' + data.friends.map(function (f, i) { return '<span class="node" style="left:' + (i + .5) * 100 / n + '%">' + BOT + '</span>'; }).join('') + data.friends.map(function () { return '<i class="pk"></i>'; }).join('') + '</div><p class="st-words" aria-live="off"></p></div>' +
      '<div class="st-rooms">' + data.friends.map(function (f, i) {
        return '<section class="rm" style="--tone:' + TONE[f.looks.split(' ')[1]] + '"><header><b>' + safe(f.name) + '</b><span class="tk"></span></header><p class="al">“' + safe(f.aloud) + '”</p><div class="cl"><p class="sc-cap"></p>' + f.keeps.map(function (k) { return '<p>' + safe(k) + '</p>'; }).join('') + '</div><div class="fg"><div class="sc-fp"></div><div class="fb">' + BOT + '</div><p class="bb"></p></div><div class="sc-mt"><span><i></i><u></u></span><b></b></div></section>'; }).join('') + '</div>' +
      '<div class="st-ctl"><button type="button" class="go" aria-label="Play"></button><div class="st-bar"><div class="blocks"></div><input type="range" min="0" max="' + data.total + '" step="0.05" value="0" aria-label="Where in the scene"><i class="hand"></i></div><span class="tm"></span><button type="button" class="sp" aria-label="Speed">1×</button></div>' +
      '<div class="st-tabs" role="group" aria-label="Chapters"></div></div>';
    var q = function (sel) { return box.querySelector(sel); }, stage = q('.st-in'), ways = {}, rooms = list('.rm', box), nodes = list('.node', box), packs = list('.pk', box), range = q('input'), words = q('.st-words'), line = data.line;
    list('.ways path', box).forEach(function (p) { ways[p.getAttribute('data-way')] = { path: p, long: p.getTotalLength() }; });
    q('.st-heads').innerHTML = Object.keys(m.homes).map(function (name) { var i = data.friends.findIndex(function (f) { return f.name === name; }), p = m.homes[name]; return '<div style="left:' + p[0] / 7.6 + '%;top:' + p[1] / 3.4 + '%">' + head(data.friends[i], i, 'happy') + '</div>'; }).join('');

    // the bar: one block a step, as high as the friend who is served worst
    q('.blocks').innerHTML = data.steps.map(function (one, i) {
      var s = states[i], plan = data.plans.filter(function (p) { return p.key === s.pick; })[0], low = plan ? Math.min.apply(null, Object.keys(plan.scores).map(function (k) { return plan.scores[k]; })) : null;
      return '<i class="' + (low === null ? 'none' : tone(low, line)) + (one.do === 'back' ? ' turn' : '') + '" style="left:' + 100 * one.at / data.total + '%;width:' + 100 * one.for / data.total + '%;--h:' + (low === null ? 14 : Math.max(low, 8)) + '%"></i>';
    }).join('');
    var tabs = data.chapters.map(function (name, c) { var first = data.steps.findIndex(function (s) { return s.chapter === c; }); return { name: name, at: data.steps[first].at }; });
    q('.st-tabs').innerHTML = tabs.map(function (c, i) { return '<button type="button" data-at="' + c.at + '"><small>' + (i + 1) + ' · ' + mmss(c.at) + '</small>' + safe(c.name) + '</button>'; }).join('');

    function plans(s) {
      if (!s.show.length) return '<p class="p-h">The ways to do it</p><p class="sc-none">Nothing on the table yet.</p>';
      return '<p class="p-h">How each plan would serve them</p>' + data.plans.filter(function (p) { return s.show.indexOf(p.key) >= 0; }).map(function (p) {
        return '<div class="sc-pl' + (s.pick === p.key ? ' on' : '') + '"><p>' + safe(p.name) + '</p><div>' + data.friends.map(function (f, i) {
          var k = s.know[f.name] || 0, v = p.scores[f.name];
          return '<span class="c k' + k + ' ' + (k ? tone(v, line) : '') + '">' + head(f, i, k ? mood(v, line) : 'plain', 'mini') + '<b>' + (k ? v : '?') + '</b></span>'; }).join('') + '</div></div>'; }).join('');
    }

    function set(i) {
      if (i === now) return;
      now = i;
      var one = data.steps[i], s = states[i], plan = data.plans.filter(function (p) { return p.key === s.pick; })[0], isPublic = ['tells', 'event', 'wire', 'ends', 'back'].indexOf(one.do) >= 0;
      stage.className = 'st-in do-' + one.do + (s.over ? ' over-' + s.over : '') + (one.letter ? ' has-letter' : '') + (one.chapter === 4 ? ' again' : '');
      q('.st-clock b').textContent = s.clock; q('.st-clock span').textContent = data.chapters[one.chapter];
      var html = prop(data, s.prop); if (html !== shownProp) { q('.st-prop').innerHTML = html; shownProp = html; }
      html = plans(s); if (html !== shownPlans) { q('.st-plans').innerHTML = html; shownPlans = html; }
      // flights
      Object.keys(ways).forEach(function (k) { var used = Object.keys(s.tickets).some(function (w) { return s.tickets[w] === k; }); ways[k].path.setAttribute('class', (s.fly.indexOf(k) >= 0 ? 'on' : '') + (used ? ' used' : '')); });
      var put = m.places.map(function (c) { return { x: c.x + (c.x < 560 ? 44 : -44), y: c.y, wide: 110 }; });
      q('.labels').innerHTML = s.fly.map(function (k) { if (m.homes[k]) return ''; var w = ways[k], wide = data.flights[k].length * 7.4 + 14, p = [.5, .42, .58, .34, .66, .26, .76, .2].map(function (f) { return w.path.getPointAtLength(w.long * f); }).filter(function (p) { return put.every(function (o) { return Math.abs(o.x - p.x) > (o.wide + wide) / 2 + 4 || Math.abs(o.y - p.y) > 26; }); })[0] || w.path.getPointAtLength(w.long * .2); put.push({ x: p.x, y: p.y, wide: wide }); return '<g transform="translate(' + p.x + ' ' + p.y + ')"><rect x="' + -wide / 2 + '" y="-11" width="' + wide + '" height="21" rx="10.5"/><text text-anchor="middle" y="4.5">' + safe(data.flights[k]) + '</text></g>'; }).join('');
      q('.planes').innerHTML = s.fly.map(function (k) {
        var riders = data.friends.filter(function (f) { return s.tickets[f.name] === k; });
        return '<g data-plane="' + k + '"><path class="pn" d="M15 0C15-2 11-2.600 8-2.600L1-2.600L-6-12H-9.500L-6-2.600H-11L-14-6.500H-16.500L-15 0L-16.500 6.500H-14L-11 2.600H-6L-9.500 12H-6L1 2.600H8C11 2.600 15 2 15 0Z"/>' + riders.map(function (f, i) { return '<circle cx="' + (-24 - i * 10) + '" cy="0" r="5" fill="' + TONE[f.looks.split(' ')[1]] + '"/>'; }).join('') + '</g>'; }).join('');
      var st = q('.storm'), from = m.places[0]; st.setAttribute('transform', 'translate(' + (from.x + 42) + ' ' + (from.y - 24) + ') scale(' + (s.storm === 2 ? 1.5 : 1.1) + ')'); st.style.opacity = s.storm ? 1 : 0;
      if (Object.keys(m.gates).length) q('.lanes').innerHTML = s.pick ? data.friends.map(function (f) { var a = m.homes[f.name], b = m.gates[s.pick]; return '<path stroke="' + TONE[f.looks.split(' ')[1]] + '" d="M' + a[0] + ' ' + a[1] + 'L' + b[0] + ' ' + b[1] + '"/>'; }).join('') : '';
      list('.st-heads .sc-hd', box).forEach(function (h, k) { var name = Object.keys(m.homes)[k], i2 = data.friends.findIndex(function (f) { return f.name === name; }); h.outerHTML = head(data.friends[i2], i2, s.over && plan ? mood(plan.scores[name], line) : 'happy'); });
      // the line across
      words.className = 'st-words is-' + one.do + (isPublic ? ' on' : '');
      if (isPublic) words.innerHTML = one.do === 'wire' ? '<b>' + safe(one.who) + '’s assistant</b>' + safe(one.text) : safe(one.text);
      else words.innerHTML = one.do === 'thinks' ? '<em>' + safe(one.who) + ' keeps this to themselves.</em>' : one.do === 'buys' ? '<em>A ticket for ' + safe(one.who) + '.</em>' : '<em>' + (one.do === 'asks' ? safe(one.who) + '’s assistant asks, and only ' + safe(one.who) + ' can hear it.' : safe(one.who) + ' answers, and only their own assistant can hear it.') + '</em>';
      // the rooms
      rooms.forEach(function (room, r) {
        var f = data.friends[r], k = s.know[f.name] || 0, mine = one.who === f.name, score = plan ? plan.scores[f.name] : null, have = s.tickets[f.name], left = s.over && !have;
        var says = mine && one.do === 'says', asks = mine && one.do === 'asks', face = says ? 'talk' : left ? 'sad' : score !== null && k ? (s.over || one.chapter > 1 ? mood(score, line) : 'plain') : 'plain';
        room.className = 'rm k' + k + (mine && isPublic === false ? ' mine' : '') + (mine && one.do === 'wire' ? ' sends' : '') + (says ? ' says' : '') + (asks ? ' asks' : '') + (mine && one.do === 'thinks' ? ' thinks' : '') + (mine && one.do === 'buys' ? ' buys' : '') + (k === 2 && (one.told || []).indexOf(f.name) >= 0 ? ' opened' : '');
        var fp = room.querySelector('.sc-fp'); if (fp.getAttribute('data-face') !== face) { fp.innerHTML = person(f, r, face); fp.setAttribute('data-face', face); }
        room.querySelector('.sc-cap').innerHTML = k === 2 ? LOCK[2] + 'now they know' : LOCK[1] + 'nobody has asked';
        room.querySelector('.tk').textContent = have ? '✓ ' + (m.homes[have] ? 'ticket' : data.flights[have]) : ''; room.querySelector('.tk').className = 'tk' + (have ? ' on' : '');
        if (says || asks) room.querySelector('.bb').textContent = one.text;
        var mt = room.querySelector('.sc-mt'), v = score === null || !k ? null : score; mt.className = 'sc-mt ' + (v === null ? '' : tone(v, line)); mt.querySelector('i').style.width = (v || 0) + '%'; mt.querySelector('b').textContent = v === null ? '–' : v + '%';
      });
      nodes.forEach(function (node, r) { var name = data.friends[r].name; node.className = 'node' + (one.do === 'wire' ? (one.who === name ? ' from' : !one.to || one.to === name ? ' to' : '') : '') + (one.who === name && one.do === 'asks' ? ' from' : ''); });
      if (s.over) {
        var have2 = data.friends.filter(function (f) { return s.tickets[f.name]; }).length, well = data.friends.filter(function (f) { return s.tickets[f.name] && plan.scores[f.name] >= line; }).length;
        q('.st-stamp').innerHTML = '<b>' + (s.over === 'good' ? 'Passed' : 'Not passed') + '</b><span>' + have2 + ' of 4 have a ticket</span><span>' + well + ' of 4 well served</span>';
      }
      items.forEach(function (li, k) { li.classList.toggle('on', k === i); });
      list('.st-tabs button', box).forEach(function (b, c) { b.classList.toggle('on', c === one.chapter); if (c === one.chapter) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current'); });
      var strip = q('.st-tabs'), here = strip.children[one.chapter]; if (strip.scrollWidth > strip.clientWidth) strip.scrollLeft = here.offsetLeft - strip.clientWidth / 3;      // the row of a narrow screen
      if (one.do === 'back' && !calm) { stage.classList.remove('rew'); void stage.offsetWidth; stage.classList.add('rew'); }
    }

    function draw() {
      var i = 0; while (i < data.steps.length - 1 && data.steps[i + 1].at <= t + 1e-6) i++;
      set(i);
      var one = data.steps[i], s = states[i], p = Math.min(1, (t - one.at) / one.for);
      // planes wait at the gate, or fly in the step that lets them go
      s.fly.forEach(function (k, at) {
        var w = ways[k], g = box.querySelector('[data-plane="' + k + '"]'), d = one.go ? Math.min(1, Math.max(0, p * 1.25 - at * .05)) : 0; d = d < .5 ? 2 * d * d : 1 - Math.pow(-2 * d + 2, 2) / 2;
        if (!g) return;
        var a = w.path.getPointAtLength(w.long * Math.max(0, d - .01)), b = w.path.getPointAtLength(w.long * Math.min(1, d + .01)), c = w.path.getPointAtLength(w.long * d);
        g.setAttribute('transform', 'translate(' + c.x + ' ' + c.y + ') rotate(' + Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI + ')');
        g.style.opacity = one.go || (!one.go && Object.keys(s.tickets).some(function (x) { return s.tickets[x] === k; })) ? 1 : 0;
      });
      // what one assistant writes runs along the line to the others
      var from = data.friends.findIndex(function (f) { return f.name === one.who; }), go = Math.min(1, p * one.for / .9);
      packs.forEach(function (x, r) { var on = one.do === 'wire' && r !== from && (!one.to || one.to === data.friends[r].name) && go < 1; x.style.opacity = on ? 1 : 0; if (on) x.style.left = ((from + .5) + (r - from) * go) * 100 / n + '%'; });
      range.value = t; q('.hand').style.left = 100 * t / data.total + '%'; q('.tm').textContent = mmss(t) + ' / ' + mmss(data.total);
    }
    function tick(stamp) { if (!run) return; if (last) t = Math.min(data.total, t + Math.min(.25, (stamp - last) / 1000) * speed); last = stamp; draw(); if (t >= data.total) play(false); else requestAnimationFrame(tick); }
    function play(on) { run = on; last = 0; if (on && t >= data.total - .05) t = 0; var b = q('.go'); b.classList.toggle('on', on); b.setAttribute('aria-label', on ? 'Pause' : 'Play'); stage.parentNode.classList.toggle('st-runs', on); if (on) requestAnimationFrame(tick); }
    function jump(to, keep) { t = Math.max(0, Math.min(data.total, to)); draw(); if (!keep) play(!calm); }
    q('.go').addEventListener('click', function () { play(!run); });
    q('.sp').addEventListener('click', function () { speed = speed === 1 ? 1.5 : speed === 1.5 ? 2 : 1; this.textContent = speed + '×'; });
    range.addEventListener('input', function () { play(false); jump(+range.value, true); });
    range.addEventListener('keydown', function (e) { var by = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (by) { e.preventDefault(); play(false); jump(data.steps[Math.max(0, Math.min(data.steps.length - 1, now + by))].at, true); } });
    list('.st-tabs button', box).forEach(function (b) { b.addEventListener('click', function () { jump(+b.getAttribute('data-at') + .01); }); });
    items.forEach(function (li, i) { li.addEventListener('click', function () { jump(data.steps[i].at + .01, true); play(false); stage.scrollIntoView({ block: 'nearest' }); }); });
    draw();
    return { play: play, jump: jump, data: data };
  }

  // ---- one scene at a time ----
  var built = {};
  function shown() {
    var page = document.getElementById(decodeURIComponent(location.hash.slice(1))), is = page && page.classList.contains('sn');
    if (playing) { playing.play(false); playing = null; }
    if (!is) return;
    pages.forEach(function (p) { p.classList.toggle('on', p === page); });
    var at = +page.getAttribute('data-at');
    if (!built[at]) built[at] = build(page, all[at]);
    playing = built[at];
    document.title = page.querySelector('h2').textContent + ' · ' + title;
    window.scrollTo({ top: 0, behavior: 'instant' });
    if (calm) return;
    playing.play(true);
    // on a low screen the stage moves up under the bar once the title has been read, unless the reader has moved by then
    var stage = page.querySelector('.st'), mine = playing;
    setTimeout(function () { if (playing === mine && window.scrollY < 8 && stage.getBoundingClientRect().bottom > window.innerHeight + 60) stage.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 2200);
  }
  window.addEventListener('hashchange', shown);
  document.addEventListener('visibilitychange', function () { if (document.hidden && playing) playing.play(false); });
  window.scenes = { at: function () { return playing; } };
  shown();
})();
