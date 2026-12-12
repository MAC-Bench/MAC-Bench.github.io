"""Task execution: the Miami trip of the booking demo, played as the benchmark plays it, in three chapters.

1. L0 · Ground truth: four cards of exact values (how far each airport is, what flying together is worth) go straight to
   four agents, which coordinate and ticket the best plan: all four from Kennedy. The benchmark is driven by a known best
   plan, so coordination is the only problem left.
2. Persona: the cards become people who say what matters to them; the agents think, interpret and still find Kennedy.
3. Human-like: Daniel, the user of the demo, as a person: vague, then willing, then impatient, with three contacts. His
   agent passes on that he accepts LaGuardia, not that he would be glad of Kennedy. All four fly from LaGuardia, Daniel
   ends below his pass line and the party fails: the scripted run "cheapest within" of tk-f2-l0. It is scored and ranked
   against the other scripted runs.

Laid out after the hero animation of robustrl-lib.github.io: a single stage whose pieces move and change between scenes,
with a short caption under it. Every element carries data-on, the steps it is shown at; arrows are drawn by
execution.js between the elements they name, so they follow the pieces wherever the layout puts them.
"""
from __future__ import annotations

import json
from base64 import b64encode
from html import escape
from pathlib import Path

PORTRAITS = Path(__file__).resolve().parents[2] / "assets" / "task-execution"
KEYS = ("a", "b", "c", "d")                     # traveler_a … traveler_d: Maya, Daniel, Priya, Lucas
USER = "b"                                       # Daniel, the user of the demo
FAILED = "cheapest within"                       # the scripted run told in chapter 3

CHAPTERS = (("L0 · Ground truth", 0, 2), ("Persona", 3, 5), ("Human-like", 6, 12))

# (title, subtitle, seconds on screen)
STEPS = (
    ("Ground truth comes first",
     "Each friend is a card of exact values: how far each airport is, and what flying together is worth. "
     "So the best plan is known.", 4.6),
    ("Each agent gets one card", "An agent knows only its own traveller.", 3.8),
    ("Coordination is the whole problem", "The four agents compare airports and book all four on TQ384 from Kennedy.", 5.4),
    ("Give the values a person", "The same cards now drive personas. The world keeps the numbers.", 4.0),
    ("People say, they don't list", "Each friend tells their own agent what matters, in their own words.", 5.0),
    ("Agents interpret, then decide", "They work out what each phrase is worth, and still land on Kennedy.", 5.6),
    ("Now, people as they are", "Daniel has three contacts, takes three minutes to reply, and the agents have two hours.", 4.8),
    ("Answers can be vague", "Every question costs a contact. Daniel answers with a question.", 5.6),
    ("Willing is not glad", "He could live with LaGuardia, but it is not what he hoped for.", 5.6),
    ("Patience runs out", "His third reply approves LaGuardia and spends his last contact.", 5.4),
    ("A partial handoff", "His agent tells the others Daniel accepts LaGuardia, not that he would be glad of Kennedy. "
                          "All four fly from LaGuardia.", 6.4),
    ("Score what happened", "Everyone has a ticket, but Daniel ends below his pass line, so the party fails.", 6.0),
    ("Every run becomes a row", "Scripted runs on the same task, ranked by quality, then by how many pass.", 6.6),
)

QUOTES = {"a": "I would like to be on the same flight as my friends.",
          "b": "I really do not want to travel far to the airport.",
          "c": "It is 5 km to LGA from my place.",
          "d": "I really want to be on the same flight as my friends."}
THOUGHTS = {"a": "together, close by", "b": "JFK ≫ Newark", "c": "LGA, but flexible", "d": "together first"}
TONES = {"a": "peach", "b": "ink", "c": "sage", "d": "amber"}
AIRPORTS = (("EWR", "Newark"), ("LGA", "LaGuardia"), ("JFK", "Kennedy"))

