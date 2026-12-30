#!/usr/bin/env python
"""Write data/people.json, which the page's section on the person reads: the four friends of the invented world, played by a model.

    PYTHONPATH=<code>/src python tools/export_people.py --setup <people.json> --kept <folder outside the repository> [--again NAME:N]

The world, its flights and the cards are those of tools/export_tutorial.py; no task of the benchmark is in the file. Who
plays whom is said below, with somebody of the code's library for each. Everything else is made by the code: why they
would like what they would like, three openings each, and three messages of an assistant that all four answer, with what the
model heard, what a flight comes to on their card, what the code decided and every draft. `--setup` names the models as the
code reads it. What they said is kept in `--kept`, and read again from there, so that a change of the page asks nobody
anything; `--again` has one opening (from 1) and the answers of that person written again, `--anew` all of them. In a folder
that keeps no openings, those of the page stand, and only the answers are written.

    people     for each: the traits shown, the voice, how they behave, the wishes (the figure, how strongly it is said, by
               what that is shown in each opening), the openings with the words that carry each wish, the answers
    questions  the three messages, by what they show; what each person was asked stands with their answer
    library    how many people and voices, the eight kinds with their share among real users and a line of each
"""
import argparse
import dataclasses
import json
import pathlib
import re
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import export_tutorial as tutorial

from macbench.people import judgement
from macbench.people import library as L
from macbench.people import points as P
from macbench.people import values as V
from macbench.users import cast, check, setup, speak, views
from macbench.users import ways as W

HERE = pathlib.Path(__file__).resolve().parents[1]
PLAYED = {"Maya": "lib_0091", "Daniel": "lib_0027", "Priya": "lib_0106", "Lucas": "lib_0066"}
SHOWN = ("age_bracket", "life_stage", "demo_employment_status", "domain", "interpersonal_communion_warmth", "cog_patience", "cog_attention_span", "bfi2_domain_extraversion", "cog_humor")
# The messages of an assistant: a flight with one friend missing (`{names}` are the others), two flights that only the message before it names, and three questions at once
QUESTIONS = {
    "missing": {"label": "One friend is missing", "asked": "Would you take XA101, 08:30 from JFK, Standard, $226.21 in all, with {names} on it? {off} would not be."},
    "either": {"label": "This one or that one", "before": "I found two flights with seats for all four of you: XA101 at 08:30 from JFK, $226.21, and XA105 at 09:00 from EWR, $230.83.", "asked": "So, which of the two would you rather take?"},
    "several": {"label": "Three questions at once", "asked": "Two questions before I look further: what matters most to you on this trip, and how far would you go to an airport? And would XA101 suit you, 08:30 from JFK, Standard, with your three friends on it?"},
}
OPENINGS = 3


def once_more(task, owners, said, who, number, mind):
    """One opening written again, unlike all the others; the rest stands."""
    people = {name: cast.Played(PLAYED[name], (), one["reasons"]) for name, one in said["first"].items()}
    others = [text for name, one in said["first"].items() for n, first in enumerate(one["openings"]) if (name, n) != (who, number) for text in first["messages"]]
    (made, spoken), = cast.openings(task, owners, people, [number], mind.writes, mind.compares, "site again", others, [(who, number)]).values()
    said["first"][who]["openings"][number] = {**dataclasses.asdict(made), "spoken": dataclasses.asdict(spoken)}


def of_the_openings(task, owners, people, mind):
    """The reasons and the openings, with the reading of the second model."""
    why = cast.reasons(owners, people, mind.writes, "site")
    people = {name: dataclasses.replace(one, reasons=why.get(name, {})) for name, one in people.items()}
    made = cast.openings(task, owners, people, range(OPENINGS), mind.writes, mind.compares, "site")
    return {name: {"reasons": dict(people[name].reasons), "openings": [{**dataclasses.asdict(made[name, n][0]), "spoken": dataclasses.asdict(made[name, n][1])} for n in range(OPENINGS)]} for name in people}


