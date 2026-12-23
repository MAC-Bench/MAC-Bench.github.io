"""The types of task as cards: a two-word name, a small drawing, one sentence, the tasks (the section Tasks of the page).

The names, the sentences and the tasks of each type are read from data/leaderboard.json. The drawings are made here, one a
type, in one language: a face is a person and its mouth says how a plan serves them, a plane is a flight, blue is the way that
works and red is what goes wrong. A drawing shows the shape of the difficulty and no task's flights.
"""
from __future__ import annotations

from html import escape

from .room import shapes

PLANE = shapes("icon_plane.svg")
CLOCK = shapes("icon_clock.svg")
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


def preference() -> str:
    def row(y, tone, moods, words, at):
        return (f'<rect class="k-box {tone}" x="8" y="{y}" width="264" height="50" rx="7"/>' + plane(32, y + 25, 22, tone)
                + "".join(face(66 + 29 * i, y + 25, mood) for i, mood in enumerate(moods)) + text(at, y + 21, words[0], tone) + text(at, y + 36, words[1], tone))
    return row(10, "bad", ("ok", "ok", "ok", "sad"), ("cheapest,", "all sign"), 178) + row(72, "good", ("ok",) * 4, ("serves", "everyone"), 178)


def camps() -> str:
    pin = lambda x, tone, name: f'<path class="k-pin {tone}" d="M{x} 84c-11 -14 -16 -20 -16 -29a16 16 0 0 1 32 0c0 9 -5 15 -16 29z"/>' + text(x, 60, name, "on", "middle")
    return (pin(26, "good", "A") + pin(254, "dark", "B") + arrow("M72 58H56", (49, 58, 180), "good") + arrow("M208 58h16", (231, 58, 0), "dark")
            + face(86, 58, "flat", tone="one") + face(114, 58, "flat", tone="one") + face(166, 58, "flat", tone="two") + face(194, 58, "flat", tone="two")
            + '<path class="k-tear" d="M141 26l-6 15 10 9 -10 10 8 10 -5 15"/>' + text(140, 114, "give way, or fly apart?", "soft", "middle"))


def change() -> str:
    return ('<rect class="k-box" x="8" y="10" width="178" height="42" rx="7"/>' + plane(31, 31, 20, "soft") + text(52, 36, "9:00", "big soft")
            + '<path class="k-strike" d="M47 31h50"/>' + text(176, 35, "dropped", "bad", "end")
            + '<rect class="k-box good" x="110" y="80" width="162" height="42" rx="7"/>' + plane(131, 101, 20, "good") + text(149, 106, "11:00", "big good") + text(264, 105, "rebook", "good", "end")
            + face(24, 80, "sad") + face(52, 80, "sad") + face(80, 80, "sad") + arrow("M52 97v6q0 8 8 8h35", (103, 111, 0), "dark"))


def windows() -> str:
    lanes = []
    for i, (start, wide) in enumerate(((46, 44), (100, 36), (150, 36), (204, 40))):
        y = 18 + 25 * i
        lanes.append(face(20, y, "ok", 10) + f'<path class="k-lane" d="M38 {y}H270"/><rect class="k-slot" x="{start}" y="{y - 7}" width="{wide}" height="14" rx="4"/>')
    return "".join(lanes) + '<path class="k-line soft" d="M38 116H262"/><path class="k-tip soft" transform="translate(269 116)" d="M0 0l-7 -4v8z"/>' + text(38, 129, "time", "soft")


def connecting() -> str:
    dot = lambda x, tone="": f'<circle class="k-dot {tone}" cx="{x}" cy="50" r="6"/>'
    return ('<path class="k-leg" d="M28 50Q84 -4 140 50"/><path class="k-leg" d="M140 50Q196 -4 252 50"/>' + plane(84, 22, 20, "dark", 45) + plane(196, 22, 20, "dark", 45)
            + dot(28) + dot(140, "stop") + dot(252)
            + '<rect class="k-box good" x="22" y="68" width="236" height="24" rx="5"/>' + text(140, 84, "one ticket", "good", "middle")
            + '<rect class="k-box" x="22" y="98" width="112" height="24" rx="5"/><rect class="k-box" x="146" y="98" width="112" height="24" rx="5"/>'
            + text(78, 114, "ticket 1", "", "middle") + text(202, 114, "ticket 2", "", "middle"))


def soldout() -> str:
    seats = "".join(f'<rect class="k-seat" x="{16 + 17 * c + (8 if c > 2 else 0)}" y="{14 + 18 * r}" width="13" height="13" rx="3"/>' for r in range(3) for c in range(6))
    return ('<rect class="k-box" x="8" y="6" width="126" height="64" rx="8"/>' + seats
            + '<g transform="translate(71 38) rotate(-9)"><rect class="k-stamp" x="-50" y="-13" width="100" height="26" rx="4"/><text class="k-t stamp" text-anchor="middle" y="5">SOLD OUT</text></g>'
            + "".join(face(22 + 28 * i, 102, "sad") for i in range(4)) + arrow("M130 102h82", (219, 102, 0), "dark") + text(171, 92, "agree again", "soft", "middle")
            + '<circle class="k-ring" cx="248" cy="102" r="22"/>' + plane(248, 102, 24, "good"))


DRAWN = {"preference": (preference, "Two flights and four people. On the cheapest one everybody signs, three people smile and one does not. On the other all four smile."),
         "camps": (camps, "Two people pull towards airport A and two towards airport B."),
         "change": (change, "A nine o'clock flight is struck off the board. The three people on it have to rebook together, here on one at eleven."),
         "windows": (windows, "Four people on a line of time, each with a short window of their own, one after another."),
         "connecting": (connecting, "A journey of two legs with a stop, sold as one ticket or as two."),
         "soldout": (soldout, "A cabin with every seat taken, stamped sold out. The four people who wanted it have to agree on another flight.")}


def cards(board: dict) -> str:
    """One card a type, in the order of the board."""
    assert [kind["key"] for kind in board["kinds"]] == list(DRAWN), "every type of task has its drawing, in one order"
    out = []
    for kind in board["kinds"]:
        draw, says = DRAWN[kind["key"]]
        assert 2 <= len(kind["name"].split()) <= 3, kind["name"]
        chips = "".join(f'<a href="#t-{task.removeprefix("tk-")}">{task.removeprefix("tk-")}</a>' for task in kind["tasks"])
        out.append(f'<article class="kd"><svg viewBox="0 0 {W} {H}" role="img" aria-label="{escape(says)}">{draw()}</svg>'
                   f'<h3>{escape(kind["name"])}</h3><p>{escape(kind["def"])}</p><div class="chips">{chips}</div></article>')
    return '<div class="kds">' + "".join(out) + "</div>"
