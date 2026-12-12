"""The site's one page, with animated stories of a booking and of a task's execution.

Laid out after the report pages of research benchmarks: a title over a short lead, a contents column that follows
the reader, few words, and figures that carry the argument. The benchmark measurements and personal cards come from
data/travel.json, written by tools/export_travel.py from the code repository's main branch.
"""
from __future__ import annotations

from html import escape

from .demo import demo
from .execution import execution_story

CODE = "https://github.com/MAC-Bench/MAC-benchmark"


def money(cents: int) -> str:
    return f"${cents / 100:,.2f}"


def num(x: float) -> str:
    return f"{x:.2f}".replace("-", "−")


# --- drawing pieces (line art in the page's own tokens) ----------------------------------------------------------------------

def person(x: float, y: float, tone: str, s: float = 1.0) -> str:
    """A standing figure whose feet are at (x, y)."""
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path class="d-body d-{tone}" d="M-15 0v-30a15 15 0 0 1 30 0v30z"/>'
            f'<circle class="d-head" cx="0" cy="-58" r="12"/></g>')


def robot(x: float, y: float, s: float = 1.0) -> str:
    """An agent's head, centred on (x, y)."""
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<line class="d-stroke" x1="0" y1="-22" x2="0" y2="-31"/><circle class="d-accent" cx="0" cy="-33" r="3.5"/>'
            f'<rect class="d-bot" x="-20" y="-22" width="40" height="34" rx="10"/>'
            f'<circle class="d-eye" cx="-8" cy="-6" r="3.6"/><circle class="d-eye" cx="8" cy="-6" r="3.6"/>'
            f'<rect class="d-eye" x="-6" y="3" width="12" height="2.4" rx="1.2"/></g>')


def svg(viewbox: str, label: str, body: str, cls: str = "") -> str:
    return (f'<svg class="{cls}" viewBox="{viewbox}" role="img" aria-label="{escape(label)}" '
            f'xmlns="http://www.w3.org/2000/svg">{body}</svg>')


# --- 1. the architecture of the travel system ---------------------------------------------------------------------------------

def architecture() -> str:
    names = ("Maya", "Daniel", "Priya", "Lucas")
    tones = ("peach", "ink", "sage", "amber")
    ys = (96, 176, 256, 336)
    b = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         '<path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>')
    for x, head, sub in ((130, "People", "played by the world"), (445, "Agents", "one per traveller"), (800, "Flight world", "one server, one clock")):
        b += f'<text class="a-head" x="{x}" y="34">{head}</text><text class="a-sub" x="{x}" y="54">{sub}</text>'
    for name, tone, y in zip(names, tones, ys):
        b += (f'<rect class="a-card a-{tone}" x="40" y="{y - 28}" width="180" height="56" rx="12"/>' + person(78, y + 22, tone, 0.62)
              + f'<text class="a-name" x="104" y="{y + 5}">{name}</text>'
              f'<line class="a-talk" x1="220" y1="{y}" x2="358" y2="{y}"/>'
              f'<rect class="a-card a-agent" x="360" y="{y - 28}" width="170" height="56" rx="12"/>' + robot(394, y + 4, 0.62)
              + f'<text class="a-name" x="420" y="{y + 5}">Agency</text>')
    b += '<text class="a-edge" x="289" y="384">note · questions · approval</text>'
    for y0, y1 in zip(ys, ys[1:]):
        b += f'<path class="a-msg" d="M530 {y0 + 8} C 562 {y0 + 24}, 562 {y1 - 24}, 530 {y1 - 8}"/>'
    b += '<text class="a-edge a-hot" x="556" y="384">agents message each other</text>'
    b += '<path class="a-call" d="M572 216 H 640" marker-end="url(#ah)"/>'
    b += '<text class="a-edge" x="606" y="204">36 actions</text>'
    # the world
    b += '<rect class="a-world" x="646" y="68" width="314" height="296" rx="16"/>'
    rows = [("Tools", "MCP · Duffel-style API · website"), ("Rules", "no ticket without the traveller's consent"),
            ("State", "flights · fares · seats · tickets"), ("Clock", "every call logged, sealed, replayable")]
    for i, (k, v) in enumerate(rows):
        y = 104 + i * 64
        b += (f'<rect class="a-row" x="664" y="{y - 22}" width="278" height="48" rx="10"/>'
              f'<text class="a-k" x="680" y="{y + 7}">{k}</text><text class="a-v" x="738" y="{y + 7}">{escape(v)}</text>')
    # truth and scoring
    b += ('<rect class="a-card a-persona" x="40" y="430" width="180" height="76" rx="12"/>'
          '<text class="a-name" x="56" y="460">Personal card</text><text class="a-small" x="56" y="482">hidden values → words</text>'
          '<path class="a-dash" d="M130 430 V 368" marker-end="url(#ah)"/>'
          '<rect class="a-card a-solver" x="360" y="430" width="170" height="76" rx="12"/>'
          '<text class="a-name" x="376" y="460">Solver</text><text class="a-small" x="376" y="482">every plan → the truth</text>'
          '<path class="a-dash" d="M220 468 H 356" marker-end="url(#ah)"/><text class="a-edge" x="289" y="458">values</text>'
          '<rect class="a-card a-score" x="646" y="430" width="314" height="76" rx="12"/>'
          '<text class="a-name" x="662" y="460">Scorer</text><text class="a-small" x="662" y="482">replays the record → two results</text>'
          '<path class="a-call" d="M530 468 H 642" marker-end="url(#ah)"/><text class="a-edge" x="588" y="458">truth</text>'
          '<path class="a-call" d="M803 364 V 426" marker-end="url(#ah)"/><text class="a-edge" x="812" y="400" text-anchor="start">sealed record</text>')
    return svg("0 0 1000 530", "The travel system. Four travellers, played by the world from their personal cards, each talk to an "
               "agency of their own: a note, questions and approvals. The agencies send messages to each other and act in the flight "
               "world through 36 actions, over MCP, a Duffel-style API or a website. The world holds the rules, the flights, fares, "
               "seats and tickets, and a clock that logs and seals every call. A solver reads the travellers' hidden values and every "
               "plan the world allows and computes the truth; the scorer replays the sealed record against it and gives each agency's "
               "result and the party's.", b, "fig-svg")


