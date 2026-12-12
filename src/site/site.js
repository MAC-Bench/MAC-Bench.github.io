// The contents column marks the section being read.
(function () {
  var links = document.querySelectorAll('.toc a');
  var secs = Array.prototype.map.call(links, function (a) { return document.getElementById(a.getAttribute('data-sec')); });
  function onRead() {
    var mark = window.innerHeight * 0.3, at = 0;
    secs.forEach(function (s, i) { if (s && s.getBoundingClientRect().top < mark) at = i; });
    links.forEach(function (a, i) { a.classList.toggle('on', i === at); });
  }

  window.addEventListener('scroll', onRead, { passive: true });
  onRead();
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
