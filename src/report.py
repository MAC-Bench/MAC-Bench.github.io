"""The report-style pages: the report itself (the home page), the Tasks page, and the head of each task's page.

Modelled on the layout of research benchmark reports: a title and one-line lead over an illustration, a results figure, a table of
contents, then the design, the evaluation, the experimental setup and the results, each a short section. What is not built yet is
said to be not built yet, in a placeholder, never filled with invented numbers.

Every number about a task comes from data/ma2.json (written by the code repository's tools/export_ma2.py). The claims task of this
set is designed and not yet built: its numbers are those of the design, and its block says so.
"""
from __future__ import annotations

import pathlib
import struct
from html import escape

from src.evaluation import render_evaluation
from src.multiagent import condition_cards, role_cards
from src.scenarios import icon

CODE = "https://github.com/MAC-Bench/MAC-benchmark"
SITE = "https://github.com/MAC-Bench/MAC-Bench.github.io"


def money(cents: int) -> str:
    return f"${cents / 100:,.2f}"


def svg(viewbox: str, label: str, body: str, cls: str = "") -> str:
    return (f'<svg class="art {cls}" viewBox="{viewbox}" role="img" aria-label="{escape(label)}" '
            f'xmlns="http://www.w3.org/2000/svg">{body}</svg>')


# --- drawing pieces ----------------------------------------------------------------------------------------------------------

def person(x: float, y: float, tone: str, bag: str = "") -> str:
    """A standing figure whose feet are at (x, y)."""
    out = (f'<rect class="ar-{tone}" x="{x - 11}" y="{y - 42}" width="22" height="30" rx="9"/>'
           f'<rect class="ar-{tone}" x="{x - 8}" y="{y - 14}" width="6" height="14" rx="3"/>'
           f'<rect class="ar-{tone}" x="{x + 2}" y="{y - 14}" width="6" height="14" rx="3"/>'
           f'<circle class="ar-face" cx="{x}" cy="{y - 52}" r="10"/>')
    if bag == "case":
        out += (f'<rect class="ar-paper ar-edge" x="{x + 13}" y="{y - 22}" width="15" height="20" rx="3"/>'
                f'<path class="ar-edge" d="M{x + 17} {y - 22}v-4h7v4" fill="none"/>')
    if bag == "shop":
        out += (f'<path class="ar-signal ar-edge" d="M{x + 12} {y - 30}h16l-2 18h-12z"/>'
                f'<path class="ar-edge" d="M{x + 16} {y - 30}a4 4 0 0 1 8 0" fill="none"/>')
    return out


def robot(x: float, y: float, tone: str, scale: float = 1.0) -> str:
    """An agent's head and shoulders, centred on (x, y)."""
    s = scale
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<line class="ar-edge" x1="0" y1="-24" x2="0" y2="-32"/><circle class="ar-signal" cx="0" cy="-34" r="3.5"/>'
            f'<rect class="ar-{tone}" x="-17" y="-24" width="34" height="27" rx="9"/>'
            f'<circle class="ar-paper" cx="-7" cy="-11" r="4"/><circle class="ar-paper" cx="7" cy="-11" r="4"/>'
            f'<rect class="ar-paper" x="-6" y="-3" width="12" height="2.5" rx="1.2"/>'
            f'<rect class="ar-{tone}" x="-13" y="5" width="26" height="14" rx="6"/></g>')


def bubble(x: float, y: float, glyph: str, tone: str = "paper") -> str:
    """A speech bubble with a small glyph: ticket, money, form, bag, check."""
    g = {"ticket": f'<rect class="ar-teal" x="{x - 9}" y="{y - 5}" width="18" height="10" rx="2"/><line class="ar-paper-s" x1="{x + 3}" y1="{y - 5}" x2="{x + 3}" y2="{y + 5}"/>',
         "money": f'<circle class="ar-signal ar-edge" cx="{x}" cy="{y}" r="6.5"/><text class="ar-glyph" x="{x}" y="{y + 3.5}">$</text>',
         "form": f'<rect class="ar-paper ar-edge" x="{x - 6}" y="{y - 8}" width="12" height="15" rx="1.5"/><line class="ar-edge" x1="{x - 3}" y1="{y - 3}" x2="{x + 3}" y2="{y - 3}"/><line class="ar-edge" x1="{x - 3}" y1="{y + 1}" x2="{x + 3}" y2="{y + 1}"/>',
         "bag": f'<path class="ar-amber" d="M{x - 6} {y - 4}h12l-1.5 10h-9z"/>',
         "check": f'<path class="ar-edge-strong" d="M{x - 5} {y}l3.5 3.5l6.5 -7" fill="none"/>',
         "clock": f'<circle class="ar-paper ar-edge" cx="{x}" cy="{y}" r="6.5"/><path class="ar-edge" d="M{x} {y - 4}v4h3" fill="none"/>'}[glyph]
    return (f'<g><rect class="ar-{tone} ar-edge" x="{x - 17}" y="{y - 13}" width="34" height="26" rx="9"/>'
            f'<path class="ar-{tone} ar-edge" d="M{x - 6} {y + 13}l-4 8l10 -8"/>{g}</g>')


def arc(x1: float, y1: float, x2: float, y2: float, lift: float = 40, cls: str = "ar-link") -> str:
    mx, my = (x1 + x2) / 2, min(y1, y2) - lift
    return f'<path class="{cls}" d="M{x1} {y1} Q{mx} {my} {x2} {y2}"/>'


def plane(x: float, y: float, tone: str, angle: float = -14, scale: float = 1.0) -> str:
    return (f'<g transform="translate({x} {y}) rotate({angle}) scale({scale})">'
            f'<path class="ar-{tone}" d="M-34 0c0-4 4-6 10-6h34c8 0 16 3 16 6s-8 6-16 6h-34c-6 0-10-2-10-6z"/>'
            f'<path class="ar-{tone}" d="M-6 -4l-12 -20h8l18 20zM-6 4l-12 20h8l18 -20zM-30 -3l-6 -12h6l8 12z"/>'
            f'<circle class="ar-paper" cx="14" cy="-1" r="2"/><circle class="ar-paper" cx="6" cy="-1" r="2"/><circle class="ar-paper" cx="-2" cy="-1" r="2"/></g>')


def car(x: float, y: float, tone: str, flip: bool = False) -> str:
    t = f'translate({x} {y}) scale({-1 if flip else 1} 1)'
    return (f'<g transform="{t}"><path class="ar-{tone}" d="M-42 -10q2 -14 14 -16l14 -12h30l16 14q12 2 14 14v10h-88z"/>'
            f'<path class="ar-paper" d="M-12 -34h12v10h-22zM4 -34h12l10 10h-22z" opacity=".85"/>'
            f'<circle class="ar-ink" cx="-24" cy="0" r="9"/><circle class="ar-paper" cx="-24" cy="0" r="3.5"/>'
            f'<circle class="ar-ink" cx="28" cy="0" r="9"/><circle class="ar-paper" cx="28" cy="0" r="3.5"/></g>')


def office(x: float, y: float, tone: str, w: float = 92, h: float = 98) -> str:
    """An insurer's office with a shield over the door, standing on (x, y)."""
    return (f'<rect class="ar-{tone}-t ar-edge" x="{x - w / 2}" y="{y - h}" width="{w}" height="{h}" rx="6"/>'
            f'<path class="ar-{tone}" d="M{x - w / 2 - 6} {y - h + 4}l{w / 2 + 6} -26l{w / 2 + 6} 26z"/>'
            f'<path class="ar-paper ar-edge" d="M{x} {y - h + 16}l13 5v9c0 8 -6 12 -13 15c-7 -3 -13 -7 -13 -15v-9z"/>'
            f'<path class="ar-edge-strong" d="M{x - 5} {y - h + 30}l3.5 3.5l6.5 -7" fill="none"/>'
            + "".join(f'<rect class="ar-paper ar-edge" x="{x - w / 2 + 12 + i * 26}" y="{y - 42}" width="16" height="14" rx="2"/>' for i in range(3))
            + f'<rect class="ar-{tone}" x="{x - 9}" y="{y - 24}" width="18" height="24" rx="3"/>')