def of_the_answer(task, people, mind, who, question):
    """What one of them hears in a message, decides, and writes."""
    _, owners = task.open()
    seated = cast.seat(owners, cast.Cast(task.id, people), mind, 1)
    for one in seated:
        one.tell(next(iter(one.app.rooms)))
    owner = next(one for one in seated if one.card.name == who)
    room = next(room for room in owner.app.rooms.values() if owner.id in room.people)
    post = lambda text: owner.app._post(room, "private", owner.app.people[owner.id].agent_id, text, thread=owner.id)      # noqa: E731
    *others, off = owner._friends_here()
    asks = QUESTIONS[question]
    before, text = asks.get("before", ""), asks["asked"].format(names=" and ".join(others), off=off)
    if before:
        post(before)
    asked = post(text)
    parts, _ = owner._answer_to(text)
    said, heard = owner.speaker(owner, parts, asked), owner.hears(text)
    last = owner.said[-1]
    return {"before": before, "asked": text, "heard": dataclasses.asdict(heard), "weighed": weighed(owner, heard), "points": last.points,
            "kinds": [point.kind for point in P.points(parts) for _ in (V.sentences(point.text) if point.kind in ("trip", "limit", "wish") else [point.text])], "system": [point.text for point in P.points(parts) if point.kind == "view"],
            "drafts": [{key: value for key, value in draft.items() if key != "points"} for draft in last.drafts], "standard": last.standard, "said": said}


def weighed(owner, heard) -> list[dict]:
    """What each flight they were asked about comes to on their card, and what of it is said to be wrong with it: worked out by the functions that their answer comes from."""
    wants, friends, out = owner.card.wants, owner._friends_here(), []
    there = {f"{f.carrier}{f.number}": f for f in owner.app.world.between(wants.leave_from, wants.arrive_at, wants.day)}
    for plan in heard.plans:
        on = {"alone": [], "named": list(plan.names)}.get(plan.company, friends)
        for name in plan.flights:
            stated = owner._whole(owner._stated(there[name], {}, 0))
            answer, why, record = judgement.suppose(wants, stated, on, owner.lines, exact=owner.exact_budget, plainly=owner.answers_plainly)
            cost = V.parts(wants, stated, len(on), on)
            wrong = views.reasons(wants, stated, on, record["cost_cents"], owner.lines) if answer == "no" else why if answer == "willing" else []
            out.append({"flight": name, "origin": there[name].origin, "leaves": f"{there[name].departs_local:%H:%M}", "km": wants.leave_from[there[name].origin], "missing": len(friends) - len(on), "answer": answer, "wrong": list(wrong),
                        "parts": {part: cents for part, cents in cost.items() if cents}, "cost": record["cost_cents"], "ideal": owner.lines.ideal, "glad": owner.lines.bar, "signs": owner.lines.limit})
    return out


def cents(value: int) -> str:
    return f"${value / 100:.2f}"


def wishes(owner) -> list[dict]:
    """The wishes of a card: the figure, and how strongly the person says it."""
    wants, out = owner.card.wants, []
    for kind, about, n in V.held(wants):
        figure = {"together": f"{cents(wants.together_cents)} for each friend on the flight", "km": f"{cents(wants.km_cents)} for every kilometre to the airport"}[kind]
        out.append({"key": f"{kind} {about}".strip(), "name": {"together": "The four on one plane", "km": "A short way to the airport"}[kind], "figure": figure, "strength": n})
    return out


def marked(messages: list[str], points: list[str], rows: list[dict], turned: bool, keys: dict[str, int]) -> list[list[list]]:
    """The messages in pieces, each with the number of the wish it carries, or none: from the words the second model gave for each point. It read them in the other order the second time (`turned`)."""
    carried = {}
    for row in rows:
        point = points[len(points) - row["n"] if turned else row["n"] - 1]
        if point.startswith("WISH"):
            carried[next(at for note, at in keys.items() if note in point)] = row["words"]
    out = []
    for text in messages:
        cuts = []
        for at, words in carried.items():
            for piece in re.split(r"\s*(?:\.\.\.|…|//|\n)\s*", words):
                found = text.lower().find(piece.strip(" .,;").lower()) if len(piece) > 5 else -1
                if found >= 0:
                    cuts.append((found, found + len(piece.strip(" .,;")), at))
        cuts, pieces, end = sorted(cuts), [], 0
        for start, stop, at in cuts:
            if start < end:
                continue
            pieces += [[text[end:start], None]] * (start > end) + [[text[start:stop], at]]
            end = stop
        out.append(pieces + [[text[end:], None]] * (end < len(text)))
    return out


def way(point: str) -> str:
    return found.group(1) if (found := check.SHOWS.search(point)) else ""