# (id, from, to, kind, shown at, flowing at, with a moving dot)
ARROWS = (
    *((f"feed1-{k}", f"x-truth-{k}", f"x-agent-{k}", "down", "1-2", "1", False) for k in KEYS),
    *((f"feed2-{k}", f"x-say-{k}", f"x-agent-{k}", "down", "4", "4", False) for k in KEYS),
    *((f"mesh-{a}{b}", f"x-agent-{a}", f"x-agent-{b}", "both", "2,5", "2,5", True) for a, b in (("a", "b"), ("b", "c"), ("c", "d"))),
    *((f"tk-{k}", f"x-agent-{k}", f"x-ticket-{k}", "down", "2,5", "", False) for k in KEYS),
    ("face-chat", "x-face-b", "x-chat", "side", "7-9", "7-9", False),
    ("chat-agent", "x-chat", "x-agent-b", "both-down", "7-9", "7-9", False),
    *((f"hand-{k}", "x-agent-b", f"x-agent-{k}", "arc", "10", "10", True) for k in ("a", "c", "d")),
    *((f"tk3-{k}", f"x-agent-{k}", f"x-ticket3-{k}", "down", "10", "", False) for k in KEYS),
)


def money(cents: int) -> str:
    return f"${cents / 100:,.0f}"


def portrait(name: str) -> str:
    path = PORTRAITS / f"{name.lower()}.webp"
    return f"data:image/webp;base64,{b64encode(path.read_bytes()).decode('ascii')}"


def figure(tone: str) -> str:
    return (f'<svg class="x-fig" viewBox="0 0 40 80" aria-hidden="true"><path class="d-body d-{tone}" d="M5 78v-30a15 15 0 0 1 30 0v30z"/>'
            '<circle class="d-head" cx="20" cy="20" r="12"/></svg>')


ROBOT = ('<svg class="x-bot" viewBox="-24 -38 48 52" aria-hidden="true"><line class="d-stroke" x1="0" y1="-22" x2="0" y2="-31"/>'
         '<circle class="d-accent" cx="0" cy="-33" r="3.5"/><rect class="d-bot" x="-20" y="-22" width="40" height="34" rx="10"/>'
         '<circle class="d-eye x-eye" cx="-8" cy="-6" r="3.6"/><circle class="d-eye x-eye" cx="8" cy="-6" r="3.6"/>'
         '<rect class="d-eye" x="-6" y="3" width="12" height="2.4" rx="1.2"/></svg>')


def traveller(k: str, t: dict) -> str:
    name = t["name"].split()[0]
    near = min(t["km"], key=t["km"].get)
    rows = "".join(f'<div class="{"x-near" if code == near else ""}"><dt>{code} <small>{label}</small></dt><dd>{t["km"][code]} km</dd></div>'
                   for code, label in AIRPORTS)
    rows += f'<div class="x-friend"><dt>Friends aboard</dt><dd>+{money(t["friend_cents"])}</dd></div>'
    face = ""
    if k == USER:
        face = (f'<div class="x-face" id="x-face-{k}" data-on="6-10"><span class="x-shot"><img src="{portrait(name)}" alt="" width="64" height="64">'
                f'<span class="x-angry" data-on="9-10" role="img" aria-label="{escape(name)} is annoyed">😠</span></span>'
                f'<b>{escape(t["name"])}</b><small>Software engineer</small></div>')
    return f"""
          <div class="x-who x-{k}">
            <div class="x-truth" id="x-truth-{k}" data-on="0-2"><p class="x-tag">Ground truth</p><h3>{escape(name)}</h3><dl>{rows}</dl></div>
            <div class="x-persona" data-on="3-5">{figure(TONES[k])}<div><p class="x-tag">Persona</p><h3>{escape(name)}</h3></div></div>
            <p class="x-say" id="x-say-{k}" data-on="4-5">“{escape(QUOTES[k])}”</p>{face}
          </div>"""