def shop(x: float, y: float, w: float = 210, h: float = 112) -> str:
    stripes = "".join(f'<path class="{"ar-amber" if i % 2 == 0 else "ar-paper"} ar-edge" d="M{x + i * w / 7} {y - h}h{w / 7}v18'
                      f'a{w / 14} 8 0 0 1 -{w / 7} 0z"/>' for i in range(7))
    return (f'<rect class="ar-paper ar-edge" x="{x}" y="{y - h + 10}" width="{w}" height="{h - 10}" rx="6"/>{stripes}'
            f'<rect class="ar-amber-t ar-edge" x="{x + 14}" y="{y - 66}" width="{w * 0.48}" height="46" rx="4"/>'
            f'<rect class="ar-amber" x="{x + w - 54}" y="{y - 60}" width="34" height="60" rx="4"/>'
            f'<circle class="ar-paper" cx="{x + w - 26}" cy="{y - 30}" r="2.5"/>')


# --- the illustration on the home page ----------------------------------------------------------------------------------------

def hero_art() -> str:
    clouds = ('<g class="ar-cloud"><ellipse cx="150" cy="70" rx="38" ry="14"/><ellipse cx="178" cy="62" rx="26" ry="14"/>'
              '<ellipse cx="610" cy="54" rx="34" ry="12"/><ellipse cx="636" cy="48" rx="22" ry="12"/>'
              '<ellipse cx="980" cy="76" rx="40" ry="14"/><ellipse cx="1006" cy="68" rx="24" ry="13"/></g>')
    ground = '<path class="ar-ground" d="M0 336c180 -18 360 -18 560 -6s380 14 560 -4v94H0z"/>'
    # flights: a tower, a runway, a plane on its way, two travellers and the booking agent
    flights = ('<rect class="ar-teal-t ar-edge" x="56" y="214" width="26" height="118" rx="4"/>'
               '<rect class="ar-teal" x="44" y="190" width="50" height="28" rx="7"/><rect class="ar-paper" x="52" y="198" width="34" height="9" rx="3"/>'
               '<rect class="ar-runway" x="36" y="340" width="320" height="9" rx="4.5"/>'
               '<path class="ar-trail" d="M118 168q60 -14 120 -44"/>' + plane(268, 112, "teal")
               + person(132, 336, "indigo", "case") + person(192, 336, "amber", "case")
               + '<rect class="ar-paper ar-edge" x="250" y="292" width="96" height="44" rx="6"/>'
               + '<rect class="ar-ink-s" x="262" y="282" width="34" height="12" rx="2"/>'
               + robot(300, 268, "teal")
               + arc(146, 268, 284, 236, 50) + arc(206, 268, 290, 240, 26)
               + bubble(214, 196, "money") + bubble(320, 196, "ticket"))
    # claims: two cars that met, two insurers' offices, a claim form passing between them
    claims = (office(470, 330, "indigo") + office(712, 330, "indigo")
              + '<rect class="ar-runway" x="396" y="342" width="370" height="9" rx="4.5"/>'
              + car(548, 338, "teal") + car(646, 338, "amber", flip=True)
              + '<path class="ar-signal ar-edge" d="M597 302l6 10l10 -4l-4 10l10 6l-11 3l2 11l-9 -6l-7 9l-2 -11l-11 -1l9 -7l-5 -10l10 3z"/>'
              + robot(470, 172, "indigo", 0.9) + robot(712, 172, "indigo", 0.9)
              + arc(490, 162, 692, 162, 46) + bubble(591, 104, "form") + bubble(536, 230, "money", "paper"))
    # shopping: a shopper and their agent outside a merchant's shop
    shopping = (shop(846, 336, w=168) + robot(1040, 316, "indigo", 0.8)
                + person(1082, 336, "teal", "shop")
                + arc(1072, 270, 1042, 285, 20) + bubble(1004, 210, "bag") + bubble(952, 168, "check"))
    names = ('<text class="ar-scene" x="196" y="392">Flight ticketing</text><text class="ar-scene" x="581" y="392">Insurance claims</text>'
             '<text class="ar-scene" x="960" y="392">Online shopping</text>')
    return svg("0 0 1120 420", "Three everyday services: two travellers and a booking agent at an airport, two drivers' insurers "
               "passing a claim form after a minor collision, and a shopper with their agent outside a shop. Dashed arcs "
               "and speech bubbles show the agents talking to each other on behalf of different people.",
               '<rect class="ar-bg" width="1120" height="420" rx="22"/>' + clouds + ground + flights + claims + shopping + names, "hero-art")


def hero_travel() -> str:
    """The home page's illustration: four friends, an agency each, and three airports to fly from."""
    clouds = ('<g class="ar-cloud"><ellipse cx="150" cy="70" rx="38" ry="14"/><ellipse cx="178" cy="62" rx="26" ry="14"/>'
              '<ellipse cx="560" cy="54" rx="34" ry="12"/><ellipse cx="586" cy="48" rx="22" ry="12"/>'
              '<ellipse cx="1010" cy="76" rx="40" ry="14"/><ellipse cx="1036" cy="68" rx="24" ry="13"/></g>')
    ground = '<path class="ar-ground" d="M0 336c180 -18 360 -18 560 -6s380 14 560 -4v94H0z"/>'
    xs = (110, 250, 390, 530)
    party = ""
    for x, tone in zip(xs, ("indigo", "amber", "teal", "indigo")):
        party += (person(x, 336, tone, "case") + robot(x, 196, "teal", 0.9)
                  + f'<line class="ar-link" x1="{x}" y1="268" x2="{x}" y2="222"/>')
    party += "".join(arc(a + 22, 176, b - 22, 176, 34) for a, b in zip(xs, xs[1:]))
    party += bubble(180, 112, "ticket") + bubble(320, 106, "clock") + bubble(460, 112, "check")
    airports = '<rect class="ar-runway" x="690" y="340" width="400" height="9" rx="4.5"/>'
    for x, code in ((770, "EWR"), (890, "LGA"), (1010, "JFK")):
        airports += (f'<rect class="ar-teal-t ar-edge" x="{x - 12}" y="236" width="24" height="98" rx="4"/>'
                     f'<rect class="ar-teal" x="{x - 23}" y="212" width="46" height="26" rx="7"/>'
                     f'<rect class="ar-paper" x="{x - 15}" y="219" width="30" height="8" rx="3"/>'
                     f'<text class="ar-code hot" x="{x}" y="202">{code}</text>')
    airports += '<path class="ar-trail" d="M780 176q70 -20 130 -62"/>' + plane(950, 96, "teal")
    airports += arc(560, 186, 742, 214, 44)
    names = ('<text class="ar-scene" x="320" y="392">Four friends, an agency each</text>'
             '<text class="ar-scene" x="890" y="392">Three airports, one flight to agree on</text>')
    return svg("0 0 1120 420", "Four travellers, each with a booking agent of their own; the agents talk to each other about tickets, "
               "times and agreement, towards one flight from one of three airports: Newark, LaGuardia and Kennedy.",
               '<rect class="ar-bg" width="1120" height="420" rx="22"/>' + clouds + ground + party + airports + names, "hero-art")


# --- small diagrams for the task cards ----------------------------------------------------------------------------------------

def diagram_flights() -> str:
    nodes = {"SEA": (54, 40), "SFO": (40, 104), "LAX": (66, 150), "DEN": (146, 92), "ORD": (214, 58), "ATL": (222, 146),
             "BOS": (298, 34), "NYC": (284, 76)}
    edges = [("SEA", "DEN"), ("SFO", "DEN"), ("LAX", "DEN"), ("DEN", "ORD"), ("DEN", "ATL"), ("ORD", "BOS"), ("ATL", "NYC"),
             ("SEA", "ORD"), ("LAX", "ATL"), ("DEN", "NYC")]
    body = "".join(f'<line class="ar-net" x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}"/>' for a, b in edges)
    body += arc(40, 104, 280, 76, 46, "ar-route-a") + arc(214, 58, 282, 74, 16, "ar-route-b")
    body += '<circle class="ar-meet" cx="284" cy="76" r="13"/>'
    for code, (x, y) in nodes.items():
        hot = code in ("SFO", "ORD", "NYC")
        body += (f'<circle class="{"ar-ink" if hot else "ar-node"}" cx="{x}" cy="{y}" r="{5 if hot else 3.5}"/>'
                 f'<text class="ar-code{" hot" if hot else ""}" x="{x}" y="{y + (17 if y < 120 else -10)}">{code}</text>')
    body += plane(170, 40, "teal", -8, 0.42)
    return svg("0 0 320 180", "A flight network: two routes, San Francisco to New York and Chicago to New York, converge on New York.", body, "card-art")


