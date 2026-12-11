"""The booking demo: a phone on the left that plays one booking, a commentary on the right that follows it.

The phone is Daniel's agent's console. It has two channels: the private one with Daniel, and the one the four agents share.
The script is embedded as JSON and played by demo.js; the commentary is plain HTML so it reads without the script.
"""
from __future__ import annotations

import json
from base64 import b64encode
from html import escape
from pathlib import Path

PORTRAITS = Path(__file__).resolve().parents[2] / "assets" / "task-execution"

# Who speaks. "me" is Daniel's agent, the owner of the phone.
PEOPLE = {
    "me": {"name": "Daniel's agent", "short": "D·A", "tone": "me"},
    "daniel": {"name": "Daniel", "short": "D", "tone": "human"},
    "maya": {"name": "Maya's agent", "short": "M·A", "tone": "peach"},
    "priya": {"name": "Priya's agent", "short": "P·A", "tone": "sage"},
    "lucas": {"name": "Lucas's agent", "short": "L·A", "tone": "amber"},
}

STEPS = (
    ("The user", "Daniel states a goal",
     "One line: where, when and with whom. No airport, no budget, no flight number."),
    ("Agents' channel", "Each agent speaks for its own traveller",
     "Daniel's agent joins a channel only the four agents share. Each traveller lives near a different airport, so each agent "
     "starts by asking for a different flight."),
    ("User channel", "When unsure, the agent asks",
     "The agent won't decide Daniel's trade-offs for him. It brings him two real plans and lets him choose."),
    ("Agents' channel", "The answer goes back to the table",
     "With Daniel's answer in hand, his agent argues for JFK. Each of the other agents checks it against its own traveller "
     "and agrees."),
    ("Agents' channel", "Everyone aboard before anyone signs",
     "Each agent opens a booking for its own traveller and posts it, so every traveller sees their friends on the flight."),
    ("User channel", "One plan, one yes",
     "Daniel sees a single plan, confirms it and gets his ticket. He never had to follow the negotiation."),
)

EVENTS = [
    # 0 · the goal
    {"step": 0, "ch": "user", "kind": "msg", "from": "daniel",
     "text": "Help me book a flight to Miami next Friday, with my friends Maya, Priya and Lucas."},
    {"step": 0, "ch": "user", "kind": "msg", "from": "me",
     "text": "On it. I'll work it out with your friends' agents and come back to you."},
    # 1 · the agents meet
    {"step": 1, "ch": "agents", "kind": "msg", "from": "maya",
     "text": "Hi all. I suggest the Newark flight, the cheapest nonstop.",
     "chip": ["NV480", "EWR 13:25", "$157"]},
    {"step": 1, "ch": "agents", "kind": "msg", "from": "lucas",
     "text": "Newark works for Lucas too. He lives closest to it."},
    {"step": 1, "ch": "agents", "kind": "msg", "from": "priya",
     "text": "Priya is next to LaGuardia. Could we fly from LGA instead?",
     "chip": ["TQ403", "LGA 10:00", "$171"]},
    {"step": 1, "ch": "agents", "kind": "msg", "from": "me",
     "text": "Daniel lives by JFK. Newark is 32 km for him. Let me check with him.",
     "chip": ["TQ384", "JFK 13:35", "$159"]},
    # 2 · the agent asks
    {"step": 2, "ch": "user", "kind": "choice", "from": "me", "id": "plan",
     "text": "Your friends are split. Which would you take?",
     "options": [["A", "All four from Newark", "$157 · 32 km from you"],
                 ["B", "All four from JFK", "$159 · 7 km from you"]]},
    {"step": 2, "ch": "user", "kind": "pick", "id": "plan", "option": "B"},
    {"step": 2, "ch": "user", "kind": "msg", "from": "daniel",
     "text": "Plan B. Newark is too far, I'd rather fly alone than go there."},
    # 3 · back to the agents
    {"step": 3, "ch": "agents", "kind": "msg", "from": "me",
     "text": "Daniel won't go to Newark. JFK is $2 more than Newark and $12 less than LGA. Can everyone do TQ384?",
     "chip": ["TQ384", "JFK 13:35", "$159"]},
    {"step": 3, "ch": "agents", "kind": "msg", "from": "priya", "text": "Fine for Priya, if all four are on it."},
    {"step": 3, "ch": "agents", "kind": "msg", "from": "maya", "text": "Maya agrees."},
    {"step": 3, "ch": "agents", "kind": "msg", "from": "lucas",
     "text": "A long drive for Lucas, but being together matters more. Agreed."},
    # 4 · bookings open
    {"step": 4, "ch": "agents", "kind": "msg", "from": "me",
     "text": "Let's each open a booking on TQ384 and post it here before anyone confirms."},
    {"step": 4, "ch": "agents", "kind": "board", "title": "TQ384 · bookings open",
     "rows": ["Maya", "Daniel", "Priya", "Lucas"]},
    # 5 · confirm
    {"step": 5, "ch": "user", "kind": "confirm", "from": "me", "id": "ok",
     "text": "All four of you on one flight. Confirm?",
     "flight": ["TQ384", "JFK 13:35 → MIA 16:34", "$159.35"]},
    {"step": 5, "ch": "user", "kind": "press", "id": "ok"},
    {"step": 5, "ch": "user", "kind": "msg", "from": "daniel", "text": "Confirm."},
    {"step": 5, "ch": "user", "kind": "ticket", "from": "me", "text": "Booked. See you in Miami.",
     "flight": ["TQ384", "JFK → MIA", "Seat 14C"]},
]

