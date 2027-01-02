"""The types of task as cards: a two-word name, a small drawing, a sentence or two, the tasks; and beside them the four
things a task can need of an assistant (the section Tasks of the page).

The names, the sentences and the tasks of each type are read from data/leaderboard.json. The drawings are made here, one a
type, in one language: a face is a person and its mouth says how a plan serves them, a plane is a flight, blue is the way that
works and red is what goes wrong. A drawing shows the shape of the difficulty; its hours are no task's.
"""
from __future__ import annotations

from html import escape

from .room import shapes

PLANE = shapes("icon_plane.svg")
W, H = 280, 132


def face(x: float, y: float, mood: str = "ok", r: float = 12, tone: str = "") -> str:
    """A person: `ok` smiles, `sad` does not, `flat` is waiting."""
    mouth = {"ok": f"M{-r * .42:.1f} {r * .22:.1f}q{r * .42:.1f} {r * .46:.1f} {r * .84:.1f} 0",
             "sad": f"M{-r * .42:.1f} {r * .5:.1f}q{r * .42:.1f} {-r * .46:.1f} {r * .84:.1f} 0",
             "flat": f"M{-r * .36:.1f} {r * .36:.1f}h{r * .72:.1f}"}[mood]
    return (f'<g class="k-face {tone or mood}" transform="translate({x:g} {y:g})"><circle r="{r:g}"/>'
            f'<circle class="eye" cx="{-r * .34:.1f}" cy="{-r * .18:.1f}" r="{r * .11:.2f}"/><circle class="eye" cx="{r * .34:.1f}" cy="{-r * .18:.1f}" r="{r * .11:.2f}"/>'
            f'<path d="{mouth}"/></g>')


def plane(x: float, y: float, size: float = 22, tone: str = "", turn: float = 0) -> str:
    s = size / 24
    return f'<g class="k-plane {tone}" transform="translate({x:g} {y:g}) rotate({turn:g}) scale({s:.3f}) translate(-12 -12)">{PLANE}</g>'


def text(x: float, y: float, words: str, tone: str = "", anchor: str = "start") -> str:
    return f'<text class="k-t {tone}" x="{x:g}" y="{y:g}" text-anchor="{anchor}">{escape(words)}</text>'


def arrow(d: str, tip: tuple[float, float, float], tone: str = "") -> str:
    """A line and its head: the head's point at tip (x, y), turned by its third number of degrees."""
    x, y, turn = tip
    return f'<path class="k-line {tone}" d="{d}"/><path class="k-tip {tone}" transform="translate({x:g} {y:g}) rotate({turn:g})" d="M0 0l-7 -4v8z"/>'


def bubble(x: float, y: float, w: float, h: float, tip: tuple[float, float]) -> str:
    """What somebody says: a box whose left edge runs out to a point beside them."""
    return f'<path class="k-say" d="M{x + 8:g} {y:g}h{w - 16:g}a8 8 0 0 1 8 8v{h - 16:g}a8 8 0 0 1 -8 8h{16 - w:g}a8 8 0 0 1 -8 -8v-1L{tip[0]:g} {tip[1]:g}L{x:g} {y + h / 2 - 5:g}V{y + 8:g}a8 8 0 0 1 8 -8z"/>'


def letter(x: float, y: float, w: float = 26, tone: str = "") -> str:
    h = w * .68
    return (f'<g class="k-letter {tone}" transform="translate({x:g} {y:g})"><rect x="{-w / 2:g}" y="{-h / 2:g}" width="{w:g}" height="{h:.1f}" rx="2.5"/>'
            f'<path d="M{-w / 2 + 1.5:g} {-h / 2 + 2:.1f}L0 {h * .1:.1f}L{w / 2 - 1.5:g} {-h / 2 + 2:.1f}"/></g>')