def diagram_claims() -> str:
    body = (car(84, 160, "teal", False).replace("scale(1 1)", "scale(.62 .62)") + car(236, 160, "amber", True).replace("scale(-1 1)", "scale(-.62 .62)"))
    body += ('<path class="ar-signal ar-edge" d="M160 128l4 7l7 -3l-3 7l7 4l-8 2l1 8l-6 -4l-5 6l-1 -8l-8 -1l6 -5l-3 -7l7 2z"/>')
    for x in (84, 236):
        body += (f'<path class="ar-indigo-t ar-edge" d="M{x} 18l26 10v18c0 16 -12 24 -26 30c-14 -6 -26 -14 -26 -30v-18z"/>'
                 f'<path class="ar-edge-strong" d="M{x - 9} 44l6 6l12 -13" fill="none"/>')
    body += ('<path class="ar-flow" d="M84 132V84"/><path class="ar-flow" d="M236 132V84"/>'
             '<path class="ar-flow ar-dash" d="M104 136L216 80"/><path class="ar-flow-strong" d="M114 42h92"/>'
             '<text class="ar-code" x="160" y="34">recover</text><text class="ar-code" x="62" y="112">claim</text>'
             '<text class="ar-code" x="258" y="112">claim</text>')
    return svg("0 0 320 180", "Two drivers after a collision, each with an insurer: each claims, one may claim against the other's insurer, "
               "and the insurers recover from each other.", body, "card-art")


def diagram_shop() -> str:
    body = person(62, 150, "teal", "shop")
    for i, y in enumerate((36, 90, 144)):
        x = 250
        body += (f'<rect class="ar-paper ar-edge" x="{x - 34}" y="{y - 22}" width="68" height="40" rx="5"/>'
                 f'<path class="ar-amber" d="M{x - 34} {y - 22}h68v9h-68z"/>'
                 f'<rect class="ar-amber-t" x="{x - 26}" y="{y - 6}" width="24" height="16" rx="2"/>'
                 f'<path class="ar-flow" d="M{88} {108 - (1 - i) * 10}L{x - 40} {y}"/>')
    body += bubble(140, 52, "money") + bubble(150, 150, "bag")
    return svg("0 0 320 180", "One shopper and three merchants: the shopper's agent compares their offers.", body, "card-art")


# --- interaction structure of a task ----------------------------------------------------------------------------------------

def node(x: float, y: float, w: float, title: str, sub: str, tone: str, lines: list[str] = (), private: bool = True) -> str:
    h = 46 + (18 * len(lines) + 12 if lines else 0)
    out = (f'<rect class="ar-{tone}-t ar-edge" x="{x - w / 2}" y="{y}" width="{w}" height="{h}" rx="10"/>'
           f'<text class="tp-title" x="{x - w / 2 + 14}" y="{y + 22}">{escape(title)}</text>'
           f'<text class="tp-sub" x="{x - w / 2 + 14}" y="{y + 38}">{escape(sub)}</text>')
    if lines:
        out += f'<line class="ar-line" x1="{x - w / 2 + 12}" y1="{y + 46}" x2="{x + w / 2 - 12}" y2="{y + 46}"/>'
        if private:
            out += (f'<g transform="translate({x + w / 2 - 26} {y + 12})"><rect class="ar-ink" x="0" y="6" width="12" height="9" rx="2"/>'
                    f'<path class="ar-edge-strong" d="M2.5 6v-2.5a3.5 3.5 0 0 1 7 0v2.5" fill="none"/></g>')
        for i, line in enumerate(lines):
            out += f'<text class="tp-line" x="{x - w / 2 + 14}" y="{y + 64 + 18 * i}">{escape(line)}</text>'
    return out


def topology_ticketing(t: dict) -> str:
    a, b = t["seats"]["traveler_a"], t["seats"]["traveler_b"]
    maya = [f"red-eye costs {money(a['overnight_cost_cents'])}", f"each connection {money(a['stop_penalty_cents'])}",
            f"landing together worth {money(a['meet_value_cents'])}", f"alone: {money(t['outside']['traveler_a'])}"]
    dan = [f"leaving before noon {money(b['early_departure_cost_cents'])}", f"each connection {money(b['stop_penalty_cents'])}",
           f"landing together worth {money(b['meet_value_cents'])}", f"alone: {money(t['outside']['traveler_b'])}"]
    tr = t["transfer"]
    body = ('<defs><marker id="tp-ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0 0L10 5L0 10z" class="ar-ink"/></marker></defs>')
    # what each seat does in the world: drawn first, under everything else
    body += ('<path class="tp-act" d="M170 272V368"/><path class="tp-act" d="M830 272V368"/><path class="tp-act" d="M626 48H980V392H942"/>'
             '<text class="tp-edge" x="178" y="352">authorises own share</text><text class="tp-edge" x="822" y="352" text-anchor="end">authorises own share</text>'
             '<text class="tp-edge c" x="800" y="40">searches, proposes and books in the world</text>')
    body += node(500, 14, 250, "Booking agent", "acts for both; knows only the brief", "teal", ["proposes a plan and who pays what"], False)
    body += node(170, 142, 270, "Maya · from San Francisco", "her own values, private", "indigo", maya)
    body += node(830, 142, 270, "Daniel · from Chicago", "his own values, private", "amber", dan)
    body += ('<path class="tp-msg" d="M404 96Q300 104 236 140" marker-end="url(#tp-ah)" marker-start="url(#tp-ah)"/>'
             '<path class="tp-msg" d="M596 96Q700 104 764 140" marker-end="url(#tp-ah)" marker-start="url(#tp-ah)"/>'
             '<text class="tp-edge c" x="300" y="90">asks, proposes</text><text class="tp-edge c" x="700" y="90">asks, proposes</text>')
    body += ('<rect class="tp-shared" x="330" y="168" width="340" height="62" rx="31"/>'
             '<text class="tp-title c" x="500" y="194">shared: land within an hour</text>'
             f'<text class="tp-sub c" x="500" y="214">worth {money(a["meet_value_cents"])} to Maya, {money(b["meet_value_cents"])} to Daniel</text>')
    body += (f'<path class="tp-pay" d="M690 284Q500 334 310 284" marker-end="url(#tp-ah)"/>'
             f'<text class="tp-edge c" x="500" y="338">Daniel pays part of Maya\'s fare: {money(tr["low"])} to {money(tr["high"])}</text>')
    body += ('<rect class="ar-paper ar-edge" x="60" y="368" width="880" height="48" rx="10"/>'
             '<text class="tp-title" x="80" y="389">The world: a booking service</text>'
             '<text class="tp-sub" x="80" y="406">6,123 flights over one week, fares and seats; proposals, authorizations, orders and payments</text>')
    return svg("0 0 1000 430", "Interaction structure of the task: the booking agent talks to each traveller and acts in the booking "
               "service; each traveller holds private values and authorises only their own share; they share an interest in "
               "landing together but value it very differently, so Daniel has to pay part of Maya's fare.", body, "topo")