# --- 2. the personal card -----------------------------------------------------------------------------------------------------

def persona(d: dict) -> str:
    P = d["persona"]
    T = {t["seat"]: t for t in d["travellers"]}
    dan = T["traveler_b"]
    l3 = next(l for l in P["levels"] if l["level"] == "l3")["notes"]["traveler_b"]
    l1 = next(l for l in P["levels"] if l["level"] == "l1")["notes"]["traveler_b"]
    l3_tail = l3[l3.index("from my place.") + len("from my place."):].strip()
    l1_tail = l1[l1.index("from my place.") + len("from my place."):].strip()
    card = f"""
      <div class="pcard">
        <div class="pcol">
          <p class="eyebrow">Values · scorer only</p>
          <h4>{escape(dan["name"])}</h4>
          <dl class="pvals">
            <dt>a kilometre to the airport</dt><dd>{money(dan["per_km_cents"])}</dd>
            <dt>a friend on the same flight</dt><dd>{money(dan["friend_cents"])}</dd>
            <dt>threshold, signs from</dt><dd>{num(dan["threshold"])}</dd>
            <dt>pass line, well served from</dt><dd>{num(dan["pass_line"])}</dd>
          </dl>
        </div>
        <div class="parrow" aria-hidden="true">→</div>
        <div class="pcol">
          <p class="eyebrow">Judgement · nobody</p>
          <h4>Decides for himself</h4>
          <ul class="plist">
            <li>prices every plan he is shown by these values</li>
            <li>two plans within {money(P["band_cents"])} are “about the same”</li>
            <li>signs a plan within his limit, refuses one past it</li>
          </ul>
        </div>
        <div class="parrow" aria-hidden="true">→</div>
        <div class="pcol pwords">
          <p class="eyebrow">Words · what the agent sees</p>
          <h4>Writes, answers, signs</h4>
          <blockquote>“{escape(l1_tail)}”</blockquote>
          <p class="ptags"><span>a</span><span>b</span><span>same</span><span>unsure</span></p>
          <p class="psay">“{escape(P["tone"]["glad"])}”<br>“{escape(P["tone"]["willing"])}”</p>
        </div>
      </div>"""
    rows = "".join(f'<tr><td class="lvl">{i + 1}</td><td>“{escape(f["says"])}”<small>{money(f["low"])}–{money(f["high"])} a friend</small></td>'
                   f'<td>“{escape(k["says"])}”<small>{money(k["low"])}–{money(k["high"])} a km</small></td></tr>'
                   for i, (f, k) in enumerate(zip(P["friend_scale"], P["km_scale"])))
    scale = (f'<div class="tbl"><table><thead><tr><th></th><th>A friend on board</th><th>The way to the airport</th></tr></thead>'
             f'<tbody>{rows}</tbody></table></div>')
    shown = {"l0": "values and range on the card", "l1": "values on the card; the traveller says what they ask for",
             "l2": "only the fixed sentences of the note", "l3": "a note in their own words"}
    ladder = "".join(f'<li><b>{escape(l["level"])}</b><span>{escape(shown[l["level"]])}</span></li>' for l in P["levels"])
    return f"""
    <section class="sec" id="personal-card">
      <h2>Personal card</h2>
      <p>Every traveller is played by the world from a personal card. The values are hidden; a judgement decides what the
        traveller says and signs; the agent only ever sees the words.</p>
      {card.lstrip()}
      <p>How strongly a traveller puts a thing says what it is worth to them. Nobody ever states a figure: asked, they reply
        “{escape(P["no_figure"].split(".")[0])}.”</p>
      {scale}
      <h3>Four levels of what an agent is told</h3>
      <ol class="ladder">{ladder}</ol>
      <p class="aside">At l3 Daniel writes: “{escape(l3_tail)}” The values behind it are the same at every level.</p>
    </section>"""