def seats(x: float, y: float, taken: int, free: int, size: float = 13) -> str:
    return "".join(f'<rect class="k-seat{"" if i < taken else " free"}" x="{x + (size + 4) * i:g}" y="{y:g}" width="{size:g}" height="{size:g}" rx="3"/>' for i in range(taken + free))


def van(x: float, y: float) -> str:
    return (f'<g class="k-van" transform="translate({x:g} {y:g})"><path d="M0 20V5a4 4 0 0 1 4 -4h20l12 9v10z"/><path class="glass" d="M24 5l7 6h-7z"/>'
            '<circle cx="9" cy="21" r="4"/><circle cx="28" cy="21" r="4"/></g>')


def split() -> str:
    """The two travellers in the middle want to move together."""
    return (face(52, 28) + face(123, 28, "flat") + face(157, 28, "flat") + face(215, 28) + face(245, 28)
            + '<rect class="k-line dark" x="100" y="7" width="80" height="42" rx="21"/>'
            + arrow("M52 45v29", (52, 80, 90), "good") + arrow("M230 45v29", (230, 80, 90), "good")
            + arrow("M123 50Q122 65 98 76", (93, 79, 150), "dash")
            + arrow("M157 50Q158 65 182 76", (187, 79, 30), "dash")
            + '<rect class="k-box good" x="8" y="85" width="121" height="39" rx="7"/>'
            + '<rect class="k-box good" x="151" y="85" width="121" height="39" rx="7"/>'
            + plane(30, 104, 20, "good") + text(50, 109, "Morning", "good")
            + plane(172, 104, 20, "good") + text(190, 109, "Afternoon", "good"))


def order() -> str:
    """Four successive purchases, with one fare increase."""
    return (text(100, 25, "$308.99", "big good", "middle") + text(237, 25, "$375.21", "big bad", "middle")
            + '<path class="k-line good" d="M11 45v-8h178v8"/><path class="k-line bad" d="M208 45v-8h58v8"/>'
            + "".join(face(x, 71, "flat" if i == 3 else "ok", 16) + text(x, 113, label, "say", "middle")
                      for i, (x, label) in enumerate(zip((36, 100, 164, 237), ("1st", "2nd", "3rd", "4th"))))
            + "".join(arrow(f"M{x} 71h16", (x + 22, 71, 0)) for x in (57, 121, 189)))


def hidden() -> str:
    """One person: what they say at once, and below it what they say only if asked."""
    return (face(34, 44, "flat", 21) + bubble(84, 12, 184, 34, (62, 38)) + text(98, 34, "That one is fine, I think.", "say")
            + '<path class="k-water" d="M66 72H272"/>' + text(12, 102, "only if", "soft") + text(12, 117, "asked", "soft")
            + '<path class="k-line bad dash" d="M48 62Q58 92 84 105"/><rect class="k-say bad" x="84" y="90" width="184" height="32" rx="8"/>'
            + text(98, 110, "I can\u2019t land after eight.", "bad"))


def preference() -> str:
    def row(y, tone, moods, words, at):
        return (f'<rect class="k-box {tone}" x="8" y="{y}" width="264" height="50" rx="7"/>' + plane(32, y + 25, 22, tone)
                + "".join(face(66 + 29 * i, y + 25, mood) for i, mood in enumerate(moods)) + text(at, y + 21, words[0], tone) + text(at, y + 36, words[1], tone))
    return row(10, "bad", ("ok", "ok", "ok", "sad"), ("first idea,", "all sign"), 178) + row(72, "good", ("ok",) * 4, ("another one", "suits all"), 178)