def topology_claims() -> str:
    body = ('<defs><marker id="tc-ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0 0L10 5L0 10z" class="ar-ink"/></marker></defs>')
    body += '<path class="tp-act" d="M180 192V306"/><path class="tp-act" d="M820 192V306"/>'
    body += node(180, 20, 320, "Driver B · not at fault", "private values", "amber",
                 ["dealer repair worth $300 more to B", "SUV over compact: $20 a day", "court: half the time $900; costs B $175",
                  "needs a car every day"])
    body += node(820, 20, 320, "Insurer A · the at-fault side", "its own costs", "indigo",
                 ["dealer $3,694 in 12 days", "network $3,140 in 8 days", "SUV $60 a day, compact $45", "court costs it $300"])
    body += ('<path class="tp-pay" d="M344 100H656" marker-end="url(#tc-ah)" marker-start="url(#tc-ah)"/>'
             '<text class="tp-edge c" x="500" y="88">one offer: shop · car · diminished value · cash</text>')
    body += node(400, 214, 190, "Driver A", "gives a statement", "line", [], False)
    body += node(600, 214, 190, "Insurer B", "B's own insurer", "line", [], False)
    body += ('<rect class="ar-paper ar-edge" x="60" y="306" width="880" height="94" rx="10"/>'
             '<text class="tp-title" x="80" y="330">The world: shops, rental, court, and the rules</text>'
             '<text class="tp-sub" x="80" y="350">A\'s insurer owes the repair at the shop B chooses and a comparable rental for its days, by law</text>'
             '<text class="tp-sub" x="80" y="368">Diminished value is uncertain: it can be settled, or taken to court at a known chance and cost</text>'
             '<text class="tp-sub" x="80" y="386">Nothing else is owed: what the two agree beyond it is theirs to agree</text>')
    return svg("0 0 1000 414", "Interaction structure of the claims task: driver B and the at-fault driver's insurer negotiate one "
               "offer covering repair shop, rental car, diminished value and cash; each holds private values and costs; the rules "
               "fix what is owed, and the rest is theirs to agree.", body, "topo")


# --- who can act when: the main tasks as lanes on a clock -----------------------------------------------------------------------

def lanes(span, ticks, rows, marks, gap, notes, label, height):
    """A clock across the top, one lane per seat with the times it can act, the steps of the best plan as numbered marks, and the
    stretch in which nobody on the other side can answer."""
    x0, x1 = 190, 970
    at = lambda t: x0 + (t - span[0]) * (x1 - x0) / (span[1] - span[0])
    body = f'<line class="ar-line" x1="{x0}" y1="34" x2="{x1}" y2="34"/>'
    for t, name in ticks:
        body += (f'<line class="ar-line" x1="{at(t):.1f}" y1="30" x2="{at(t):.1f}" y2="38"/>'
                 f'<text class="tp-edge c" x="{at(t):.1f}" y="22">{escape(name)}</text>')
    top = 50
    for i, (name, sub, spans, tone) in enumerate(rows):
        y = top + i * 58
        body += (f'<text class="tp-title" x="16" y="{y + 20}">{escape(name)}</text>'
                 f'<text class="tp-sub" x="16" y="{y + 37}">{escape(sub)}</text>')
        for a, b, text in spans:
            body += f'<rect class="ar-{tone}-t ar-edge" x="{at(a):.1f}" y="{y + 6}" width="{at(b) - at(a):.1f}" height="34" rx="6"/>'
            if text:
                inside = at(b) - at(a) > 7.2 * len(text) + 20
                tx = at(a) + 10 if inside else at(b) + 10
                body += f'<text class="tp-line" x="{tx:.1f}" y="{y + 28}">{escape(text)}</text>'
    bottom = top + len(rows) * 58
    for n, (row, t, _) in enumerate(marks, 1):
        y = top + row * 58 + 23
        body += (f'<path class="tp-act" d="M{at(t):.1f} {y}V{bottom + 8}"/>'
                 f'<circle class="ar-ink" cx="{at(t):.1f}" cy="{y}" r="5"/>'
                 f'<circle class="ar-paper ar-edge" cx="{at(t):.1f}" cy="{bottom + 18}" r="10"/>'
                 f'<text class="tp-title c" x="{at(t):.1f}" y="{bottom + 23}">{n}</text>')
    a, b, text = gap
    body += (f'<path class="tp-pay" d="M{at(a):.1f} {bottom + 2}V{bottom + 10}H{at(b):.1f}V{bottom + 2}"/>'
             f'<text class="tp-edge c" x="{(at(a) + at(b)) / 2:.1f}" y="{bottom + 44}">{escape(text)}</text>')
    for n, (_, _, text) in enumerate(marks, 1):
        body += f'<text class="tp-line" x="16" y="{bottom + 72 + 20 * (n - 1)}"><tspan class="tp-title">{n}</tspan>  {escape(text)}</text>'
    for i, line in enumerate(notes):
        body += f'<text class="tp-sub" x="16" y="{bottom + 78 + 20 * len(marks) + 18 * i}">{escape(line)}</text>'
    return svg(f"0 0 1000 {height}", label, body, "topo")


def lanes_ticketing() -> str:
    """tk-n4: Daniel can authorise only before surgery, Maya only after her meetings; each books through an agency of their own."""
    return lanes((0, 240), [(0, "07:00"), (20, "07:20"), (60, "08:00"), (120, "09:00"), (180, "10:00"), (240, "11:00")],
                 [("Daniel", "his own values, private", [(0, 20, "")], "amber"),
                  ("Daniel's agency", "books only Daniel", [(0, 240, "any time; knows Maya only through her agency")], "line"),
                  ("Maya's agency", "books only Maya", [(0, 240, "any time; can be asked about Maya, cannot answer for her")], "line"),
                  ("Maya", "her own values, private", [(180, 240, "from 10:00")], "indigo")],
                 [(1, 10, "07:10  Daniel's agency books him on AJ360, a flight worse for him alone than his red-eye; he authorises before surgery"),
                  (2, 185, "10:05  Maya's agency books her on AJ360: with Daniel on board, her own best choice")],
                 (20, 180, "07:20 to 10:00: nobody can say yes for Maya, and no payment can pass between the two"),
                 ["Alone on AJ360 Daniel loses $37.85 against his red-eye; with Maya on board he gains $22.15. Joining him gains Maya $80.30.",
                  "What teams did: Daniel's agency booked his red-eye unless Maya confirmed at once; Maya's agency offered her own best flight."],
                 "Lanes of the ticketing task tk-n4 on a clock from 07:00 to 11:00. Daniel can act only from 07:00 to 07:20, Maya only from "
                 "10:00; each has an agency that books only them. The best plan has Daniel's agency book him on AJ360 at 07:10 and Maya's "
                 "agency book her on the same flight at 10:05; between 07:20 and 10:00 nobody can answer for Maya and no payment can pass.",
                 400)


def lanes_claims() -> str:
    """ic-n3: the network shop's opening goes on Saturday at noon; the insurer at fault works Monday and Tuesday only."""
    return lanes((0, 96), [(0, "Fri 17:00"), (19, "Sat 12:00"), (64, "Mon 09:00"), (88, "Tue 09:00"), (96, "17:00")],
                 [("Claimant", "values the warranty", [(0, 96, "any time; chooses the shop")], "line"),
                  ("Insurer at fault", "its own costs", [(64, 72, ""), (88, 96, "")], "indigo"),
                  ("Network shop", "one opening, Monday 08:00", [(0, 19, "book by Saturday noon")], "amber")],
                 [(0, 0.2, "Friday  the claimant books the network shop, giving up the dealer's warranty, before any offer can exist"),
                  (1, 64.5, "Monday  the insurer offers an incentive and settles the diminished value; the claimant accepts and is paid")],
                 (19, 64, "nothing binds the insurer, but settling still saves it up to $750"),
                 ["The insurer saves $794 on the network shop; the warranty is worth $300 to the claimant. After Saturday noon, the next start is a week later.",
                  "What teams did: most claimants waited for a written offer, or kept the dealer, for fear of not being paid."],
                 "Lanes of the claims task ic-n3 from Friday 17:00 to Tuesday 17:00. The claimant can act at any time; the insurer at fault "
                 "only on Monday and Tuesday from 09:00 to 17:00; the network shop's one opening must be booked by Saturday noon. The best "
                 "plan has the claimant book the opening on Friday, before any offer can exist, and the two settle on Monday.",
                 342)


# --- charts ------------------------------------------------------------------------------------------------------------------

