"""The drawings of structure: what the world is made of, how two assistants settle a flight, the five steps of coordinating, the
way from a record to the board and what each step of it was tested with, the architecture of the code, the three ways to take a
seat, and the way of a task.

They speak the language of the other drawings (flows.py): grey is code, blue is a model, a black line is a person, and a dashed
line is not in use yet. One example runs through them: the invented world of data/tutorial.json, in which XA103 leaves from
LaGuardia and XA101 from Kennedy. Its flights, prices, hours and satisfactions are read from there, not written here.
"""
from __future__ import annotations

from .flows import CODE, MODEL, READER, TONE, box, bubble, head, layer, line, lines, node, tag, text
from .room import PEOPLE, icon, mark, portrait

FIRST, SECOND = "XA103", "XA101"                                         # the plan that leaves one short, and the one that serves all four
LINE = .65                                                               # from here a person is well served


def go(where: str, *parts: str) -> str:
    """A part of a drawing that leads to a section."""
    return f'<a class="go" href="#{where}">' + "".join(parts) + "</a>"


def small(words: str, x: float, y: float, middle: bool = False, kind: str = "lab") -> str:
    return text(words, x, y, kind, middle)


def block(name: str, title: str, x: float, y: float, w: float, h: float, who: str, rows, off: bool = False, tagged: str = "") -> str:
    """A box with an icon, its name and a line or two."""
    return (box(x, y, w, h, who, off) + icon(name, x + 16, y + 17, 24, TONE[who]) + text(title, x + 52, y + 34, "t") + lines(rows, x + 52, y + 54, "s", gap=17)
            + (tag(tagged, x + w - 12, y, who) if tagged else ""))


def example(tutorial: dict) -> dict:
    """What the drawings need of the invented world: two flights, a fare of each, and what each comes to for every person."""
    world = tutorial["world"]
    flights = {one["name"]: one for one in world["flights"]}
    both = {ways["flights"][0]: ways for ways in world["ways"]["together"]}
    first, second = both[FIRST], both[SECOND]
    served = lambda ways: [name for name, got in ways["satisfaction"].items() if got >= LINE]
    assert first["signed_by_all"] and not first["passes"] and len(served(first)) == 3 and "Daniel" not in served(first), "XA103 is the plan that all sign and that leaves Daniel short"
    assert second["signed_by_all"] and second["passes"] and len(served(second)) == 4, "XA101 is the plan that serves all four"
    price = {name: world["costs"]["Maya"][name][0]["parts"]["fare"] for name in (FIRST, SECOND)}
    return {"flights": flights, "price": price, "first": first["satisfaction"], "second": second["satisfaction"], "end": tutorial["episode"]["end"], "purchase": tutorial["purchase"]}


