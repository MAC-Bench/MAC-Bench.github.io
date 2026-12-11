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