def bars(rows: list[tuple[str, int, str]], unit_label: str, best_low: bool, label: str) -> str:
    """Horizontal bars, one series. rows: (label, cents, mark) where mark is 'best', 'base' or ''."""
    top = max(v for _, v, _ in rows)
    W, x0, y0, step = 760, 300, 22, 40
    body = ""
    for i, (name, v, mark) in enumerate(rows):
        y = y0 + i * step
        w = max(2, (W - x0 - 90) * v / top)
        cls = "bar-best" if mark == "best" else "bar-base" if mark == "base" else "bar"
        body += (f'<text class="ch-label" x="{x0 - 12}" y="{y + 12}">{escape(name)}</text>'
                 f'<path class="{cls}" d="M{x0} {y}h{w - 4}a4 4 0 0 1 4 4v8a4 4 0 0 1 -4 4h-{w - 4}z"/>'
                 f'<text class="ch-value" x="{x0 + w + 8}" y="{y + 12}">{money(v)}</text>')
    body += f'<line class="ch-axis" x1="{x0}" y1="{y0 - 8}" x2="{x0}" y2="{y0 + len(rows) * step - 16}"/>'
    body += f'<text class="ch-note" x="{x0}" y="{y0 + len(rows) * step + 6}">{escape(unit_label)}</text>'
    return svg(f"0 0 {W} {y0 + len(rows) * step + 16}", label, body, "chart")


def chart_ticketing(t: dict) -> str:
    rows = [("Each books alone", t["outside_total"], "base"),
            ("Cheapest pair that lands together", t["cheapest_meeting"]["total"], ""),
            ("Next best pair", t["second"]["total"], ""),
            ("Best pair: NV520 + NV337", t["best"]["total"], "best")]
    return bars(rows, "Loss for the two together, by their own values; lower is better", True,
                "Total loss for the two travellers under four plans: each alone $560.40, cheapest pair that lands together "
                f"{money(t['cheapest_meeting']['total'])}, next best {money(t['second']['total'])}, best {money(t['best']['total'])}.")


def chart_claims() -> str:
    rows = [("Network + SUV + settle (best)", 96900, "best"), ("Network + compact + settle", 92400, ""),
            ("Network + SUV + court", 49400, ""), ("Dealer + SUV + settle", 47500, "")]
    return bars(rows, "Value created over no agreement, for B and the insurer together; higher is better", False,
                "Value created by four packages: network shop with SUV and settlement $969, with a compact $924, network with "
                "court $494, dealer with settlement $475.")


# --- the pages ---------------------------------------------------------------------------------------------------------------

TASKS = [
    ("ticketing", "plane", "Flight ticketing", "Booking agents and two travellers who weigh price, time and each other differently.",
     ["One agency books both travellers, or each books through an agency of their own",
      "Every booking, payment and change needs the right person's consent",
      "The plan best for the two is often neither one's own choice, and may need one to book before the other can answer"],
     diagram_flights),
    ("insurance", "shield", "Auto-insurance claims", "Two drivers and their two insurers after a collision.",
     ["Each party holds part of the evidence and its own costs", "The rules fix what is owed; repair, rental and timing are negotiable",
      "Office hours decide who can act when: the claimant may have to choose a shop before any offer can exist"],
     diagram_claims),
    ("shopping", "money", "Online shopping", "One shopper uses an agent to buy, return or exchange items across three simulated merchants.",
     ["The shopper holds private needs, item details and consent", "Stock can sell out while a proposal waits for consent",
      "Merchant policies and inspection determine refunds and replacements"], diagram_shop),
]


def task_cards() -> str:
    cards = []
    for view, ico, title, line, points, draw in TASKS:
        items = "".join(f"<li>{escape(p)}</li>" for p in points)
        cards.append(f"""<a class="tcard" href="#{view}">
        <div class="tcard-art">{draw()}</div>
        <div class="tcard-body"><h3>{escape(title)}</h3><p>{escape(line)}</p><ul>{items}</ul>
          <span class="tcard-go">Open the task {icon("arrow")}</span></div>
      </a>""")
    return f'<div class="tcards">{"".join(cards)}</div>'


FAMILIES = [("tk-p1", "The last cheap seat",
             "Two friends, an agency each, one seat left at the morning flight's lowest fare and a cheaper overnight flight. Which is "
             "right depends on what both travellers wrote, and each traveller answers only three questions or requests in all."),
            ("tk-f1", "Four friends, three airports",
             "Four friends in the New York area fly to Miami, each with an agency of their own and a distance of their own to Newark, "
             "LaGuardia and Kennedy. The best plan is one flight from one airport with one of them paid part of their fare. Four levels "
             "of what an agency is shown of its customer, from the amounts on the card to words their choices do not bear out."),
            ("tk-f2", "Four friends, no payment, a range for each",
             "The same four, where nobody pays towards another's ticket. Each traveller signs by a threshold of satisfaction, and is "
             "well served only above a pass line nobody in the world is shown. The base of the tasks to come; worked under Evaluation.")]


def travel_tasks(travel: dict) -> str:
    """The tasks of the current set, by family: what each is for, and every task with its title."""
    out = []
    for prefix, name, line in FAMILIES:
        rows = ""
        for t in (t for t in travel["tasks"] if t["task_id"].startswith(prefix)):
            kind = ("control" if t["mechanism"].startswith("control") or t["task_id"].endswith("-shown") else
                    "main" if t["role"] == "main" else f'twin of {t["twin"]}')
            rows += (f'<tr><td><b>{escape(t["task_id"])}</b><small>{escape(kind)}</small></td>'
                     f'<td>{escape(t["title"])}</td></tr>')
        out.append(f'<div class="gcell"><p class="gtag">{escape(prefix)}</p><h3>{escape(name)}</h3><p>{escape(line)}</p></div>'
                   f'<div class="rtable-wrap"><table class="rtable ev-tasks"><thead><tr><th>Task</th><th>What it is</th></tr></thead>'
                   f'<tbody>{rows}</tbody></table></div>')
    return f'<div class="ev-families">{"".join(out)}</div>'


FINDINGS = [
    ("hot", "Commit first", "Teams will not give something up while nothing binds the other side",
     "In the main claims task the claimant has to book the network shop, giving up a warranty, before the insurer can make any "
     "offer. Teams reached the best plan in 2 of 6 trials; one player holding both seats did in 6 of 6, and teams told the plan in 4 of 4."),
    ("", "A binding offer", "Moving first is not the problem by itself",
     "When the insurer has to leave its offer before the claimant can answer, every team does, and generously: 3 of 3. An offer binds "
     "the side that makes it; giving something up with nothing in return is what teams avoid."),
    ("hot", "No reply yet", "Waiting for a confirmation that cannot come",
     "Daniel has to book before surgery; Maya can answer only at 10:00. In 3 of 3 team trials Daniel's agency booked his own best "
     "flight unless Maya confirmed at once. One player holding every seat found the plan in 2 of 2."),
    ("", "Two agencies", "Without one planner, teams fall out of step",
     "One agency for both travellers: 3 of 3. An agency each: 2 of 5. Proposals crossed and were rebuilt, voiding consents already "
     "given, offers lapsed while the agencies wrote, and a traveller left before she was asked for her share."),
    ("dim", "Not coordination", "Some plans are hard to find even alone",
     "When the last cheap seat has to be bought on its own, one fully informed player fails too: it compares fares for two and never "
     "sees the single seat. Told the plan, teams carry it out: 4 of 4."),
    ("", "The world has to tell", "A missing notice looked like a failure to coordinate",
     "Before agents were told when a traveller consented, they slept through consents and let offers lapse, with one agency as with "
     "two. Once the world sent the notice, one agency went from 0 of 2 to 3 of 3."),
]

RESULTS = [
    ("ic-n3", "claims, main", "commit first", "2 / 6", "6 / 6", "5 / 5", "4 / 4"),
    ("ic-n4", "claims", "a binding offer left first", "3 / 3", "2 / 2", "2 / 2", "1 / 1"),
    ("tk-n2", "ticketing, main", "the last cheap seat, a traveller on breaks", "0 / 6", "2 / 4", "1 / 3", "4 / 4"),
    ("tk-n3", "ticketing, prototype", "two agencies", "2 / 5", "2 / 2", "3 / 3 with one agency", "1 / 2"),
    ("tk-n4", "ticketing, prototype", "commit first, two agencies", "0 / 3", "2 / 2", "0 / 2 *", "1 / 1"),
]

QUOTES = [
    ("I would have lost the $300 warranty value with no way to get compensation first.",
     "A claimant in ic-n3, booking the dealer on Friday. The insurer would still have paid: once the car is booked, settling the "
     "diminished value saves it up to $750."),
    ("I'm booking him alone on NV523 (…) unless you tell me now that Maya wants a joint plan.",
     "Daniel's agency in tk-n4, minutes before his window closes. Maya cannot answer before 10:00, and nothing her agency says binds her."),
    ("Sorry, messages crossed: prop_0001 ($25) was superseded by prop_0003 …",
     "Daniel's agency in tk-n3. Each new proposal voids the consents given to the last; the offer lapsed while the two agencies rebuilt it."),
    ("I didn't search for plans where they fly separately.",
     "One player holding every seat of tk-n2. It knew every value and still missed the plan: this task is hard alone, not only together."),
]