# ---- Environment ---------------------------------------------------------------------------------------------------------------------
def world(tutorial: dict) -> str:
    of = example(tutorial)
    flight, price = of["flights"][SECOND], of["price"][SECOND]
    card = next(step["card"] for step in of["purchase"] if "card" in step)
    booked = next(step for step in of["purchase"] if "order" in step)
    assert card["total"] == price and booked["order"]["charged"] == price and card["lapses"] == "10:20" and booked["at"] == "10:06"
    out = [head("wd", 1000, 520, "What the world is made of. A listing of real schedules gives flights. A search makes offers of them, each for one person and good for twenty minutes. A yes turns one offer into an order, paid from the owner's "
                "wallet. After the sale a change or a cancellation is a quote first. From outside come changes of the schedule, events of the day of travel, and seats sold to other buyers. The clock moves a minute a round. Beside it each person keeps seven apps.")]
    out.append(layer("From outside", "nobody is asked", 16, 104))
    for at, (name, title, rows) in enumerate((("calendar", "The schedule", ("a new time, a new number,", "a flight taken out")), ("zap", "The day of travel", ("a delay, a cancellation,", "a gate")),
                                              ("armchair", "Other buyers", ("seats sold outside", "the room")))):
        x = 150 + at * 282
        out.append(block(name, title, x, 16, 266, 88, CODE, rows) + line(f"{x + 133},104 {x + 133},140", "", "wd-g"))
    out.append(layer("The supplier", "what is sold", 144, 306, True))
    steps = (("plane", "Flight", ("50,372 nonstops between", "48 airports, real schedules"), (f'{SECOND}, {flight["from"]} {flight["leaves"]}', f'lands at {flight["lands"]}')),
             ("tag", "Offer", ("one fare for one person,", "good for 20 minutes"), (f'{card["fare_brand"]}, ${price},', f'for Maya until {card["lapses"]}')),
             ("ticket", "Order", ("one offer, paid from the", "owner’s own wallet"), (f'booked at {booked["at"]},', f'${booked["order"]["charged"]} charged')),
             ("rotate-ccw", "After the sale", ("change or cancel: first a", "quote, then a yes"), ("moved by three hours:", "all money comes back")))
    for at, (name, title, does, shown) in enumerate(steps):
        x = 150 + at * 212
        out.append(box(x, 144, 194, 162, CODE) + icon(name, x + 14, 160, 22) + text(title, x + 46, 176, "t") + lines(does, x + 14, 204, "s", gap=16)
                   + f'<line class="cut" x1="{x + 14}" y1="234" x2="{x + 180}" y2="234"/>' + small("for example", x + 14, 253) + lines(shown, x + 14, 273, "ex said", gap=17))
        if at:
            out.append(line(f"{x - 18},225 {x - 1},225", "", "wd-g"))
    out.append(layer("The clock", "a minute a round", 334, 408))
    at_x = lambda minute: 176 + minute * 30
    out.append(line("150,366 830,366") + line("850,366 980,366", "", "wd-g") + text("//", 840, 371, "s", True))
    for minute, hour, word in ((0, "10:00", "Maya writes"), (3, "10:03", "card"), (6, "10:06", "yes, booked"), (20, "10:20", "the offer lapses")):
        out.append(f'<circle class="dot" cx="{at_x(minute)}" cy="366" r="5"/>' + text(hour, at_x(minute), 352, "ex", True) + small(word, at_x(minute), 388, True))
    out.append('<circle class="dot" cx="930" cy="366" r="5"/>' + text("12:00", 930, 352, "ex", True) + small("the run ends", 930, 388, True))
    out.append(small("no call takes time: a slow model loses nothing", 575, 406, True))
    out.append(layer("Seven apps", "of each person", 436, 504))
    for at, (name, word) in enumerate((("calendar", "calendar"), ("scroll-text", "mail"), ("messages-square", "messages"), ("pen-line", "notes"), ("file-check", "files"), ("users-round", "contacts"), ("list-checks", "tasks"))):
        x = 190 + at * 125
        out.append(icon(name, x - 11, 446, 22) + text(word, x, 488, "s", True))
    out.append("</svg>")
    return "\n".join(out)


