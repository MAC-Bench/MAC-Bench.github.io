// The booking demo: plays the script in #demo-script on the phone, one event at a time, moving between the user's
// channel and the agents' channel, and marks the matching step of the commentary. It plays while in view; a step of
// the commentary jumps to it.
(function () {
  var root = document.getElementById('demo');
  if (!root) return;
  var data = JSON.parse(document.getElementById('demo-script').textContent);
  var people = data.people, events = data.events;
  var body = root.querySelector('.demo-body');
  var phone = root.querySelector('.phone');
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

  // Glide a channel to its bottom. Done here rather than with CSS smooth scrolling: two scroll requests in one frame
  // (a message and the typing dots that answer it) can leave a smooth scroll stuck until the next one snaps it into place.
  // A call during a glide restarts it from where the list is, so the list never jumps.
  var glide = { user: 0, agents: 0 };
  function scroll(ch) {
    var l = lists[ch];
    window.cancelAnimationFrame(glide[ch]);
    glide[ch] = 0;
    if (root.classList.contains('instant') || motion.matches) { l.scrollTop = l.scrollHeight; return; }
    var from = l.scrollTop, t0 = 0;
    glide[ch] = window.requestAnimationFrame(function step(now) {
      if (!t0) t0 = now;
      var k = Math.min((now - t0) / 360, 1), e = 1 - Math.pow(1 - k, 3);
      l.scrollTop = from + (l.scrollHeight - l.clientHeight - from) * e;
      glide[ch] = k < 1 ? window.requestAnimationFrame(step) : 0;
    });
  }

  function typingFor(ev, late) {
    var b = bubble(ev, null);
    if (late) b.row.style.animationDelay = '.1s';  // fades in just after the message it answers, in the same scroll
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

  // How much there is to read in an event.
  function weight(ev) {
    if (!ev) return 0;
    return (ev.text ? ev.text.length : 0) + (ev.chip ? 20 : 0) + (ev.kind === 'board' ? 150 : 0) +
      (ev.kind === 'choice' || ev.kind === 'confirm' ? 60 : 0);
  }

  // The pause before an event starts. An agent starts thinking as soon as a message lands: its typing dots are the
  // reading time, so they go into the list with the message (one scroll, not two) and only fade in a moment later.
  // Only a channel change, Daniel's taps and Daniel's own replies wait for the viewer to read.
  function gap(prev, ev) {
    if (!prev) return 300;
    if (ev.ch !== prev.ch) return 600 + Math.min(weight(prev) * 8, 1250);
    if (ev.kind === 'pick' || ev.kind === 'press') return 1500;
    if (ev.from === 'daniel') return prev.kind === 'pick' || prev.kind === 'press' ? 300 : 800;
    return 0;
  }

  // How long the typing dots show: an agent thinks about what it just read, Daniel types what he writes.
  function typing(prev, ev) {
    if (ev.kind === 'pick' || ev.kind === 'press') return 0;
    if (ev.from === 'daniel') return 900 + Math.min(ev.text.length * 11, 900);
    return 850 + Math.min(weight(prev) * 3, 350);
  }

  function next() {
    if (!playing) return;
    if (at >= events.length) { playing = false; sync(); return; }
    var ev = events[at], prev = events[at - 1], g = gap(prev, ev);
    var start = function () {
      setStep(ev.step);
      if (ev.ch === channel) { show(ev, prev, g === 0); return; }
      notice.firstChild.textContent = '→ ' + names[ev.ch];
      notice.classList.add('on');
      root.querySelector('.ph-tab[data-ch="' + ev.ch + '"]').classList.add('unread');
      wait(300, function () {
        setChannel(ev.ch);
        wait(400, function () { notice.classList.remove('on'); show(ev, prev, false); });
      });
    };
    if (g) wait(g, start); else start();
  }

  function show(ev, prev, late) {
    var t = typing(prev, ev);
    var go = function () { render(ev); scroll(ev.ch); at += 1; next(); };
    if (t) {
      if (late) t += 100;
      var dots = typingFor(ev, late);
      wait(t, function () { dots.remove(); go(); });
    } else go();
  }

  function stop() { token += 1; window.clearTimeout(timer); root.querySelectorAll('.typing').forEach(function (t) { t.closest('.m').remove(); }); }

  // Rebuild the state just before the first event of step n, without motion.
  function jump(n) {
    stop();
    playing = false;                       // its timers are gone; the caller plays again if it should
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
    if (playing) return;                   // a second chain of timers would play every event twice
    if (at >= events.length) jump(0);
    playing = true;
    started = true;
    sync();
    next();
  }

  function pause() { playing = false; stop(); sync(); }

  playBtn.addEventListener('click', function () { if (playing) pause(); else play(); });
  replayBtn.addEventListener('click', function () { jump(0); play(); });
  var resume = false;
  steps.forEach(function (s) {
    s.querySelector('button').addEventListener('click', function () {
      jump(Number(s.getAttribute('data-step')));
      if (inView) play();
      else { pause(); resume = true; }
    });
  });

  new IntersectionObserver(function (entries) {
    inView = entries[0].isIntersecting;
    if (inView && resume) { resume = false; play(); }
    else if (inView && !started && !motion.matches) play();
    else if (!inView && playing) { resume = true; pause(); }
  }, { threshold: 0.45 }).observe(phone);

  jump(0);
  // Give the paused phone its opening message before it enters the viewport.
  render(events[at]);
  at += 1;
  sync();
})();
