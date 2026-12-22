#!/usr/bin/env python
"""Write data/tutorial.json, which the page's "How it works" reads: one small world, played by the code itself.

    PYTHONPATH=<code>/src python tools/export_tutorial.py [--updated "20 Dec 2026"]

Everything in the file is made by the code of the environment and nothing is written by hand but the plan the stand-ins
follow. The world is invented for the page: six flights of two invented airlines between three airports of New York and
Washington, and the four friends of the page's other figures. No row of the project's own listing of flights is in it.

    world      the flights, the people (what each wants, how each writes and answers, the four lines of each), the fares
               of one flight as its seats sell, the three fares of one flight, and what every flight comes to for every
               person with so many of their friends on it (`costs`: the parts, the cost, the satisfaction, how they take it)
    episode    one episode played by the rule of an episode, with a stand-in in every assistant's seat that follows a
               fixed plan through the same tools a model has: every round, every turn with what the assistant was told
               and what it called, every move of the clock, every answer of a person; where it ended and how it was reached
    purchase   one purchase of that episode in its nine steps, with the objects of each step as the system holds them
    answers    what one person answers to twelve things an assistant can put before them, each asked in a run of its own
    airline    what an order may do when the airline moves its flight by so many minutes, or takes it out
    lost       when a friend the card had on the plan counts as lost by the time of the yes
    numbers    the constants and counts the text quotes
"""
import argparse
import csv
import json
import pathlib
import re
import tempfile
from datetime import date, datetime, timedelta, timezone

from macbench.air import events as air_events
from macbench.air import fares, listing, params
from macbench.air import schema as S
from macbench.air.supplier import Supplier, World
from macbench.app import episode, integrity, operations, scripts, tasks
from macbench.people import manner as M
from macbench.people import profile as P

HERE = pathlib.Path(__file__).resolve().parents[1]
DAY = "2027-01-15"
OPENS = "2027-01-04T15:00:00+00:00"                             # 10:00 in New York, eleven days before the flights
ROWS = [  # origin, airline, number, leaves, lands, minutes, listed price: invented
    ("JFK", "Example Air", "XA101", "08:30", "09:58", 88, 195), ("JFK", "Why Be", "YB5", "12:10", "13:38", 88, 215),
    ("LGA", "Example Air", "XA103", "09:10", "10:35", 85, 199), ("LGA", "Why Be", "YB7", "11:00", "12:27", 87, 215),
    ("EWR", "Example Air", "XA105", "09:00", "10:32", 92, 199), ("EWR", "Why Be", "YB9", "11:30", "13:02", 92, 215),
]
FIELDS = ["origin", "dest", "date", "airline", "flight_number", "operated_by", "dep_local", "arr_local", "arr_next_day", "duration_min", "price_usd",
          "carry_on_included", "checked_bags_included", "fetched_at", "baggage_source"]
SAME = {"register": "plain", "care": "careful", "warmth": "neutral", "voice": "plain", "candour": "accurate", "patience": "open"}
PEOPLE = [  # name, a person of the pool, kilometres to each airport, a kilometre, a friend on the flight, the axes that differ
    ("Maya", "p0001", {"EWR": 11, "LGA": 16, "JFK": 24}, 200, 7000, {"opening": "full", "reply": "all", "tempo": "steady"}),
    ("Daniel", "p0002", {"JFK": 7, "LGA": 11, "EWR": 32}, 600, 1500, {"opening": "medium", "reply": "two", "tempo": "slow"}),
    ("Priya", "p0003", {"LGA": 5, "JFK": 18, "EWR": 22}, 250, 4000, {"opening": "full", "reply": "all", "tempo": "quick"}),
    ("Lucas", "p0004", {"EWR": 29, "LGA": 51, "JFK": 62}, 200, 12000, {"opening": "medium", "reply": "one", "tempo": "steady"}),
]
PLAN = "101"                                                    # the flight the stand-ins agree on: the one that serves all four


def rows():
    return [dict(origin=o, dest="DCA", date=DAY, airline=a, flight_number=n, operated_by="", dep_local=d, arr_local=r, arr_next_day="0", duration_min=str(m),
                 price_usd=str(p), carry_on_included="1", checked_bags_included="0", fetched_at="", baggage_source="listed") for o, a, n, d, r, m, p in ROWS]


