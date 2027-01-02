// One part of the page at a time: the opening, the benchmark, the results, the tasks, the pages for developers. A link to anything
// in a part shows the part and goes there, so every address of the page keeps its meaning. The contents column marks the section
// being read. Without this script the parts stand one below the other. Runs last, when everything a link can lead to is drawn.
(function () {
  var root = document.documentElement, parts = all('.part'), links = all('.toc a[data-sec]'), strip = document.querySelector('.toc'), name = document.title, at = '';
  function all(sel, from) { return Array.prototype.slice.call((from || document).querySelectorAll(sel)); }
  function key(el) { return el.getAttribute('data-part'); }

  function show(where) {
    if (where === at) return;
    at = where;
    root.setAttribute('data-at', where);
    parts.forEach(function (p) { p.classList.toggle('on', key(p) === where); });
    all('.toc .group, .toc .items').forEach(function (el) { el.classList.toggle('on', key(el) === where); });
    all('.bar nav a[data-part]').forEach(function (a) {
      if (key(a) === (where === 'scene' ? 'tasks' : where)) { a.setAttribute('aria-current', 'true'); document.title = a.textContent + ' \u00b7 ' + name; } else a.removeAttribute('aria-current');
    });
    if (where === 'home') document.title = name;
    window.dispatchEvent(new Event('partshown'));
  }
  function go() {
    var id = decodeURIComponent(location.hash.slice(1)), el = id && document.getElementById(id), part = el && el.closest('.part');
    show(part ? key(part) : 'home');
    for (var up = el; up; up = up.parentElement) if (up.tagName === 'DETAILS') up.open = true;
    if (part && el !== part) el.scrollIntoView({ behavior: 'instant', block: 'start' }); else window.scrollTo({ top: 0, behavior: 'instant' });
    read();
  }
  function read() {
    var mark = window.innerHeight * 0.3, on = null;
    links.forEach(function (a) {
      var sec = document.getElementById(a.getAttribute('data-sec'));
      if (sec.closest('.part').classList.contains('on') && (!on || sec.getBoundingClientRect().top < mark)) on = a;
    });
    if (!on || on.classList.contains('on')) return;
    links.forEach(function (a) { a.classList.toggle('on', a === on); });
    strip.scrollLeft = on.offsetLeft - strip.clientWidth / 3;                       // only the narrow screen's row can move
  }
  function bar() { root.style.setProperty('--bar', document.querySelector('.bar').offsetHeight + 'px'); }       // the contents stick under it on a narrow screen
  window.addEventListener('resize', bar);
  bar();
  window.addEventListener('hashchange', go);
  window.addEventListener('scroll', read, { passive: true });
  go();
})();