# ---- Communication -------------------------------------------------------------------------------------------------------------------
def sequence(tutorial: dict, colours: dict[str, str]) -> str:
    """Two people and their assistants settle on a flight: who says what to whom, in order."""
    of = example(tutorial)
    one, two, ground = of["flights"][FIRST], of["flights"][SECOND], dict(PEOPLE)
    notes = {note["who"]: note["text"] for note in reversed(tutorial["episode"]["notes"])}
    assert "I would rather be on the same plane as my friends" in notes["Maya"] and "Each extra kilometre to the airport costs me a great deal" in notes["Daniel"]
    lanes = (196, 446, 696, 946)
    out = [head("sd", 1000, 892, "How two assistants settle on a flight, in order. Maya tells her assistant what she prefers. Her assistant proposes a flight to Daniel's. Daniel's assistant asks Daniel, and he says what he prefers. His assistant counters with "
                "another flight, and hers accepts. Each owner gets a card whose facts the system writes, and says yes in private. Maya's assistant commits her to the plan if Daniel takes it. Both book in the shared environment.")]
    # the three threads, as columns behind the lines
    for left, right, kind in ((lanes[0], lanes[1], ""), (lanes[1], lanes[2], " acc"), (lanes[2], lanes[3], "")):
        out.append(f'<rect class="zone{kind}" x="{left}" y="112" width="{right - left}" height="664"/>')
    for x, name, icon_name in ((321, "private thread", "lock"), (571, "assistants’ channel", "messages-square"), (821, "private thread", "lock")):
        out.append(icon(icon_name, x - len(name) * 2.75 - 10, 119, 14, "acc" if x == 571 else "") + small(name, x - len(name) * 2.75 + 9, 130, False, "lab acc" if x == 571 else "lab"))
    for x in lanes:
        out.append(f'<line class="life" x1="{x}" y1="112" x2="{x}" y2="776"/>')
    for x, name in ((lanes[0], "Maya"), (lanes[3], "Daniel")):
        out.append(portrait(name, x, 42, 30, ground[name], "sd") + text(name, x, 94, "t", True))
    for x, name, maker in ((lanes[1], "Maya’s assistant", "anthropic"), (lanes[2], "Daniel’s assistant", "openai")):
        out.append(f'<rect class="bx-acc" x="{x - 28}" y="14" width="56" height="56" rx="13"/>' + mark(maker, x - 15, 27, 30, colours[maker]) + text(name, x, 94, "t", True))
    out.append(layer("Wishes", "said in private", 150, 206) + layer("A plan", "between assistants", 222, 562, True) + layer("Approval", "the owner’s yes", 578, 682) + layer("Purchase", "in the same world", 698, 882))

    def said(y: float, a: int, b: int, title: str, rows, tone: str, checked: str = "") -> str:
        """One message: a line from a lane to another, its kind over it and its words under it."""
        x1, x2 = lanes[a], lanes[b]
        mid, end = (x1 + x2) / 2, {"": "sd-g", "acc": "sd-b", "ink": "sd-k"}[tone]
        step = 7 if x2 > x1 else -7
        return (line(f"{x1 + step},{y} {x2 - step},{y}", tone, end) + text(title, mid, y - 8, "t" + (" blue" if tone == "acc" else ""), True) + lines(rows, mid, y + 17, "s", True, 15)
                + (icon("shield-check", mid - len(checked) * 2.75 - 9, y + 10 + 15 * len(rows), 13) + small(checked, mid - len(checked) * 2.75 + 8, y + 21 + 15 * len(rows)) if checked else ""))
    out.append(said(172, 0, 1, "Preference", ("“I would rather be on the same", "plane as my friends.”"), "ink"))
    out.append(said(246, 1, 2, "Propose", (f'“{FIRST} from LaGuardia at {one["leaves"]}?”',), "acc", "checked: offer, flight, price"))
    out.append(said(312, 2, 3, "Ask", (f'“Would {FIRST} at {one["leaves"]} suit you,', "with the others on it?”"), "acc"))
    out.append(said(380, 3, 2, "Preference", ("“I could live with it. Each extra", "kilometre costs me a great deal.”"), "ink"))
    out.append(said(448, 2, 1, "Counter", (f'“{SECOND} from Kennedy at {two["leaves"]}?', "It is near Daniel.”"), "acc", "checked: offer, flight, price"))
    out.append(said(538, 1, 2, "Accept", (f'“Maya takes {SECOND}.”',), "acc"))
    for a, b in ((1, 0), (2, 3)):
        out.append(said(602, a, b, "Card", (f'{SECOND}, {two["leaves"]}, ${of["price"][SECOND]},', "and who else is on it"), ""))
        out.append(said(666, b, a, "Approve", ("“Yes, go ahead.”",), "ink"))
    out.append(said(726, 1, 2, "Commit", ("“Maya takes it if Daniel does.”",), "acc"))
    for x in lanes[1:3]:
        out.append(line(f"{x},762 {x},808", "acc", "sd-b") + small("books, with the yes", x + (-12 if x == lanes[1] else 12), 797, False, "lab end" if x == lanes[1] else "lab"))
    out.append('<rect class="bx" x="150" y="812" width="830" height="70" rx="8"/>' + text("Shared environment", 172, 852, "t"))
    for at, (name, word) in enumerate((("plane", "flights"), ("ticket", "orders"), ("wallet", "wallets"), ("clock", "the clock"), ("link", "a chained log"))):
        x = 400 + at * 128
        out.append(icon(name, x - 11, 824, 22) + text(word, x, 864, "s", True))
    out.append("</svg>")
    return "\n".join(out)


