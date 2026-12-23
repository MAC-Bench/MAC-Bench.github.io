// Not on the page any more: the player of the task execution (stage.py) and the switch between it and the booking demo.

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

// See it run: one switch shows the booking demo or the task execution. Links to #demo or #task-execution pick the view.
(function () {
  var switcher = document.querySelector('.runs .switch');
  if (!switcher) return;
  var section = switcher.closest('.runs');
  var tabs = Array.prototype.slice.call(switcher.querySelectorAll('[role="tab"]'));

  function select(id, focus) {
    tabs.forEach(function (tab) {
      var on = tab.getAttribute('data-panel') === id;
      tab.setAttribute('aria-selected', on);
      tab.tabIndex = on ? 0 : -1;
      document.getElementById(tab.getAttribute('data-panel')).hidden = !on;
      if (on && focus) tab.focus();
    });
    switcher.setAttribute('data-active', id);
  }

  tabs.forEach(function (tab, i) {
    tab.addEventListener('click', function () {
      select(tab.getAttribute('data-panel'));
      history.replaceState(null, '', '#' + tab.getAttribute('data-panel'));
    });
    tab.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      e.preventDefault();
      var next = tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
      select(next.getAttribute('data-panel'), true);
      history.replaceState(null, '', '#' + next.getAttribute('data-panel'));
    });
  });

  function fromHash(scroll, instant) {
    var id = window.location.hash.slice(1);
    if (!tabs.some(function (t) { return t.getAttribute('data-panel') === id; })) return;
    select(id);
    if (scroll) section.scrollIntoView({ block: 'start', behavior: instant ? 'instant' : 'smooth' });
  }
  window.addEventListener('hashchange', function () { fromHash(true); });
  fromHash(false);                                   // the view at once; the jump once the page has its layout
  window.addEventListener('load', function () { fromHash(true, true); });
})();