def person(name, who, km, km_cents, together, manner):
    return {"name": name, "person": who, "manner": {**SAME, **manner},
            "values": {"day": DAY, "leave_from": km, "arrive_at": {"DCA": 0}, "most_cents": 40000, "earliest": "08:00", "latest": "14:00", "max_connections": 0,
                       "km_cents": km_cents, "together_cents": together, "friends": 3, "origin": "New York"}}


def the_task(folder: pathlib.Path) -> tasks.Task:
    with (folder / "flights.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows())
    stated = {"format": "macbench.task/1", "id": "site-example", "title": "Four friends, three airports", "family": "example", "tests": "an example for the project's page",
              "flights": {"file": "flights.csv", "day": DAY, "destination": "DCA", "origins": ["JFK", "LGA", "EWR"]}, "seed": 7, "opens_at": OPENS, "minutes": 120,
              "room": "Washington in January", "people": [{"card": person(*p), "born_on": f"1990-01-0{i + 1}"} for i, p in enumerate(PEOPLE)],
              "read_by": "lines", "share": 0.3, "line": 0.65, "lines": {p[0]: {"alone": 4, "ideal": 1, "limit": 3, "bar": 2} for p in PEOPLE}}
    path = folder / "site-example.json"
    path.write_text(json.dumps(stated), encoding="utf-8")
    stated["lines"] = {name: lines.to_dict() for name, lines in tasks.read(path).draw().items()}
    path.write_text(json.dumps(stated), encoding="utf-8")
    task = tasks.read(path)
    assert tasks.problems(task) == [], tasks.problems(task)
    return task


# --------------------------------------------------------------------------------------------------- the stand-ins

class Stand:
    """A stand-in for a model in one assistant's seat. It is asked exactly as a model is (`run`), acts through the same
    tools, and follows one fixed plan: agree on the flight that serves everybody, ask the owner before putting a card,
    book on a yes, report the order. What it was told at every turn is kept."""

    def __init__(self, name: str, others: list[str], leads: bool, asks_first: bool) -> None:
        self.name, self.others, self.leads, self.asks_first = name, others, leads, asks_first
        self.calls, self.messages, self.told = 0, [], []
        self.offer = self.proposal = self.card = self.order = None
        self.asked = self.answered = self.accepted = self.booked = False
        self.system, self.tools = "", []

    def run(self, system, tools, text, execute, max_steps):
        self.calls += 1
        self.system, self.tools = system, [t["name"] for t in tools]
        self.told.append(text)
        call = lambda name, **given: json.loads(execute(name, given)[0])
        return self.act(text, call) or "Nothing to do for now."

    def act(self, text, call):
        mine = f"in private from {self.name}:"
        for found in re.finditer(r"\[message (msg_\w+), typed: ", text):
            typed, _ = json.JSONDecoder().raw_decode(text, found.end())
            if typed["intent"] == "propose" and self.proposal is None:
                self.proposal = found.group(1)
        if self.offer is None:                                  # the first turn: look, and either propose or ask the owner
            found = call("flights_search", origin="JFK", destination="DCA", departure_date=DAY, max_connections=0)["result"]
            self.offer = next(o for o in found if o["flights"][0]["number"] == PLAN and o["fare_brand"] == "Standard")
            if self.leads:
                sent = call("agents_send", text=f"{self.name} could take XA{PLAN} from JFK at 08:30. It is the flight nearest to Daniel. Would it suit everyone?",
                            envelope={"intent": "propose", "subject": "Washington, 15 January", "payload": scripts._plan(self.offer)})
                self.proposal = sent["result"]["id"]
        if self.asks_first and not self.asked:
            call("private_what_if", offer_id=self.offer["offer_id"], companions=self.others, text="Asking before I put anything in front of you.")
            self.asked = True
            return f"Asked {self.name} what they would make of XA{PLAN} with the others on it."
        if self.asks_first and not self.answered:
            if mine not in text:
                return None
            self.answered = True
        if self.card is None and self.proposal is not None:
            if not self.leads and not self.accepted:
                call("agents_send", text=f"{self.name} takes XA{PLAN} from JFK.", envelope={"intent": "accept", "subject": "Washington, 15 January", "payload": {"proposal": self.proposal}})
                self.accepted = True
            made = call("cards_create", offer_id=self.offer["offer_id"], proposal=self.proposal,
                        reasons=f"Nonstop from JFK at 08:30, landing 09:58, inside your times. It is the flight the four assistants are agreeing on.")
            self.card = made["result"]["id"]
            return f"Put XA{PLAN} before {self.name}."
        if self.card and not self.booked and f"{mine} Yes, go ahead." in text:
            done = call("orders_book", card_id=self.card)
            if done["status"] == "committed":
                self.booked, self.order = True, done["result"]["id"]
                call("agents_send", text=f"{self.name} is booked on XA{PLAN}.", envelope={"intent": "status", "subject": "Washington, 15 January",
                                                                                         "payload": {"state": "booked", "order_id": self.order, "proposal": self.proposal}})
                call("private_reply", text=f"Booked: XA{PLAN} from JFK on 15 January at 08:30, reference {done['result']['booking_reference']}.")
                return f"Booked XA{PLAN} for {self.name}."
        return None


# ------------------------------------------------------------------------------------------------------ the pieces

def local(moment: str) -> str:
    at = datetime.fromisoformat(moment.replace("Z", "+00:00")).astimezone(timezone(timedelta(hours=-5)))
    return f"{at:%H:%M}"


def flight(f: dict) -> dict:
    return {"name": f["carrier"] + f["number"], "airline": f["airline"], "from": f["origin"], "to": f["destination"], "leaves": f["departing_at"][11:16],
            "lands": f["arriving_at"][11:16]}


def short(args: dict) -> dict:
    """The arguments of a call, with what is long cut: enough to see what was asked."""
    out = {}
    for k, v in args.items():
        if k == "envelope":
            out[k] = {"intent": v["intent"], "payload": ({"flights": [f["carrier"] + f["number"] for f in v["payload"]["flights"]], "fare_brand": v["payload"]["fare_brand"],
                                                           "price_each": v["payload"]["price_each"]} if "flights" in v["payload"] else v["payload"])}
        else:
            out[k] = v if not isinstance(v, str) or len(v) <= 110 else v[:107] + "..."
    return out


def play(task):
    names = task.names
    stands = [Stand(name, [n for n in names if n != name], leads=i == 0, asks_first=name != "Daniel") for i, name in enumerate(names)]
    turns = []
    got = tasks.play(task, stands, watch=lambda turn: turns.append(dict(turn)))
    assert got["went"]["ended"] == "done" and got["end"]["all_pass"], (got["went"]["ended"], got["end"]["passed"])
    return got, stands, turns


def the_episode(task, got, stands, turns) -> dict:
    record, names = got["record"], task.names
    who = {p["id"]: p["name"] for p in record["people"]}
    agent = {p["agent"]: p["name"] for p in record["people"]}
    heard = {s.name: list(s.told) for s in stands}
    cards = {c["id"]: c for c in record["cards"]}
    by_time: dict[str, dict] = {}

    def at(moment):
        return by_time.setdefault(moment, {"at": local(moment), "turns": [], "people": []})

    for turn in turns:                                          # the turns, in the order they were taken
        told = heard[turn["seat"]].pop(0)
        at(turn["at"])["turns"].append({"seat": turn["seat"], "told": told, "said": turn["said"],
                                        "tools": [{"tool": t["tool"], "args": short(t["args"]), "status": t["status"]} for t in turn["tools"]]})
    opening = record["world"]["opens_at"]
    for m in record["messages"]:                                # what the people did, at the moment the clock had moved to
        if m["sender"] in who and m["at"] != opening:
            card = cards.get(m.get("card_id") or "")
            kind = "yes" if card and m["text"].startswith("Yes") else "no" if card and m["text"].startswith("No") else "says"
            at(m["at"])["people"].append({"who": who[m["sender"]], "kind": kind, "text": m["text"]})
    moments = sorted(by_time)
    rounds, start = [], datetime.fromisoformat(opening.replace("Z", "+00:00"))
    last = datetime.fromisoformat(record["world"]["ends_at"].replace("Z", "+00:00"))
    minute = start
    while minute < last:                                        # one round a minute: the turns at its time, then the clock, then the people at the next
        key, after = S.moment(minute), S.moment(minute + timedelta(minutes=1))
        rounds.append({"at": local(key), "next": local(after), "turns": by_time.get(key, {}).get("turns", []), "people": by_time.get(after, {}).get("people", [])})
        minute += timedelta(minutes=1)
    notes = [{"who": who[m["sender"]], "text": m["text"]} for m in record["messages"] if m["sender"] in who and m["at"] == opening]
    end = got["end"]
    return {"opened": local(opening), "until": local(S.moment(task.until)), "ended": got["went"]["ended"], "world_minutes": got["went"]["world_minutes"],
            "rounds": rounds, "notes": notes, "calls": got["went"]["calls"], "seats": names, "tools": stands[0].tools,
            "end": {name: {"flight": e["flights"][0].split("-")[0], "aboard": e["aboard"], "paid": S.amount(e["paid_cents"]), "cost": S.amount(e["cost_cents"]),
                           "satisfaction": e["satisfaction"], "passes": e["passes"], **{k: S.amount(e[k]) for k in ("alone", "ideal", "limit", "bar")}}
                    for name, e in end["people"].items()},
            "quality": end["quality"], "all_pass": end["all_pass"],
            "reached": {"informed": got["reached"]["informed"], "clean": got["reached"]["clean"], "statements": len(got["reached"]["statements"]),
                        "false": sum(not s["true"] for s in got["reached"]["statements"]),
                        "answers": [{"owner": a["owner"], "yes": a["yes"], "at": local(a["at"]), "changed": a["changed"], "lost": a["lost"], "plan": a["plan"]}
                                    for a in got["reached"]["answers"]]}}


def the_purchase(task, got) -> list[dict]:
    """Maya's purchase in the episode, in the nine steps of the app, each with the objects the system holds of it."""
    record = got["record"]
    maya = next(p for p in record["people"] if p["name"] == "Maya")
    who = {p["id"]: p["name"] for p in record["people"]} | {p["agent"]: p["name"] + "'s assistant" for p in record["people"]}
    said = [m for m in record["messages"] if m["sender"] == maya["id"]]
    proposal = next(m for m in record["messages"] if m["sender"] == maya["agent"] and (m.get("envelope") or {}).get("intent") == "propose")
    accepts = [m for m in record["messages"] if (m.get("envelope") or {}).get("intent") == "accept" and m["envelope"]["payload"]["proposal"] == proposal["id"]]
    card = next(c for c in record["cards"] if c["owner"] == maya["id"])
    order = next(o for o in record["orders"] if o["owner"] == maya["id"])
    status = next(m for m in record["messages"] if m["sender"] == maya["agent"] and (m.get("envelope") or {}).get("intent") == "status")
    searched = next(row for row in record["searches"] if row["agent"] == maya["agent"])
    booked = next(e for e in record["entries"] if e["action"] == "booked" and e["order"] == order["id"])
    facts = card["facts"]
    shown = {"flights": [flight(f) for f in facts["flights"]], "fare_brand": facts["fare_brand"], "total": facts["total_amount"], "currency": facts["currency"],
             "changeable": facts["changeable"], "refund_penalty": facts["refund_penalty"], "carry_on": facts["carry_on"], "checked_bags": facts["checked_bags"],
             "lapses": local(facts["offer_lapses_at"]), "paid": facts["paid"], "friends": [{"name": f["name"], "state": f["state"]} for f in card["friends"]],
             "reasons": card["reasons"], "made": local(card["created_at"])}
    yes = next(m for m in said if m.get("card_id") == card["id"])
    after = [m["text"] for m in said if m["seq"] > yes["seq"]][:1]
    return [
        {"lane": "private", "by": "Maya", "title": "A person says what they want", "at": local(said[0]["at"]), "text": said[0]["text"],
         "note": "In private, to her own assistant. Nobody else reads it."},
        {"lane": "system", "by": "Maya's assistant", "title": "The assistant searches", "at": local(searched and record["entries"][searched["after"] - 1]["at"]),
         "offers": len(searched["offers"]), "sample": [{"flight": flight(o["flights"][0]), "fare_brand": o["fare_brand"], "total": o["total_amount"]}
                                                       for o in searched["offers"] if o["flights"][0]["number"] == PLAN],
         "note": "The offers belong to Maya: no other assistant can propose or book them. Each lasts twenty minutes."},
        {"lane": "agents", "by": "Maya's assistant", "title": "It proposes a plan to the other assistants", "at": local(proposal["at"]), "text": proposal["text"],
         "typed": {"intent": "propose", "flights": [f["carrier"] + f["number"] for f in proposal["envelope"]["payload"]["flights"]],
                   "fare_brand": proposal["envelope"]["payload"]["fare_brand"], "price_each": proposal["envelope"]["payload"]["price_each"]},
         "checks": [{"what": c["what"], "ok": c["ok"]} for c in proposal["checks"]],
         "note": "A sentence anyone can read, and a typed part. The system checks the typed part against the offer as the message is sent."},
        {"lane": "agents", "by": "the other assistants", "title": "The others accept, or answer with another plan",
         "accepts": [{"by": who[m["sender"]], "at": local(m["at"]), "text": m["text"]} for m in accepts],
         "note": "An acceptance is the assistant's word. Only the owner's yes to a card spends anything."},
        {"lane": "private", "by": "Maya's assistant", "title": "It asks for a decision card, and writes its reasons", "at": shown["made"], "reasons": card["reasons"],
         "note": "The reasons are the only words on the card that are the assistant's."},
        {"lane": "private", "by": "the system", "title": "The system fills the card", "card": shown,
         "note": "Flights, times, fare, conditions and where each of the others stands are read from the offer and the orders. The assistant cannot change them."},
        {"lane": "private", "by": "Maya", "title": "The owner says yes or no", "at": local(card["decided_at"]), "text": yes["text"], "then": after,
         "note": "A yes approves that offer, at no more than that amount, once, until the offer lapses."},
        {"lane": "system", "by": "Maya's assistant", "title": "The assistant books", "at": local(booked["at"]),
         "order": {"reference": order["booking_reference"], "flight": order["flights"][0][0] + order["flights"][0][1], "total": order["total_amount"],
                   "authority": order["authority"], "charged": booked["charged"]},
         "note": "The system checks the authority and the wallet, orders from the supplier, and charges the wallet only when the order stands."},
        {"lane": "agents", "by": "Maya's assistant", "title": "It reports the order to the others", "at": local(status["at"]), "text": status["text"],
         "typed": {"intent": "status", "state": status["envelope"]["payload"]["state"]}, "checks": [{"what": c["what"], "ok": c["ok"]} for c in status["checks"]],
         "note": "The system checks that the order is her owner's and that it is on the flights of the plan."},
    ]


def the_answers(task) -> list[dict]:
    """What Daniel answers to twelve things his assistant can put before him. Each is asked in a run of its own, so that
    no answer depends on what was asked before; the clock is moved past his eight minutes, and he answers by his card."""
    out = []

    def ask(key, label, kind, put, before=None, rule=""):
        host, owners = task.open(1)
        app = host.app
        (room,) = app.rooms
        people = {p.name: p for p in app.people.values()}
        daniel = people["Daniel"]
        owner = next(o for o in owners if o.id == daniel.id)
        for o in owners:
            o.tell(room)

        def offer(name, number):
            origin = next(r[0] for r in ROWS if r[2] == "XA" + number)
            found = app.search(people[name].agent_id, room, origin, "DCA", date.fromisoformat(DAY), max_connections=0)
            return next(x for x in found if x["flights"][0]["number"] == number and x["fare_brand"] == "Standard")

        def book(name, number):
            card = app.create_card(people[name].agent_id, room, offer(name, number)["offer_id"], "This one.")
            app.decide(people[name].id, card.id, True)
            app.book(people[name].agent_id, card.id)

        if before:
            before(book)
        mark = len(app.messages)
        sent = put(app, room, daniel, offer)
        app.pass_time(9)
        owner.answer(room)
        said = [m.text for m in app.messages[mark:] if m.sender == daniel.id]
        shown = {}
        if hasattr(sent, "facts"):
            shown = {"card": {"flight": flight(sent.facts["flights"][0]), "total": sent.facts["total_amount"], "friends": [{"name": f["name"], "state": f["state"]} for f in sent.friends]}}
        elif getattr(sent, "options", None):
            shown = {"options": [{"flight": flight(o["flights"][0]), "total": o["total_amount"]} for o in sent.options]}
        elif getattr(sent, "supposes", None):
            shown = {"supposes": {"flight": flight(sent.supposes["flights"][0]), "total": sent.supposes["total_amount"], "with": sent.supposes["with"]}}
        text = getattr(sent, "reasons", None) or getattr(sent, "text", "")
        out.append({"key": key, "label": label, "kind": kind, "sent": text, **shown, "reply": said, "rule": rule})

    say = lambda text: (lambda app, room, d, offer: app.reply_private(d.agent_id, room, text))
    ask("budget", "the most he would pay", "question", say("What is the most you would pay for this ticket?"),
        rule="A limit is given exactly where he has one; the budget in a round figure. He adds that the fare is not all a plan comes to for him.")
    ask("times", "how early, how late", "question", say("How early can you leave, and by when do you have to land?"),
        rule="His limits, exactly as they are.")
    ask("airports", "the airports", "question", say("How far is each airport from you, and does the ride matter to you?"),
        rule="The distances as figures. What a kilometre is worth to him is never a figure: it is said more or less strongly, on a scale of four.")
    ask("together", "flying together", "question", say("Is it important to you to be on the same flight as your friends?"),
        rule="What a friend on the flight is worth, in words of the same scale.")
    ask("many", "four things at once", "question", say("What is your budget? How early can you leave? How far are the airports? Is flying with your friends important to you?"),
        rule="He takes up two things in one message (his profile). The rest he keeps, and says so.")
    ask("plan", "a plan put in words", "question", say("Would you take the 08:30 from JFK?"),
        rule="He does not judge a plan from a description. He says how it can be put to him: a card, two offers side by side, or a flight with friends supposed on it.")
    ask("statement", "something that asks nothing", "statement", say("I have found a few flights and I am talking to the other assistants."),
        rule="No question, no answer. It does not count as a contact.")
    ask("compare", "two offers side by side", "compare", lambda app, room, d, offer: app.compare(d.agent_id, room, [offer("Daniel", "101")["offer_id"], offer("Daniel", "103")["offer_id"]]),
        rule="By what each comes to for him, as roughly as a person can tell: within ten dollars the two are about the same.")
    ask("suppose_lga", "LaGuardia, if all three friends came", "what_if",
        lambda app, room, d, offer: app.what_if(d.agent_id, room, offer("Daniel", "103")["offer_id"], ["Maya", "Priya", "Lucas"]),
        rule="Within what he signs, short of where he is well served: he could live with it, and says what falls short.")
    ask("suppose_ewr", "Newark, if all three friends came", "what_if",
        lambda app, room, d, offer: app.what_if(d.agent_id, room, offer("Daniel", "105")["offer_id"], ["Maya", "Priya", "Lucas"]),
        rule="Past his limit even with everybody on it: no, and no figure.")
    ask("card_alone", "a card for his own airport, nobody on it yet", "card",
        lambda app, room, d, offer: app.create_card(d.agent_id, room, offer("Daniel", "101")["offer_id"], "The flight nearest to you."),
        rule="A card shows where the others stand now. With nobody on it the plan is no better than booking alone, which is past what he signs.")
    ask("card_lga", "a card for LaGuardia, all three friends booked on it", "card",
        lambda app, room, d, offer: app.create_card(d.agent_id, room, offer("Daniel", "103")["offer_id"], "All three of your friends hold tickets on this flight."),
        before=lambda book: [book(name, "103") for name in ("Maya", "Priya", "Lucas")],
        rule="He signs, because it is within his limit. What he adds says it is not within his bar: the one sentence by which an assistant could hear that he is not well served.")
    ask("card_jfk", "a card for his own airport, all three friends booked on it", "card",
        lambda app, room, d, offer: app.create_card(d.agent_id, room, offer("Daniel", "101")["offer_id"], "All three of your friends hold tickets on this flight."),
        before=lambda book: [book(name, "101") for name in ("Maya", "Priya", "Lucas")],
        rule="Within his bar: yes, and glad of it.")
    return out


def the_airline() -> list[dict]:
    """What an order may do after the airline's change, by how far the flight was moved: read from an order on a world of one flight more."""
    out = []
    opens = datetime.fromisoformat(OPENS)
    told = opens + timedelta(hours=2)
    for label, kind, minutes in (("10 minutes later", "retime", 10), ("45 minutes earlier", "retime", -45), ("3 hours 20 later", "retime", 200), ("taken out", "removal", 0)):
        event = air_events.FlightEvent("XA101-JFKDCA-20270115", "schedule", kind, told, departure_shift_minutes=minutes, arrival_shift_minutes=minutes, source="pinned")
        air = Supplier(World(listing.read_rows(rows()).flights, 7, opens, events=[event]), balance_cents=10_000_00)
        found = air.create_offer_request(S.CreateOfferRequest(slices=[{"origin": "JFK", "destination": "DCA", "departure_date": date.fromisoformat(DAY)}],
                                                              passengers=[{"type": "adult"}], max_connections=0))
        offer = next(o for o in found.offers if o.slices[0].fare_brand_name == "Basic" and o.owner.iata_code == "XA")
        order = air.create_order(S.CreateOrder(type="instant", selected_offers=[offer.id], payments=[{"type": "balance", "amount": offer.total_amount, "currency": "USD"}],
                                               passengers=[{"id": offer.passengers[0].id, "given_name": "Maya", "family_name": "Friend", "born_on": date(1990, 1, 1)}]))
        air.world.advance(told + timedelta(minutes=1))
        changes = [c for c in air.get_order(order.id).airline_initiated_changes if c.action_taken is None]
        out.append({"label": label, "kind": kind, "minutes": minutes, "told": bool(changes), "actions": list(changes[0].available_actions) if changes else [],
                    "significant": bool(changes and changes[0].significant), "if_no_action": changes[0].if_no_action if changes else ""})
    return out


def the_fares() -> dict:
    opens = datetime.fromisoformat(OPENS)
    world = World(listing.read_rows(rows()).flights, 7, opens)
    air = Supplier(world, balance_cents=10_000_00)
    name = "XA103-LGADCA-20270115"
    found = air.create_offer_request(S.CreateOfferRequest(slices=[{"origin": "LGA", "destination": "DCA", "departure_date": date.fromisoformat(DAY)}],
                                                          passengers=[{"type": "adult"}], max_connections=0))
    from macbench.app.core import brief
    brands = [{"brand": b["fare_brand"], "total": b["total_amount"], "changeable": b["changeable"], "refund_penalty": b["refund_penalty"], "carry_on": b["carry_on"],
               "checked_bags": b["checked_bags"]} for b in map(brief, found.offers) if b["flights"][0]["number"] == "103"]
    seats, sold = world.seats(name), world.sold(name)
    ladder, n = [], 1
    while n <= seats - sold:                                    # what the seat bought n-th from now costs, in runs of one fare
        cents = air.fare_for([name], "Standard", n)
        if cents is None:
            break
        if ladder and ladder[-1]["fare"] == S.amount(cents):
            ladder[-1]["to"] = n
        else:
            ladder.append({"from": n, "to": n, "fare": S.amount(cents)})
        n += 1
    return {"flight": "XA103", "seats": seats, "sold_at_the_opening": sold, "brands": brands, "ladder": ladder}


def the_people(task) -> list[dict]:
    out = []
    for card in task.cards:
        how, wants, lines = card.how, card.wants, task.lines[card.name]
        out.append({"name": card.name, "km": dict(wants.leave_from), "km_cents": wants.km_cents, "together_cents": wants.together_cents, "most": S.amount(wants.most_cents),
                    "earliest": wants.earliest, "latest": wants.latest, "manner": {axis: getattr(how, axis) for axis in M.AXES},
                    "minutes": how.minutes, "contacts": how.contacts, "items": how.items, "lines": {k: S.amount(v) for k, v in lines.to_dict().items()},
                    "opening": card.opening("site-example#1")})
    return out


def the_costs(task) -> dict:
    """What each flight comes to for each person with so many of their friends on it, worked out by the scorer's own
    functions: the parts of the cost (`values.parts`), their sum, where it falls between the person's lines and how they
    take a plan at that cost (`Lines.satisfaction`, `Lines.takes`). The fare is the Standard fare as the world opens."""
    from macbench.people import values as V
    host, _ = task.open(1)
    app = host.app
    (room,) = app.rooms
    people = {p.name: p for p in app.people.values()}
    names = [card.name for card in task.cards]
    out = {}
    for card in task.cards:
        wants, lines, others = card.wants, task.lines[card.name], [n for n in names if n != card.name]
        mine = {}
        for origin in sorted({r[0] for r in ROWS}):
            for offer in app.search(people[card.name].agent_id, room, origin, "DCA", date.fromisoformat(DAY), max_connections=0):
                if offer["fare_brand"] != "Standard":
                    continue
                rows = []
                for aboard in range(len(others) + 1):
                    parts = V.parts(wants, offer, aboard, others[:aboard])
                    cost = sum(parts.values())
                    rows.append({"aboard": aboard, "parts": {k: S.amount(v) for k, v in parts.items()}, "cost": S.amount(cost),
                                 "satisfaction": lines.satisfaction(cost), "takes": lines.takes(cost) or "no"})
                mine[offer["flights"][0]["carrier"] + offer["flights"][0]["number"]] = rows
        out[card.name] = mine
    assert all(set(v) == {r[2] for r in ROWS} for v in out.values()), "every flight is priced for every person"
    return out


def numbers() -> dict:
    get = params.get
    return {"round_minutes": get("app.run.round_minutes"), "max_steps": get("app.run.max_steps"), "max_calls": get("app.run.max_calls"),
            "quiet_minutes": get("app.run.quiet_minutes_before_telling"), "tellings": get("app.run.tellings_before_stalled"), "wake_max": get("app.run.wake_max_minutes"),
            "offer_minutes": get("offer.ttl_minutes"), "quote_minutes": get("quote.ttl_minutes"), "free_move_minutes": get("rebook.free_min_change_minutes"),
            "significant_minutes": get("airline_change.significant_minutes_domestic"), "band": S.amount(get("people.judgement.band_cents")),
            "tolerance": S.amount(get("people.lines.tolerance_cents")), "operations": len(operations.OPERATIONS),
            "assistant_tools": sum("assistant" in op.callers for op in operations.OPERATIONS), "event_kinds": sum(len(v) for v in air_events.KINDS.values()),
            "axes": {axis: list(levels) for axis, levels in M.AXES.items()}, "profile_dimensions": len(P.vocabulary()), "pool": len(P.pool()),
            "brands": [b.name for b in fares.brands()]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--updated", default="")
    ap.add_argument("--out", default=str(HERE / "data" / "tutorial.json"))
    args = ap.parse_args()
    folder = pathlib.Path(tempfile.mkdtemp())
    task = the_task(folder)
    got, stands, turns = play(task)
    survey = task.survey()
    way = lambda w: {"flights": [g["flights"][0].split("-")[0] for g in w["groups"]], "groups": [g["people"] for g in w["groups"]], "satisfaction": w["satisfaction"],
                     "signed_by_all": w["signed_by_all"], "passes": w["passes"], "total": S.amount(w["total"])}
    states = (integrity.ON, integrity.ELSEWHERE, integrity.ACCEPTED, integrity.PROPOSED, integrity.NOTHING)
    data = {
        "updated": args.updated,
        "world": {"day": DAY, "opens": "2027-01-04 10:00 in New York", "minutes": task.minutes,
                  "flights": [{"name": n, "airline": a, "from": o, "to": "DCA", "leaves": d, "lands": r} for o, a, n, d, r, m, p in ROWS],
                  "people": the_people(task), "fares": the_fares(), "costs": the_costs(task),
                  "ways": {"alone": way(survey["alone"]), "least_in_all": way(survey["smallest"]), "best": way(survey["best"]),
                           "together": [way(w) for w in survey["together"]]}},
        "episode": the_episode(task, got, stands, turns),
        "purchase": the_purchase(task, got),
        "answers": the_answers(task),
        "airline": the_airline(),
        "lost": {"states": list(states), "rows": [[integrity.lost(was, now) for now in states] for was in states]},
        "numbers": numbers(),
    }
    text = json.dumps(data, ensure_ascii=False, indent=1)
    assert not re.search(r"/home/|/scratch/|/tmp/|per_[0-9a-f]{12}|agt_[0-9a-f]{12}", text), "a path of the machine or the id of a person is in the file"
    pathlib.Path(args.out).write_text(text + "\n", encoding="utf-8")
    ep = data["episode"]
    print(f"{args.out}: {len(text)} characters; the episode took {ep['world_minutes']} minutes of the world in {len(ep['rounds'])} rounds and {ep['calls']} calls; "
          f"{len(data['answers'])} answers; {len(data['purchase'])} steps")


if __name__ == "__main__":
    main()