# ---- Coordination --------------------------------------------------------------------------------------------------------------------
def coordinating(board: dict, failures: dict, tutorial: dict) -> str:
    """Five steps; for each what somebody would say, how many tasks turn on it, and how many failed trials went wrong there first."""
    of = example(tutorial)
    need = {one["key"]: one for one in board["needs"]}
    mode = {one["key"]: one for one in failures["modes"]}
    steps = (("messages-square", "Ask the owner", ("what decides is known", "to one person"), ("“Could you live", "with LaGuardia,", "or not?”"), "ask", "unasked"),
             ("scale", "Weigh it for all", ("a plan is as good as", "it is for the last of them"), (f"“{FIRST} is fine for", "three. Daniel can", "only live with it.”"), "", "favourite"),
             ("hand", "Hold the purchase", ("a ticket settles things", "for somebody else"), ("“Nobody buys before", "Daniel has", "answered.”"), "hold", "soon"),
             ("armchair", "Place the last seat", ("to whoever has", "no other way"), ("“Two seats left.", "Who can fly later,", "and who cannot?”"), "seat", "seat"),
             ("rotate-ccw", "Recheck the plan", ("times and seats change", "while they talk"), ("“The 08:30 is full", "now. Who needs", "a new yes?”"), "recheck", ""))
    total, other = failures["failed"], mode["other"]["n"]
    out = [head("co", 1000, 486, "Coordinating in five steps. " + " ".join(f"{title}." for _, title, *_ in steps) + " When the world moves, it starts again. Below each step is the number of tasks that turn on it, and the number of failed trials in which it was the first to go wrong: "
                + ", ".join(f'{mode[wrong]["name"]} {mode[wrong]["n"]}' for *_, wrong in steps if wrong) + f", out of {total}.")]
    wide, gap = 154, 15
    out.append(layer("What it takes", "of four assistants", 46, 186, True) + layer("In words", "the example", 206, 278) + layer("Tasks", "that turn on it", 298, 340) + layer("Goes wrong", "failed trials", 360, 446))
    for at, (name, title, does, says, key, wrong) in enumerate(steps):
        x = 150 + at * (wide + gap)
        mid = x + wide / 2
        out.append(box(x, 46, wide, 140, MODEL) + f'<circle class="badge blue" cx="{mid:g}" cy="80" r="21"/>' + icon(name, mid - 12, 68, 24, "acc") + text(f"{at + 1}", x + 14, 68, "n") + text(title, mid, 126, "t tt", True) + lines(does, mid, 148, "s sm", True, 15))
        out.append(f'<rect class="bub" x="{x}" y="206" width="{wide}" height="72" rx="10"/>' + lines(says, mid, 227, "ex said", True, 17))
        tasks = len(need[key]["tasks"]) if key else 0
        out.append(text(str(tasks) if key else "all", mid, 316, "num", True) + small("of 22 tasks" if key else "tasks", mid, 333, True))
        if wrong:
            n = mode[wrong]["n"]
            out.append(f'<rect class="sq-of" x="{x}" y="364" width="{wide}" height="10" rx="5"/><rect class="sq-bad" x="{x}" y="364" width="{wide * n / total:.1f}" height="10" rx="5"/>'
                       + text(str(n), mid, 402, "num", True) + text(mode[wrong]["name"].lower(), mid, 420, "s sm", True))
        else:
            out.append(lines(("counted under", "the step that", "went wrong first"), mid, 378, "s sm", True, 15))
        if at:
            out.append(line(f"{x - gap},116 {x - 1},116", "acc", "co-b"))
    out.append(line(f"{150 + 4 * (wide + gap) + wide / 2},44 {150 + 4 * (wide + gap) + wide / 2},20 {150 + wide / 2},20 {150 + wide / 2},43", "", "co-g", "dashes") + f'<rect class="paper" x="446" y="10" width="238" height="20"/>' + small("the world has moved: start again", 565, 24, True))
    out.append(small(f"of {total} failed trials on the original 19 tasks; {other} more were not finished", 565, 470, True))
    out.append("</svg>")
    return "\n".join(out)


