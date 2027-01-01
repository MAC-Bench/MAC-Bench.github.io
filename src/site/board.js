// The board and everything counted from it: the leaderboard (the rows by pass@1, with pass^3 and pass@3), pass@1 against what an
// episode costs or takes, the verifier's questions and the needs of the tasks row by row, how many of the friends each trial
// served, how often a task is solved again, the explorer of tasks, and what the measures count. All of it reads
// data/leaderboard.json, which tools/export_leaderboard.py writes. A row carries its maker's mark and colour, and may have
// played some of the tasks only. The two charts compare the rows within the selected set of tasks; how many were served and what
// the measures count stay on the original comparison. A row with a `note` stands apart and does not set a frontier.
// Three trials a task:
//   pass@1  the share of trials passed;
//   pass^3  the share of tasks passed in all three trials;
//   pass@3  the share of tasks passed in at least one.
(function () {
  var src = document.getElementById('board-data');
  if (!src) return;
  var B = JSON.parse(src.textContent), ROWS = B.rows, ALL = [];
  // Only tasks with published trials enter comparisons.
  function measured(id) { return ROWS.some(function (r) { return r.cells[id]; }); }
  B.kinds.forEach(function (k) { ALL = ALL.concat(k.tasks.filter(measured)); });
  var EXTRA = (B.additional_tasks || []).filter(measured);
  var original = ALL.filter(function (id) { return EXTRA.indexOf(id) < 0; });
  var core = ROWS.filter(function (r) { return original.some(function (id) { return r.cells[id]; }); });
  var SHOWN = original.filter(function (id) { return core.every(function (r) { return r.cells[id]; }); });
  var sets = [{ key: 'original', ids: SHOWN, label: 'Original ' + SHOWN.length + ' tasks' }];
  if (EXTRA.length) {
    sets.push({ key: 'new', ids: EXTRA, label: EXTRA.length + ' new tasks' });
    if (ROWS.every(function (r) { return ALL.every(function (id) { return r.cells[id]; }); })) {
      sets.unshift({ key: 'all', ids: ALL, label: 'All ' + ALL.length + ' tasks' });
    }
  }
  var requested = /[?&]tasks=([^&]+)/.exec(location.search);
  var selected = sets.find(function (set) { return requested && set.key === requested[1]; }) || sets[0];
  var WORD = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen',
    'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty'];
  function word(n) { return WORD[n] || String(n); }
  var tab = 'cost';
  var TABS = [['cost', 'Cost frontier'], ['time', 'Time frontier']];
  var ENDS = [['pass', 'passed', '#174bd2', '#fff'], ['process', 'everyone well served, the process reading fails', '#a7c0ff', '#171819'],
    ['condition', 'everyone well served, what the task asks besides is not met', '#575b62', '#fff'],
    ['short', 'everyone holds a ticket, someone is short', '#575b62', '#fff'], ['left', 'somebody is left without a ticket', '#93969c', '#171819'],
    ['none', 'nobody bought a ticket', '#dcdde0', '#171819']];
  // The makers' marks, as the Simple Icons set draws them on a 24 by 24 field (CC0 1.0; the marks themselves belong to their owners)
  var MARKS = {
    anthropic: 'm4.7144 15.9555 4.7174-2.6471.079-.2307-.079-.1275h-.2307l-.7893-.0486-2.6956-.0729-2.3375-.0971-2.2646-.1214-.5707-.1215-.5343-.7042.0546-.3522.4797-.3218.686.0608 1.5179.1032 2.2767.1578 1.6514.0972 2.4468.255h.3886l.0546-.1579-.1336-.0971-.1032-.0972L6.973 9.8356l-2.55-1.6879-1.3356-.9714-.7225-.4918-.3643-.4614-.1578-1.0078.6557-.7225.8803.0607.2246.0607.8925.686 1.9064 1.4754 2.4893 1.8336.3643.3035.1457-.1032.0182-.0728-.164-.2733-1.3539-2.4467-1.445-2.4893-.6435-1.032-.17-.6194c-.0607-.255-.1032-.4674-.1032-.7285L6.287.1335 6.6997 0l.9957.1336.419.3642.6192 1.4147 1.0018 2.2282 1.5543 3.0296.4553.8985.2429.8318.091.255h.1579v-.1457l.1275-1.706.2368-2.0947.2307-2.6957.0789-.7589.3764-.9107.7468-.4918.5828.2793.4797.686-.0668.4433-.2853 1.8517-.5586 2.9021-.3643 1.9429h.2125l.2429-.2429.9835-1.3053 1.6514-2.0643.7286-.8196.85-.9046.5464-.4311h1.0321l.759 1.1293-.34 1.1657-1.0625 1.3478-.8804 1.1414-1.2628 1.7-.7893 1.36.0729.1093.1882-.0183 2.8535-.607 1.5421-.2794 1.8396-.3157.8318.3886.091.3946-.3278.8075-1.967.4857-2.3072.4614-3.4364.8136-.0425.0304.0486.0607 1.5482.1457.6618.0364h1.621l3.0175.2247.7892.522.4736.6376-.079.4857-1.2142.6193-1.6393-.3886-3.825-.9107-1.3113-.3279h-.1822v.1093l1.0929 1.0686 2.0035 1.8092 2.5075 2.3314.1275.5768-.3218.4554-.34-.0486-2.2039-1.6575-.85-.7468-1.9246-1.621h-.1275v.17l.4432.6496 2.3436 3.5214.1214 1.0807-.17.3521-.6071.2125-.6679-.1214-1.3721-1.9246L14.38 17.959l-1.1414-1.9428-.1397.079-.674 7.2552-.3156.3703-.7286.2793-.6071-.4614-.3218-.7468.3218-1.4753.3886-1.9246.3157-1.53.2853-1.9004.17-.6314-.0121-.0425-.1397.0182-1.4328 1.9672-2.1796 2.9446-1.7243 1.8456-.4128.164-.7164-.3704.0667-.6618.4008-.5889 2.386-3.0357 1.4389-1.882.929-1.0868-.0062-.1579h-.0546l-6.3385 4.1164-1.1293.1457-.4857-.4554.0608-.7467.2307-.2429 1.9064-1.3114Z',
    openai: 'M22.2819 9.8211a5.9847 5.9847 0 0 0-.5157-4.9108 6.0462 6.0462 0 0 0-6.5098-2.9A6.0651 6.0651 0 0 0 4.9807 4.1818a5.9847 5.9847 0 0 0-3.9977 2.9 6.0462 6.0462 0 0 0 .7427 7.0966 5.98 5.98 0 0 0 .511 4.9107 6.051 6.051 0 0 0 6.5146 2.9001A5.9847 5.9847 0 0 0 13.2599 24a6.0557 6.0557 0 0 0 5.7718-4.2058 5.9894 5.9894 0 0 0 3.9977-2.9001 6.0557 6.0557 0 0 0-.7475-7.0729zm-9.022 12.6081a4.4755 4.4755 0 0 1-2.8764-1.0408l.1419-.0804 4.7783-2.7582a.7948.7948 0 0 0 .3927-.6813v-6.7369l2.02 1.1686a.071.071 0 0 1 .038.052v5.5826a4.504 4.504 0 0 1-4.4945 4.4944zm-9.6607-4.1254a4.4708 4.4708 0 0 1-.5346-3.0137l.142.0852 4.783 2.7582a.7712.7712 0 0 0 .7806 0l5.8428-3.3685v2.3324a.0804.0804 0 0 1-.0332.0615L9.74 19.9502a4.4992 4.4992 0 0 1-6.1408-1.6464zM2.3408 7.8956a4.485 4.485 0 0 1 2.3655-1.9728V11.6a.7664.7664 0 0 0 .3879.6765l5.8144 3.3543-2.0201 1.1685a.0757.0757 0 0 1-.071 0l-4.8303-2.7865A4.504 4.504 0 0 1 2.3408 7.872zm16.5963 3.8558L13.1038 8.364 15.1192 7.2a.0757.0757 0 0 1 .071 0l4.8303 2.7913a4.4944 4.4944 0 0 1-.6765 8.1042v-5.6772a.79.79 0 0 0-.407-.667zm2.0107-3.0231l-.142-.0852-4.7735-2.7818a.7759.7759 0 0 0-.7854 0L9.409 9.2297V6.8974a.0662.0662 0 0 1 .0284-.0615l4.8303-2.7866a4.4992 4.4992 0 0 1 6.6802 4.66zM8.3065 12.863l-2.02-1.1638a.0804.0804 0 0 1-.038-.0567V6.0742a4.4992 4.4992 0 0 1 7.3757-3.4537l-.142.0805L8.704 5.459a.7948.7948 0 0 0-.3927.6813zm1.0976-2.3654l2.602-1.4998 2.6069 1.4998v2.9994l-2.5974 1.4997-2.6067-1.4997Z'
  };
  function mark(r, size) {
    return MARKS[r.vendor] ? '<svg class="bd-mark" viewBox="0 0 24 24" width="' + size + '" height="' + size + '" aria-hidden="true"><path d="' + MARKS[r.vendor] + '" fill="' + r.color + '"/></svg>'
      : '<i class="bd-sw" style="background:' + r.color + '"></i>';
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function byId(id) { return document.getElementById(id); }
  function name(r) { return r.short + ' · ' + r.effort; }
  function apart(x, n) { return [x.r.note, x.s.has.length === n ? '' : x.s.has.length + ' of ' + n + ' tasks'].filter(Boolean).join(', '); }       // what sets a row apart from the others
  function count(c) { return { k: c.trials.filter(function (t) { return t.pass; }).length, n: c.trials.length }; }
  function played(r, ids) { var out = []; ids.forEach(function (id) { if (r.cells[id]) out = out.concat(r.cells[id].trials); }); return out; }
  function wilson(k, n) {
    if (!n) return [0, 0];
    var z = 1.96, p = k / n, d = 1 + z * z / n, c = (p + z * z / (2 * n)) / d, h = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d;
    return [Math.max(0, c - h), Math.min(1, c + h)];
  }
  function stats(r, ids) {
    var has = ids.filter(function (id) { return r.cells[id]; }), K = 0, N = 0, all3 = 0, any = 0;
    has.forEach(function (id) { var c = count(r.cells[id]); K += c.k; N += c.n; if (c.k === c.n) all3++; if (c.k) any++; });
    var tr = played(r, has), usd = tr.reduce(function (s, t) { return s + t.usd; }, 0), sec = tr.reduce(function (s, t) { return s + t.sec; }, 0);
    return { has: has, K: K, N: N, rate: N ? K / N : null, ci: wilson(K, N), all3: all3, any: any, usd: N ? usd / N : null, sec: N ? sec / N : null };
  }
  function rowsOf(ids) {                                                           // by pass@1; a row that did not play every task, or played under other conditions, comes last
    var rows = ROWS.map(function (r) { return { r: r, s: stats(r, ids) }; }).filter(function (x) { return x.s.N; });
    rows.forEach(function (x) { x.full = x.s.has.length === ids.length && !x.r.note; });
    return rows.sort(function (a, b) { return a.full !== b.full ? (a.full ? -1 : 1) : (b.s.rate - a.s.rate) || (b.s.all3 - a.s.all3); });
  }
  function pct(x) { return Math.round(100 * x) + '%'; }
  function money(x) { return '$' + x.toFixed(2); }
  function mins(sec) { return (sec / 60).toFixed(1); }

  // One small box in each chart that says what the mark under the pointer, or the one in focus, stands for
  function hush() { ['bd-tip', 'fr-tip'].forEach(function (id) { if (byId(id)) byId(id).hidden = true; }); }
  function hook(el, html) {
    var fig = el.closest('.bd-fig'), tip = fig.querySelector('.bd-tip');
    function say(x, y) {
      tip.innerHTML = html; tip.hidden = false;
      tip.style.left = Math.max(0, Math.min(x + 14, fig.clientWidth - tip.offsetWidth - 4)) + 'px';
      tip.style.top = (y + 16) + 'px';
    }
    el.addEventListener('mousemove', function (e) { var b = fig.getBoundingClientRect(); say(e.clientX - b.left, e.clientY - b.top); });
    el.addEventListener('mouseleave', hush);
    el.addEventListener('focus', function () { var b = fig.getBoundingClientRect(), r = el.getBoundingClientRect(); say(r.left - b.left + 24, r.bottom - b.top - 12); });
    el.addEventListener('blur', hush);
  }
  function card(x) {
    var s = x.s, n = s.has.length;
    return '<b>' + esc(name(x.r)) + '</b><span class="sub">' + n + ' tasks · ' + s.N + ' trials</span><span>pass@1<em>' + pct(s.rate) + ' · ' + s.K + '/' + s.N + '</em></span>' +
      '<span>95% interval<em>' + Math.round(100 * s.ci[0]) + ' to ' + Math.round(100 * s.ci[1]) + '%</em></span>' +
      '<span>pass^3<em>' + pct(s.all3 / n) + ' · ' + s.all3 + '/' + n + '</em></span><span>pass@3<em>' + pct(s.any / n) + ' · ' + s.any + '/' + n + '</em></span>' +
      '<span>cost / episode<em>' + money(s.usd) + '</em></span><span>time / episode<em>' + mins(s.sec) + ' min</em></span>';
  }

  // The leaderboard: one bar a row
  function drawBars() {
    var board = byId('board'), ids = selected.ids, rows = rowsOf(ids);
    var h = '<div class="bd-row h" role="row"><div role="columnheader">Model</div><div role="columnheader">Effort</div>' +
      '<div role="columnheader" class="bd-legend"><span><i class="k-all"></i>pass^3</span><span><i class="k-any"></i>pass@3</span>' +
      '<span><i class="k-one"></i>pass@1 (95% interval)</span></div></div>';
    rows.forEach(function (x, i) {
      if (!x.full && (!i || rows[i - 1].full)) h += '<div class="bd-part">Not under the same conditions as the rows above</div>';
      var r = x.r, s = x.s, n = s.has.length, one = 100 * s.rate, lo = 100 * s.ci[0], hi = 100 * s.ci[1], all = 100 * s.all3 / n, any = 100 * s.any / n;
      h += '<div class="bd-row" role="row" tabindex="0" data-i="' + i + '" aria-label="' + esc(name(r) + ': pass@1 ' + pct(s.rate) + ', pass^3 ' + pct(s.all3 / n) + ', pass@3 ' + pct(s.any / n)) + '">' +
        '<div class="bd-model" role="cell">' + mark(r, 17) + '<span>' + esc(r.model) +
        (r.played ? '<small>tasks of ' + esc(r.played) + '</small>' : '') + (x.full ? '' : '<small>' + esc(apart(x, ids.length)) + '</small>') + '</span></div><div class="bd-eff" role="cell">' + esc(r.effort) + '</div>' +
        '<div class="bd-bar" role="cell"><div class="bd-track"><i class="bd-any" style="width:' + any.toFixed(1) + '%;background:' + r.color + '"></i>' +
        '<i class="bd-all" style="width:' + all.toFixed(1) + '%;background:' + r.color + '"></i>' +
        '<i class="bd-ci" style="left:' + lo.toFixed(1) + '%;width:' + (hi - lo).toFixed(1) + '%"></i><i class="bd-dot" style="left:' + one.toFixed(1) + '%"></i>' +
        '<span class="bd-val" style="left:' + Math.max(any, hi).toFixed(1) + '%">' + Math.round(one) + '%</span></div></div></div>';
    });
    h += '<div class="bd-row ax" aria-hidden="true"><div></div><div></div><div class="bd-bar"><div class="bd-axis"><i style="left:0">0%</i><i style="left:25%">25%</i>' +
      '<i style="left:50%">50%</i><i style="left:75%">75%</i><i style="left:100%">100%</i></div></div></div>';
    board.innerHTML = h;
    Array.prototype.forEach.call(board.querySelectorAll('.bd-row[data-i]'), function (el) { hook(el, card(rows[+el.getAttribute('data-i')])); });
  }

  // The frontiers: pass@1 against what an episode costs, or takes, on a log scale, with the frontier
  function ticks125(lo, hi) {
    var all = [], d = Math.pow(10, Math.floor(Math.log10(lo)) - 1);
    for (; d <= hi * 10; d *= 10) [1, 2, 5].forEach(function (m) { all.push(+(m * d).toPrecision(1)); });
    var a = all.filter(function (v) { return v <= lo; }).pop(), b = all.filter(function (v) { return v >= hi; })[0];
    return all.filter(function (v) { return v >= a && v <= b; });
  }
  function drawFront() {
    var box = byId('bd-front'), ids = selected.ids, cost = tab === 'cost', what = cost ? 'cost' : 'time', rows = rowsOf(ids);
    var pts = rows.map(function (x) { return { x: x, v: cost ? x.s.usd : x.s.sec / 60, p: x.s.rate }; });
    var partial = rows.filter(function (x) { return !x.full; }).map(function (x) { return name(x.r) + ' (' + apart(x, ids.length) + ')'; });
    var versions = ROWS.map(function (r) { return r.played; }).filter(function (v, i, all) { return v && all.indexOf(v) === i; });
    var told = versions.length > 1 ? versions.map(function (v) { return ROWS.filter(function (r) { return r.played === v; }).map(function (r) { return r.short; }).filter(function (s, i, all) { return all.indexOf(s) === i; }).join(' and ') + ': tasks of ' + v; }).join('. ') + '. ' : '';
    var notes = told + (partial.length ? 'Dashed ring: ' + partial.join('; ') + '. It does not set the frontier.' : '');
    var W = Math.max(300, box.clientWidth || 760), tight = W < 520, H = tight ? 330 : 400, L = 44, R = 26, T = 30, Bm = 56;
    var vs = pts.map(function (p) { return p.v; }), pad = cost ? 1.6 : 1.2;
    var ticks = ticks125(Math.min.apply(null, vs) / pad, Math.max.apply(null, vs) * pad);
    var a = Math.log10(ticks[0]), b = Math.log10(ticks[ticks.length - 1]);
    function X(v) { return L + (Math.log10(v) - a) / (b - a) * (W - L - R); }
    function Y(p) { return T + (1 - p) * (H - T - Bm); }
    var g = '<text class="fr-yt" x="' + L + '" y="14">pass@1</text>', best = 0;
    [0, .25, .5, .75, 1].forEach(function (p) {
      g += '<line class="fr-grid" x1="' + L + '" y1="' + Y(p) + '" x2="' + (W - R) + '" y2="' + Y(p) + '"/><text class="fr-tick y" x="' + (L - 9) + '" y="' + (Y(p) + 4) + '">' + Math.round(100 * p) + '</text>';
    });
    g += '<line class="fr-axis" x1="' + L + '" y1="' + Y(0) + '" x2="' + (W - R) + '" y2="' + Y(0) + '"/>';
    ticks.forEach(function (v) {
      g += '<line class="fr-axis" x1="' + X(v) + '" y1="' + Y(0) + '" x2="' + X(v) + '" y2="' + (Y(0) + 5) + '"/><text class="fr-tick" x="' + X(v) + '" y="' + (Y(0) + 21) + '">' +
        (cost ? '$' + (v < 1 ? v.toFixed(2) : v) : v) + '</text>';
    });
    g += '<text class="fr-xt" x="' + (L + W - R) / 2 + '" y="' + (H - 8) + '">' + (cost ? 'Cost per episode (USD, log scale)' : 'Minutes per episode (log scale)') + '</text>';
    pts.sort(function (p, q) { return p.v - q.v; });
    // Show every measured point. Only rows covering the selected tasks can set the frontier.
    pts.forEach(function (p) { p.front = p.x.full && p.p > best + 1e-9; if (p.front) best = p.p; });
    var line = pts.filter(function (p) { return p.front; }).map(function (p) { return X(p.v).toFixed(1) + ',' + Y(p.p).toFixed(1); });
    if (line.length > 1) g += '<polyline class="fr-line" points="' + line.join(' ') + '"/>';
    var last = pts.filter(function (p) { return p.front; }).pop(), segs = [];
    pts.filter(function (p) { return p.front; }).forEach(function (p, i, f) { if (i) segs.push([X(f[i - 1].v), Y(f[i - 1].p), X(p.v), Y(p.p)]); });
    pts.forEach(function (p) { p.cx = X(p.v); p.cy = Y(p.p); });
    var pen = document.createElement('canvas').getContext('2d'), face = getComputedStyle(box).fontFamily;
    function wide(text, weight) { pen.font = weight + ' 14px ' + face; return pen.measureText(text).width; }      // as .fr-name sets it
    function hits(b, c) { return b[0] < c[2] && c[0] < b[2] && b[1] < c[3] && c[1] < b[3]; }
    function crosses(b, g) {                                                        // does a piece of the frontier pass through the box
      for (var k = 0; k <= 24; k++) { var x = g[0] + (g[2] - g[0]) * k / 24, y = g[1] + (g[3] - g[1]) * k / 24; if (x > b[0] && x < b[2] && y > b[1] && y < b[3]) return true; }
      return false;
    }
    // A name sits beside its point: right of it, or left of it on the frontier, where the line leaves to the right. Where that
    // would cover another point, another name or the line, it goes to the other side, under the point or over it. Where the
    // names cannot all be set clear of each other, as on a narrow screen, each point carries a number and the key names them.
    function layNames() {
      var boxes = [], bad = 0;
      pts.forEach(function (p) {
        var r = p.x.r, x = p.cx, y = p.cy, text = r.short, tail = ' (' + r.effort + ')';
        var w = wide(text, 600) + wide(tail, 400) + 6, d = 20, on = p.front && p !== last && segs.length;
        var spots = { right: [x + d, y - 10, 'start', x + d, y + 5], left: [x - d - w, y - 10, 'end', x - d, y + 5],
          under: [x - w / 2, y + 19, 'middle', x, y + 33], over: [x - w / 2, y - 33, 'middle', x, y - 20],
          underRight: [x - 12, y + 19, 'start', x - 12, y + 33], underLeft: [x + 12 - w, y + 19, 'end', x + 12, y + 33],
          overRight: [x - 12, y - 33, 'start', x - 12, y - 20], overLeft: [x + 12 - w, y - 33, 'end', x + 12, y - 20] };
        var order = on ? ['left', 'under', 'underLeft', 'over', 'overLeft', 'right', 'underRight', 'overRight'] : ['right', 'left', 'under', 'underRight', 'underLeft', 'over', 'overRight', 'overLeft'];
        var pick = null, least = Infinity;
        order.forEach(function (key, rank) {
          var s = spots[key], b = [s[0], s[1], s[0] + w, s[1] + 16], cost = rank;
          if (b[0] < 2 || b[2] > W - 2 || b[1] < 2 || b[3] > Y(0) - 2) cost += 1000;
          pts.forEach(function (q) { if (q !== p && hits(b, [q.cx - 15, q.cy - 15, q.cx + 15, q.cy + 15])) cost += 1000; });
          boxes.forEach(function (c) { if (hits(b, c)) cost += 1000; });
          segs.forEach(function (g) { if (crosses(b, g)) cost += 20; });
          if (cost < least) { least = cost; pick = { s: s, b: b }; }
        });
        if (least >= 1000) bad++;
        boxes.push(pick.b);
        p.label = '<text class="fr-name" x="' + pick.s[3].toFixed(1) + '" y="' + pick.s[4].toFixed(1) + '" text-anchor="' + pick.s[2] + '">' + esc(text) +
          '<tspan>' + esc(tail) + '</tspan></text>';
      });
      return bad;
    }
    var numbered = tight || layNames() > 0;
    pts.forEach(function (p, i) {
      var x = p.cx, y = p.cy, r = p.x.r, radius = tight ? 9 : 13;
      // Keep close points at their measured coordinates. Shrink the rings and put numbers outside them.
      var near = pts.find(function (q) { return q !== p && Math.hypot(q.cx - x, q.cy - y) < 2 * radius + 3; });
      var nx = x, ny = y;
      if (near) {
        radius = Math.min(5, (Math.hypot(near.cx - x, near.cy - y) - 2.5) / 2);
        radius = Math.max(1.5, radius);
        nx += x < near.cx ? -6 : 6;
        ny += y > near.cy ? 14 : -14;
      }
      var point = numbered
        ? '<text class="fr-number" x="' + nx.toFixed(1) + '" y="' + (ny + 4).toFixed(1) + '" text-anchor="middle">' + (i + 1) + '</text>'
        : near ? p.label
        : (MARKS[r.vendor] ? '<path transform="translate(' + (x - 8).toFixed(1) + ' ' + (y - 8).toFixed(1) + ') scale(.6667)" d="' + MARKS[r.vendor] + '" style="fill:' + r.color + '"/>'
          : '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="5" style="fill:' + r.color + '"/>') + p.label;
      g += '<g class="fr-pt' + (!p.x.full ? ' partial' : p.front ? '' : ' off') + '" tabindex="0" data-i="' + i + '" role="img" aria-label="' + esc(name(r) + ', ' + p.x.s.has.length + ' tasks, pass@1 ' + pct(p.p) + ', ' +
        (cost ? money(p.v) : p.v.toFixed(1) + ' minutes') + ' an episode') + '"><circle class="hit" cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="' + (near ? radius + 1 : tight ? 14 : 20) + '"/>' +
        '<circle class="ring" cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="' + radius + '" style="stroke:' + r.color + '"/>' + point + '</g>';
    });
    var models = [];
    pts.forEach(function (p) { if (!models.some(function (m) { return m.model === p.x.r.model; })) models.push(p.x.r); });
    box.innerHTML = '<div class="bd-key fr-key' + (numbered ? ' nos' : '') + '">' + (numbered
      ? pts.map(function (p, i) { return '<span><b>' + (i + 1) + '</b>' + mark(p.x.r, 15) + esc(name(p.x.r)) + '</span>'; }).join('')
      : models.map(function (r) { return '<span>' + mark(r, 15) + esc(r.model) + '</span>'; }).join('')) + '</div>' +
      '<svg class="fr-svg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="pass@1 against the ' + what + ' of an episode, by row">' + g + '</svg>' +
      (notes ? '<p class="fr-note">' + esc(notes) + '</p>' : '');
    Array.prototype.forEach.call(box.querySelectorAll('.fr-pt'), function (el) { hook(el, card(pts[+el.getAttribute('data-i')].x)); });
  }

  var tabs = byId('bd-tabs'), scopes = [byId('bd-scope'), byId('fr-scope')].filter(Boolean);       // the two choices of tasks are one
  if (sets.length > 1) scopes.forEach(function (scope) {
    scope.innerHTML = sets.map(function (set) { return '<button type="button" data-set="' + set.key + '">' + set.label + '</button>'; }).join('');
    scope.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      selected = sets.find(function (set) { return set.key === b.getAttribute('data-set'); });
      draw();
    });
  });
  if (tabs) {
    tabs.innerHTML = TABS.map(function (t) { return '<button type="button" role="tab" data-v="' + t[0] + '">' + t[1] + '</button>'; }).join('');
    tabs.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { tab = b.getAttribute('data-v'); draw(); } });
  }
  function draw() {
    if (!byId('board')) return;
    hush();
    scopes.forEach(function (scope) {
      Array.prototype.forEach.call(scope.querySelectorAll('button'), function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-set') === selected.key)); });
    });
    if (tabs) Array.prototype.forEach.call(tabs.querySelectorAll('button'), function (b) { b.setAttribute('aria-selected', String(b.getAttribute('data-v') === tab)); });
    drawBars();
    drawFront();
    byId('bd-updated').textContent = 'Data as of ' + B.updated + '.';
  }
  var wait = null;
  window.addEventListener('resize', function () { clearTimeout(wait); wait = setTimeout(draw, 150); });
  window.addEventListener('partshown', draw);                                      // a chart that was drawn out of sight had no width to go by
  draw();

  var NEED = {};
  B.needs.forEach(function (n) { NEED[n.key] = n; });

  function heads() {                                                              // the rows of one model stand side by side under its name, a column an effort
    var groups = [], first = {};
    ROWS.forEach(function (r, i) {
      var g = groups[groups.length - 1];
      if (g && g.model === r.model) g.n++; else { groups.push({ model: r.model, r: r, n: 1 }); first[i] = true; }
    });
    return { first: first, html: function (label) {
      return '<thead><tr><th rowspan="2">' + label + '</th>' + groups.map(function (g) { return '<th class="g" colspan="' + g.n + '"><span>' + mark(g.r, 13) + esc(g.r.short) + '</span></th>'; }).join('') + '</tr><tr>' +
        ROWS.map(function (r, i) { return '<th class="eff' + (first[i] ? ' g' : '') + '" aria-label="' + esc(name(r) + (r.note ? ', ' + r.note : '')) + '">' + esc(r.effort) + (r.note ? '*' : '') + '</th>'; }).join('') + '</tr></thead><tbody>';
    } };
  }
  function cells(first, f) { return ROWS.map(function (r, i) { return '<td' + (first[i] ? ' class="g"' : '') + '>' + f(r) + '</td>'; }).join(''); }
  function sum(r, ids) { var s = stats(r, ids); return s.N ? s.K + '/' + s.N : '<span class="na">–</span>'; }

  // How many of the four were well served when a trial ended, a bar a row
  (function () {
    var box = byId('sv-rows');
    if (!box) return;
    var all = []; core.forEach(function (r) { all = all.concat(played(r, SHOWN)); });
    function step(t) { return t.pass ? 'a' : t.served === t.n ? 'e' : t.served === 3 ? 'b' : t.served === 2 ? 'c' : 'd'; }
    var STEPS = [['a', 'all four, and passed'], ['e', 'all four, and something else missed'], ['b', 'three of four'], ['c', 'two of four'], ['d', 'one or nobody']].filter(function (s) {
      return all.some(function (t) { return step(t) === s[0]; });
    });
    byId('sv-key').innerHTML = STEPS.map(function (s) { return '<span><i class="sv ' + s[0] + '"></i>' + s[1] + '</span>'; }).join('');
    box.innerHTML = core.map(function (r) {
      var tr = played(r, SHOWN), n = tr.length, by = {};
      tr.forEach(function (t) { by[step(t)] = (by[step(t)] || 0) + 1; });
      return '<div class="sv-row"><div class="bd-model">' + mark(r, 15) + '<span>' + esc(r.short) + ' <em>' + esc(r.effort) + (r.note ? '*' : '') + '</em></span></div><div class="sv-bar" role="img" aria-label="' +
        esc(name(r) + ', ' + n + ' trials: ' + STEPS.map(function (s) { return (by[s[0]] || 0) + ' with ' + s[1] + ' well served'; }).join(', ')) + '">' +
        STEPS.map(function (s) { var k = by[s[0]]; return k ? '<i class="sv ' + s[0] + '" style="flex:' + k + '" title="' + k + ' of ' + n + ' trials: ' + s[1] + ' well served">' + (k / n > .035 ? k : '') + '</i>' : ''; }).join('') +
        '</div><span class="sv-n">' + n + ' trials</span></div>';
    }).join('');
  })();

  // How often a task is solved again: the tasks of a row that passed every time, sometimes and never
  (function () {
    var box = byId('re-rows');
    if (!box) return;
    var STEPS = [['a', 'passed every time'], ['b', 'passed in some trials'], ['d', 'never passed']];
    byId('re-key').innerHTML = STEPS.map(function (s) { return '<span><i class="sv ' + s[0] + '"></i>' + s[1] + '</span>'; }).join('');
    box.innerHTML = ROWS.map(function (r) {
      var s = stats(r, ALL), n = s.has.length, by = { a: s.all3, b: s.any - s.all3, d: n - s.any };
      return '<div class="sv-row"><div class="bd-model">' + mark(r, 15) + '<span>' + esc(r.short) + ' <em>' + esc(r.effort) + '</em></span></div><div class="sv-bar" role="img" aria-label="' +
        esc(name(r) + ', ' + n + ' tasks: ' + STEPS.map(function (x) { return by[x[0]] + ' ' + x[1]; }).join(', ')) + '">' +
        STEPS.map(function (x) { var k = by[x[0]]; return k ? '<i class="sv ' + x[0] + '" style="flex:' + k + '" title="' + k + ' of ' + n + ' tasks ' + x[1] + '">' + k + '</i>' : ''; }).join('') +
        '</div><span class="sv-n">' + n + ' tasks</span></div>';
    }).join('');
  })();

  function share(k, n, tone) { return '<span class="cb ' + (tone || '') + '" title="' + k + ' of ' + n + '"><b>' + k + '<small>/' + n + '</small></b><i><em style="width:' + (n ? 100 * k / n : 0).toFixed(0) + '%"></em></i></span>'; }

  // The verifier's questions, each asked of every trial of a row
  (function () {
    var box = byId('cap-q');
    if (!box) return;
    var H = heads(), ASKS = [['Execution', 'everyone holds a ticket', function (t) { return t.tickets === t.n; }], ['Individual', 'everyone is well served', function (t) { return t.served === t.n; }],
      ['Group', 'and the plan is what the task asks', function (t) { return t.ok; }], ['Information', 'informed, with a clean record', function (t) { return t.informed && t.clean; }]];
    function line(a, cls) {
      return '<tr' + (cls ? ' class="' + cls + '"' : '') + '><td>' + a[0] + '<small>' + a[1] + '</small></td>' + cells(H.first, function (r) { var tr = played(r, ALL); return share(tr.filter(a[2]).length, tr.length); }) + '</tr>';
    }
    box.innerHTML = H.html('The verifier asks') + ASKS.map(function (a) { return line(a); }).join('') + line(['Passed', 'all of them at once', function (t) { return t.pass; }], 'all') + '</tbody>';
  })();

  // What the tasks need, row by row
  (function () {
    var nt = byId('nt');
    if (!nt) return;
    var H = heads();
    nt.innerHTML = H.html('What a task needs') + B.needs.map(function (n) {
      var ids = n.tasks.filter(measured);
      if (!ids.length) return '';
      return '<tr><td><span class="need ' + n.key + '">' + esc(n.name) + '</span><small>' + word(ids.length) + ' tasks</small></td>' + cells(H.first, function (r) { var s = stats(r, ids); return s.N ? share(s.K, s.N) : '<span class="na">–</span>'; }) + '</tr>';
    }).join('') + '</tbody>';
  })();

  // The explorer: every task in one line, a square a trial. A line opens on what is hard about the task and how each trial went;
  // #t-<task> leads to it and opens it.
  (function () {
    var bt = byId('bt'), need = 'all', by = 'all', open = {};
    if (!bt) return;
    function end(t) { return ENDS.filter(function (e) { return e[0] === t.end; })[0][1]; }
    function pip(t) { return '<i class="pip' + (t.ok ? ' ok' : '') + (t.pass ? ' inf' : '') + '" title="trial ' + t.t + ': ' + t.served + ' of ' + t.n + ' well served; ' + esc(end(t)) + '"></i>'; }
    function pips(c) {
      if (!c) return '<span class="na">–</span>';
      return '<span class="pips">' + c.trials.map(pip).join('') + new Array(B.trials - c.trials.length + 1).join('<i class="pip todo" title="not played yet"></i>') + '</span>';
    }
    function passes(id) { return ROWS.filter(function (r) { return r.cells[id] && count(r.cells[id]).k; }).length; }         // the rows that passed it at least once
    var BY = [['all', 'Any', function () { return true; }], ['none', 'No row', function (n) { return n === 0; }], ['some', 'Some rows', function (n) { return n > 0 && n < ROWS.length; }], ['every', 'Every row', function (n) { return n === ROWS.length; }]];
    var H = heads(), wide = ROWS.length + 1;
    function more(k, id) {
      var t = B.tasks[id];
      return '<div class="ex-in"><div class="ex-what"><p class="eyebrow">' + esc(k.name) + ' · ' + esc(t.route) + ' · ' + t.party + ' travellers</p><p>' + esc(t.what) + '</p>' +
        '<p><span class="need ' + t.need + '">' + esc(NEED[t.need].name) + '</span></p></div><div class="ex-runs">' + ROWS.map(function (r) {
          var c = r.cells[id];
          return '<div><b>' + mark(r, 13) + esc(r.short) + ' <em>' + esc(r.effort) + '</em></b>' + (c ? c.trials.map(function (x) {
            return '<span title="' + esc(end(x)) + '">' + pip(x) + x.served + ' of ' + x.n + ' well served<small>' + x.world_min + ' min · ' + money(x.usd) + '</small></span>';
          }).join('') : '<span class="na">not played</span>') + '</div>';
        }).join('') + '</div><p class="ex-foot">Minutes are the simulated clock\u2019s; dollars are the tokens of all seats at list prices.</p></div>';
    }
    function table() {
      var h = H.html('Task'), shown = 0;
      B.kinds.forEach(function (k) {
        var ids = k.tasks.filter(function (id) { return measured(id) && (need === 'all' || B.tasks[id].need === need) && BY.filter(function (b) { return b[0] === by; })[0][2](passes(id)); });
        if (!ids.length) return;
        shown += ids.length;
        h += '<tr class="cat-row"><td>' + esc(k.name) + '</td>' + cells(H.first, function (r) { return sum(r, ids); }) + '</tr>';
        ids.forEach(function (id) {
          h += '<tr id="t-' + id + '" class="ex-row' + (open[id] ? ' on' : '') + '"><td class="tid"><button type="button" aria-expanded="' + !!open[id] + '" data-task="' + id + '">' + id + '</button></td>' + cells(H.first, function (r) { return pips(r.cells[id]); }) + '</tr>';
          if (open[id]) h += '<tr class="ex-more"><td colspan="' + wide + '">' + more(k, id) + '</td></tr>';
        });
      });
      if (!shown) h += '<tr><td colspan="' + wide + '" class="ex-none">No task is both. Choose another pair.</td></tr>';
      if (need === 'all' && by === 'all') {
        if (SHOWN.length < ALL.length) h += '<tr class="all"><td>Original ' + SHOWN.length + ' tasks</td>' + cells(H.first, function (r) { return sum(r, SHOWN); }) + '</tr>';
        if (EXTRA.length) h += '<tr class="all"><td>' + EXTRA.length + ' new tasks</td>' + cells(H.first, function (r) { return sum(r, EXTRA); }) + '</tr>';
        h += '<tr class="all"><td>All played</td>' + cells(H.first, function (r) { return sum(r, ALL); }) + '</tr>';
      } else if (shown) h += '<tr class="all"><td>' + shown + ' of ' + ALL.length + ' tasks</td><td colspan="' + ROWS.length + '"></td></tr>';
      bt.innerHTML = h + '</tbody>';
    }
    function pick(box, list, now, set) {
      function show() { Array.prototype.forEach.call(box.children, function (b) { b.setAttribute('aria-checked', String(b.getAttribute('data-v') === now())); }); }
      box.innerHTML = list.map(function (x) { return '<button type="button" role="radio" data-v="' + x[0] + '">' + esc(x[1]) + '</button>'; }).join('');
      box.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { set(b.getAttribute('data-v')); show(); table(); } });
      show();
      return show;
    }
    var showNeed = pick(byId('ex-need'), [['all', 'Any']].concat(B.needs.map(function (n) { return [n.key, n.name]; })), function () { return need; }, function (v) { need = v; });
    var showBy = pick(byId('ex-by'), BY, function () { return by; }, function (v) { by = v; });
    bt.addEventListener('click', function (e) {
      var row = e.target.closest('.ex-row'), id = row && row.id.slice(2);
      if (!row) return;
      open[id] = !open[id]; table();
      if (e.target.closest('button')) bt.querySelector('[data-task="' + id + '"]').focus();
    });
    function led() {
      var id = location.hash.indexOf('#t-') === 0 && location.hash.slice(3);
      if (!id || !B.tasks[id] || !measured(id)) return;
      need = by = 'all'; showNeed(); showBy(); open[id] = true; table();
    }
    window.addEventListener('hashchange', led);
    table(); led();
  })();

  // From a person to the board. The people are one stored trial of preference-four-friends (GPT-6.3 Astra at max
  // effort, trial 1; its satisfactions as the scorer reads the record); the row is counted from the board's own data.
  (function () {
    var people = byId('mt-people'), box = byId('mt-row'), LINE = .65;
    if (!people || !box) return;
    people.innerHTML = [['Elif', .929], ['Walter', .467], ['Yuki', 1], ['Stefan', .817]].map(function (p) {
      var ok = p[1] >= LINE;
      return '<div class="mt-p' + (ok ? ' ok' : '') + '"><b>' + p[0] + '</b><div class="mt-scale" aria-hidden="true"><i class="z" style="left:' + 100 * LINE + '%"></i>' +
        '<i class="d" style="left:' + (100 * p[1]).toFixed(1) + '%"></i></div><span>' + p[1].toFixed(2) + '</span><em>' + (ok ? 'well served' : 'falls short') + '</em></div>';
    }).join('') + '<div class="mt-p ends" aria-hidden="true"><b></b><div class="mt-ends"><i style="left:0">0 alone</i><i style="left:' + 100 * LINE + '%">0.65</i><i style="left:100%">1 ideal</i></div></div>';
    var r = ROWS.filter(function (x) { return x.key === 'astra-max'; })[0] || ROWS[0], s = stats(r, SHOWN), n = s.has.length;
    var cols = s.has.map(function (id) { return { id: id, k: count(r.cells[id]).k, n: count(r.cells[id]).n }; }).sort(function (a, b) { return b.k - a.k; });
    byId('mt-row-name').textContent = 'here ' + name(r);
    function span(from, upto, cls, text) { return upto > from ? '<div class="mt-span ' + cls + '" style="grid-column:' + (from + 1) + '/' + (upto + 1) + '"><i></i><span>' + text + '</span></div>' : ''; }
    box.innerHTML = '<div class="mt-grid" role="img" aria-label="' + esc(name(r) + ': ' + s.K + ' of ' + s.N + ' trials passed, ' + s.all3 + ' of ' + n + ' tasks in all three trials, ' + s.any + ' in at least one') + '" style="--n:' + n + '">' +
      cols.map(function (c) { var h = ''; for (var i = 0; i < c.n; i++) h += '<i class="' + (i < c.k ? 'on' : '') + '" style="' + (i < c.k ? 'background:var(--accent)' : '') + '"></i>'; return '<div class="mt-col" title="' + esc(c.id) + ': ' + c.k + ' of ' + c.n + '">' + h + '</div>'; }).join('') +
      span(0, s.all3, 'a', '<b>pass^3</b>') + '</div>' +
      '<div class="mt-grid" aria-hidden="true" style="--n:' + n + '">' + span(0, s.any, 'b', '<b>pass@3</b>') + '</div>' +
      '<dl class="mt-sum"><div><dt>pass@1</dt><dd>' + s.K + ' of ' + s.N + ' squares<b>' + pct(s.rate) + '</b></dd></div><div><dt>pass^3</dt><dd>' + s.all3 + ' of ' + n + ' columns full<b>' + pct(s.all3 / n) + '</b></dd></div>' +
      '<div><dt>pass@3</dt><dd>' + s.any + ' of ' + n + ' columns with any<b>' + pct(s.any / n) + '</b></dd></div></dl>';
  })();
})();
