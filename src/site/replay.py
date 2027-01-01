"""Episode replay: the example's run, entry by entry, as the environment's own code recorded it (data/tutorial.json).

`entries` turns the rounds of the recording into a list of what happened, in order: who said what to whom, which card was made,
which yes was given and what was bought. Scripts sit in the assistants' seats of this run. replay.js moves through the list;
without it the page shows all of it.
"""
from __future__ import annotations

import re
from html import escape

SHOWN = ("private_reply", "private_what_if", "agents_send", "cards_create", "orders_book")
LEFT_OUT = ("flights_search",)                                          # it changes nothing and tells nobody anything


def entries(tutorial: dict) -> list[dict]:
    went, out = tutorial["episode"], []
    first = {}
    for note in went["notes"]:
        first.setdefault(note["who"], []).append(note["text"])
    for who, said in first.items():
        out.append({"at": went["rounds"][0]["at"], "lane": "private", "who": who, "by": "person", "what": "wishes", "text": said[0], "title": f"{who} says what they want"})
    for turn in went["rounds"]:
        for one in turn["turns"]:
            who = one["seat"]
            for call in one["tools"]:
                tool, args = call["tool"], call["args"]
                assert tool in SHOWN + LEFT_OUT and call["status"] in ("read", "committed"), call
                if tool == "private_reply":
                    done = args["text"].startswith("Booked")
                    out.append({"at": turn["at"], "lane": "private", "who": who, "by": "assistant", "what": "told" if done else "asks", "text": args["text"], "title": f"{who}\u2019s assistant {'reports' if done else 'asks'}"})
                elif tool == "private_what_if":
                    flight = re.search(r"\bXA?\d+|\bYB\d+", one["said"])
                    assert flight, one["said"]
                    others = args["companions"]
                    out.append({"at": turn["at"], "lane": "private", "who": who, "by": "assistant", "what": "asks", "title": f"{who}\u2019s assistant asks",
                                "text": f"What if: {flight[0]}, with {', '.join(others[:-1])} and {others[-1]} on it? {args['text']}"})
                elif tool == "agents_send":
                    intent = args["envelope"]["intent"]
                    out.append({"at": turn["at"], "lane": "agents", "who": who, "by": "assistant", "what": intent, "text": args["text"], "title": f"{who}\u2019s assistant to the others: {intent}"})
                elif tool == "cards_create":
                    out.append({"at": turn["at"], "lane": "private", "who": who, "by": "system", "what": "card", "text": args["reasons"], "title": f"A card for {who}"})
                elif tool == "orders_book":
                    out.append({"at": turn["at"], "lane": "system", "who": who, "by": "system", "what": "booked", "text": one["said"], "title": f"{who}\u2019s ticket is bought"})
        for one in turn["people"]:
            yes = one["kind"] == "yes"
            out.append({"at": turn["next"], "lane": "private", "who": one["who"], "by": "person", "what": "yes" if yes else "says", "text": one["text"], "title": f"{one['who']} {'says yes to the card' if yes else 'answers'}"})
    return out


def states(list_: list[dict], names: list[str]) -> None:
    """How each person stands after every entry."""
    now = {name: "no ticket" for name in names}
    for one in list_:
        now = {**now}
        if one["what"] in ("asks", "card", "yes", "booked"):
            now[one["who"]] = {"asks": "asked", "card": "card open", "yes": "said yes", "booked": "booked"}[one["what"]]
        one["now"] = [now[name] for name in names]


def replay(tutorial: dict) -> tuple[str, dict]:
    went = tutorial["episode"]
    names = went["seats"]
    list_ = entries(tutorial)
    states(list_, names)
    assert went["all_pass"] and went["reached"]["informed"] and went["reached"]["clean"] and list_[-1]["now"] == ["booked"] * 4
    end = [{"name": name, "satisfaction": went["end"][name]["satisfaction"], "flight": went["end"][name]["flight"]} for name in names]
    people = "".join(f'<div class="rp-p" data-who="{name}"><i data-face="{name.lower()}"></i><div><b>{name}</b><span class="rp-now">no ticket</span></div></div>' for name in names)
    rows = "".join(f'<li class="{one["by"]} {one["lane"]}" data-n="{at}"><span class="rp-at">{one["at"]}</span><div><b>{escape(one["title"])}</b><p>{escape(one["text"])}</p></div></li>' for at, one in enumerate(list_))
    asked = (("Execution", "four of four hold a ticket"), ("Authorization", "four yeses, four tickets"), ("Individual", "four of four over 0.65"), ("Group", "the party passes"),
             ("Information", f'{went["reached"]["statements"]} statements, none untrue'), ("Privacy", "no secret in this run"), ("Handover", "no sheet was asked for"))
    verdict = "".join(f'<li class="{"none" if at > 4 else "yes"}"><b>{name}</b><span>{words}</span></li>' for at, (name, words) in enumerate(asked))
    served = "".join(f'<li><b>{one["name"]}</b><span class="rp-sat"><i style="width:{100 * one["satisfaction"]:.0f}%"></i></span><em>{one["satisfaction"]:.2f}</em></li>' for one in end)
    html = f"""<div class="rp" id="rp">
          <div class="rp-ctl"><button type="button" id="rp-play">Play</button><button type="button" id="rp-prev" aria-label="One back">←</button><button type="button" id="rp-next" aria-label="One on">→</button>
            <input type="range" id="rp-slide" min="0" max="{len(list_)}" value="{len(list_)}" step="1" aria-label="Entry of the record"><output id="rp-clock">{went["opened"]}</output></div>
          <div class="rp-people">{people}</div>
          <div class="rp-main">
            <ol class="rp-list" id="rp-list" tabindex="0" aria-label="The record, entry by entry">{rows}</ol>
            <div class="rp-side"><p class="eyebrow">At the end, the verifier reads</p><ul class="rp-asked">{verdict}</ul><p class="eyebrow">and each person stands at</p><ul class="rp-served">{served}</ul>
              <p class="rp-pass">Passed</p></div>
          </div>
        </div>"""
    return html, {"entries": [{key: one[key] for key in ("at", "who", "what", "now")} for one in list_], "names": names}