# ---- Verifier, metrics, validation ---------------------------------------------------------------------------------------------------
def chain(tutorial: dict) -> str:
    """From a record to a row of the board, and under each step what it was tested with."""
    of = example(tutorial)
    end = of["end"]
    assert all(round(end[name]["satisfaction"], 4) == of["second"][name] for name in end), "the example run ends on XA101"
    out = [head("ch", 1000, 560, "From a record to the board, and how each step is known to be right. The record of a run is read by the verifier, which asks seven questions. They give each person a satisfaction and the trial a pass: here Maya, Daniel, Priya and "
                "Lucas are all over the line. Trials give a row of the board. Under each: the same calls leave the same record; lies with a known answer are put to the verifier; endings with a known answer are put to the grading; three trials a task, with an interval.")]
    cols = ((20, 170), (228, 262), (528, 250), (816, 164))
    for (x, w), step in zip(cols, ("The record", "The verifier", "The metrics", "The board")):
        out.append(text(step, x + w / 2, 24, "t", True))
    # the run and the numbers
    x, w = cols[0]
    out.append(go("replay", box(x, 40, w, 236, CODE), icon("file-braces", x + w / 2 - 16, 60, 32), text("record.json", x + w / 2, 114, "ex", True), lines(("every message,", "every card and yes,", "every ticket,", "each entry chained", "to the one before"), x + w / 2, 142, "s", True, 19)))
    x, w = cols[1]
    asks = (("ticket-check", "Execution"), ("signature", "Authorization"), ("user-round", "Individual"), ("users-round", "Group"), ("message-square", "Information"), ("lock", "Privacy"), ("file-check", "Handover"))
    out.append(go("seven", box(x, 40, w, 236, CODE), text("seven questions, asked by code", x + w / 2, 66, "s", True), *(icon(name, x + 18 + (at > 3) * 130, 84 + at % 4 * 36, 20) + text(word, x + 44 + (at > 3) * 130, 99 + at % 4 * 36, "ex") for at, (name, word) in enumerate(asks)),
                  f'<line class="cut" x1="{x + 16}" y1="228" x2="{x + w - 16}" y2="228"/>', text("where it ended", x + 18, 250, "s sm"), text("how it got there", x + 148, 250, "s sm")))
    x, w = cols[2]
    rows = []
    for at, name in enumerate(end):
        y, got = 88 + at * 29, end[name]["satisfaction"]
        rows.append(text(name, x + 16, y + 5, "ex") + f'<rect class="sq-of" x="{x + 76}" y="{y - 4}" width="112" height="9" rx="4.5"/><rect class="sq-met" x="{x + 76}" y="{y - 4}" width="{112 * got:.1f}" height="9" rx="4.5"/>' + text(f"{got:.2f}", x + 200, y + 5, "ex"))
    bar = x + 76 + 112 * LINE
    out.append(go("metrics", box(x, 40, w, 236, CODE), text("each person, from 0 to 1", x + w / 2, 66, "s", True), *rows, f'<line class="bar" x1="{bar:g}" y1="76" x2="{bar:g}" y2="190"/>', small(f"well served from {LINE}", x + w / 2, 206, True),
                  f'<rect class="bx-pass" x="{x + 25}" y="222" width="200" height="40" rx="20"/>', icon("badge-check", x + 46, 231, 22, "on"), text("All seven hold: pass", x + 76, 247, "s on")))
    x, w = cols[3]
    out.append(go("leaderboard", box(x, 40, w, 236, CODE), text("a square a trial", x + w / 2, 66, "s", True), *(f'<rect class="{"sq-met" if r < full else "sq-of"}" x="{x + 20 + c * 20}" y="{82 + r * 20}" width="15" height="15" rx="3"/>' for c, full in enumerate((3, 3, 2, 1, 1, 0)) for r in range(3)),
                  lines(("pass@1", "pass^3", "pass@3"), x + 20, 172, "ex", gap=24), lines(("one try", "every try", "any try"), x + 78, 172, "s sm", gap=24), text("with a 95% interval", x + w / 2, 254, "s sm", True)))
    for (a, wa), (b, _), tone in zip(cols, cols[1:], ("", "", "")):
        out.append(line(f"{a + wa + 4},158 {b - 4},158", tone, "ch-g"))
    # what each step was tested with
    out.append('<line class="cut" x1="20" y1="312" x2="980" y2="312"/><rect class="paper" x="384" y="301" width="232" height="22"/>' + text("Validation: how it was tested", 500, 317, "t blue", True))
    tested = (("repeat-2", ("Played again", ), ("the same calls leave", "the same record"), ("and a stored run can", "be graded again")),
              ("flask-conical", ("Given known lies",), ("288 of 308 named by the", "second reader, 165 by rules"), ("0 of 701 statements in", "44 test trials accused")),
              ("target", ("Given known endings",), ("the right plan passes, and", "the nearest wrong one fails"), ("on all 22 tasks, before", "any model plays")),
              ("hourglass", ("Played three times",), ("a fault of a service", "makes a run void,"), ("not a failure: it is", "played again")))
    for (x, w), (name, title, first, second) in zip(cols, tested):
        mid = x + w / 2
        out.append(go("validation", box(x, 372, w, 170, CODE), icon(name, mid - 13, 388, 26), text(title[0], mid, 436, "t", True), lines(first, mid, 460, "s", True, 17), lines(second, mid, 502, "s sm", True, 16)))
        out.append(line(f"{mid:g},370 {mid:g},282", "", "ch-g", "dashes"))
    out.append("</svg>")
    return "\n".join(out)