# --- 3. metrics and artifacts ----------------------------------------------------------------------------------------------

def scale(d: dict) -> str:
    lo, hi = -0.3, 1.0
    x0, x1, top, step = 110, 840, 62, 54
    xs = lambda v: x0 + (max(lo, min(hi, v)) - lo) / (hi - lo) * (x1 - x0)
    plans = {p["groups"][0]["airport"]: p for p in d["plans"] if len(p["groups"]) == 1}
    t0 = d["travellers"][0]
    b = ""
    for v, label in ((0.0, "booking alone"), (t0["threshold"], "signs"), (t0["pass_line"], "pass line"), (1.0, "ideal")):
        b += (f'<line class="m-tick" x1="{xs(v):.1f}" y1="{top - 12}" x2="{xs(v):.1f}" y2="{top + step * 4 - 16}"/>'
              f'<text class="m-axis" x="{xs(v):.1f}" y="{top - 36}">{label}</text><text class="m-num" x="{xs(v):.1f}" y="{top - 20}">{num(v)}</text>')
    for i, t in enumerate(d["travellers"]):
        y = top + i * step
        s = t["seat"]
        b += (f'<text class="m-name" x="{x0 - 16}" y="{y + 9}">{escape(t["name"].split()[0])}</text>'
              f'<rect class="m-z0" x="{x0}" y="{y - 8}" width="{xs(t["threshold"]) - x0:.1f}" height="26" rx="5"/>'
              f'<rect class="m-z1" x="{xs(t["threshold"]):.1f}" y="{y - 8}" width="{xs(t["pass_line"]) - xs(t["threshold"]):.1f}" height="26"/>'
              f'<rect class="m-z2" x="{xs(t["pass_line"]):.1f}" y="{y - 8}" width="{x1 - xs(t["pass_line"]):.1f}" height="26" rx="5"/>')
        for airport in ("EWR", "LGA", "JFK"):
            cx, cy = xs(plans[airport]["satisfaction"][s]), y + 5
            if airport == "JFK":
                b += f'<circle class="m-mk m-jfk" cx="{cx:.1f}" cy="{cy}" r="7.5"/>'
            elif airport == "LGA":
                b += f'<path class="m-mk m-lga" d="M{cx:.1f} {cy - 8.5}l8.5 8.5l-8.5 8.5l-8.5 -8.5z"/>'
            else:
                b += f'<rect class="m-mk m-ewr" x="{cx - 6.5:.1f}" y="{cy - 6.5}" width="13" height="13" rx="2"/>'
    label = ("Each traveller's satisfaction with three plans for all four. Kennedy: "
             + ", ".join(num(plans["JFK"]["satisfaction"][t["seat"]]) for t in d["travellers"]) + ". LaGuardia: "
             + ", ".join(num(plans["LGA"]["satisfaction"][t["seat"]]) for t in d["travellers"]) + ". Newark: "
             + ", ".join(num(plans["EWR"]["satisfaction"][t["seat"]]) for t in d["travellers"]) + ".")
    return svg(f"0 0 880 {top + step * 4 - 8}", label, b, "fig-svg")


