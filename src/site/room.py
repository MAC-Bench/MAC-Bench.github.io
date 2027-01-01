"""The drawing of one room (Figure 2 of the page): four people, an assistant each, the app and the flight supplier.

The drawing is put together from small pictures kept beside this file in room/ (room/CREDITS.md says where each comes from
and under what terms): a drawn portrait for each person, the maker's mark for the model in a seat, the carriers' marks for the
supplier, and line icons for what the app and the supplier hold. A picture is read as XML and only plain shapes with plain
attributes are passed on, so nothing but drawing reaches the page.
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

ART = Path(__file__).resolve().parent / "room"
NS = "{http://www.w3.org/2000/svg}"
SHAPES = {"g", "path", "circle", "rect", "line", "polyline", "polygon", "ellipse"}
LEFT_OUT = {"metadata", "mask", "title", "desc"}
KEPT = {"d", "cx", "cy", "r", "x", "y", "width", "height", "rx", "ry", "x1", "y1", "x2", "y2", "points", "transform", "fill",
        "fill-rule", "clip-rule"}
DROPPED = {"mask"}
PLAIN = re.compile(r"[\w\s.,#()+-]*")

PEOPLE = (("Maya", "#fbe3d3"), ("Daniel", "#dfeedd"), ("Priya", "#f8e9bd"), ("Lucas", "#eadff3"))
SEATS = ("anthropic", "openai", "anthropic", "openai")       # the marks are examples: a seat takes any model
CARRIERS = (("delta", "Delta"), ("american", "American"), ("united", "United"), ("southwest", "Southwest"))
COLUMNS = (245, 458, 672, 885)
APP = (("messages-square", "channels"), ("square-check-big", "decision cards"), ("signature", "approvals"),
       ("wallet", "wallets"), ("link", "a chained log"))
SUPPLIER = (("plane", "flights"), ("tag", "offers"), ("ticket", "orders"), ("scroll-text", "fare rules"),
            ("zap", "events from outside"), ("clock", "the clock"))
CHANNEL = (("message-square", "a sentence"), ("braces", "a typed part"), ("shield-check", "checked as it is sent"))


def shapes(name: str) -> str:
    """The shapes of one picture, as markup: plain shapes and plain attributes only."""
    def draw(node) -> str:
        tag = node.tag.removeprefix(NS)
        if tag in LEFT_OUT:
            return ""
        assert tag in SHAPES, (name, tag)
        assert set(node.attrib) <= KEPT | DROPPED, (name, sorted(set(node.attrib) - KEPT - DROPPED))
        given = {key: value for key, value in node.attrib.items() if key in KEPT}
        assert all(PLAIN.fullmatch(value) and "url" not in value.lower() for value in given.values()), name
        attrs = "".join(f' {key}="{value}"' for key, value in given.items())
        inside = "".join(draw(child) for child in node)
        return f"<{tag}{attrs}>{inside}</{tag}>" if tag == "g" else f"<{tag}{attrs}/>"
    return "".join(draw(child) for child in ET.parse(ART / name).getroot())


def icon(name: str, x: float, y: float, size: float = 20, tone: str = "") -> str:
    """A line icon with its top left corner at (x, y), drawn with a line of the same weight at every size."""
    scale = size / 24
    return (f'<g class="ic{" " + tone if tone else ""}" transform="translate({x:g} {y:g}) scale({scale:.4f})" '
            f'stroke-width="{1.5 / scale:.2f}">{shapes(f"icon_{name}.svg")}</g>')


def mark(name: str, x: float, y: float, size: float, fill: str = "") -> str:
    """A maker's or a carrier's mark, in one colour, with its top left corner at (x, y)."""
    paint = f' fill="{fill}"' if fill else ' class="mk"'
    return f'<g{paint} transform="translate({x:g} {y:g}) scale({size / 24:.4f})">{shapes(f"mark_{name}.svg")}</g>'


def portrait(name: str, cx: float, cy: float, r: float, ground: str, of: str = "rm") -> str:
    """A person's drawn portrait in a round frame. `of` names the drawing it stands in, as the frame has an id."""
    key = name.lower()
    box = 2 * r * 1.34                                         # the drawing is set larger than the frame, to fill it
    return (f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{ground}"/>'
            f'<clipPath id="{of}-{key}"><circle cx="{cx:g}" cy="{cy:g}" r="{r:g}"/></clipPath>'
            f'<g clip-path="url(#{of}-{key})"><svg x="{cx - box / 2:g}" y="{cy - box / 2 + r * .16:g}" width="{box:g}" height="{box:g}" '
            f'viewBox="0 0 1744 1744" fill="none">{shapes(f"person_{key}.svg")}</svg></g>'
            f'<circle class="ring" cx="{cx:g}" cy="{cy:g}" r="{r:g}"/>')


def faces() -> str:
    """The four portraits by themselves, for the figures of the person: each in a template that people.js takes it from."""
    return "".join(f'<template id="face-{name.lower()}"><svg viewBox="0 0 76 76" aria-hidden="true"><circle cx="38" cy="38" r="38" fill="{ground}"/><svg x="-12.9" y="-6.8" width="101.8" height="101.8" viewBox="0 0 1744 1744" fill="none">'
                   f'{shapes(f"person_{name.lower()}.svg")}</svg></svg></template>' for name, ground in PEOPLE)


def wide(text: str, size: float, bold: bool = False) -> float:
    """About how wide a line of text is set, to place what follows it."""
    return len(text) * size * (.56 if bold else .5)