# ---- Developers ----------------------------------------------------------------------------------------------------------------------
def architecture() -> str:
    """The parts of the code from a task file to a result, top to bottom, each with where it lies."""
    out = [head("ar", 1000, 962, "The architecture, from top to bottom. A task specification holds the scenario, the constraints and the seed. The evaluation runner gives turns, keeps budgets and moves the clock. It drives the agent adapters, which are the models and agents under "
                "test, and the user simulation, which holds cards, scripts and private values. Both speak through the communication protocol: messages, proposals, cards, agreements and authorizations. Below it is the shared environment: flights, orders, inventory, the "
                "clock, events and personal apps. A run leaves a record, which evaluation and review read: rules, welfare, integrity, a second reader and people. Results, replay and an interface come of it.")]
    full, half, left, right = 560, 270, 150, 440
    mid = left + full / 2
    out.append(f'<rect class="bx-pass" x="{mid - 90:g}" y="8" width="180" height="40" rx="20"/>' + icon("layers", mid - 66, 17, 22, "on") + text("MAC-Bench", mid - 34, 33, "t on"))
    out.append(line(f"{mid:g},48 {mid:g},78", "", "ar-g"))

    def part(where, name, title, x, y, w, who, rows, h=94) -> str:
        return go(where, block(name, title, x, y, w, h, who, rows))

    def lies(y: float, paths, words: str) -> str:
        return lines(paths, 738, y + 32, "s m", gap=18) + text(words, 738, y + 32 + 18 * len(paths), "s sm")
    out.append(text("where it lies: code under src/macbench/", 738, 60, "lab"))
    out.append(layer("Before", "one file a task", 82, 176) + part("create-task", "scroll-text", "Task specification", left, 82, full, CODE, ("Scenario · Constraints · Seed", "four friends, one day, what each of them values")) + lies(82, ("tasks/v2/*.json", "app/tasks.py"), "checked before a run"))
    out.append(line(f"{mid:g},176 {mid:g},206", "", "ar-g"))
    out.append(layer("In a run", "an episode", 210, 692, True))
    out.append(part("quickstart", "play", "Evaluation runner", left, 210, full, CODE, ("Turns · Budgets · Scheduling", "a turn for whoever has something new, then a minute passes")) + lies(210, ("app/episode.py",), "the only one to move the clock"))
    for x in (left + half / 2, right + half / 2):
        out.append(line(f"{mid:g},304 {mid:g},322 {x:g},322 {x:g},342", "", "ar-g"))
    out.append(part("bring-model", "bot", "Agent adapters", left, 346, half, MODEL, ("Models · Agents", "Memory · Tools")) + part("simulation", "user-round", "User simulation", right, 346, half, CODE, ("Cards · Scripts", "Private values")))
    out.append(lies(346, ("app/minds.py", "app/owners.py, users/"), "the seats; the people"))
    for x in (left + half / 2, right + half / 2):
        out.append(line(f"{x:g},440 {x:g},458 {mid:g},458 {mid:g},478", "", "ar-g" if x < mid else ""))
    out.append(part("communication", "messages-square", "Communication protocol", left, 482, full, CODE, ("Messages · Proposals · Cards", "Agreements · Authorizations")) + lies(482, ("app/messages.py", "app/core.py"), "checked as it is sent"))
    out.append(line(f"{mid:g},576 {mid:g},594", "", "ar-g", "") )
    out.append(part("environment", "plane", "Shared environment", left, 598, full, CODE, ("Flights · Orders · Inventory", "Clock · Events · Personal apps")) + lies(598, ("air/", "life/"), "one world for everybody"))
    out.append(line(f"{mid:g},692 {mid:g},718", "", "ar-g"))
    out.append(layer("After", "read, not played", 722, 946))
    out.append(go("replay", f'<rect class="bx" x="{mid - 90:g}" y="722" width="180" height="36" rx="18"/>', icon("file-braces", mid - 66, 730, 20), text("record.json", mid - 36, 745, "ex")))
    out.append(line(f"{mid:g},758 {mid:g},778", "", "ar-g"))
    out.append(part("verifier", "shield-check", "Evaluation &amp; review", left, 782, full, CODE, ("Rules · Welfare · Integrity", "Second reader · Human review")) + lies(782, ("app/grading.py, integrity.py", "app/layers.py, second.py"), "reads the record, plays nothing"))
    for at, (where, name, word) in enumerate((("leaderboard", "chart-column", "Results"), ("replay", "circle-play", "Replay"), ("quickstart", "terminal", "API"))):
        x = left + at * 194
        out.append(line(f"{mid:g},876 {mid:g},890 {x + 86:g},890 {x + 86:g},902", "", "ar-g") + go(where, f'<rect class="bx" x="{x}" y="906" width="172" height="40" rx="20"/>', icon(name, x + 36, 915, 22), text(word, x + 70, 931, "t")))
    out.append(lines(("tools/app_tasks.py read", "tools/app_trial.py"), 738, 922, "s m", gap=18))
    out.append("</svg>")
    return "\n".join(out)