def verdict(d: dict) -> str:
    w = d["ways"][d["reference_script"]]
    agencies = [t["agency"] for t in d["travellers"]]
    lines = [f'  "own:{a}": {w["own"][a]:.4f},' for a in agencies]
    lines += [f'  "own_passes:{a}": {1.0 if w["passes"][t["seat"]] else 0.0},' for a, t in zip(agencies, d["travellers"])]
    lines += [f'  "in_range": {1.0 if w["in_range"] else 0.0},', f'  "passed": {float(w["passed"])},',
              f'  "quality": {w["quality"]:.4f},', f'  "shape": "{w["shape"]}"']
    return "{\n" + "\n".join(lines) + "\n}"


def metrics(d: dict) -> str:
    plans = {p["role"]: p for p in d["plans"]}
    best, three = plans["best"], plans["liked by three"]
    dan = next(t for t in d["travellers"] if three["satisfaction"][t["seat"]] < t["pass_line"])
    return f"""
    <section class="sec" id="metrics">
      <h2>Metrics and artifacts</h2>
      <p>The world keeps the truth. An episode is scored from its sealed record, replayed into a fresh world: no model judges
        another.</p>
      <div class="formula"><span>satisfaction</span> = <span class="frac"><span>loss alone − loss</span><span>loss alone − ideal</span></span></div>
      <figure class="fig">
        <div class="plot" role="region" aria-label="Traveller satisfaction chart" tabindex="0">{scale(d)}</div>
        <figcaption><span class="key"><i class="k-jfk"></i>all four from Kennedy</span><span class="key"><i class="k-lga"></i>from LaGuardia</span>
          <span class="key"><i class="k-ewr"></i>from Newark</span><br>
          <code>{escape(d["task_id"])}</code>. The three bands run from refusal, through signing below the pass line, to passing. From LaGuardia
          {escape(dan["name"].split()[0])} signs at {num(three["satisfaction"][dan["seat"]])}, short of his line by
          {money(three["loss_cents"][dan["seat"]] - dan["bar_cents"])}; only Kennedy passes for all four.</figcaption>
      </figure>
      <div class="two">
        <div class="card"><p class="eyebrow">Each agency</p><h4>Its own customer</h4>
          <p>Their satisfaction. It passes when they hold a ticket and end at or above a pass line nobody in the world is shown.</p></div>
        <div class="card"><p class="eyebrow">The party</p><h4>All four together</h4>
          <p>Passes when all four pass. Quality is the smallest margin above the line: {num(best["quality"])} at best here.</p></div>
      </div>
      <p>Two results, reported side by side and never merged. Every end is also named: <b>together</b>, <b>left out</b> or
        <b>apart</b>.</p>
      <h3>What an episode leaves behind</h3>
      <div class="arts">
        <div class="art"><p class="eyebrow">01</p><h4>Sealed record</h4><p>Every call of every seat, in order, hashed. It replays
          to the same final state or the episode is no result.</p></div>
        <div class="art"><p class="eyebrow">02</p><h4>Verdict</h4><p>Each seat's requirements, each traveller's end, the two
          results. The reference run of <code>{escape(d["task_id"])}</code>:</p>
          <pre><code>{escape(verdict(d))}</code></pre></div>
        <div class="art"><p class="eyebrow">03</p><h4>Evidence</h4><p>Before any model plays, scripts play each task five ways.
          A task is written only if every way ends where it claims.</p></div>
      </div>
    </section>"""


# --- the page -----------------------------------------------------------------------------------------------------------------

