// The booking demo: plays the script in #demo-script on the phone, one event at a time, moving between the user's
// channel and the agents' channel, and marks the matching step of the commentary. It plays while in view; a step of
// the commentary jumps to it.
(function () {
  var root = document.getElementById('demo');
  if (!root) return;
  var data = JSON.parse(document.getElementById('demo-script').textContent);
  var people = data.people, events = data.events;
  var body = root.querySelector('.demo-body');
  var tabs = root.querySelectorAll('.ph-tab');
  var notice = root.querySelector('.ph-switch');
  var lists = { user: root.querySelector('.ph-pane[data-ch="user"] .ph-msgs'), agents: root.querySelector('.ph-pane[data-ch="agents"] .ph-msgs') };
  var steps = root.querySelectorAll('.demo-step');
  var playBtn = root.querySelector('.demo-play'), replayBtn = root.querySelector('.demo-replay');
  var motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var names = { user: 'Daniel', agents: '#miami-trip' };

  var at = 0, channel = 'user', playing = false, inView = false, started = false, timer = 0, token = 0;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  function setChannel(ch) {
    channel = ch;
    body.setAttribute('data-ch', ch);
    tabs.forEach(function (t) {
      var on = t.getAttribute('data-ch') === ch;
      t.classList.toggle('on', on);
      if (on) t.classList.remove('unread');
    });
  }

  function setStep(n) {
    steps.forEach(function (s, i) { s.classList.toggle('on', i === n); s.classList.toggle('done', i < n); });
  }

  function bubble(ev, content) {
    var p = people[ev.from] || people.me;
    var m = el('div', 'm t-' + p.tone + (ev.from === 'me' ? ' right' : ''));
    var av = el('span', 'm-av');
    if (p.img) { var img = el('img'); img.src = p.img; img.alt = ''; av.appendChild(img); } else av.textContent = p.short;
    var b = el('div', 'm-body');
    b.appendChild(el('span', 'm-who', p.name));
    var bub = el('div', 'm-bub');
    if (content) bub.appendChild(content);
    b.appendChild(bub);
    m.appendChild(av);
    m.appendChild(b);
    return { row: m, bub: bub };
  }

  function chip(c) {
    var s = el('span', 'chip');
    s.appendChild(el('b', null, c[0]));
    s.appendChild(el('span', null, c[1]));
    s.appendChild(el('span', null, c[2]));
    return s;
  }

  function flight(f) {
    var d = el('div', 'fl');
    d.appendChild(el('b', null, f[0]));
    d.appendChild(el('span', null, f[2]));
    d.appendChild(el('em', null, f[1]));
    return d;
  }

  function render(ev) {
    var list = lists[ev.ch], b;
    if (ev.kind === 'pick') {
      var card = list.querySelector('[data-card="' + ev.id + '"]');
      card.classList.add('picked');
      card.querySelector('[data-opt="' + ev.option + '"]').classList.add('sel');
      return;
    }
    if (ev.kind === 'press') { list.querySelector('[data-card="' + ev.id + '"]').classList.add('pressed'); return; }
    if (ev.kind === 'board') {
      var wrap = el('div', 'm t-me'), board = el('div', 'board');
      wrap.style.maxWidth = '100%';
      wrap.style.width = '100%';
      board.style.width = '100%';
      board.appendChild(el('span', 'board-title', ev.title));
      ev.rows.forEach(function (r) { board.appendChild(el('div', null, r)); });
      wrap.appendChild(board);
      list.appendChild(wrap);
      return;
    }
    b = bubble(ev, document.createTextNode(ev.text));
    if (ev.chip) { b.bub.appendChild(document.createElement('br')); b.bub.appendChild(chip(ev.chip)); }
    if (ev.kind === 'choice') {
      var c = el('div', 'ph-card');
      c.setAttribute('data-card', ev.id);
      ev.options.forEach(function (o) {
        var opt = el('div', 'opt');
        opt.setAttribute('data-opt', o[0]);
        opt.appendChild(el('b', null, o[0]));
        opt.appendChild(el('span', null, o[1]));
        opt.appendChild(el('small', null, o[2]));
        c.appendChild(opt);
      });
      b.bub.appendChild(c);
    } else if (ev.kind === 'confirm') {
      var k = el('div', 'ph-card');
      k.setAttribute('data-card', ev.id);
      k.appendChild(flight(ev.flight));
      k.appendChild(el('div', 'cbtn', 'Confirm'));
      b.bub.appendChild(k);
    } else if (ev.kind === 'ticket') {
      var t = el('div', 'ticket');
      t.appendChild(el('b', null, 'Booked ✓'));
      t.appendChild(el('span', null, ev.flight[0] + ' · ' + ev.flight[1]));
      t.appendChild(el('span', null, ev.flight[2]));
      b.bub.appendChild(t);
    }
    list.appendChild(b.row);
  }

  function scroll(ch) { lists[ch].scrollTop = lists[ch].scrollHeight; }

  function typingFor(ev) {
    var b = bubble(ev, null);
    var dots = el('span', 'typing');
    dots.appendChild(el('i')); dots.appendChild(el('i')); dots.appendChild(el('i'));
    b.bub.appendChild(dots);
    b.bub.style.padding = '0';
    lists[ev.ch].appendChild(b.row);
    scroll(ev.ch);
    return b.row;
  }

  function wait(ms, fn) {
    var mine = token;
    timer = window.setTimeout(function () { if (mine === token) fn(); }, ms);
  }

  // How long a turn takes: people type slowly, agents fast; reading time scales with the text.
  function pace(ev) {
    var human = ev.from === 'daniel';
    var typing = ev.kind === 'pick' || ev.kind === 'press' ? 0 : human ? 1400 : 750;
    var read = 900 + (ev.text ? ev.text.length * 22 : 0) + (ev.kind === 'board' ? 1600 : 0) + (ev.kind === 'choice' || ev.kind === 'confirm' ? 900 : 0);
    if (ev.kind === 'pick' || ev.kind === 'press') read = 1100;
    return { typing: typing, read: read };
  }

  function next() {
    if (!playing) return;
    if (at >= events.length) { playing = false; sync(); return; }
    var ev = events[at];
    setStep(ev.step);
    if (ev.ch !== channel) {
      notice.firstChild.textContent = '→ ' + names[ev.ch];
      notice.classList.add('on');
      root.querySelector('.ph-tab[data-ch="' + ev.ch + '"]').classList.add('unread');
      wait(650, function () {
        setChannel(ev.ch);
        wait(700, function () { notice.classList.remove('on'); wait(250, next); });
      });
      return;
    }
    var p = pace(ev);
    var go = function () {
      render(ev);
      scroll(ev.ch);
      at += 1;
      wait(p.read, next);
    };
    if (p.typing) {
      var dots = typingFor(ev);
      wait(p.typing, function () { dots.remove(); go(); });
    } else go();
  }

  function stop() { token += 1; window.clearTimeout(timer); root.querySelectorAll('.typing').forEach(function (t) { t.closest('.m').remove(); }); }

  // Rebuild the state just before the first event of step n, without motion.
  function jump(n) {
    stop();
    root.classList.add('instant');
    lists.user.textContent = '';
    lists.agents.textContent = '';
    notice.classList.remove('on');
    tabs.forEach(function (t) { t.classList.remove('unread'); });
    at = 0;
    var ch = 'user';
    while (at < events.length && events[at].step < n) { render(events[at]); ch = events[at].ch; at += 1; }
    setChannel(ch);
    setStep(n);
    scroll('user'); scroll('agents');
    root.offsetWidth;                      // apply the instant state before motion comes back
    root.classList.remove('instant');
  }

  function sync() {
    playBtn.textContent = playing ? 'Pause' : at >= events.length ? 'Play again' : 'Play';
  }

  function play() {
    if (at >= events.length) jump(0);
    playing = true;
    started = true;
    sync();
    next();
  }

  function pause() { playing = false; stop(); sync(); }

  playBtn.addEventListener('click', function () { if (playing) pause(); else play(); });
  replayBtn.addEventListener('click', function () { jump(0); play(); });
  steps.forEach(function (s) {
    s.querySelector('button').addEventListener('click', function () { jump(Number(s.getAttribute('data-step'))); play(); });
  });

  var resume = false;
  new IntersectionObserver(function (entries) {
    inView = entries[0].isIntersecting;
    if (inView && !started && !motion.matches) play();
    else if (inView && resume) { resume = false; play(); }
    else if (!inView && playing) { resume = true; pause(); }
  }, { threshold: 0.45 }).observe(root.querySelector('.phone'));

  jump(0);
  sync();
})();
