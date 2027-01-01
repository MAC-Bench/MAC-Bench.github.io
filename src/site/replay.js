// The replay: the record of the example, one entry at a time, with how each of the four stands. What is still to come is pale, and
// the verifier's answers show when the last entry is in. Reads #replay-data, which replay.py writes.
(function () {
  var box = document.getElementById('rp'), src = document.getElementById('replay-data');
  if (!box || !src) return;
  var D = JSON.parse(src.textContent), E = D.entries, n = 0, timer = null;
  function id(x) { return document.getElementById(x); }
  var list = id('rp-list'), rows = list.children, play = id('rp-play'), slide = id('rp-slide'), people = box.querySelectorAll('.rp-p');
  box.classList.add('ready');
  Array.prototype.forEach.call(box.querySelectorAll('[data-face]'), function (el) { var t = id('face-' + el.getAttribute('data-face')); if (t) el.innerHTML = t.innerHTML; });
  function show(to) {
    n = Math.max(0, Math.min(E.length, to));
    for (var i = 0; i < rows.length; i++) { rows[i].classList.toggle('now', i === n - 1); rows[i].classList.toggle('yet', i >= n); }
    var one = E[n - 1], row = rows[Math.max(0, n - 1)];
    Array.prototype.forEach.call(people, function (p, i) {
      var is = one ? one.now[i] : 'no ticket';
      p.querySelector('.rp-now').textContent = is;
      p.className = 'rp-p ' + is.replace(/ /g, '-') + (one && one.who === p.getAttribute('data-who') ? ' here' : '');
    });
    slide.value = n;
    id('rp-clock').textContent = one ? one.at + ' \u00b7 ' + n + ' of ' + E.length : 'before the first word';
    id('rp-prev').disabled = n === 0; id('rp-next').disabled = n === E.length;
    box.classList.toggle('over', n === E.length);
    list.scrollTop = row.offsetTop - Math.max(10, (list.clientHeight - row.offsetHeight) / 2);
  }
  function stop() { clearInterval(timer); timer = null; play.textContent = n === E.length ? 'Play again' : 'Play'; }
  play.addEventListener('click', function () {
    if (timer) return stop();
    if (n === E.length) show(0);
    play.textContent = 'Pause';
    timer = setInterval(function () { show(n + 1); if (n === E.length) stop(); }, 1100);
  });
  id('rp-prev').addEventListener('click', function () { show(n - 1); stop(); });
  id('rp-next').addEventListener('click', function () { show(n + 1); stop(); });
  slide.addEventListener('input', function () { show(+slide.value); stop(); });
  list.addEventListener('click', function (e) { var row = e.target.closest('li'); if (row) { show(+row.getAttribute('data-n') + 1); stop(); } });
  window.addEventListener('partshown', function () { show(n); if (timer && !box.offsetParent) stop(); });
  show(1);
})();

// Two runs side by side: one pair at a time
(function () {
  var pick = document.getElementById('fp-pick'), box = document.getElementById('fps');
  if (!pick || !box) return;
  function show(key) {
    Array.prototype.forEach.call(pick.children, function (b) { b.setAttribute('aria-checked', String(b.getAttribute('data-pair') === key)); });
    Array.prototype.forEach.call(box.children, function (p) { p.hidden = p.getAttribute('data-pair') !== key; });
  }
  pick.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) show(b.getAttribute('data-pair')); });
  show(pick.firstElementChild.getAttribute('data-pair'));
})();