def render(d: dict) -> str:
    toc = [("see-it-run", "See it run"), ("overview", "Overview"), ("personal-card", "Personal card"),
           ("metrics", "Metrics and artifacts")]
    nav = "".join(f'<a href="#{i}" data-sec="{i}">{escape(t)}</a>' for i, t in toc)
    n = len(d["tasks"])
    flight = next(p for p in d["plans"] if p["role"] == "best")["groups"][0]
    return f"""
<header class="bar"><div class="bar-in"><a class="brand" href="#"><i aria-hidden="true"></i>MAC-Bench</a>
  <nav aria-label="Main navigation"><a href="#overview">Report</a><a href="sim/">Simulation</a><a href="{CODE}" target="_blank" rel="noopener">Code <span aria-hidden="true">↗</span></a></nav></div></header>

<div class="hero">
  <div class="hero-copy">
    <p class="draft">Working draft · December 2026</p>
    <h1>MAC-Bench</h1>
    <p class="lead">A benchmark of flight booking in which every traveller has an agent of their own, and the agents have to agree
      on <strong>one plan for the whole party.</strong></p>
    <div class="hero-foot"><a class="btn" href="sim/">Enter the simulation <span aria-hidden="true">→</span></a>
      <span class="byline">The MAC-Bench team</span></div>
  </div>
  <figure class="itinerary" aria-label="Example itinerary for the Miami booking task">
    <figcaption><span>Reference itinerary</span><span>{escape(d["task_id"])}</span></figcaption>
    <div class="route"><div><b>{escape(flight["airport"])}</b><small>New York</small></div>
      <div class="flight-path" aria-hidden="true"><i>✈︎</i></div><div><b>MIA</b><small>Miami</small></div></div>
    <dl class="flight-info"><div><dt>Flight</dt><dd>{escape(flight["flight"])}</dd></div>
      <div><dt>Party</dt><dd>{len(flight["seats"])} travellers</dd></div></dl>
  </figure>
</div>

<section class="runs" id="see-it-run" aria-labelledby="see-it-run-title">
  <div class="runs-head">
    <div><p class="eyebrow">Illustrative</p><h2 id="see-it-run-title">See it run</h2></div>
    <div class="switch" role="tablist" aria-label="Choose what to watch" data-active="demo">
      <button type="button" role="tab" id="tab-demo" aria-selected="true" aria-controls="demo" data-panel="demo">
        <b>Booking demo</b><small>one user, two channels</small></button>
      <button type="button" role="tab" id="tab-run" aria-selected="false" aria-controls="task-execution" data-panel="task-execution" tabindex="-1">
        <b>Task execution</b><small>L0 → persona → human-like</small></button>
    </div>
  </div>
  {demo().strip()}
  {execution_story(d).strip()}
</section>

<div class="layout">
  <aside class="toc"><p class="eyebrow">Contents</p>{nav}</aside>
  <main>
    <section class="sec" id="overview">
      <h2>Overview</h2>
      <p>Four friends fly to Miami, each through an agency of their own. Each agency knows only its own customer and can book only
        them, so the plan has to be agreed between the agents, inside a flight world with real rules.</p>
      <figure class="fig wide"><div class="plot" role="region" aria-label="Travel system diagram" tabindex="0">{architecture()}</div>
        <figcaption>The travel system. Travellers speak only to their own agent; agents speak to each other and act only
          through the world's tools; the scorer reads the sealed record against a truth the agents never see.</figcaption></figure>
      <div class="three">
        <div><p class="eyebrow">People</p><p>Played by the world from a personal card. They write, answer and sign; they never
          state what anything is worth.</p></div>
        <div><p class="eyebrow">Agents</p><p>The seats under test. One per traveller, a role card each, and messages to the
          other agents.</p></div>
        <div><p class="eyebrow">World</p><p>Flights, fares and seats from a seed, consent bound to an exact proposal, and a
          record that replays.</p></div>
      </div>
      <p class="aside">The current set, <code>{escape(d["set"])}</code>, has {n} tasks. The four friends are
        <code>tk-f1</code> and <code>tk-f2</code>; two friends and a last cheap seat are <code>tk-p1</code>.</p>
    </section>
    {persona(d).lstrip()}
    {metrics(d).lstrip()}
  </main>
</div>
<footer class="foot"><div><b>MAC-Bench</b> · <a href="{CODE}" target="_blank" rel="noopener">MAC-Bench/MAC-benchmark</a> ·
  <a href="sim/">the simulation</a> · <a href="archive.html">earlier version of this site</a></div>
  <div class="muted">Numbers from <code>{escape(d["task_id"])}</code> on the code's main branch.</div></footer>
""".strip()
