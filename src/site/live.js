// See it run: the pictures of the online app, one step at a time. It moves on by itself while in view, until the reader picks a
// step or pauses it, or if they ask for less motion.
(function () {
  var root = document.getElementById('live');
  if (!root) return;
  var shots = root.querySelectorAll('.live-shots img'), items = root.querySelectorAll('.live-steps li');
  var toggle = document.getElementById('live-toggle'), app = document.getElementById('live-app');
  var N = items.length, at = 0, timer = null, inView = false;
  // on a narrow screen the steps stand under the picture, and words that change by themselves would move the page
  var held = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce), (max-width: 860px)').matches);
  root.classList.add('js');
  toggle.hidden = false;

  function show(n) {
    at = (n + N) % N;
    Array.prototype.forEach.call(items, function (li, i) {
      var on = i === at, button = li.querySelector('button');
      li.classList.toggle('on', on);
      shots[i].classList.toggle('on', on);
      shots[i].setAttribute('aria-hidden', on ? 'false' : 'true');
      if (on) { button.setAttribute('aria-current', 'step'); app.textContent = button.querySelector('small').textContent; }
      else button.removeAttribute('aria-current');
    });
  }
  function run() {
    clearInterval(timer);
    timer = held || !inView ? null : setInterval(function () { show(at + 1); }, 5000);
    toggle.textContent = held ? 'Play' : 'Pause';
  }
  toggle.addEventListener('click', function () { held = !held; if (!held) show(at + 1); run(); });
  Array.prototype.forEach.call(items, function (li, i) {
    li.querySelector('button').addEventListener('click', function () { held = true; show(i); run(); });
  });
  show(0);
  run();
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { inView = es[es.length - 1].isIntersecting; run(); }, { threshold: 0.35 }).observe(root);
  }
})();