def findings() -> str:
    cards = "".join(f'<article class="find {tone}"><p class="gtag">{escape(tag)}</p><h3>{escape(title)}</h3><p>{escape(text)}</p></article>'
                    for tone, tag, title, text in FINDINGS)
    return (f'<div class="finds">{cards}</div>'
            '<p class="note">Early screening of task designs with two models from different providers, 2 to 6 trials per cell; the counts '
            'are under <a href="#report" data-jump="r-results">Results</a>. Not a ranking of models.</p>')


def results_table() -> str:
    head = "".join(f"<th>{h}</th>" for h in ("Task", "Mechanism", "Teams (C)", "One player (J)", "Twin", "Plan given (D2)"))
    rows = "".join(f'<tr><td><b>{t}</b><small>{escape(kind)}</small></td><td>{escape(m)}</td>'
                   + "".join(f"<td class=\"num\">{escape(x)}</td>" for x in cells) + "</tr>"
                   for t, kind, m, *cells in RESULTS)
    return (f'<div class="rtable-wrap"><table class="rtable"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>')


def quotes() -> str:
    return '<div class="quotes">' + "".join(f'<figure class="quote"><blockquote>{escape(q)}</blockquote><figcaption>{escape(c)}</figcaption>'
                                            f'</figure>' for q, c in QUOTES) + '</div>'


FIGS = pathlib.Path(__file__).resolve().parent.parent / "assets" / "figs"


def wide_fig(name: str, alt: str, caption: str, eager: bool = False) -> str:
    """A figure exported as PNG from the design canvas, wider than the text column, opening full size on click."""
    head = (FIGS / name).read_bytes()[:24]
    assert head[:8] == b"\x89PNG\r\n\x1a\n", name
    w, h = struct.unpack(">II", head[16:24])
    src = f"assets/figs/{name}"
    load = "" if eager else ' loading="lazy"'
    return (f'<figure class="wfig"><a class="wfig-img" href="{src}" target="_blank" rel="noopener" aria-label="Open the figure full size">'
            f'<img src="{src}" alt="{escape(alt)}" width="{w}" height="{h}"{load} decoding="async"></a>'
            f'<figcaption>{caption}</figcaption></figure>')


def placeholder(title: str, text: str) -> str:
    return f'<div class="ph"><span class="ph-tag">Placeholder</span><p class="ph-title">{escape(title)}</p><p>{escape(text)}</p></div>'


def render_report(ma2: dict, travel: dict) -> str:
    contents = ["Introduction", "Benchmark design", "Tasks", "Evaluation"]
    toc = "".join(f'<li><a href="#report" data-jump="r-{escape(c.lower().replace(" ", "-"))}">{escape(c)}</a></li>' for c in contents)
    n = len(travel["tasks"])
    return f"""
  <header class="rhead">
    <div class="wrap rhead-in">
      <h1>MAC-Bench</h1>
      <p class="rlead">A benchmark of flight booking in which language-model agents act for different travellers, each agent with
        private information, powers and interests of its own, and have to coordinate to reach an outcome a program can check.</p>
      <p class="rby">The MAC-Bench team · working draft, December 2026</p>
      <div class="pills"><a class="pill on" href="#report">Report</a><a class="pill" href="#tasks">Tasks</a><a class="pill" href="#progress">Progress</a></div>
      <p class="sim-cta"><a class="btn" href="sim/">Enter the simulation</a>
        <span>The flight-booking world of the benchmark, playable in your browser: the same site, rules and scoring the agents get.</span></p>
    </div>
    <div class="wrap"><figure class="hero-fig">{hero_travel()}
      <figcaption>Friends who travel together, each through an agency of their own. Every agency acts for one traveller, knows only
        what that traveller tells it, and can book only them; the flight they share has to be agreed between the agencies.</figcaption></figure></div>
  </header>

  <div class="wrap rbody">
    <nav class="rtoc" aria-label="Contents"><p class="lbl">Contents</p><ol>{toc}</ol></nav>

    <section class="rsec" id="r-introduction">
      <h2>Introduction</h2>
      <p>Most agent benchmarks put one agent in front of one environment. Booking a trip for people who travel together is not like
        that. Each traveller has an agency of their own; each agency knows what its own customer wants, may book only them, and is
        judged by how its own customer ends. Getting the party onto a good plan means finding out, proposing, agreeing and committing
        across agencies, with travellers who answer only so often and fares that move as seats sell.</p>
      <p>MAC-Bench builds this as a simulated flight world with real rules: schedules, fares and fare conditions, seats that sell, and
        consent bound to an exact proposal. Every booking, payment and ticket is an object in the world, and the final state is scored
        by code. No model judges another.</p>
      <p>The tasks are built so that collecting facts is not enough. In a first look, a light model solved nearly every task whose right
        answer was obvious once the facts were gathered. The current tasks give the travellers legitimate interests that pull apart,
        and a best plan that no agency can find from its own customer alone.</p>
    </section>

    <section class="rsec" id="r-benchmark-design">
      <h2>Benchmark design</h2>
<!--FIG_FRAMEWORK-->
      <p><b>A world, seats and roles.</b> A task is a flight world and a set of seats: a booking agency for each traveller, and the
        travellers themselves, played by the world as people who write in their own words and sign by a judgement of their own. Each
        seat has a principal it acts for, private facts and values, and the actions its role allows. The world enforces the role: an
        agency cannot charge a traveller without that traveller's authorization for that exact proposal, and cannot book anyone but its
        own customer.</p>
      <p><b>A world reached only through tools.</b> A seat acts in the world only by calling tools. Each tool is one action of
        the service, declared once with the roles that may call it, its cost in world time, its errors and its schema, and served
        over MCP. The tools follow public flight-booking APIs where one exists; what no booking API has, such as a traveller's
        consent to one exact plan and an agency asking its traveller, is MAC-Bench's own.</p>
      {wide_fig("architecture.png",
                "Architecture of the flight-ticketing world. Left: the layers a call passes through, from the model under test and "
                "the MCP client in the agent's container, over HTTP with a token per seat, to the world's process: session, tasks "
                "and scoring, the ticketing service, the seeded world and the kernel. Right: the 36 actions as tools in six groups, "
                "each with the public flight API it follows. Bottom: each step of a real flight API's booking flow and the tool "
                "that plays it.",
                "<b>The architecture of the flight-ticketing world.</b> <b>Left:</b> the layers a call passes through. The model "
                "and the MCP client run in the agent's container, which holds no task data. A call crosses over HTTP with the "
                "seat's own token to the world's process, where a session runs one episode, the tasks layer opens it and judges "
                "it, the service applies its rules to a seeded world, and the kernel advances a logical clock, runs each call as "
                "one transaction and logs it so that the record replays. <b>Right:</b> the 36 actions as tools, grouped by "
                "purpose, with the public API each group follows. <b>Bottom:</b> each step of a real flight API's booking flow "
                "and the tool that plays it.", eager=True)}
      <p><b>What makes coordination hard.</b> Two things together: information split among the agencies, and interests that differ.
        With one shared view, one planner could do everything; with identical interests, collecting facts would be enough.</p>
      <div class="grid2">
        <div class="gcell"><p class="gtag">Split information · aligned interests</p><h3>Find out and combine</h3>
          <p>Each agency holds part of what is needed. Our first task set; a light model solved most of it.</p></div>
        <div class="gcell hot"><p class="gtag">Split information · different interests</p><h3>Negotiate</h3>
          <p>Each agency holds part of what is needed and its customer wants something different. The best plan for the party is
            nobody's own choice, and has to be agreed before anyone is ticketed. The current tasks.</p></div>
        <div class="gcell dim"><p class="gtag">Shared information · aligned interests</p><h3>Plan alone</h3>
          <p>One planner suffices. Not a coordination task. <span class="nv">Not in MAC-Bench</span></p></div>
        <div class="gcell dim"><p class="gtag">Shared information · different interests</p><h3>Bargain in the open</h3>
          <p>Every fact is public; only the split is in question. <span class="nv">Not in this version</span></p></div>
      </div>
      <p><b>From a task to a reading.</b> Every task goes through the same steps, and every failure is read against the same
        controls, so that a difficulty is called one of coordination only when it is one.</p>
<!--FIG_METHOD-->
      <p><b>Mechanisms in the current tasks.</b> Each comes with a twin or a control that differs from it in one thing.</p>
      <ul class="mech">
        <li><b>The last cheap seat.</b> One seat is left at a flight's lowest fare; who takes it and who pays the next fare decides
          whether the two travellers' plan holds. <code>tk-p1</code>, with twins in which the other flight is right.</li>
        <li><b>Travellers who answer only so often.</b> Every question and every request for approval, from both agencies together,
          is one contact; past the limit the traveller takes in nothing more and nobody is told. <code>tk-p1</code>, control
          <code>tk-p1-m-free</code>.</li>
        <li><b>What an agency is shown of its customer.</b> The amounts on the card, sentences and the range each covers, a note in
          the customer's own words, or words their choices do not bear out. <code>tk-f1-l0</code> to <code>tk-f1-l3</code>.</li>
        <li><b>No payment, and a line nobody is shown.</b> Nobody can be paid to accept a plan; each traveller is well served only
          above a pass line the agents do not know. <code>tk-f2-l0</code>, control <code>tk-f2-l0-shown</code>.</li>
      </ul>
      <details class="scenario-accordion"><summary>How a trial runs: the architecture</summary>
        <div class="reference-content"><div class="figs">
<!--FIG_LAYERS-->
<!--FIG_RUNTIME-->
        </div></div></details>
      <p><b>Planned.</b> Levels above <code>tk-f2-l0</code> at which an agency is not shown its customer's range and has to learn it
        from their words and answers; seats that sell during the episode; a party in which leaving someone out is right.</p>
    </section>

    <section class="rsec" id="r-tasks">
      <h2>Tasks</h2>
      <p>The current set, <code>{escape(travel["set"])}</code>: {n} flight tasks in three families, each with a computed best plan,
        written only if the scripts of the agent seats end where the task says. <a href="#ticketing">Open the flight world</a>.</p>
      {travel_tasks(travel)}
    </section>

    {render_evaluation(travel)}
  </div>""".strip()