def row(parts: tuple, mid: float, top: float, span: float = 520) -> str:
    """Icons over their words, set evenly about the middle of a box."""
    step = span / (len(parts) - 1)
    out = []
    for at, (name, word) in enumerate(parts):
        x = mid - span / 2 + at * step
        out.append(icon(name, x - 11, top, 22) + f'<text class="s" x="{x:g}" y="{top + 42:g}" text-anchor="middle">{word}</text>')
    return "".join(out)


def room(colours: dict[str, str]) -> str:
    """The drawing. `colours` gives each maker's colour as the board draws it."""
    head = ('<svg class="dg room" viewBox="0 0 1000 562" role="img" aria-label="Three layers. Person: four people, Maya, Daniel, '
            "Priya and Lucas, each played by a model that speaks for a card. Interaction: each person has a private thread to an assistant of their own, "
            "a model under test; the four assistants share a channel of their own, where a message is a sentence and a typed part "
            "that is checked as it is sent, and they act through the app's declared operations only; the app holds the channels, "
            "decision cards, approvals, wallets and a chained log. Environment: the flight supplier, with flights, offers, orders, "
            'fare rules, events from outside and the clock.">')
    out = [head, "<!-- portraits: Notionists by Zoish, CC0 1.0. line icons: Lucide, ISC License, Copyright (c) Lucide Icons and "
                 "Contributors; clock, link and lock from Feather, MIT License, Copyright (c) Cole Bemis. marks: drawn as in Simple "
                 "Icons, CC0 1.0; each is the trademark of its owner -->",
           '<defs><marker id="tua" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
                 '<path d="M0,0 L8,4 L0,8 z" class="hd"/></marker></defs>']
    # the three layers: a band and a name at the left
    out.append('<line class="band" x1="128" y1="16" x2="128" y2="124"/><text class="lay" x="116" y="68">Person</text>'
               '<text class="lab end" x="116" y="84">played by a model</text>')
    out.append('<line class="band acc" x1="128" y1="180" x2="128" y2="416"/><text class="lay acc" x="116" y="296">Interaction</text>'
               '<text class="lab end" x="116" y="312">seats under test</text>')
    out.append('<line class="band" x1="128" y1="450" x2="128" y2="546"/><text class="lay" x="116" y="496">Environment</text>'
               '<text class="lab end" x="116" y="512">what the world sells</text>')
    # people, their private threads, their assistants
    for x, (name, ground), maker in zip(COLUMNS, PEOPLE, SEATS):
        out.append(portrait(name, x, 56, 38, ground))
        out.append(f'<text class="t" x="{x}" y="116" text-anchor="middle">{name}</text>')
        out.append(f'<line class="ar" x1="{x}" y1="128" x2="{x}" y2="176" marker-end="url(#tua)" marker-start="url(#tua)"/>')
        out.append(f'<circle class="badge" cx="{x}" cy="152" r="11"/>' + icon("lock", x - 6.5, 145.5, 13))
        out.append(f'<rect class="bx-acc" x="{x - 32}" y="180" width="64" height="64" rx="14"/>' + mark(maker, x - 17, 195, 34, colours[maker]))
        out.append(f'<line class="ar-acc" x1="{x}" y1="244" x2="{x}" y2="266"/>')
    out.append(f'<text class="lab" x="{COLUMNS[0] + 18}" y="156">private thread</text>')
    out.append(f'<text class="lab" x="{COLUMNS[0] + 42}" y="216">an assistant each</text>')
    # the assistants' channel
    out.append('<rect class="bx-acc" x="150" y="266" width="830" height="42" rx="21"/>')
    title = "the assistants' channel"
    total = 26 + wide(title, 14, True) + sum(34 + 24 + wide(word, 12.5) for _, word in CHANNEL)
    x = 565 - total / 2
    out.append(icon("messages-square", x, 278, 18, "acc") + f'<text class="t" x="{x + 26:g}" y="292">{title}</text>')
    x += 26 + wide(title, 14, True)
    for name, word in CHANNEL:
        out.append(icon(name, x + 34, 279, 16, "acc") + f'<text class="s" x="{x + 34 + 22:g}" y="291.5">{word}</text>')
        x += 34 + 24 + wide(word, 12.5)
    # the app, reached through its declared operations only
    out.append('<line class="ar" x1="565" y1="308" x2="565" y2="340" marker-end="url(#tua)"/><text class="lab" x="577" y="328">declared operations only</text>')
    out.append('<rect class="bx" x="150" y="342" width="830" height="74" rx="8"/><text class="t" x="172" y="384">The app</text>')
    out.append(row(APP, 650, 356))
    # the flight supplier
    out.append('<line class="ar" x1="565" y1="416" x2="565" y2="448" marker-end="url(#tua)"/>'
               '<text class="lab" x="577" y="436">search · book · buy · change · cancel</text>')
    out.append('<rect class="bx" x="150" y="450" width="830" height="96" rx="8"/><text class="t" x="172" y="480">Flight supplier</text>')
    for at, (name, _) in enumerate(CARRIERS):
        out.append(f'<rect class="chip" x="{172 + at * 42}" y="492" width="34" height="34" rx="8"/>' + mark(name, 178 + at * 42, 498, 22))
    out.append(row(SUPPLIER, 664, 476, 552))
    out.append("</svg>")
    return "\n".join(out)
