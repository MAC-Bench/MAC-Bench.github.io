// Task execution: plays the steps of #task-execution on one stage. At each step, an element with data-on="0-2,5" is
// shown when the step is in its ranges; the stage carries data-step and data-phase (1, 2 or 3) for what moves.
// Arrows (.x-arrow) are drawn each frame between the elements their data-from and data-to name, so they follow the
// pieces as they move; data-flow lists the steps at which an arrow carries something.
// It loops while in view; a chapter jumps to its first step.
(function () {
  var section = document.getElementById('task-execution');
  if (!section || !section.querySelector('.x-stage')) return;
  var stage = section.querySelector('.x-stage');
  var svg = stage.querySelector('.x-arrows');
  var times = JSON.parse(stage.getAttribute('data-times')).map(function (s) { return s * 1000; });
  var cuts = [0];
  times.forEach(function (t) { cuts.push(cuts[cuts.length - 1] + t); });
  var total = cuts[cuts.length - 1];

  function steps(spec) {
    var set = [];
    (spec || '').split(',').forEach(function (part) {
      if (!part) return;
      var ab = part.split('-').map(Number);
      for (var i = ab[0]; i <= (ab.length > 1 ? ab[1] : ab[0]); i++) set.push(i);
    });
    return set;
  }

  var shown = Array.prototype.map.call(section.querySelectorAll('[data-on]'), function (el) {
    return { el: el, set: steps(el.getAttribute('data-on')) };
  });
  var arrows = Array.prototype.map.call(svg.querySelectorAll('.x-arrow'), function (g) {
    return { g: g, path: g.querySelector('path'), kind: g.getAttribute('data-kind'), flow: steps(g.getAttribute('data-flow')),
             from: document.getElementById(g.getAttribute('data-from')), to: document.getElementById(g.getAttribute('data-to')) };
  });
  var chapters = Array.prototype.map.call(section.querySelectorAll('[data-jump]'), function (b) {
    return { el: b, from: Number(b.getAttribute('data-from')), to: Number(b.getAttribute('data-to')) };
  });
  var toggle = section.querySelector('.x-play');
  var motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var playing = !motion.matches, inView = false, elapsed = 0, last = null, frame = 0, step = -1;

  function phase(n) { return n <= 2 ? 1 : n <= 5 ? 2 : 3; }

  function show(n) {
    if (n === step) return;
    step = n;
    stage.setAttribute('data-step', n);
    stage.setAttribute('data-phase', phase(n));
    shown.forEach(function (s) { s.el.classList.toggle('on', s.set.indexOf(n) >= 0); });
    arrows.forEach(function (a) { a.g.classList.toggle('flow', a.flow.indexOf(n) >= 0); });
  }

  // A box relative to the stage, in pixels.
  function box(el, base) {
    var r = el.getBoundingClientRect();
    return { l: r.left - base.left, r: r.right - base.left, t: r.top - base.top, b: r.bottom - base.top,
             x: (r.left + r.right) / 2 - base.left, y: (r.top + r.bottom) / 2 - base.top };
  }

  function route(kind, f, t) {
    var g = 7, p, q, k;
    if (kind === 'down' || kind === 'both-down') {
      p = [f.x, f.b + g]; q = [t.x, t.t - g];
      k = (q[1] - p[1]) / 2;
      return 'M' + p + 'C' + [p[0], p[1] + k] + ' ' + [q[0], q[1] - k] + ' ' + q;
    }
    if (kind === 'arc') {
      p = [f.x + (t.x > f.x ? 1 : -1) * (f.r - f.l) * 0.25, f.t - g]; q = [t.x, t.t - g];
      k = 16 + Math.abs(q[0] - p[0]) * 0.1;
      return 'M' + p + 'C' + [p[0], p[1] - k] + ' ' + [q[0], q[1] - k] + ' ' + q;
    }
    // side and both: from the facing edges, bowing gently upwards
    var right = t.x > f.x;
    p = [right ? f.r + g : f.l - g, f.y]; q = [right ? t.l - g : t.r + g, t.y];
    k = Math.min(26, Math.abs(q[0] - p[0]) * 0.18);
    var dx = (q[0] - p[0]) / 3;
    return 'M' + p + 'C' + [p[0] + dx, p[1] - k] + ' ' + [q[0] - dx, q[1] - k] + ' ' + q;
  }

  function drawArrows() {
    var base = stage.getBoundingClientRect();
    svg.setAttribute('viewBox', '0 0 ' + base.width + ' ' + base.height);
    arrows.forEach(function (a) {
      if (!a.g.classList.contains('on') || !a.from || !a.to) return;
      a.path.setAttribute('d', route(a.kind, box(a.from, base), box(a.to, base)));
    });
  }

  function draw() {
    var n = 0;
    while (n < times.length - 1 && elapsed >= cuts[n + 1]) n++;
    show(n);
    chapters.forEach(function (c) {
      var a = cuts[c.from], b = cuts[c.to + 1];
      c.el.style.setProperty('--p', Math.min(1, Math.max(0, (elapsed - a) / (b - a))));
      c.el.classList.toggle('on', n >= c.from && n <= c.to);
    });
  }

  function tick(now) {
    if (playing) {
      if (last !== null) elapsed = (elapsed + now - last) % total;
      last = now;
      draw();
    }
    drawArrows();                          // also while paused, so arrows follow pieces still settling
    frame = window.requestAnimationFrame(tick);
  }

  function sync() {
    toggle.textContent = playing ? 'Pause' : 'Play';
    if (!playing) last = null;
    if (inView && !document.hidden) {
      if (!frame) frame = window.requestAnimationFrame(tick);
    } else if (frame) {
      window.cancelAnimationFrame(frame);
      frame = 0;
      last = null;
    }
  }

  // Jump without replaying every transition on the way.
  function jump(n) {
    stage.classList.add('instant');
    elapsed = cuts[n];
    step = -1;
    draw();
    drawArrows();
    stage.offsetWidth;
    stage.classList.remove('instant');
  }

  toggle.addEventListener('click', function () { playing = !playing; sync(); });
  chapters.forEach(function (c) {
    c.el.addEventListener('click', function () { jump(c.from); if (!motion.matches) playing = true; sync(); });
  });
  stage.querySelector('.x-file').addEventListener('focus', function () { playing = false; sync(); });
  document.addEventListener('visibilitychange', sync);
  new IntersectionObserver(function (entries) {
    inView = entries[0].intersectionRatio >= 0.35;
    sync();
  }, { threshold: [0, 0.35] }).observe(stage);
  draw();
  sync();
})();