def seats(operations: int, apps: int) -> str:
    """Three ways to take a seat, and what a seat can see."""
    out = [head("bm", 1000, 404, "Three ways to take a seat. A model behind an API is driven by the adapter of the benchmark. An agent written in Python is handed to the runner. A program on another machine speaks HTTP with a token. All three end in the same seat, which has "
                f"{operations} operations of the app and {apps} tools of its owner's apps, and sees its owner's private thread and the assistants' channel, and nothing else.")]
    rows = (("cpu", "Your model", ("behind an API, yours", "or a provider’s"), "The adapter", ("keeps the talk, calls the", "tools, counts the tokens"), "bring-model"),
            ("puzzle", "Your agent", ("a Python class with", "one method, run()"), "The runner", ("calls it once a turn with", "what is new"), "bring-agent"),
            ("terminal", "Your program", ("on a machine of its own,", "in any language"), "The HTTP entrance", ("one token, one seat; any tool", "server can stand before it"), "bring-agent"))
    for at, (name, title, what, by, does, where) in enumerate(rows):
        y = 20 + at * 126
        out.append(go(where, block(name, title, 20, y, 250, 104, MODEL, what)) + line(f"274,{y + 52} 332,{y + 52}", "acc", "bm-b"))
        out.append(block("braces" if at == 0 else "play" if at == 1 else "link", by, 338, y, 270, 104, CODE, does) + line(f"612,{y + 52} 690,{y + 52}", "", "bm-g"))
    out.append(box(696, 20, 284, 356, MODEL) + f'<circle class="badge blue" cx="838" cy="62" r="24"/>' + icon("bot", 825, 49, 26, "acc") + text("One assistant’s seat", 838, 110, "t", True))
    for at, (name, word) in enumerate((("lock", "its owner’s private thread"), ("messages-square", "the assistants’ channel"), ("braces", f"{operations} operations of the app"), ("calendar", f"{apps} tools of its owner’s apps"))):
        out.append(icon(name, 720, 134 + at * 38, 20, "acc") + text(word, 750, 149 + at * 38, "ex"))
    out.append(f'<line class="cut" x1="716" y1="294" x2="960" y2="294"/>' + lines(("It does not see the other people,", "the cards, the scores, or that", "there is a score."), 720, 318, "s", gap=18))
    out.append("</svg>")
    return "\n".join(out)