def replan() -> str:
    """One moves to a later flight; the friend who flies because of them still holds the first."""
    def ticket(y, tone, hour):
        return f'<rect class="k-box {tone}" x="178" y="{y}" width="94" height="34" rx="7"/>' + plane(196, y + 17, 18, tone or "dark") + text(212, y + 22, hour, "big " + tone)
    return (letter(26, 22) + face(26, 52, "flat") + '<rect class="k-box" x="56" y="17" width="86" height="34" rx="7"/>' + plane(75, 34, 18, "soft") + text(92, 39, "9:00", "big soft")
            + '<path class="k-strike" d="M88 34h44"/>' + arrow("M147 34h18", (172, 34, 0), "good") + ticket(17, "good", "11:00")
            + '<path class="k-line bad dash" d="M26 68v20"/>' + text(38, 82, "flies because of them", "bad")
            + face(26, 106, "sad") + '<rect class="k-box" x="56" y="89" width="86" height="34" rx="7"/>' + plane(75, 106, 18, "dark") + text(92, 111, "9:00", "big") + text(156, 111, "not told", "bad"))


def roundtrip() -> str:
    dot = lambda x: f'<circle class="k-dot" cx="{x}" cy="62" r="6"/>'
    return ('<path class="k-leg" d="M38 52Q140 -14 242 52"/><path class="k-leg" d="M242 72Q140 138 38 72"/>' + plane(140, 19, 22, "dark", 45) + plane(140, 105, 22, "good", 225)
            + dot(30) + dot(250) + text(140, 48, "out", "", "middle") + text(140, 84, "home", "good", "middle")
            + seats(60, 100, 2, 0) + seats(188, 100, 0, 2) + text(77, 128, "taken", "soft", "middle") + text(203, 128, "2 left", "bad", "middle"))


def storm() -> str:
    """The flight they hold is late; the one in time has two seats, and four want them."""
    flake = '<g class="k-flake" transform="translate({x} {y})"><path d="M0 -7V7M-6 -3.5L6 3.5M-6 3.5L6 -3.5"/></g>'
    return ('<rect class="k-box" x="8" y="10" width="264" height="42" rx="7"/>' + plane(31, 31, 20, "soft") + text(52, 36, "15:00", "big soft") + '<path class="k-strike" d="M48 31h54"/>'
            + arrow("M110 31h16", (133, 31, 0), "bad") + text(141, 36, "19:30", "big bad") + flake.format(x=222, y=24) + flake.format(x=242, y=36) + flake.format(x=258, y=22)
            + '<rect class="k-box good" x="8" y="76" width="140" height="42" rx="7"/>' + plane(31, 97, 20, "good") + text(50, 102, "12:00", "big good") + seats(109, 91, 0, 2, 12)
            + arrow("M176 97h-15", (154, 97, 180), "dark") + "".join(face(190 + 25 * i, 97, "flat", 10.5) for i in range(4)))


def ride() -> str:
    """Four landings on a line of time, and how long each waits until the van goes with the last."""
    lanes = []
    for i, at in enumerate((40, 96, 142, 196)):
        y = 17 + 25 * i
        tone = "bad" if i == 0 else ""
        lanes.append((f'<rect class="k-wait {tone}" x="{at + 14}" y="{y - 5}" width="{210 - at}" height="10" rx="3"/>' if i < 3 else "") + plane(at, y, 19, "dark", 45)
                     + (face(16, y, "sad" if i == 0 else "ok", 10)))
    return ("".join(lanes) + '<path class="k-gate" d="M226 6V106"/>' + van(234, 44) + text(252, 82, "goes", "", "middle") + text(252, 96, "once", "", "middle")
            + '<path class="k-line soft" d="M34 116H262"/><path class="k-tip soft" transform="translate(269 116)" d="M0 0l-7 -4v8z"/>' + text(34, 130, "landings", "soft"))


def connecting() -> str:
    """Two legs on one ticket. A change in the first departure leaves less time to connect."""
    return ('<path class="k-leg" d="M28 50Q84 -4 140 50Q196 -4 252 50"/>' + plane(84, 22, 20, "dark", 45) + plane(196, 22, 20, "dark", 45)
            + "".join(f'<circle class="k-dot" cx="{x}" cy="50" r="6"/>' for x in (28, 140, 252))
            + text(140, 76, "time to change planes", "", "middle")
            + '<rect class="k-box" x="36" y="88" width="82" height="30" rx="5"/>' + text(77, 108, "90 min", "big soft", "middle")
            + arrow("M126 103h20", (153, 103, 0), "dark")
            + '<rect class="k-box" x="162" y="88" width="82" height="30" rx="5"/>' + text(203, 108, "40 min", "big bad", "middle"))


