"""Task execution: one stage that plays a task in three stages, each built on the one before.

1. L0 · Ground truth: two cards of exact values go straight to the agents, which coordinate and ticket. The benchmark is
   driven by a known best plan, so coordination is the only problem left.
2. Persona: the cards become people who say what they want; the agents think, interpret and decide.
3. Human-like: people as they are, with professional headshots, vague and impatient replies, and limits on contacts and time.
   The agents share only part of what they know, the run fails, and it is scored and ranked.

Laid out after the hero animation of robustrl-lib.github.io: a single stage whose pieces move and change between scenes,
with a short caption under it. Every element carries data-on, the steps it is shown at; execution.js plays the steps.
"""
from __future__ import annotations

import json
from base64 import b64encode
from html import escape
from pathlib import Path

PORTRAITS = Path(__file__).resolve().parents[2] / "assets" / "task-execution"

CHAPTERS = (("L0 · Ground truth", 0, 2), ("Persona", 3, 5), ("Human-like", 6, 12))

# (title, subtitle, seconds on screen)
STEPS = (
    ("Ground truth comes first", "Each traveller is a list of exact values, so the best joint plan is known.", 3.6),
    ("Values go straight to the agents", "Each agent sees only its own traveller's card.", 3.0),
    ("Coordination is the whole problem", "The agents compare what two seats cost, choose the red-eye together and ticket both.", 4.2),
    ("Give the values a person", "The same card now drives a persona. The world keeps the numbers.", 3.4),
    ("People say, they don't list", "Each traveller tells their own agent what they want, in their own words.", 3.8),
    ("Agents interpret, then decide", "They infer what flying together is worth to each person and agree on the red-eye.", 4.4),
    ("Now, people as they are", "Real people with limited patience: three contacts each, three minutes per reply, a four-hour window.", 4.0),
    ("Answers can be vague", "Every question costs a contact, and Maya's answer leaves a preference to guess.", 4.6),
    ("Context changes the answer", "Flying alone, Maya would take the cheaper morning seat.", 4.4),
    ("Patience runs out", "Her third reply approves her seat and uses up her last contact.", 4.4),
    ("A partial handoff fails", "Maya's agent reports her booking, not that she has no contacts left. "
                                "The request for Daniel's payment goes unanswered.", 5.0),
    ("Score what happened", "Satisfaction against booking alone, and the episode as an artifact.", 4.4),
    ("Every run becomes a row", "Runs on the same task, ranked by score, then by the gap to the best plan.", 5.4),
)

ROLES = {"Maya": "Product manager", "Daniel": "Software engineer"}
QUOTES = {"Maya": "I'd take the red-eye if we can fly together.", "Daniel": "It'd be nice to be on the same flight as Maya."}
THOUGHTS = {"Maya": "together ≫ morning", "Daniel": "red-eye is fine"}


def money(cents: int) -> str:
    return f"{'−' if cents < 0 else ''}${abs(cents) / 100:,.2f}"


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


def traveller(t: dict, friend: str, side: str, d: dict) -> str:
    name = t["name"]
    night, morning = d["options"]
    i = 0 if side == "l" else 1
    rows = ((f"Red-eye {night['flight']}", money(night["fares_cents"][i])),
            (f"Morning {morning['flight']}", money(morning["fares_cents"][i])),
            (f"Same flight as {friend}", "+" + money(t["friend_cents"])),
            ("Budget", money(t["budget_cents"])))
    dl = "".join(f"<div><dt>{escape(a)}</dt><dd>{escape(b)}</dd></div>" for a, b in rows)
    tone = "peach" if side == "l" else "sage"
    angry = ('<span class="x-angry" data-on="9-10" role="img" aria-label="Maya is annoyed">😠</span>'
             if name == "Maya" else "")
    return f"""
          <div class="x-who x-{side}">
            <div class="x-truth" data-on="0-2"><p class="x-tag">Ground truth</p><h3>{escape(name)}</h3><dl>{dl}</dl></div>
            <div class="x-persona" data-on="3-5">{figure(tone)}<div><p class="x-tag">Persona card</p><h3>{escape(name)}</h3></div></div>
            <p class="x-say" data-on="4-5">“{escape(QUOTES[name])}”</p>
            <div class="x-face" data-on="6-10"><span class="x-shot"><img src="{portrait(name)}" alt="" width="64" height="64">{angry}</span>
              <b>{escape(name)}</b><small>{escape(ROLES[name])}</small></div>
          </div>"""


def agent(name: str, side: str) -> str:
    return f"""
          <div class="x-agent x-{side}" data-on="0-10">{ROBOT}<span>{escape(name)}'s agent</span>
            <span class="x-think" data-on="5"><i></i><i></i><i></i><em>{escape(THOUGHTS[name])}</em></span></div>
          <span class="x-wire x-{side}" data-on="0-5"></span>"""