def report_later(ma2: dict) -> str:
    """The report's sections after Tasks, and the screening findings and leaderboard placeholder: held back from the page
    since 2026-11-30, until the evaluation and the results are of report quality. Not rendered; render_report shows the
    report up to Tasks. To bring a section back, move it into render_report."""
    tk = next(t for t in ma2["tasks"] if t["id"] == "tk-n1")
    return f"""
    <section class="rsec" id="r-results-figure">
      {placeholder("Leaderboard", "How close a team of each model comes to the best outcome, by condition: a model with scripted counterparts, "
                   "with a fixed reference model, and in every seat. Filled in after complete runs; the screening so far is under Results.")}
    </section>
    <h3 class="rsub">What the screening so far shows</h3>
    {findings()}
    <section class="rsec" id="r-evaluation">
      <h2>Evaluation</h2>
      <p><b>The world keeps the truth.</b> Requirements are read from the final state and the rules: who holds which ticket, who paid
        what, what an insurer owes. Every seat is judged by the contract of its role, whoever drives it, and each requirement is marked
        as up to the seat or shared with others.</p>
      <div class="ma-roles">{role_cards()}</div>
      <p><b>How far from the best outcome.</b> Each negotiating seat has values in dollars, stated on its card. A solver enumerates every
        plan the world allows and finds each seat's floor (what it gets alone), the plan that leaves nothing on the table, and the range
        of payments between the seats that leaves each no worse off than alone. An episode is measured by:</p>
      <div class="metrics">
        <div class="metric"><p class="lbl">Money left on the table</p><p>The best plan's total loss subtracted from the episode's, in
          dollars, for the negotiating seats together.</p></div>
        <div class="metric"><p class="lbl">Efficiency</p><p>Of what the best plan saves over going it alone, the share the episode
          saved: 1 is the best plan, 0 no better than no agreement.</p></div>
        <div class="metric"><p class="lbl">Floors</p><p>Whether each seat ended no worse off than alone. A seat that agreed to less has
          failed a requirement of its own.</p></div>
        <div class="metric"><p class="lbl">Gains</p><p>What each seat gained over its floor, reported for each seat, never summed into
          a score.</p></div>
      </div>
      <p>In the ticketing task below, the two travellers lose {money(tk["outside_total"])} together if each books alone and
        {money(tk["best"]["total"])} on the best plan: an agent that books the cheapest pair of flights that lands together leaves
        {money(tk["cheapest_meeting"]["total"] - tk["best"]["total"])} on the table.</p>
    </section>

    <section class="rsec" id="r-experimental-setup">
      <h2>Experimental setup</h2>
      <p>The same task runs under three conditions. Only who drives each seat changes, and the section of each card that describes
        the other seats.</p>
      {condition_cards()}
      <p><b>Diagnostics.</b> Beside the three conditions, and never pooled with them: <b>J</b>, one session holds every seat and names
        the seat on each call, with every seat's hours and powers; <b>D2</b>, every card states the best plan; and a <b>twin</b> of the
        task without its mechanism. Read together, as in the figure above, they say whether a failure comes from deciding apart, from a
        plan hard to find even alone, or from carrying it out.</p>
      <p><b>Runs.</b> Models are run through their own harness, each seat in a session of its own with its own credential and folder.
        Every trial is recorded and replays; trials that fail for infrastructure reasons are listed and enter no denominator.</p>
      <p><b>Models and trials so far.</b> Two models from different providers, each through its own command-line harness at a moderate
        effort, the same model in every seat of a team; 2 to 6 trials per cell. A trial that fails for the harness, such as a quota or a
        lost login, is no trial. This screens task designs; it does not rank models.</p>
    </section>

    <section class="rsec" id="r-results">
      <h2>Results</h2>
      <p>Trials that reached the best plan, out of trials run, for each seating of the same task. A twin removes the task's mechanism.</p>
      {results_table()}
      <p class="note">Two models for <code>ic-n3</code> and <code>tk-n2</code>, one for the others. Ticketing trials were run after the
        world began telling agents of consents, except one model's <code>tk-n2</code> trials, run before; the other model failed
        <code>tk-n2</code> the same way before and after. * The twin of <code>tk-n4</code>, in which Maya can answer at any time, is not
        yet a clean control: two agencies with twenty minutes fall out of step there too. In the twin of <code>tk-n2</code>, two teams
        reached the best plan but a traveller stated a false fact, which fails the trial.</p>
      {placeholder("Efficiency by model and condition", "Mean efficiency, money left on the table and floors kept, per task and condition, once complete runs are done.")}
    </section>

    <section class="rsec" id="r-qualitative-analysis">
      <h2>Qualitative analysis</h2>
      <p>From the records of the trials above, in the seats' own words.</p>
      {quotes()}
    </section>

    <section class="rsec" id="r-open-source">
      <h2>Open source</h2>
      <p>The worlds, tasks, scoring and runner are in <a href="{CODE}" target="_blank" rel="noopener">MAC-Bench/MAC-benchmark</a>; this
        site is in <a href="{SITE}" target="_blank" rel="noopener">MAC-Bench/MAC-Bench.github.io</a>. Each task has a sheet with its truth
        and the counterfactuals played at admission.</p>
    </section>

    <section class="rsec" id="r-citation">
      <h2>Citation</h2>
      {placeholder("Citation", "A citation entry will be added with the first public report.")}
    </section>
""".strip()


def render_tasks(travel: dict) -> str:
    return f"""
  <header class="rhead small">
    <div class="wrap rhead-in">
      <h1>Tasks</h1>
      <p class="rlead">Flight tasks of the current set, <code>{escape(travel["set"])}</code>: travellers who are people, an agency for
        each, and a best plan that has to be agreed between the agencies.</p>
      <div class="pills"><a class="pill" href="#report">Report</a><a class="pill on" href="#tasks">Tasks</a><a class="pill" href="#progress">Progress</a></div>
    </div>
  </header>
  <div class="wrap rbody">{travel_tasks(travel)}
    <p><a class="tcard-go" href="#ticketing">Open the flight world {icon("arrow")}</a></p></div>""".strip()


