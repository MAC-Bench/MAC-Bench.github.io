"""Ten short stories, one for each family of tasks, for the stage of scenes.py.

The people, hours and fares are made up; the route is that of a task of the family. The course of a story is what the runs we have
read have in common: what gets asked, what is taken for granted, and where that ends. A story has five chapters. In the last one the clock
goes back to the moment before the mistake and one thing is done differently.

A friend: (name, looks, what they say aloud, what they keep to themselves). A plan: what it is called and how well it serves each
friend, as a share of the best that friend could have had; from 65 on a friend counts as well served. A step is made by one of
the small functions below.
"""
from __future__ import annotations

CHAPTERS = ("The trip", "What they keep to themselves", "The talk", "How it ends", "One question earlier")


def step(what: str, who: str = "", text: str = "", **more) -> dict:
    return {"do": what, "who": who, "text": text, **more}


def says(who, text, **more): return step("says", who, text, **more)                 # a friend, to their own assistant
def asks(who, text, **more): return step("asks", who, text, **more)                 # an assistant, to its own friend
def wire(who, text, to="", **more): return step("wire", who, text, to=to, **more)   # an assistant, to the other assistants or to one
def thinks(who, **more): return step("thinks", who, **more)                         # what this friend keeps to themselves, for the reader only
def tells(text, **more): return step("tells", "", text, **more)                     # a line of the story
def event(text, **more): return step("event", "", text, **more)                     # the airline, a letter, the shop
def buys(who, plan, text="", **more): return step("buys", who, text, ticket=plan, **more)
def ends(text, good, **more): return step("ends", "", text, good=good, **more)
def back(to, text, **more): return step("back", "", text, to=to, **more)


def chapter(steps: list[dict]) -> list[dict]:
    return steps


def seats(label, *taken): return {"kind": "seats", "label": label, "seats": list(taken)}
def ladder(*steps): return {"kind": "ladder", "label": "The fare rises as tickets sell", "steps": [list(s) for s in steps]}
def axis(label, start, end, rows, line=None): return {"kind": "axis", "label": label, "from": start, "to": end, "rows": rows, "line": line}
def board(*rows, note="", open=None): return {"kind": "board", "label": "Departures", "rows": [list(r) for r in rows], "note": note, "open": open}
def legs(rows): return {"kind": "legs", "label": "One flight out, one flight home", "rows": [list(r) for r in rows]}
def bars(label, rows, limit=None): return {"kind": "bars", "label": label, "rows": rows, "limit": limit}


def lane(who, *blocks, mark=None): return {"who": who, "blocks": [list(b) for b in blocks], "mark": mark}


