/* The simulated site inside a page: a Python runtime in the browser holds one episode, and this
   shell is its browser window. Every link and every form of the site becomes a call into Python;
   nothing is sent anywhere. */
(function () {
  "use strict";
  const SITE = "https://www.terntravel.example";
  const $ = (id) => document.getElementById(id);
  const frame = $("frame");
  let py = null, world = null, tasks = [], cookie = "", assets = {}, here = "/", seat = "";

  function say(text, bad) {
    $("status").textContent = text;
    $("status").classList.toggle("bad", Boolean(bad));
  }

  // What runs inside the site's frame: it hands every navigation to the shell.
  const BRIDGE = `(function () {
    function go(method, url, body) { parent.postMessage({ type: "nav", method: method, url: url, body: body || "" }, "*"); }
    function local(href) { return href && !/^[a-z][a-z0-9+.-]*:/i.test(href) && href.slice(0, 2) !== "//"; }
    document.addEventListener("click", function (e) {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
      var a = e.target.closest && e.target.closest("a[href]");
      if (!a) return;
      var href = a.getAttribute("href");
      if (href.charAt(0) === "#") { e.preventDefault(); var el = document.getElementById(href.slice(1)); if (el) { el.scrollIntoView(); if (el.focus) el.focus(); } return; }
      if (!local(href)) { a.target = "_blank"; a.rel = "noopener"; return; }
      e.preventDefault();
      go("GET", href);
    });
    window.addEventListener("submit", function (e) {
      if (e.defaultPrevented) return;
      e.preventDefault();
      var f = e.target, s = e.submitter, data;
      try { data = new FormData(f, s); } catch (x) { data = new FormData(f); if (s && s.name) data.append(s.name, s.value); }
      var action = (s && s.getAttribute("formaction")) || f.getAttribute("action") || "";
      var method = ((s && s.getAttribute("formmethod")) || f.getAttribute("method") || "get").toUpperCase();
      var body = new URLSearchParams(data).toString();
      if (method === "GET") go("GET", action.split("?")[0] + (body ? "?" + body : "")); else go("POST", action, body);
    });
  })();`;

  function request(method, target, body) {
    const out = world.request(method, target, body || "", cookie).toJs({ dict_converter: Object.fromEntries });
    for (const [name, value] of out.headers) {
      if (name.toLowerCase() === "set-cookie") {
        const pair = value.split(";")[0];
        cookie = pair.endsWith("=") ? "" : pair;
      }
    }
    return out;
  }

  function header(out, name) {
    const found = out.headers.find(([k]) => k.toLowerCase() === name);
    return found ? found[1] : "";
  }

  function render(html) {
    html = html.replace('<link rel="stylesheet" href="/static/site.css">', "<style>" + assets["site.css"] + "</style>")
               .replace('<link rel="stylesheet" href="/static/widgets.css">', "<style>" + assets["widgets.css"] + "</style>")
               .replace('<script src="/static/site.js" defer></script>', "<script>" + assets["site.js"].replace(/<\/script/g, "<\\/script") + "</script>")
               .replace("</body>", "<script>" + BRIDGE + "</script></body>");
    frame.srcdoc = html;
  }

  function navigate(method, target, body, push) {
    let out = request(method, target, body), hops = 0, landed = method === "GET" ? target : null;
    while ([301, 302, 303, 307, 308].includes(out.status) && hops++ < 6) {
      landed = header(out, "location");
      out = request("GET", landed);
    }
    if (landed) {                                           // a form answered in place keeps the address it was sent from
      here = landed;
      if (push !== false) history.pushState({ target: here }, "", "#" + here);
    }
    $("address").textContent = SITE + here;
    render(out.body);
    tick();
  }

  function tick() {
    const c = world.clock().toJs({ dict_converter: Object.fromEntries });
    $("clock").textContent = "World time " + c.world_time.slice(0, 16).replace("T", " ") + " UTC" + (c.episode === "closed" ? " · ended" : "");
  }

  function drawer(title, node) {
    $("drawer-title").textContent = title;
    $("drawer-body").replaceChildren(node);
    $("drawer").hidden = false;
    $("drawer-close").focus();
  }

  function brief() {
    const box = document.createElement("div"), note = document.createElement("p"), pre = document.createElement("pre");
    note.className = "fine";
    note.textContent = "This is the brief an agent gets, word for word. It names the actions of the programming interface; on the site the same things are pages and buttons. The travellers answer messages and requests on their own.";
    pre.textContent = world.card(seat);
    box.append(note, pre);
    drawer("Your brief", box);
  }

  function finish() {
    if (!confirm("End this session and see the result? The world then runs on to the end of its day, and nothing more can be booked.")) return;
    const r = world.result().toJs({ dict_converter: Object.fromEntries });
    const box = document.createElement("div");
    const verdict = document.createElement("p");
    verdict.className = "verdict " + (r.solved ? "yes" : "no");
    verdict.textContent = !r.scored ? "This session could not be scored." : r.solved ? "Solved: the travellers got what the task asked for." : "Not solved: the task's goal was not reached.";
    box.append(verdict);
    if (r.scored) {
      const facts = document.createElement("dl");
      facts.className = "facts";
      for (const [k, v] of [["Calls you made", r.calls], ["Session ended by you on the site", r.finished ? "yes" : "no"]]) {
        const dt = document.createElement("dt"), dd = document.createElement("dd");
        dt.textContent = k; dd.textContent = v; facts.append(dt, dd);
      }
      box.append(facts);
    }
    const note = document.createElement("p");
    note.textContent = "The score comes from replaying the record of your calls in a fresh world, as it does for an agent. Choose another scenario to play again.";
    box.append(note);
    drawer("Result", box);
    navigate("GET", here, "", false);
  }

  function start(task) {
    say("Starting the world of “" + task.title + "”…");
    setTimeout(function () {                                // let the message paint before Python takes the thread
      try {
        py.globals.set("task_json", JSON.stringify(task.task));
        py.runPython("import json\nfrom macbench.web.embedded import Embedded\nworld = Embedded(json.loads(task_json))");
        world = py.globals.get("world");
        cookie = "";
        for (const name of ["site.css", "widgets.css", "site.js"]) {
          const got = request("GET", "/static/" + name);
          assets[name] = got.status === 200 ? got.body : "";
        }
        seat = world.seats().toJs({ dict_converter: Object.fromEntries })[0].seat;
        request("POST", "/login", "seat=" + encodeURIComponent(seat) + "&next=%2F");
        $("intro").hidden = true;
        $("browser").hidden = false;
        for (const id of ["clock", "brief-open", "finish", "restart"]) $(id).hidden = false;
        navigate("GET", "/");
        brief();
      } catch (e) {
        say("The world could not be started: " + e, true);
      }
    }, 30);
  }

  function choose() {
    world = null;
    $("drawer").hidden = true;
    $("browser").hidden = true;
    $("intro").hidden = false;
    for (const id of ["clock", "brief-open", "finish", "restart"]) $(id).hidden = true;
    history.replaceState(null, "", location.pathname + location.search);
    say("Choose a scenario.");
    const list = $("scenarios");
    list.replaceChildren(...tasks.map(function (task) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "scenario";
      const t = document.createElement("strong"), d = document.createElement("span");
      t.textContent = task.title; d.textContent = task.brief;
      b.append(t, d);
      b.addEventListener("click", () => start(task));
      return b;
    }));
    list.hidden = false;
  }

  async function boot() {
    try {
      say("Loading the Python runtime…");
      py = await loadPyodide({ indexURL: window.MACBENCH_RUNTIME });
      say("Loading packages…");
      await py.loadPackage(["pydantic", "tzdata"]);
      say("Unpacking the world…");
      const [zip, listed] = await Promise.all([fetch("macbench.zip?v=" + window.MACBENCH_BUILD).then((r) => r.arrayBuffer()), fetch("tasks.json?v=" + window.MACBENCH_BUILD).then((r) => r.json())]);
      py.unpackArchive(zip, "zip", { extractDir: "/lib/macbench_site" });
      py.runPython('import sys\nsys.path.insert(0, "/lib/macbench_site")');
      tasks = listed;
      choose();
    } catch (e) {
      say("The simulation could not be loaded: " + e, true);
    }
  }

  window.addEventListener("message", function (e) {
    if (e.source !== frame.contentWindow || !world || !e.data || e.data.type !== "nav") return;
    navigate(e.data.method, e.data.url, e.data.body);
  });
  window.addEventListener("popstate", function (e) {
    if (world) navigate("GET", (e.state && e.state.target) || location.hash.slice(1) || "/", "", false);
  });
  $("back").addEventListener("click", () => history.back());
  $("reload").addEventListener("click", () => navigate("GET", here, "", false));
  $("brief-open").addEventListener("click", brief);
  $("finish").addEventListener("click", finish);
  $("restart").addEventListener("click", function () { if (confirm("Leave this world and choose another scenario?")) choose(); });
  $("drawer-close").addEventListener("click", () => { $("drawer").hidden = true; });
  boot();
})();