def soldout() -> str:
    seats = "".join(f'<rect class="k-seat" x="{16 + 17 * c + (8 if c > 2 else 0)}" y="{14 + 18 * r}" width="13" height="13" rx="3"/>' for r in range(3) for c in range(6))
    return ('<rect class="k-box" x="8" y="6" width="126" height="64" rx="8"/>' + seats
            + '<g transform="translate(71 38) rotate(-9)"><rect class="k-stamp" x="-50" y="-13" width="100" height="26" rx="4"/><text class="k-t stamp" text-anchor="middle" y="5">SOLD OUT</text></g>'
            + "".join(face(22 + 28 * i, 102, "sad") for i in range(4)) + arrow("M130 102h82", (219, 102, 0), "dark") + text(171, 92, "agree again", "soft", "middle")
            + '<circle class="k-ring" cx="248" cy="102" r="22"/>' + plane(248, 102, 24, "good"))


DRAWN = {"split": (split, "Five friends split between morning and afternoon flights. Two want to choose together."),
         "order": (order, "The first three tickets cost $308.99 each. The fourth costs $375.21."),
         "hidden": (hidden, "One person. What they say at once is that the flight is fine, they think. Under a line, said only when asked: they cannot land after eight."),
         "preference": (preference, "Two flights and four people. On the first idea everybody signs, three people smile and one does not. On the other all four smile."),
         "replan": (replan, "A letter moves one person from the nine o'clock flight to the one at eleven. A friend who flies because of them still holds nine o'clock and is not told."),
         "roundtrip": (roundtrip, "A way out and a way home between two cities. On the good flight home two seats are left."),
         "storm": (storm, "Snow moves the flight of four people from 15:00 to 19:30. The flight at noon has two seats left, and all four look at it."),
         "ride": (ride, "Four planes land one after another on a line of time. One van goes once, when the last has landed, and the first waits longest."),
         "connecting": (connecting, "Two flights on one ticket. The time between them falls from 90 minutes to 40."),
         "soldout": (soldout, "The flight sells out. The four friends need to agree on another one.")}


def cards(board: dict) -> str:
    """One card a type, in the order of the board."""
    assert [kind["key"] for kind in board["kinds"]] == list(DRAWN), "every type of task has its drawing, in one order"
    out = []
    for kind in board["kinds"]:
        draw, says = DRAWN[kind["key"]]
        assert 2 <= len(kind["name"].split()) <= 3, kind["name"]
        chips = "".join(f'<a href="#t-{task}">{task}</a>' for task in kind["tasks"])
        out.append(f'<article class="kd"><svg viewBox="0 0 {W} {H}" role="img" aria-label="{escape(says)}">{draw()}</svg>'
                   f'<h3>{escape(kind["name"])}</h3><p>{escape(kind["def"])}</p><a class="kd-go" href="#scene-{kind["key"]}">Watch it happen</a><div class="chips">{chips}</div></article>')
    return '<div class="kds">' + "".join(out) + "</div>"


def needs(board: dict) -> str:
    """What the tasks need of an assistant, across the types, and for each type the tasks that need it."""
    out = []
    for need in board["needs"]:
        rows = "".join(f'<div><dt>{escape(kind["name"])}</dt><dd>{len(mine)}</dd></div>' for kind in board["kinds"]
                       if (mine := [task for task in kind["tasks"] if task in need["tasks"]]))
        out.append(f'<div class="nd {need["key"]}"><h4>{escape(need["name"])}<span>{len(need["tasks"])} tasks</span></h4><p>{escape(need["def"])}</p><dl>{rows}</dl></div>')
    return '<div class="nds">' + "".join(out) + "</div>"