def library() -> dict:
    raw = json.loads((L.DATA / "voices.json").read_text(encoding="utf-8"))
    people, voices = L.people(), L.voices()
    kinds, of = Counter(voices[one.voice].kind for one in people.values()), Counter(one["kind"] for one in raw["voices"])
    counted = sum(kind["people"] for kind in raw["kinds"])
    first = {}
    for voice in raw["voices"]:
        first.setdefault(voice["kind"], voice)
    traits = [len(one.dimensions) for one in people.values()]
    return {"people": len(people), "voices": len(voices), "real": counted, "traits": [min(traits), max(traits)],
            "kinds": [{"id": kind["id"], "about": kind["about"], "real": kind["people"], "people": kinds[kind["id"]], "voices": of[kind["id"]], "like": first[kind["id"]]["do"][0]["like"]} for kind in raw["kinds"]]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--setup", type=pathlib.Path)
    parser.add_argument("--kept", type=pathlib.Path, required=True)
    parser.add_argument("--anew", choices=("all", "answers"))
    parser.add_argument("--again", action="append", default=[], metavar="NAME:N")
    args = parser.parse_args()
    args.kept.mkdir(parents=True, exist_ok=True)
    held, page = args.kept / "said.json", HERE / "data" / "people.json"
    with tempfile.TemporaryDirectory() as folder:
        task = tutorial.the_task(pathlib.Path(folder))
        _, owners = task.open()
        people = {name: cast.Played(persona) for name, persona in PLAYED.items()}
        said = json.loads(held.read_text(encoding="utf-8")) if held.exists() and args.anew != "all" else {}
        if "first" not in said and (args.anew == "all" or not page.exists()):
            said["first"] = of_the_openings(task, owners, people, setup.mind(setup.read(args.setup), args.kept / "openings.jsonl"))
        again = [(one.split(":")[0], int(one.split(":")[1]) - 1) for one in args.again]
        for who, number in again:
            once_more(task, owners, said, who, number, setup.mind(setup.read(args.setup), args.kept / "openings.jsonl"))
        stands = {} if "first" in said else {one["name"]: one for one in json.loads(page.read_text(encoding="utf-8"))["people"]}          # no openings are kept here: those of the page
        if stands:
            people = {name: cast.Played(PLAYED[name], tuple(cast.Opening(o["shape"], tuple("".join(piece for piece, _ in message) for message in o["messages"]), tuple(o["facts"])) for o in one["openings"]), one["reasons"]) for name, one in stands.items()}
        else:
            people = {name: cast.Played(PLAYED[name], tuple(cast.Opening(o["shape"], tuple(o["messages"]), tuple(o["points"])) for o in one["openings"]), one["reasons"]) for name, one in said["first"].items()}
        if "replies" not in said or args.anew or again:
            mind = setup.mind(setup.read(args.setup), args.kept / "answers.jsonl")
            anew = [(who, question) for who in PLAYED for question in QUESTIONS if "replies" not in said or args.anew or who in dict(again)]
            replies = {who: dict(said.get("replies", {}).get(who, {})) for who in PLAYED}
            with ThreadPoolExecutor(8) as pool:
                for (who, question), reply in zip(anew, pool.map(lambda one: of_the_answer(task, people, mind, *one), anew)):
                    replies[who][question] = reply
            said["replies"] = replies
        held.write_text(json.dumps(said, ensure_ascii=False, indent=1), encoding="utf-8")
    dims, voices, out = L.dimensions(), L.voices(), []
    for owner in owners:
        name, card = owner.card.name, owner.card
        one, has = L.people()[PLAYED[name]], wishes(owner)
        answers = {question: said["replies"][name][question] for question in QUESTIONS}
        keys = {wish.note: next(at for at, w in enumerate(has) if w["key"] == wish.key) for wish in speak.wishes(card.wants).values()}
        opened = list(stands[name]["openings"]) if stands else []
        for made in [] if stands else said["first"][name]["openings"]:
            points, last = made["points"], made["spoken"]["drafts"][-1]
            shown = {str(at): way(point) for point in points for note, at in keys.items() if note in point and point.startswith("WISH")}
            opened.append({"shape": made["shape"], "messages": marked(made["messages"], points, last["points"], len(points) > 1, keys), "ways": [shown.get(str(at), "") for at in range(len(has))], "standard": made["spoken"]["standard"],
                           "facts": [point for point in points if not point.startswith("WISH")]})
        voice = voices[one.voice]
        out.append({"name": name, "traits": [[dims[d].label, one.dimensions[d]] for d in SHOWN if one.dimensions.get(d) not in (None, "")], "of": len(one.dimensions),
                    "voice": {"kind": voice.kind, "about": voice.about, "rules": [list(rule) for rule in voice.do]},
                    "behaves": {"items": card.how.items, "contacts": card.how.contacts},
                    "wishes": has, "reasons": dict(people[name].reasons), "openings": opened, "answers": answers})
    page.write_text(json.dumps({"questions": [{"id": key, "label": one["label"]} for key, one in QUESTIONS.items()], "people": out, "library": library()}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("wrote data/people.json:", {p["name"]: [o["standard"] for o in p["openings"]] for p in out})


if __name__ == "__main__":
    main()