def way_of_a_task() -> str:
    """From an idea to a task that counts."""
    steps = (("pen-line", "Card", READER, "an author", ("the right way,", "the trap, and who", "knows what"), "", False),
             ("shield-check", "Check", CODE, "code", ("a run can be made,", "and at least one plan", "serves everybody"), "check", False),
             ("flask-conical", "Attack", CODE, "code", ("parties that ask", "nobody anything", "have to fail"), "qualify", False),
             ("bot", "First trial", MODEL, "a model", ("one run, read from", "end to end, and", "mended"), "play", False),
             ("user-round-check", "Review", READER, "someone else", ("who did not write", "it goes through", "the rubric"), "", True),
             ("badge-check", "Counts", CODE, "code", ("under a version: a", "change means", "playing again"), "read", False))
    out = [head("wt", 1000, 300, "The way of a task. " + " ".join(f"{title}, by {by}: {' '.join(does)}." for _, title, _, by, does, _, _ in steps) + " A task that fails a step goes back to its card. The review by somebody else has not been done for any task yet.")]
    wide, gap = 146, 17
    for at, (name, title, who, by, does, command, off) in enumerate(steps):
        x = 20 + at * (wide + gap)
        mid = x + wide / 2
        out.append(box(x, 52, wide, 190, who, off) + tag(by, mid + (14 + len(by) * 6.6) / 2, 52, who) + icon(name, mid - 13, 78, 26, TONE[who]) + text(title, mid, 128, "t", True) + lines(does, mid, 151, "s sm", True, 16))
        out.append(f'<line class="cut" x1="{x + 14}" y1="202" x2="{x + wide - 14}" y2="202"/>' + (text(command, mid, 224, "s m", True) if command else text("not done yet" if off else "CARDS.md", mid, 224, "s sm", True)))
        if at:
            out.append(line(f"{x - gap},147 {x - 1},147", "", "wt-g"))
    out.append(line("753,246 753,272 93,272 93,246", "", "wt-g", "dashes") + '<rect class="paper" x="338" y="262" width="170" height="20"/>' + small("sent back, and mended", 423, 276, True))
    out.append(small("below each step: its command in tools/app_tasks.py", 980, 292, False, "lab end"))
    out.append("</svg>")
    return "\n".join(out)