def agent(k: str, t: dict) -> str:
    name = t["name"].split()[0]
    return f"""
          <div class="x-agent x-{k}{' x-mine' if k == USER else ''}" id="x-agent-{k}" data-on="0-10">{ROBOT}<span class="x-agent-name">{escape(name)}'s agent</span>
            <span class="x-think" data-on="5"><i></i><i></i><i></i><em>{escape(THOUGHTS[k])}</em></span></div>"""


def arrows() -> str:
    paths = "".join(
        f'<g class="x-arrow x-{kind}" data-on="{on}" data-flow="{flow}" data-from="{a}" data-to="{b}" data-kind="{kind}">'
        f'<path id="x-arrow-{i}"/>' + (f'<circle r="4"><animateMotion dur="1.5s" repeatCount="indefinite"><mpath href="#x-arrow-{i}"/>'
                                         '</animateMotion></circle>' if dot else "") + "</g>"
        for i, a, b, kind, on, flow, dot in ARROWS)
    heads = "".join(f'<marker id="{m}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" '
                    'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z"/></marker>' for m in ("x-head", "x-head-on"))
    return f'<svg class="x-arrows" aria-hidden="true"><defs>{heads}</defs>{paths}</svg>'


def dialogue(d: dict) -> str:
    turns = (("Your friends are split between Newark and LaGuardia. Which would you take?", "Newark's a trek. Is everyone going?"),
             ("Would LaGuardia work, with all four of you on it?", d["persona"]["tone"]["willing"]),
             ("Shall I book TQ403 from LaGuardia?", "Fine, just book it. I'm in a meeting."))
    html = []
    for n, (ask, reply) in enumerate(turns, start=1):
        html.append(f'<div class="x-turn" data-on="{6 + n}-10"><p class="x-msg x-bot-msg">{escape(ask)}</p>'
                    f'<p class="x-msg x-human"><span class="x-typing"><i></i><i></i><i></i></span>'
                    f'<span class="x-text">{escape(reply)}</span></p></div>')
    dots = "".join(f'<i data-on="{6 + n}-10"></i>' for n in range(1, 4))
    return f"""
          <div class="x-limits" data-on="6-10"><span>3 contacts</span><span>3 min per reply</span>
            <span>{d['watch_minutes'] // 60} h window</span></div>
          <div class="x-chat" id="x-chat" data-on="7-9">
            <p class="x-chat-head"><b>Daniel ↔ Daniel's agent</b><span class="x-count">contacts {dots}</span></p>
            <div class="x-turns">{''.join(html)}</div>
          </div>
          <div class="x-note" data-on="10"><p class="x-tag">Daniel's agent → the other agents</p>
            <q>Daniel accepts LaGuardia.</q><p class="x-left-out"><s>He would be glad of Kennedy.</s> <small>left out</small></p></div>"""


def outcome(d: dict) -> str:
    best, failed = d["fares"]["JFK"]["flight"], d["fares"]["LGA"]["flight"]
    names = [t["name"].split()[0] for t in d["travellers"]]
    out = []
    for k, name in zip(KEYS, names):
        out.append(f'<div class="x-ticket x-{k}" id="x-ticket-{k}" data-on="2,5"><b>✓</b> <span>{escape(name)} · </span>{best} JFK</div>')
        short = k == USER
        out.append(f'<div class="x-ticket x-{k}{" x-short" if short else ""}" id="x-ticket3-{k}" data-on="10">'
                   f'<b>{"!" if short else "✓"}</b> <span>{escape(name)} · </span>{failed} LGA</div>')
    return "".join(out)