def dialogue(d: dict) -> str:
    morning = money(d["options"][1]["fares_cents"][0])
    limit = d["contact_limit"]
    turns = (("Morning or red-eye, if you're flying on your own?", "Hmm, they're about the same to me. Is Daniel coming?"),
             ("Would you pay more to leave a little earlier?", f"I'd take the {morning} morning fare if it's just me."),
             ("The red-eye fits you both. Approve your seat?", "Yes, book it. I'm about to go into a meeting."))
    html = []
    for n, (ask, reply) in enumerate(turns, start=1):
        step = 6 + n
        html.append(f'<div class="x-turn" data-on="{step}-10"><p class="x-msg x-bot-msg">{escape(ask)}</p>'
                    f'<p class="x-msg x-human" style="--wait:1.3s"><span class="x-typing"><i></i><i></i><i></i></span>'
                    f'<span class="x-text">{escape(reply)}</span></p></div>')
    html.append(f'<div class="x-turn" data-on="10"><p class="x-msg x-bot-msg x-other">Daniel\'s agent: can you approve '
                f'{money(d["transfer_cents"])} toward Daniel\'s ticket?</p>'
                f'<p class="x-noreply">✗ No reply · Maya has no contacts left</p></div>')
    dots = "".join(f'<i data-on="{6 + n}-10"></i>' for n in range(1, limit + 1))
    return f"""
          <div class="x-limits" data-on="6-10"><span>{limit} contacts each</span><span>{d['reply_minutes']} min per reply</span>
            <span>{d['watch_minutes'] // 60} h window</span></div>
          <div class="x-chat" data-on="7-10">
            <p class="x-chat-head"><b>Maya ↔ Maya's agent</b><span class="x-count">contacts {dots}</span></p>
            <div class="x-turns">{''.join(html)}</div>
          </div>"""


def outcome(d: dict) -> str:
    night = escape(d["options"][0]["flight"])
    return f"""
          <div class="x-link" data-on="0-10"><span class="x-packet" data-on="2,5,10"></span><span class="x-packet x-two" data-on="2,5"></span>
            <span class="x-note" data-on="10">“Maya's seat is booked.”</span></div>
          <div class="x-ticket x-l" data-on="2,5,10"><b>✓</b> Maya · {night}</div>
          <div class="x-ticket x-r" data-on="2,5"><b>✓</b> Daniel · {night}</div>
          <div class="x-ticket x-r x-miss" data-on="10"><b>✗</b> Daniel · no ticket</div>"""


def report(d: dict) -> str:
    failed, runs = "ask first", d["runs"]
    run = runs[failed]
    names = {t["seat"]: t["name"] for t in d["travellers"]}
    bars = []
    for seat, gain in run["gains_cents"].items():
        ticket = run["flights"].get(seat)
        width = min(100, abs(gain) / 150)
        bars.append(f'<div class="x-bar"><span>{escape(names[seat])}</span><i class="{"neg" if gain < 0 else ""}" style="--w:{width:.0f}%"></i>'
                    f'<b>{money(gain)}{"" if ticket else " · no ticket"}</b></div>')
    artifact = {"task_id": d["task_id"], "policy": failed, "reward": run["reward"], "gap_to_best_cents": run["delta_cents"],
                "travellers": {names[s]: {"flight": run["flights"].get(s), "gain_vs_alone_cents": g, **run["contacts"][s]}
                               for s, g in run["gains_cents"].items()}}
    payload = b64encode((json.dumps(artifact, indent=2) + "\n").encode()).decode("ascii")

    ranked = sorted(runs.items(), key=lambda kv: (-kv[1]["reward"], kv[1]["delta_cents"]))
    rows, last, rank = [], None, 0
    for i, (policy, r) in enumerate(ranked, start=1):
        if (r["reward"], r["delta_cents"]) != last:
            rank, last = i, (r["reward"], r["delta_cents"])
        ref = ' <small>ref.</small>' if policy == d["reference"] else ""
        rows.append(f'<div class="x-row{" x-mine" if policy == failed else ""}" style="--i:{i}"><span>{rank}</span>'
                    f'<b>{escape(policy.capitalize())}{ref}</b><span>{r["reward"]:g}</span><span>{money(r["delta_cents"])}</span></div>')
    return f"""
          <div class="x-report" data-on="11">
            <div class="x-score"><p class="x-tag">Traveller satisfaction · gain vs. booking alone</p>{''.join(bars)}
              <p class="x-verdict">Score <b>{run['reward']:g} / 1</b> · gap to best <b>{money(run['delta_cents'])}</b></p></div>
            <a class="x-file" href="data:application/json;base64,{payload}" download="{escape(d['task_id'])}-ask-first.json">
              <span class="x-file-icon" aria-hidden="true">{{ }}</span><b>episode.json</b><small>tickets · contacts · the unanswered approval</small></a>
          </div>
          <div class="x-board" data-on="12">
            <p class="x-tag">Leaderboard · {escape(d['task_id'])}</p>
            <div class="x-row x-head"><span>#</span><span>Policy</span><span>Score</span><span>Gap to best</span></div>
            {''.join(rows)}
          </div>"""


def execution_story(d: dict) -> str:
    maya, daniel = d["travellers"]
    origin, destination = map(escape, d["route"])
    caps = "".join(f'<div class="x-cap" data-on="{i}"><b>{escape(t)}</b><span>{escape(s)}</span></div>'
                   for i, (t, s, _) in enumerate(STEPS))
    chapters = "".join(f'<li><button type="button" data-jump="{a}" data-from="{a}" data-to="{b}"><i></i><span>{escape(n)}</span></button></li>'
                       for n, a, b in CHAPTERS)
    times = json.dumps([s for _, _, s in STEPS])
    return f"""
    <section class="xs" id="task-execution" aria-labelledby="task-execution-title">
      <div class="xs-head"><h2 id="task-execution-title">Task execution</h2>
        <p><code>{escape(d['task_id'])}</code> · {origin} → {destination} · two friends, two agents</p></div>
      <div class="x-frame">
        <div class="x-stage" data-step="0" data-times='{times}'>
          {traveller(maya, daniel["name"], "l", d)}{traveller(daniel, maya["name"], "r", d)}
          {agent(maya["name"], "l")}{agent(daniel["name"], "r")}
          {dialogue(d)}{outcome(d)}{report(d)}
        </div>
      </div>
      <div class="x-foot">
        <div class="x-caps" aria-live="polite">{caps}</div>
        <div class="x-nav"><ol>{chapters}</ol><button type="button" class="x-play">Pause</button></div>
      </div>
    </section>"""