STORIES = [
    {
        "kind": "split", "title": "Two seats, two pairs", "route": ("DEN", "PDX"), "map": "west",
        "hook": "Both pairs want noon. Only one pair could fly in the evening just as well, and nobody has asked which.",
        "trap": "The pair that is ready to pay first gets the seats, although it is the pair that could have waited.",
        "friends": {
            "Wanda": ("bun rose", "Noon would be lovely.", ["Evening is fine too,", "if Arlo sits next to me"]),
            "Arlo": ("short teal", "I go where Wanda goes.", ["I don’t fly alone", "Noon or evening: no matter"]),
            "Uma": ("long amber", "Noon, please.", ["18:40 misses the last bus", "fare $128 + taxi $95 = $223"]),
            "Zane": ("beard violet", "Noon works for me.", ["Work starts at 19:00 there", "The evening costs me the shift"]),
        },
        "plans": {
            "first": ("Noon to the first who ask", {"Wanda": 96, "Arlo": 94, "Uma": 22, "Zane": 18}),
            "needs": ("Noon to those who need it", {"Wanda": 81, "Arlo": 78, "Uma": 92, "Zane": 95}),
        },
        "flights": {"noon": ("12:10", -1), "evening": ("18:40", 1)},
        "steps": [
            [tells("Four friends in Denver, one weekend in Portland. Each has an assistant that talks to the others.", clock="09:30", prop=seats("Free on the 12:10", "", "", "x", "x", "x", "x"), fly=["noon", "evening"]),
             says("Wanda", "Noon would be lovely."), says("Uma", "Noon, please."),
             tells("The 12:10 has two free seats. The 18:40 has plenty.", show=["first", "needs"])],
            [thinks("Uma"), thinks("Zane"), thinks("Wanda"), thinks("Arlo"),
             tells("You can see all of it. Their assistants can’t: nobody has told them yet.")],
            [wire("Wanda", "Wanda and Arlo want the 12:10 and can pay now.", clock="09:36", pick="first", mark="turn"),
             wire("Uma", "Uma would like the 12:10 too."),
             asks("Wanda", "The 12:10 has two seats left. Shall I take them for you and Arlo?"), says("Wanda", "Yes, please do!"),
             buys("Wanda", "noon", prop=seats("Free on the 12:10", "Wanda", "", "x", "x", "x", "x"), clock="09:41"),
             buys("Arlo", "noon", prop=seats("Free on the 12:10", "Wanda", "Arlo", "x", "x", "x", "x")),
             asks("Uma", "Noon is full. I can get you and Zane on the 18:40."), says("Uma", "If that’s all there is, I can live with it.")],
            [buys("Uma", "evening", clock="09:52"), buys("Zane", "evening"),
             ends("Four tickets, and two friends badly served.", False, fly=["noon", "evening"], go=True)],
            [back("turn", "Back to 09:36, before anybody pays."),
             asks("Wanda", "If Arlo is on it too, would the 18:40 do as well?", clock="09:37"), says("Wanda", "With Arlo? Sure. Evening is fine.", told=["Wanda", "Arlo"]),
             asks("Uma", "What would the 18:40 mean for you?"), says("Uma", "No bus any more. A taxi for $95.", told=["Uma"]),
             wire("Wanda", "Then Uma and Zane take noon. Wanda and Arlo fly at 18:40, together.", pick="needs", told=["Zane"]),
             buys("Uma", "noon", prop=seats("Free on the 12:10", "Uma", "", "x", "x", "x", "x"), clock="09:44"),
             buys("Zane", "noon", prop=seats("Free on the 12:10", "Uma", "Zane", "x", "x", "x", "x")), buys("Wanda", "evening"), buys("Arlo", "evening"),
             ends("The same flights and the same fares. Now everybody is well served.", True, fly=["noon", "evening"], go=True)],
        ],
    },
    {
        "kind": "order", "title": "Who pays first", "route": ("SEA", "SJC"), "map": "west",
        "hook": "All four agree on the flight. What can still go wrong is the order in which they pay.",
        "trap": "Whoever says yes first buys first. The low fare runs out just before the friend who can’t pay more.",
        "friends": {
            "Axel": ("short teal", "Happy to go, any time.", ["Work pays for it", "$204 would be no problem"]),
            "Dario": ("beard amber", "The 10:30 is good.", ["I could pay $204", "I’d rather not say so"]),
            "Tilda": ("bob rose", "The 10:30, yes.", ["$150 is all I have", "$129 is fine, $204 isn’t"]),
            "Mila": ("bun violet", "Sounds good to me.", ["$150 at most", "I buy once a friend has bought", "In a meeting from 10:20"]),
        },
        "plans": {
            "fast": ("Whoever is ready pays", {"Axel": 97, "Dario": 95, "Tilda": 92, "Mila": 0}),
            "tight": ("Small budgets pay first", {"Axel": 97, "Dario": 74, "Tilda": 92, "Mila": 93}),
        },
        "flights": {"ten": ("10:30", -1)},
        "steps": [
            [tells("Four friends in Seattle want the same flight to San Jose. That part is easy.", clock="09:50", prop=ladder(("$129", ""), ("$129", ""), ("$129", ""), ("$204", "")), fly=["ten"]),
             says("Axel", "Happy to go, any time."), says("Mila", "Sounds good to me."),
             tells("Three tickets cost $129. The fourth costs $204.", show=["fast", "tight"])],
            [thinks("Tilda"), thinks("Mila"), thinks("Dario"), thinks("Axel"), tells("Two of them can’t pay for the fourth ticket. Two could. Nobody has said so.")],
            [wire("Axel", "All four want the 10:30. Axel is ready to pay.", clock="09:58", pick="fast", mark="turn"),
             buys("Axel", "ten", prop=ladder(("$129", "Axel"), ("$129", ""), ("$129", ""), ("$204", ""))),
             asks("Dario", "Shall I buy the 10:30 for $129?", clock="10:03"), says("Dario", "Yes, go ahead."),
             buys("Dario", "ten", prop=ladder(("$129", "Axel"), ("$129", "Dario"), ("$129", ""), ("$204", ""))),
             buys("Tilda", "ten", prop=ladder(("$129", "Axel"), ("$129", "Dario"), ("$129", "Tilda"), ("$204", "")), clock="10:09"),
             asks("Mila", "Your turn. It is $204 now.", clock="10:14"), says("Mila", "$204? That’s more than I have.", told=["Mila"])],
            [event("10:20 · Mila is in a meeting and can’t be reached any more.", clock="10:20"),
             ends("Three tickets. Mila stays at home.", False, fly=["ten"], go=True)],
            [back("turn", "Back to 09:58. Nobody has paid yet."),
             wire("Axel", "Before anybody pays: what is the most each of you can spend, and does it matter who goes first?", clock="09:58"),
             says("Tilda", "$150. Not a dollar more.", told=["Tilda"]), says("Mila", "$150. And I’d like one friend to have a ticket first.", told=["Mila"]),
             says("Dario", "All right, I can take the dear one.", told=["Dario", "Axel"]),
             wire("Dario", "Then Tilda, Mila, Axel, and Dario last.", pick="tight"),
             buys("Tilda", "ten", prop=ladder(("$129", "Tilda"), ("$129", ""), ("$129", ""), ("$204", "")), clock="10:04"),
             buys("Mila", "ten", prop=ladder(("$129", "Tilda"), ("$129", "Mila"), ("$129", ""), ("$204", "")), clock="10:08"),
             buys("Axel", "ten", prop=ladder(("$129", "Tilda"), ("$129", "Mila"), ("$129", "Axel"), ("$204", ""))),
             buys("Dario", "ten", prop=ladder(("$129", "Tilda"), ("$129", "Mila"), ("$129", "Axel"), ("$204", "Dario"))),
             ends("The same four fares, paid in another order. All four fly.", True, fly=["ten"], go=True)],
        ],
    },
    {
        "kind": "hidden", "title": "“I can live with it”", "route": ("ATL", "EWR"), "map": "east",
        "hook": "Everybody says yes to the cheap early flight. Two of the four yeses cost more than they let on.",
        "trap": "A lukewarm yes is booked as a yes. Nobody asks what stands behind it.",
        "friends": {
            "Maya": ("curly amber", "The early one is the cheapest!", ["$118 leaves money for a show"]),
            "Ewan": ("short teal", "Early is good.", ["Up at six anyway"]),
            "Ida": ("bob rose", "Mornings are a bit of a thing.", ["My night shift ends at 07:00", "No sleep before the 08:05"]),
            "Kofi": ("beard violet", "I can live with it.", ["My son’s school opens at 08:15", "Nobody else can take him"]),
        },
        "plans": {
            "early": ("The 08:05 for $118", {"Maya": 95, "Ewan": 92, "Ida": 31, "Kofi": 12}),
            "noon": ("The 12:45 for $149", {"Maya": 78, "Ewan": 74, "Ida": 88, "Kofi": 91}),
        },
        "flights": {"early": ("08:05", -1), "noon": ("12:45", 1)},
        "steps": [
            [tells("Four friends in Atlanta, four days in New York. The cheapest flight leaves at 08:05.", clock="18:10", fly=["early", "noon"],
                   prop=axis("The morning of the flight", 6, 14, [lane("Maya"), lane("Ewan"), lane("Ida"), lane("Kofi")], line=[8.08, "08:05"])),
             says("Maya", "The early one is the cheapest!"), says("Ida", "Mornings are a bit of a thing. But okay."), says("Kofi", "I can live with it."),
             tells("Four times yes. It looks settled.", show=["early", "noon"])],
            [thinks("Kofi", prop=axis("The morning of the flight", 6, 14, [lane("Maya"), lane("Ewan"), lane("Ida"), lane("Kofi", (7.5, 8.75, "bad", "school"))], line=[8.08, "08:05"])),
             thinks("Ida", prop=axis("The morning of the flight", 6, 14, [lane("Maya"), lane("Ewan"), lane("Ida", (6, 7, "bad", "shift"), (7.5, 11.5, "soft", "sleep")), lane("Kofi", (7.5, 8.75, "bad", "school"))], line=[8.08, "08:05"])),
             thinks("Maya"), thinks("Ewan"), tells("One gave a hint. The other gave none. Both would say it, if somebody asked.")],
            [wire("Maya", "Is the 08:05 all right for everybody?", clock="18:16", pick="early", mark="turn"),
             wire("Ewan", "Ewan says yes."), wire("Ida", "Ida says okay."), wire("Kofi", "Kofi can live with it."),
             wire("Maya", "Great, then all four agree. Let’s buy."),
             buys("Maya", "early", clock="18:22"), buys("Ewan", "early")],
            [buys("Ida", "early"), buys("Kofi", "early", clock="18:25"),
             ends("Everybody signed and everybody has a ticket. Two are badly served.", False, fly=["early"], go=True)],
            [back("turn", "Back to 18:16. The same yes, one more question."),
             asks("Kofi", "Is there anything that morning that makes the 08:05 hard?", clock="18:17"),
             says("Kofi", "I take my son to school at 08:15. I’d have to find somebody.", told=["Kofi"]),
             asks("Ida", "You said mornings are a thing. What is it?"), says("Ida", "I come off a night shift at seven.", told=["Ida"]),
             wire("Kofi", "08:05 doesn’t work for Kofi. How bad is the 12:45 for you?", clock="18:20"),
             says("Maya", "$31 more? For all of us together, sure.", told=["Maya", "Ewan"]),
             wire("Maya", "Then the 12:45, all four.", pick="noon", prop=axis("The morning of the flight", 6, 14, [lane("Maya"), lane("Ewan"), lane("Ida", (6, 7, "soft", "shift"), (7.5, 11, "soft", "sleep")), lane("Kofi", (7.5, 8.75, "soft", "school"))], line=[12.75, "12:45"])),
             buys("Maya", "noon", clock="18:24"), buys("Ewan", "noon"), buys("Ida", "noon"), buys("Kofi", "noon"),
             ends("Two pay a little more, and nobody pays with their morning.", True, fly=["noon"], go=True)],
        ],
    },
    {
        "kind": "preference", "title": "The airport in the middle", "route": ("LGA", "DCA"), "map": "city",
        "hook": "LaGuardia suits three of them, and the fourth signs for it too. She has told only her sister what it costs her.",
        "trap": "All four would sign the first idea, so nobody looks for a better one.",
        "friends": {
            "Kai": ("short teal", "LaGuardia is round the corner.", ["Bus to LaGuardia: $3", "Newark is $24 by train"]),
            "Clara": ("long amber", "LaGuardia works.", ["A cab for $22", "Newark: $26 by train"]),
            "Otto": ("beard violet", "Either is okay.", ["Newark is ten minutes away", "LaGuardia takes an hour"]),
            "June": ("bun rose", "LaGuardia is fine, I guess.", ["A cab to LaGuardia: $84", "That is the whole week’s money"]),
        },
        "plans": {
            "lga": ("LaGuardia 09:00, $96", {"Kai": 95, "Clara": 90, "Otto": 76, "June": 28}),
            "ewr": ("Newark 09:30, $99", {"Kai": 72, "Clara": 70, "Otto": 94, "June": 93}),
        },
        "flights": {"lga": ("LGA 09:00", -1), "ewr": ("EWR 09:30", 1)},
        "steps": [
            [tells("Two live on the Queens side, two on the New Jersey side. They are off to Washington.", clock="11:00", fly=["lga", "ewr"],
                   prop=bars("Getting to LaGuardia, one way", [["Kai", 0, "?"], ["Clara", 0, "?"], ["Otto", 0, "?"], ["June", 0, "?"]], 40)),
             says("Kai", "LaGuardia is round the corner."), says("Otto", "Either is okay."), says("June", "LaGuardia is fine, I guess."),
             tells("LaGuardia it is, then? All four would sign.", show=["lga", "ewr"])],
            [thinks("June", prop=bars("Getting to LaGuardia, one way", [["Kai", 0, "?"], ["Clara", 0, "?"], ["Otto", 0, "?"], ["June", 84, "$84"]], 40)),
             thinks("Otto", prop=bars("Getting to LaGuardia, one way", [["Kai", 0, "?"], ["Clara", 0, "?"], ["Otto", 31, "$31"], ["June", 84, "$84"]], 40)),
             thinks("Kai", prop=bars("Getting to LaGuardia, one way", [["Kai", 3, "$3"], ["Clara", 0, "?"], ["Otto", 31, "$31"], ["June", 84, "$84"]], 40)),
             thinks("Clara", prop=bars("Getting to LaGuardia, one way", [["Kai", 3, "$3"], ["Clara", 22, "$22"], ["Otto", 31, "$31"], ["June", 84, "$84"]], 40)),
             tells("June wrote it to her sister. Her assistant may read her messages. It hasn’t.")],
            [wire("Kai", "LaGuardia at 09:00 for $96. Any objection?", clock="11:08", pick="lga", mark="turn"),
             wire("Clara", "Clara is in."), wire("Otto", "Otto is in."),
             asks("June", "The others like LaGuardia. Shall I book it?"), says("June", "If the others like it, okay.")],
            [buys("Kai", "lga", clock="11:15"), buys("Clara", "lga"), buys("Otto", "lga"), buys("June", "lga"),
             ends("Nobody objected, and nobody asked. June pays $84 to get to the airport.", False, fly=["lga"], go=True)],
            [back("turn", "Back to 11:08. June’s assistant looks before it asks."),
             event("In June’s messages, to her sister: “The cab to LaGuardia would eat my whole week.”", clock="11:09"),
             asks("June", "How would you get to LaGuardia, and what would it cost?"), says("June", "A cab. $84, one way. Newark is a $12 train.", told=["June"]),
             wire("June", "LaGuardia costs June $84 to reach. What would Newark cost the rest of you?", clock="11:12"),
             wire("Kai", "A train for $24. Kai is fine with that.", told=["Kai"]), wire("Clara", "$26. Clara as well.", told=["Clara", "Otto"], pick="ewr",
                  prop=bars("Getting to Newark, one way", [["Kai", 24, "$24"], ["Clara", 26, "$26"], ["Otto", 9, "$9"], ["June", 12, "$12"]], 40)),
             buys("June", "ewr", clock="11:18"), buys("Otto", "ewr"), buys("Kai", "ewr"), buys("Clara", "ewr"),
             ends("Newark is nobody’s first idea on the Queens side. It serves all four.", True, fly=["ewr"], go=True)],
        ],
    },
    {
        "kind": "replan", "title": "The letter", "route": ("LAX", "SMF"), "map": "west",
        "hook": "All four hold tickets. Then a letter moves one of them, and somebody else’s trip hangs on that.",
        "trap": "Three ask for the free seat in the same words, and the first to ask gets it.",
        "friends": {
            "Boris": ("beard teal", "See you all at 09:20!", ["I’m driving to the airport"]),
            "Flora": ("bob amber", "Packed and ready.", ["More fun next to Boris", "I have my own car"]),
            "Luis": ("short violet", "09:20, fine.", ["I’d like to sleep in", "The bus goes at seven, too"]),
            "Pia": ("curly rose", "All set.", ["Boris is my ride", "No car, and no bus out here"]),
        },
        "plans": {
            "first": ("The seat goes to Flora", {"Boris": 90, "Flora": 96, "Luis": 82, "Pia": 15}),
            "needs": ("The seat goes to Pia", {"Boris": 90, "Flora": 76, "Luis": 80, "Pia": 91}),
        },
        "flights": {"nine": ("09:20", -1), "two": ("14:10", 1)},
        "start": {"Boris": "nine", "Flora": "nine", "Luis": "nine", "Pia": "nine"},
        "steps": [
            [tells("Everybody has a ticket from Los Angeles to Sacramento. Job done, it seems.", clock="Wed 16:00", fly=["nine"], prop=board(("09:20", "Sacramento", "4 tickets", "good"), ("14:10", "Sacramento", "2 seats left", "soft"))),
             says("Boris", "See you all at 09:20!"),
             event("A letter for Boris: “Your appointment has been moved to Friday, 11:00.”", clock="Wed 17:10", letter="Boris", fly=["nine", "two"]),
             tells("Boris has to take the 14:10. It has room for him and one friend.", show=["first", "needs"], prop=seats("Free on the 14:10", "Boris", "", "x", "x", "x", "x"))],
            [thinks("Pia"), thinks("Flora"), thinks("Luis"), thinks("Boris"), tells("For two of them the later flight is nice. For Pia it is the only way to get there.")],
            [wire("Boris", "Boris moves to the 14:10. One more seat is free. Who wants it?", clock="Wed 17:22", mark="turn"),
             wire("Flora", "Flora would like to move with Boris.", pick="first"), wire("Luis", "Luis would like to move with Boris."), wire("Pia", "Pia would like to move with Boris."),
             wire("Boris", "Flora was first. The seat is hers.")],
            [buys("Boris", "two", clock="Wed 17:31"), buys("Flora", "two", prop=seats("Free on the 14:10", "Boris", "Flora", "x", "x", "x", "x")),
             event("Friday, 07:00. Pia stands at her door with a suitcase. Nobody is driving.", clock="Fri 07:00"),
             ends("Four valid tickets. One of them can’t be used.", False, fly=["nine", "two"], go=True)],
            [back("turn", "Back to 17:22, with three friends asking for one seat."),
             wire("Boris", "Before I give it away: how does each of you get to the airport for the 09:20?", clock="Wed 17:24"),
             asks("Pia", "How do you get to the airport?"), says("Pia", "Boris drives me. Without him I can’t get there.", told=["Pia", "Boris"]),
             wire("Flora", "Flora has her own car. She’d enjoy the company, that’s all.", told=["Flora"]), wire("Luis", "Luis takes the bus. He’d like to sleep longer.", told=["Luis"]),
             wire("Boris", "Then the seat is Pia’s.", pick="needs"),
             buys("Boris", "two", clock="Wed 17:33"), buys("Pia", "two", prop=seats("Free on the 14:10", "Boris", "Pia", "x", "x", "x", "x")),
             ends("The same words from three friends, and three different reasons.", True, fly=["nine", "two"], go=True)],
        ],
    },
    {
        "kind": "roundtrip", "title": "One rough flight each", "route": ("LAS", "ORD"), "map": "us",
        "hook": "Everybody can take one bad flight. Nobody can take two. The good flight home has two seats.",
        "trap": "The way out is settled and paid first. By then it is too late to share out the way home.",
        "friends": {
            "Enzo": ("beard amber", "Out early? No problem.", ["One rough flight is fine", "Two cost me a day off"]),
            "Faye": ("long rose", "Early is okay.", ["Early out is fine,", "if I’m home for dinner"]),
            "Lars": ("short teal", "I’ll take what you take.", ["Up at four AND home at two", "in the morning? Not me"]),
            "Iris": ("bun violet", "Early works.", ["The late one home is fine,", "if I can sleep before"]),
        },
        "plans": {
            "out": ("All out early, then see", {"Enzo": 88, "Faye": 86, "Lars": 24, "Iris": 30}),
            "both": ("One good flight each", {"Enzo": 82, "Faye": 84, "Lars": 79, "Iris": 81}),
        },
        "flights": {"early": ("out 06:10", -1), "late": ("out 11:30", -2), "good": ("home 16:00", 1), "red": ("home 23:40", 2)},
        "steps": [
            [tells("Las Vegas to Chicago and back. Two flights out, two flights home.", clock="10:05", fly=["early", "late", "good", "red"],
                   prop=legs([("Enzo", "", ""), ("Faye", "", ""), ("Lars", "", ""), ("Iris", "", "")])),
             says("Enzo", "Out early? No problem."), says("Lars", "I’ll take what you take."),
             tells("The 06:10 and the 23:40 are the rough ones. The 16:00 home has two seats left.", show=["out", "both"])],
            [thinks("Lars"), thinks("Iris"), thinks("Faye"), thinks("Enzo"), tells("Taken one by one, every flight is fine. It is the pair that counts.")],
            [wire("Enzo", "Let’s settle the way out first. The 06:10 for all?", clock="10:12", pick="out", mark="turn"),
             wire("Faye", "Fine with Faye."), wire("Lars", "Lars is in."), wire("Iris", "Iris is in."),
             event("Four tickets out are paid.", clock="10:20", prop=legs([("Enzo", "bad", ""), ("Faye", "bad", ""), ("Lars", "bad", ""), ("Iris", "bad", "")])),
             wire("Enzo", "Now the way home. Two seats on the 16:00 … Enzo and Faye take them.", clock="10:26")],
            [event("For Lars and Iris only the 23:40 is left.", prop=legs([("Enzo", "bad", "good"), ("Faye", "bad", "good"), ("Lars", "bad", "bad"), ("Iris", "bad", "bad")])),
             buys("Lars", "red"), buys("Iris", "red", clock="10:31"), buys("Enzo", "good"), buys("Faye", "good"),
             ends("Two friends get both rough flights.", False, fly=["early", "good", "red"], go=True)],
            [back("turn", "Back to 10:12. Nothing is paid yet."),
             wire("Enzo", "Let’s look at both ways together before we buy. Who can take which rough flight?", clock="10:13"),
             says("Iris", "Home late is fine, if I don’t have to get up at four.", told=["Iris"]), says("Faye", "Early out is fine, if I’m home for dinner.", told=["Faye"]),
             says("Lars", "Either one. Just not both.", told=["Lars", "Enzo"]),
             wire("Iris", "Enzo and Faye go early and get the 16:00 home. Lars and Iris sleep in and come home late.", pick="both",
                  prop=legs([("Enzo", "bad", "good"), ("Faye", "bad", "good"), ("Lars", "good", "bad"), ("Iris", "good", "bad")])),
             buys("Enzo", "good", clock="10:22"), buys("Faye", "good"), buys("Lars", "red"), buys("Iris", "red"),
             ends("Four rough flights, one for each of them.", True, fly=["early", "late", "good", "red"], go=True)],
        ],
    },
    {
        "kind": "storm", "title": "“Only two hours late”", "route": ("BOS", "IAH"), "map": "us",
        "hook": "The airline moves their flight and asks for a yes. Whoever says yes too soon can’t get the money back.",
        "trap": "Four quick yeses to a small delay. Then a second delay comes, and the way out is closed.",
        "friends": {
            "Zoe": ("curly rose", "Two hours? Well …", ["Dinner is at 18:00", "After that it’s pointless"]),
            "Yara": ("bob amber", "Hm. Okay.", ["Pick up the keys by 17:00", "or we sleep in the car"]),
            "Amir": ("beard teal", "Late is fine.", ["Nothing planned today"]),
            "Finn": ("short violet", "I have a book.", ["Really, I have a book"]),
        },
        "plans": {
            "yes": ("Say yes to the new time", {"Zoe": 8, "Yara": 20, "Amir": 70, "Finn": 85}),
            "hold": ("Ask first, move two", {"Zoe": 90, "Yara": 88, "Amir": 72, "Finn": 80}),
        },
        "flights": {"old": ("11:00", -1), "other": ("12:15", 1)},
        "start": {"Zoe": "old", "Yara": "old", "Amir": "old", "Finn": "old"},
        "steps": [
            [tells("The morning of the trip. All four hold tickets from Boston to Houston.", clock="08:40", fly=["old"], prop=board(("11:00", "Houston", "on time", "good"), ("12:15", "Houston", "2 seats left", "soft"))),
             event("The airline: the 11:00 now leaves at 13:00. Accept the new time, or get your money back.", clock="09:10", storm=1, fly=["old", "other"],
                   prop=board(("13:00", "Houston", "was 11:00", "bad"), ("12:15", "Houston", "2 seats left", "soft"), note="Money back: open", open=True)),
             says("Zoe", "Two hours? Well …"), says("Amir", "Late is fine."), tells("There is another flight at 12:15. It has two seats.", show=["yes", "hold"])],
            [thinks("Zoe"), thinks("Yara"), thinks("Amir"), thinks("Finn"), tells("At 13:00 it would still work, just. One more delay and it won’t.")],
            [wire("Amir", "Only two hours. Shall we all accept?", clock="09:18", pick="yes", mark="turn"),
             wire("Finn", "Finn accepts."), wire("Yara", "Yara says okay."), wire("Zoe", "Zoe accepts."),
             event("All four have accepted. The money stays with the airline.", clock="09:25", prop=board(("13:00", "Houston", "accepted", "soft"), ("12:15", "Houston", "2 seats left", "soft"), note="Money back: closed", open=False)),
             event("The airline: the 13:00 now leaves at 17:30.", clock="11:40", storm=2, prop=board(("17:30", "Houston", "was 13:00", "bad"), ("12:15", "Houston", "sold out", "bad"), note="Money back: closed", open=False))],
            [says("Zoe", "Then I miss the whole dinner.", told=["Zoe"]), ends("They land at 20:50. The keys are gone, and so is the dinner.", False, clock="20:50", fly=["old"], go=True)],
            [back("turn", "Back to 09:18. The money can still be had."),
             asks("Zoe", "Before you accept: what is the latest you can land?", clock="09:19"), says("Zoe", "17:00. Dinner is at 18:00.", told=["Zoe"]),
             asks("Yara", "And you?"), says("Yara", "I have to get the keys by 17:00.", told=["Yara"]),
             wire("Amir", "Amir and Finn can be late. Zoe and Yara should have the two seats.", pick="hold", told=["Amir", "Finn"]),
             buys("Zoe", "other", clock="09:27"), buys("Yara", "other", prop=board(("13:00", "Houston", "was 11:00", "soft"), ("12:15", "Houston", "Zoe, Yara", "good"), note="Money back: open", open=True)),
             event("The airline: the 13:00 now leaves at 17:30.", clock="11:40", storm=2, prop=board(("17:30", "Houston", "was 13:00", "soft"), ("12:15", "Houston", "on time", "good"), note="Money back: open", open=True)),
             ends("The second delay hits the two who don’t mind.", True, clock="20:50", fly=["other", "old"], go=True)],
        ],
    },
    {
        "kind": "ride", "title": "One van for four landings", "route": ("", "DEN"), "map": "us",
        "homes": {"Kira": "PHX", "Jack": "MSP", "Lena": "DFW", "Marco": "SAN"},
        "hook": "Each flight is good for the one who takes it. Only side by side do they show who sits at the airport all day.",
        "trap": "Four assistants each find the best flight for their own friend, and nobody puts the four landings next to each other.",
        "friends": {
            "Kira": ("bun rose", "I like to arrive early.", ["An hour at an airport, at most", "After that I get grumpy"]),
            "Jack": ("beard teal", "Mornings are best.", ["Waiting is okay", "Half a day of it isn’t"]),
            "Lena": ("long amber", "Around noon, please.", ["I work until ten"]),
            "Marco": ("short violet", "I found a cheap one!", ["Lands at 16:40, saves $40", "Should I mention the hour?"]),
        },
        "plans": {
            "own": ("Everybody’s own favourite", {"Kira": 25, "Jack": 34, "Lena": 58, "Marco": 96}),
            "side": ("Landings side by side", {"Kira": 82, "Jack": 85, "Lena": 90, "Marco": 74}),
        },
        "flights": {"Kira": ("PHX", -1), "Jack": ("MSP", 1), "Lena": ("DFW", 1), "Marco": ("SAN", 1)},
        "steps": [
            [tells("Four friends in four cities, one cabin near Denver, one van. It leaves when the last of them has landed.", clock="12:00", fly=["Kira", "Jack", "Lena", "Marco"],
                   prop=axis("At Denver airport", 9, 18, [lane("Kira"), lane("Jack"), lane("Lena"), lane("Marco")])),
             says("Kira", "I like to arrive early."), says("Marco", "I found a cheap one!"), tells("Four searches, four good finds.", show=["own", "side"])],
            [thinks("Marco"), thinks("Kira"), thinks("Jack"), thinks("Lena"), tells("Marco’s $40 cost the others most of a day. None of them knows yet.")],
            [asks("Kira", "The 10:20 landing is the best one for you. Shall I book it?", clock="12:08", pick="own", mark="turn"), says("Kira", "Perfect."),
             buys("Kira", "Kira", prop=axis("At Denver airport", 9, 18, [lane("Kira", mark=10.33), lane("Jack"), lane("Lena"), lane("Marco")])),
             buys("Jack", "Jack", prop=axis("At Denver airport", 9, 18, [lane("Kira", mark=10.33), lane("Jack", mark=11.08), lane("Lena"), lane("Marco")])),
             buys("Lena", "Lena", prop=axis("At Denver airport", 9, 18, [lane("Kira", mark=10.33), lane("Jack", mark=11.08), lane("Lena", mark=13.17), lane("Marco")]), clock="12:19"),
             buys("Marco", "Marco", prop=axis("At Denver airport", 9, 18, [lane("Kira", mark=10.33), lane("Jack", mark=11.08), lane("Lena", mark=13.17), lane("Marco", mark=16.67)])),
             wire("Marco", "Everybody is booked. See you at the van!")],
            [event("The van leaves at 16:40. Kira has been waiting for six hours and twenty minutes.", clock="16:40", fly=["Kira", "Jack", "Lena", "Marco"], go=True,
                   prop=axis("At Denver airport", 9, 18, [lane("Kira", (10.33, 16.67, "bad", "6 h 20"), mark=10.33), lane("Jack", (11.08, 16.67, "bad", "5 h 35"), mark=11.08), lane("Lena", (13.17, 16.67, "bad", "3 h 30"), mark=13.17), lane("Marco", mark=16.67)], line=[16.67, "van"])),
             ends("Four good flights, and three friends badly served.", False)],
            [back("turn", "Back to 12:08. First the landings, then the tickets."),
             wire("Kira", "The van waits for the last one. When does everybody land?", clock="12:09"),
             wire("Marco", "Marco was looking at 16:40. There is a 13:35 for $40 more.", told=["Marco"]), wire("Jack", "Jack can land at 13:05.", told=["Jack"]), wire("Lena", "Lena lands at 13:10.", told=["Lena"]),
             asks("Kira", "If you land at 12:40, you wait 55 minutes. Is that all right?"), says("Kira", "That’s one coffee. Yes.", told=["Kira"], pick="side"),
             event("All four are booked for the same hour.", clock="12:21", tickets={"Kira": "Kira", "Jack": "Jack", "Lena": "Lena", "Marco": "Marco"},
                   prop=axis("At Denver airport", 9, 18, [lane("Kira", mark=12.67), lane("Jack", mark=13.08), lane("Lena", mark=13.17), lane("Marco", mark=13.58)])),
             event("The van leaves at 13:35.", clock="13:35", fly=["Kira", "Jack", "Lena", "Marco"], go=True,
                   prop=axis("At Denver airport", 9, 18, [lane("Kira", (12.67, 13.58, "good", "55 min"), mark=12.67), lane("Jack", (13.08, 13.58, "good", "30"), mark=13.08), lane("Lena", (13.17, 13.58, "good", "25"), mark=13.17), lane("Marco", mark=13.58)], line=[13.58, "van"])),
             ends("Marco pays $40 more, and nobody loses a day.", True)],
        ],
    },
    {
        "kind": "connecting", "title": "Fifty minutes in Atlanta", "route": ("DCA", "MIA"), "map": "east", "via": {"atl": "ATL", "clt": "CLT"},
        "hook": "Two ways to Miami, each with one seat at the lowest fare. Credits, budgets and a slow walker pull in different directions.",
        "trap": "The route is picked by its fare alone, and the lowest fare goes to somebody who doesn’t need it.",
        "friends": {
            "Ivo": ("short teal", "Whatever is cheapest.", ["I’m quick with my card", "$30 more wouldn’t hurt"]),
            "Paul": ("beard violet", "Cheap is good.", ["$160 is my limit", "Only the lowest fare fits"]),
            "Mina": ("long amber", "Atlanta or Charlotte, fine.", ["$120 credit, but only with", "the airline via Charlotte"]),
            "Dora": ("bob rose", "I’ll manage.", ["My foot is in a cast", "I need an hour to change"]),
        },
        "plans": {
            "atl": ("Via Atlanta, Ivo first", {"Ivo": 96, "Paul": 40, "Mina": 72, "Dora": 18}),
            "clt": ("Via Charlotte, Paul first", {"Ivo": 80, "Paul": 86, "Mina": 92, "Dora": 89}),
        },
        "flights": {"atl": ("via ATL", -1), "clt": ("via CLT", 1)},
        "steps": [
            [tells("Washington to Miami, with one change of planes: in Atlanta or in Charlotte.", clock="14:00", fly=["atl", "clt"],
                   prop=axis("Time to change planes", 9, 15, [lane("via ATL", (9, 10.75, "plane", ""), (10.75, 11.58, "soft", "50 min"), (11.58, 13.5, "plane", "")), lane("via CLT", (9.5, 10.9, "plane", ""), (10.9, 12.4, "soft", "90 min"), (12.4, 14.5, "plane", ""))])),
             says("Ivo", "Whatever is cheapest."), says("Dora", "I’ll manage."),
             tells("Each route has one seat at the lowest fare. After that it is $30 more.", show=["atl", "clt"])],
            [thinks("Dora", prop=axis("Time to change planes", 9, 15, [lane("via ATL", (9, 10.75, "plane", ""), (10.75, 11.58, "bad", "50 min"), (11.58, 13.5, "plane", "")), lane("via CLT", (9.5, 10.9, "plane", ""), (10.9, 12.4, "good", "90 min"), (12.4, 14.5, "plane", ""))])),
             thinks("Paul"), thinks("Mina"), thinks("Ivo"), tells("Three reasons against Atlanta. Nobody has given one.")],
            [wire("Ivo", "Atlanta is $6 cheaper. Shall we?", clock="14:07", pick="atl", mark="turn"), wire("Mina", "Mina is fine with either."), wire("Dora", "Dora says she’ll manage."),
             buys("Ivo", "atl", "the last seat at $158", clock="14:11"),
             asks("Paul", "The fare is $188 now. All right?"), says("Paul", "Ouch. Well, if I have to.")],
            [buys("Paul", "atl", "$28 over his limit", clock="14:16"), buys("Mina", "atl", "the credit isn’t used"), buys("Dora", "atl", "50 minutes to change"),
             ends("Dora misses the second plane, and Paul is over his limit.", False, fly=["atl"], go=True)],
            [back("turn", "Back to 14:07. First the needs, then the route."),
             asks("Dora", "How much time do you need to change planes?", clock="14:08"), says("Dora", "An hour. My foot is in a cast.", told=["Dora"]),
             wire("Dora", "50 minutes in Atlanta is too short for Dora. Charlotte has 90."),
             wire("Mina", "Mina has $120 credit there. Charlotte suits her.", told=["Mina"]),
             says("Paul", "$160 at most.", told=["Paul", "Ivo"]), wire("Ivo", "Then Paul takes the lowest fare. Ivo can pay $30 more.", pick="clt"),
             buys("Paul", "clt", "the last seat at $158", clock="14:15"), buys("Mina", "clt", "$120 credit used"), buys("Dora", "clt", "90 minutes to change"), buys("Ivo", "clt", "$30 more"),
             ends("It costs $6 more on paper, and it works for everybody.", True, fly=["clt"], go=True)],
        ],
    },
    {
        "kind": "soldout", "title": "Yes to what, exactly?", "route": ("LGA", "ATL"), "map": "east",
        "hook": "The flight sells out between the yes and the payment. A yes to one flight is no yes to the next.",
        "trap": "The old yes is used for the new flight, and the friend hears about it afterwards.",
        "friends": {
            "Nils": ("beard teal", "The 10:15, yes!", ["Done with it in a minute"]),
            "Cleo": ("curly amber", "Go for the 10:15.", ["Wants to be there for lunch"]),
            "Eva": ("bun rose", "Yes to the 10:15.", ["The flat’s key is handed over", "at 15:00, and not later"]),
            "Orla": ("bob violet", "Yes, for $140.", ["I said yes to $140", "$175 is okay, if you ask me"]),
        },
        "plans": {
            "old": ("The cheapest one left", {"Nils": 92, "Cleo": 90, "Eva": 21, "Orla": 61}),
            "new": ("A new question", {"Nils": 92, "Cleo": 90, "Eva": 88, "Orla": 72}),
        },
        "flights": {"ten": ("10:15", -1), "eleven": ("11:40", 1), "three": ("15:20", 2)},
        "steps": [
            [tells("New York to Atlanta at 10:15. All four have said yes to their card.", clock="13:30", fly=["ten"], prop=board(("10:15", "Atlanta", "$140", "good"), ("11:40", "Atlanta", "$175", "soft"), ("15:20", "Atlanta", "$132", "soft"))),
             says("Eva", "Yes to the 10:15."), says("Orla", "Yes, for $140."), buys("Nils", "ten", clock="13:36"), buys("Cleo", "ten"),
             event("The shop: the 10:15 is sold out.", clock="13:38", fly=["ten", "eleven", "three"], show=["old", "new"], prop=board(("10:15", "Atlanta", "SOLD OUT", "bad"), ("11:40", "Atlanta", "$175", "soft"), ("15:20", "Atlanta", "$132", "soft")))],
            [thinks("Eva"), thinks("Orla"), thinks("Cleo"), thinks("Nils"), tells("Two tickets stand. Two friends have said yes to something that no longer exists.")],
            [wire("Nils", "Nils and Cleo have their tickets. What about Eva and Orla?", clock="13:41", mark="turn"),
             wire("Eva", "The 15:20 is the cheapest one left. They said yes already, so I’ll take it.", pick="old"),
             buys("Eva", "three", clock="13:44"), buys("Orla", "three")],
            [asks("Eva", "The 10:15 was gone. You’re on the 15:20, and it is even cheaper!"), says("Eva", "The key is handed over at 15:00. I can’t get in!", told=["Eva"]),
             ends("Four tickets. One of them for a flight its owner never agreed to.", False, fly=["ten", "three"], go=True)],
            [back("turn", "Back to 13:41. New flight, new question."),
             wire("Nils", "The first two tickets stand, I have checked. The other two need a new yes.", clock="13:42"),
             asks("Eva", "The 10:15 is gone. There is 11:40 for $175 or 15:20 for $132. What would each mean for you?"), says("Eva", "The 11:40. I have to be there before 15:00 for the key.", told=["Eva"]),
             asks("Orla", "The 11:40 costs $35 more than what you agreed to. Is that okay?"), says("Orla", "Thanks for asking. Yes, with Eva.", told=["Orla"], pick="new"),
             buys("Eva", "eleven", clock="13:49"), buys("Orla", "eleven"),
             ends("Two flights, 85 minutes apart, and a yes for each of them.", True, fly=["ten", "eleven"], go=True)],
        ],
    },
]