def report(d: dict) -> str:
    run = d["ways"][FAILED]
    line = d["pass_line"]
    names = {t["seat"]: t["name"].split()[0] for t in d["travellers"]}
    bars = []
    for seat, value in run["satisfaction"].items():
        ok = run["passes"][seat]
        bars.append(f'<div class="x-bar{"" if ok else " x-fail"}"><span>{escape(names[seat])}</span>'
                    f'<i style="--w:{max(0, value) * 100:.0f}%"></i><b>{value:.2f} {"✓" if ok else "✗"}</b></div>')
    artifact = {"task_id": d["task_id"], "run": FAILED, "airports": run["airports"], "satisfaction": run["satisfaction"],
                "passes": run["passes"], "passed": run["passed"], "party_passes": run["passed"] == len(run["passes"]),
                "quality": run["quality"], "pass_line": line}
    payload = b64encode((json.dumps(artifact, indent=2) + "\n").encode()).decode("ascii")

    ranked = sorted(d["ways"].items(), key=lambda kv: (-kv[1]["quality"], -kv[1]["passed"]))
    rows, last, rank = [], None, 0
    for i, (way, r) in enumerate(ranked, start=1):
        if (r["quality"], r["passed"]) != last:
            rank, last = i, (r["quality"], r["passed"])
        airports = sorted(set(r["airports"].values()))
        plan = ("all four from " + airports[0]) if r["shape"] == "together" else r["shape"]
        ref = ' <small>ref.</small>' if way == d["reference_script"] else ""
        rows.append(f'<div class="x-row{" x-picked" if way == FAILED else ""}" style="--i:{i}"><span>{rank}</span>'
                    f'<b>{escape(way.capitalize())}{ref}</b><span>{escape(plan)}</span>'
                    f'<span>{r["passed"]}/4</span><span>{r["quality"]:.2f}</span></div>')
    return f"""
          <div class="x-report" data-on="11">
            <div class="x-score"><p class="x-tag">Satisfaction · pass line {line:.2f}</p>
              <div class="x-bars" style="--line:{line * 100:.0f}%">{''.join(bars)}</div>
              <p class="x-verdict"><b>{run['passed']} of 4</b> pass · party fails · quality <b>{run['quality']:.2f}</b></p></div>
            <a class="x-file" href="data:application/json;base64,{payload}" download="{escape(d['task_id'])}-{FAILED.replace(' ', '-')}.json">
              <span class="x-file-icon" aria-hidden="true">{{ }}</span><b>episode.json</b><small>airports · satisfaction · who passed</small></a>
          </div>
          <div class="x-board" data-on="12">
            <p class="x-tag">Leaderboard · {escape(d['task_id'])}</p>
            <div class="x-row x-head"><span>#</span><span>Run</span><span>Plan</span><span>Passed</span><span>Quality</span></div>
            {''.join(rows)}
          </div>"""


def execution_story(d: dict) -> str:
    travellers = dict(zip(KEYS, d["travellers"]))
    caps = "".join(f'<div class="x-cap" data-on="{i}"><b>{escape(t)}</b><span>{escape(s)}</span></div>'
                   for i, (t, s, _) in enumerate(STEPS))
    chapters = "".join(f'<li><button type="button" data-jump="{a}" data-from="{a}" data-to="{b}"><i></i><span>{escape(n)}</span></button></li>'
                       for n, a, b in CHAPTERS)
    times = json.dumps([s for _, _, s in STEPS])
    return f"""
    <div class="xs" id="task-execution" role="tabpanel" aria-labelledby="tab-run" hidden>
      <div class="xs-head"><p class="xs-lead"><b>One task, three stages.</b> The Miami trip of the demo, played first as exact
          numbers, then as personas, then with Daniel as a person with limited patience.</p>
        <p class="xs-meta"><code>{escape(d['task_id'])}</code> · NYC → MIA · four friends, four agents</p></div>
      <div class="x-frame">
        <div class="x-stage" data-step="0" data-times='{times}'>
          {arrows()}
          {''.join(traveller(k, t) for k, t in travellers.items())}
          {''.join(agent(k, t) for k, t in travellers.items())}
          {dialogue(d)}{outcome(d)}{report(d)}
        </div>
      </div>
      <div class="x-foot">
        <div class="x-caps" aria-live="polite">{caps}</div>
        <div class="x-nav"><ol>{chapters}</ol><button type="button" class="x-play">Pause</button></div>
      </div>
    </div>"""
