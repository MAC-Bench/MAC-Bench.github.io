// Task execution: plays the steps of #task-execution on one stage. At each step, an element with data-on="0-2,5" is
// shown when the step is in its ranges; the stage carries data-step and data-phase (1, 2 or 3) for what moves.
// It loops while in view; a chapter jumps to its first step.
(function () {
  var section = document.getElementById('task-execution');
  if (!section || !section.querySelector('.x-stage')) return;
  var stage = section.querySelector('.x-stage');
  var times = JSON.parse(stage.getAttribute('data-times')).map(function (s) { return s * 1000; });
  var cuts = [0];
  times.forEach(function (t) { cuts.push(cuts[cuts.length - 1] + t); });
  var total = cuts[cuts.length - 1];
  var shown = Array.prototype.map.call(section.querySelectorAll('[data-on]'), function (el) {
    var set = [];
    el.getAttribute('data-on').split(',').forEach(function (part) {
      var ab = part.split('-').map(Number);
      for (var i = ab[0]; i <= (ab.length > 1 ? ab[1] : ab[0]); i++) set.push(i);
    });
    return { el: el, set: set };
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
    if (last !== null) elapsed = (elapsed + now - last) % total;
    last = now;
    draw();
    frame = window.requestAnimationFrame(tick);
  }

  function sync() {
    toggle.textContent = playing ? 'Pause' : 'Play';
    if (playing && inView && !document.hidden) {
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