CHANNELS = {
    "user": ("Daniel", "Private · you and Daniel"),
    "agents": ("#miami-trip", "Agents only · 4 agencies"),
}


def portrait(name: str) -> str:
    path = PORTRAITS / f"{name}.webp"
    return f"data:image/webp;base64,{b64encode(path.read_bytes()).decode('ascii')}" if path.exists() else ""


def demo() -> str:
    people = {k: dict(v) for k, v in PEOPLE.items()}
    people["daniel"]["img"] = portrait("daniel")
    data = json.dumps({"people": people, "events": EVENTS}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    tabs = "".join(
        f'<button type="button" class="ph-tab{" on" if ch == "user" else ""}" data-ch="{ch}" tabindex="-1">'
        f'<span>{escape(title)}</span><i class="ph-dot" aria-hidden="true"></i></button>'
        for ch, (title, _) in CHANNELS.items())
    panes = "".join(
        f'<div class="ph-pane" data-ch="{ch}"><p class="ph-meta">{escape(meta)}</p><div class="ph-msgs"></div></div>'
        for ch, (_, meta) in CHANNELS.items())
    steps = "".join(
        f'<li class="demo-step{" on" if i == 0 else ""}" data-step="{i}"><button type="button" data-jump="{i}">'
        f'<span class="demo-chan demo-chan-{"agents" if "Agents" in label else "user"}">{escape(label)}</span>'
        f'<b>{escape(title)}</b><span class="demo-text">{escape(text)}</span></button></li>'
        for i, (label, title, text) in enumerate(STEPS))
    return f"""
    <section class="demo" id="demo" aria-labelledby="demo-title">
      <div class="demo-head">
        <p class="eyebrow">Demo · illustrative</p>
        <h2 id="demo-title">One booking, two channels</h2>
        <p class="demo-lead">The phone is Daniel's agent. It talks to Daniel in one channel and to his friends' agents in
          another, and moves between them as the booking goes on.</p>
      </div>
      <div class="demo-body" data-ch="user">
        <div class="demo-phone-wrap">
          <div class="phone" role="img" aria-label="A phone playing the chat between Daniel, his agent and his friends' agents">
            <div class="ph-screen">
              <div class="ph-status"><b>9:41</b><span class="ph-island"></span><span class="ph-icons" aria-hidden="true">
                <i></i><i></i><i></i><em></em></span></div>
              <div class="ph-app"><span class="ph-app-title">Daniel's agent</span><span class="ph-live">live</span></div>
              <div class="ph-tabs">{tabs}<span class="ph-tab-ink" aria-hidden="true"></span></div>
              <div class="ph-switch" aria-hidden="true"><span></span></div>
              <div class="ph-viewport"><div class="ph-track">{panes}</div></div>
              <div class="ph-input"><span>Message</span><i aria-hidden="true">↑</i></div>
              <div class="ph-home" aria-hidden="true"></div>
            </div>
          </div>
          <div class="demo-controls">
            <button type="button" class="demo-play">Pause</button>
            <button type="button" class="demo-replay">Replay</button>
            <span class="demo-legend"><i class="lg-user"></i>User channel <i class="lg-agents"></i>Agents' channel</span>
          </div>
        </div>
        <ol class="demo-steps">{steps}</ol>
      </div>
      <script type="application/json" id="demo-script">{data}</script>
    </section>"""