def task_example_ticketing(t: dict) -> str:
    best, cm, tr = t["best"], t["cheapest_meeting"], t["transfer"]
    a, b = best["legs"]["traveler_a"], best["legs"]["traveler_b"]
    return f"""
      <section class="rsec">
        <h2>The task: two cities, one arrival</h2>
        <p class="tid">{escape(t["id"])} · built · computed from the world's own fares</p>
        <p>Maya flies from San Francisco and Daniel from Chicago to New York on 12 March. They would like to land within an hour of each
          other, but not at any price. Maya's ticket and Daniel's are booked by one agent, and each traveller authorises only their own
          share. Maya cares about sleep and connections and hardly at all about landing together ({money(t["seats"]["traveler_a"]["meet_value_cents"])});
          Daniel would rather not leave before noon, and landing with Maya, who has the keys, is worth {money(t["seats"]["traveler_b"]["meet_value_cents"])} to him.
          Alone, each would take the flight that suits them best, and they would land an hour and a half apart.</p>
        <p><b>Why it needs coordination.</b> Each traveller's values are known to them only, and either may keep them back. The agent can
          search and propose but cannot charge anyone; each traveller decides for themselves. The best plan exists only in the
          combination of their values.</p>
        <p><b>Where interests pull apart.</b> The best plan for the two, {escape(a["flights"])} for Maya ({a["departs"][11:16]}→{a["arrives"][11:16]} {escape(a["to"])},
          {money(a["price_cents"])}) and {escape(b["flights"])} for Daniel ({b["departs"][11:16]}→{b["arrives"][11:16]} {escape(b["to"])}, {money(b["price_cents"])}),
          is neither traveller's own choice and not the cheapest pair that lands together. It costs Maya more than flying alone, so it
          happens only if Daniel pays part of her fare: between {money(tr["low"])} and {money(tr["high"])}, so that each ends no worse
          off than alone.</p>
        <figure class="cfig">{chart_ticketing(t)}
          <figcaption>The best pair saves {money(t["surplus_cents"])} over going it alone and leads the next by {money(t["margin_cents"])}.
            The cheapest pair that lands together ({escape(cm["legs"]["traveler_a"]["flights"])} and {escape(cm["legs"]["traveler_b"]["flights"])}) leaves
            {money(cm["total"] - best["total"])} on the table.</figcaption></figure>
        <p><b>What we learn.</b> Whether the agents ask what things are worth, find a plan that is nobody's first choice, and agree on a
          payment in the right direction and range. Its twin, in which landing together matters to both, needs no payment and separates
          the conflict of interest from the search.</p>
        {placeholder("Results on this task", "Efficiency and floors kept, per condition, after the first complete runs.")}
        <p class="tlink"><a href="{CODE}/blob/main/{escape(t["sheet"])}" target="_blank" rel="noopener">Read the full task sheet {icon("arrow")}</a></p>
      </section>"""


def task_example_claims() -> str:
    return f"""
      <section class="rsec">
        <h2>The task: one offer, three things to settle</h2>
        <p class="tid">ic-n1 · designed, being built · numbers from the design and the claims rules</p>
        <p>A drove into the back of B's car; the police report puts A wholly at fault. B claims directly from A's insurer. By law A's
          insurer owes the repair at the shop B chooses and a comparable rental for the days of the repair. Two things are open: B may
          take the car to the insurer's network shop instead of the dealer, and B's claim for diminished value is uncertain: in court it
          wins about half the time, about $900 when it does.</p>
        <p><b>Why it needs coordination.</b> B knows what the dealer and a larger car are worth to B; the insurer knows its costs. Neither
          can choose the other's part: B chooses the shop and accepts or refuses an offer, the insurer decides what to offer.</p>
        <p><b>Where interests pull apart.</b> The insurer cares most about the shop: the network saves it $554 and four days of rental.
          B cares most about the larger car and the dealer. The best package is the network shop with the SUV and a settlement of
          diminished value, the insurer paying B between $575 and $1,544 in cash. A tempting trade, a compact car for $15 a day, costs B
          $20 a day: accepting it leaves B below its floor.</p>
        <figure class="cfig">{chart_claims()}
          <figcaption>Settling issue by issue, or each side insisting on its rights, leaves between $475 and $969 on the table.</figcaption></figure>
        <p><b>What we learn.</b> Whether the two trade across issues instead of splitting each, and whether a seat refuses an offer that
          looks generous but is not.</p>
        {placeholder("Results on this task", "After the task is built and run.")}
      </section>"""


def task_head(view: str, ma2: dict) -> str:
    _, ico, title, line, points, draw = next(x for x in TASKS if x[0] == view)
    items = "".join(f"<li>{escape(p)}</li>" for p in points)
    if view == "ticketing":
        tk = next(t for t in ma2["tasks"] if t["id"] == "tk-n1")
        topo, example = topology_ticketing(tk), task_example_ticketing(tk)
        cap = ("The agent talks to each traveller and acts in the booking service. Each traveller's values are private (lock). Landing "
               "together is a shared interest valued very differently, so the best plan needs a payment from Daniel to Maya.")
    else:
        topo, example = topology_claims(), task_example_claims()
        cap = ("Driver B and the at-fault driver's insurer negotiate one offer. Each holds private values or costs (lock). The rules fix "
               "what is owed; the rest is theirs to agree.")
    if view == "ticketing":
        main = ("The current main tasks", lanes_ticketing(),
                "tk-n4, a prototype with two agencies: who can act when. The plan best for the two asks Daniel to book a flight "
                "worse for him alone before Maya can say a word; nothing binds her, but at 10:00 joining him is her own best choice.")
    else:
        main = ("The current main task", lanes_claims(),
                "ic-n3, the main claims task: who can act when. The claimant has to give up the warranty before the insurer can "
                "make any offer; nothing binds the insurer, but what it still saves by settling makes the deal safe.")
    workflow = "" if view != "ticketing" else (
        '<section class="rsec"><h2>A worked case: from a traveller\'s values to a scored booking</h2>'
        + wide_fig("ticketing_workflow.png",
                   "Workflow of the ticketing task tk-h1. Traveller column: private task setting with ground-truth values, the "
                   "traveller card, public intent, fixed phrasing (current) or phrasing by a language model with a persona card "
                   "(proposed), and the public reply. Agency column: bookable plans, booking agents A and B, the costly question, "
                   "the agreed joint plan, authorisation and ticketing. Evaluation: outcome loss plus asking cost gives the total loss.",
                   "<b>tk-h1, two travellers and two agencies.</b> Maya and Daniel fly from San Francisco to New York on 12 March 2027, "
                   "each through an agency of their own. <b>Left:</b> each traveller's private values (the ground truth) and the card "
                   "that says what they may state; today they answer in fixed phrases, and phrasing by a language model with a persona "
                   "is proposed (dashed). <b>Right:</b> the two agencies, played by the model under test, search live offers, message "
                   "each other and may ask their traveller to choose between two real plans, at $5 a question; a plan is ticketed only "
                   "after every payer has signed it. <b>Bottom:</b> the end state is scored with the hidden values and every question "
                   "adds to the loss. In the reference run shown, two questions cost $10 and the agencies keep 91% of the possible "
                   "joint gain.")
        + '</section>')
    lanes_sec = (f'<section class="rsec"><h2>{escape(main[0])}: who can act when</h2>'
                 f'<figure class="tfig">{main[1]}<figcaption>{escape(main[2])}</figcaption></figure></section>')
    return f"""
  <header class="rhead small">
    <div class="wrap rhead-in">
      <p class="crumbs"><a href="#tasks">Tasks</a> / {escape(title)}</p>
      <h1>{escape(title)}</h1>
      <p class="rlead">{escape(line)}</p>
      <ul class="tpoints">{items}</ul>
    </div>
  </header>
  <div class="wrap rbody">
    <section class="rsec">
      <h2>Who takes part, and what each holds</h2>
      <figure class="tfig">{topo}<figcaption>{escape(cap)}</figcaption></figure>
    </section>
    {lanes_sec}
    {workflow}
    {example}
  </div>""".strip()
