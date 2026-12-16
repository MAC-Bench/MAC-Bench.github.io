#!/usr/bin/env python
"""Write data/personas.json, which the report's persona card reads: how a traveller's note comes about, one axis at a time.

    PYTHONPATH=<code>/src python tools/export_personas.py --code <checkout of MAC-benchmark with the bank of wishes>

For each traveller of the four friends, each of the eight representative profiles and three episodes, the note after each of
the six steps of the code (`profiles.STEPS`: register, opening, candour, draw, warmth, care), as the code's
`profiles.layers` gives it; the bank of natural sentences by topic, strength and register; for every sentence of the bank in
a note, the cell it was drawn from; and what the traveller says in the episode. The last step of every note is checked to be
the note the code's traveller writes. Texts are stored once and referred to by number.
"""
import argparse
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parents[1]
DRAWS = (0, 1, 2)
NAMES = {"traveler_a": "Maya", "traveler_b": "Daniel", "traveler_c": "Priya", "traveler_d": "Lucas"}
STEP_TEXT = {
    "register": ("Register", "wording", "Which sentences: the terse, plain or chatty ones of the bank, and the facts as a list or in sentences. "
                 "Every unit is here, and every wish as strongly as it is held."),
    "opening": ("Opening", "content", "Which units the note holds: the trip and the distances; then the wishes; then the budget and how much they ask for."),
    "candour": ("Candour", "content", "How strongly the strongest wish is put: as held, one strength lighter, or the other way round."),
    "draw": ("Draw", "wording", "Which sentence of each cell of the bank, and which customer's sentence for each fact: picked by the episode's number."),
    "warmth": ("Warmth", "surface", "A greeting and thanks, as often as the donor did; a brisk traveller asks for few questions."),
    "care": ("Care", "surface", "The donor's habits: lower case, no final stop, no apostrophes, casual forms, a misspelling. "
             "Never on a word that carries a strength, or on a name."),
}
KINDS = {"wording": "Which words", "content": "What is said", "surface": "How it looks"}
TOPIC = {"ride": "a short ride to the airport", "company": "company on the flight", "asks": "how much better than booking alone"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", required=True)
    code = pathlib.Path(ap.parse_args().code).resolve()
    sys.path.insert(0, str(code / "src"))
    from macbench.domains.ticketing import human as H, ma3, manner as M, profiles as P, tasks as T

    bank = M.material(M.WISHES)
    cells = {}
    for x in bank["sentences"]:
        cells.setdefault(x["topic"], {}).setdefault(str(x["strength"]), {}).setdefault(x["register"], []).append(x["text"])
    texts, index = [], {}

    def ref(text: str) -> int:
        if text not in index:
            index[text] = len(texts)
            texts.append(text)
        return index[text]

    def cell_of(tag: str, text: str, name: str):
        topic = {"wish:ride": "ride", "wish:company": "company", "asks": "asks"}.get(tag)
        if not topic:
            return None
        for x in bank["sentences"]:
            forms = {x["text"].format(name=name), (x.get("one") or x["text"]).format(name=name)}
            if x["topic"] == topic and text in forms:
                return [topic, x["strength"], x["register"], cells[topic][str(x["strength"])][x["register"]].index(x["text"])]
        raise SystemExit(f"a sentence of a note is not in the bank: {text}")

    base = ma3.TK_F3_L3
    notes = {}
    core = "I accept prop_0001 and authorise 133.55 dollars for it."
    for seat, name in NAMES.items():
        for key in P.FIRST:
            others = {s: "p01" for s in base.travelers}
            task = P.variant(base, {**others, seat: key}, f"site-{key}", "site-persona-card", style=P.SET_STYLE)
            person, facts = H.of(task), task.travelers[seat].facts
            note = next(n for n in task.notes if n["from"] == seat)
            spec = P.profile(person, seat)
            for draw in DRAWS:
                how = T.manners(task, draw)[seat]
                steps = P.layers(note, facts, person, how)
                assert steps[-1]["text"] == T.drawn(task, draw).notes[[n["from"] for n in task.notes].index(seat)]["text"]
                friends = H.friends_of(facts)
                asked, _ = P.answer(["ground_cost_per_km_cents", "budget_cents"][:spec.slots], facts, spec, how, spec.slots < 2)
                donor = M.donor_of(how["donor"])
                notes[f"{seat}|{key}|{draw}"] = {
                    "on": how["on"],
                    "donor": {"source": donor["source"], "rates": {k: round(v, 2) for k, v in donor["rates"].items()}},
                    "steps": [[[tag, ref(text)] for tag, text in s["parts"]] for s in steps[:-1]] + [ref(steps[-1]["text"])],
                    "held": {tag: cell_of(tag, text, friends) for tag, text in steps[0]["parts"] if cell_of(tag, text, friends)},
                    "said": {tag: cell_of(tag, text, friends) for tag, text in steps[-2]["parts"] if cell_of(tag, text, friends)},
                    "episode": {"asked": ref(asked),
                                "glad": ref(M.reply("accept", core, how, "prop_0001", "glad", spec.voice, friends, None)),
                                "willing": ref(M.reply("accept", core, how, "prop_0001", "willing", spec.voice, friends, "ride")),
                                "feedback": ref(M.feedback("willing", "ride", how, friends, "prop_0001"))},
                }
    out = {
        "about": "How a traveller's note comes about in the benchmark's set (style 3), one axis at a time. Written by tools/export_personas.py from the code.",
        "steps": [{"id": s, "title": STEP_TEXT[s][0], "kind": STEP_TEXT[s][1], "does": STEP_TEXT[s][2]} for s in P.STEPS],
        "kinds": KINDS,
        "travellers": [{"seat": s, "name": n, "km": base.travelers[s].facts["airport_km"]} for s, n in NAMES.items()],
        "profiles": [{"id": k, "name": P.CATALOGUE[k].name, "levels": P.CATALOGUE[k].levels(),
                      "slots": P.CATALOGUE[k].slots, "delay": P.CATALOGUE[k].delay, "contacts": P.CATALOGUE[k].contacts} for k in P.FIRST],
        "topics": TOPIC, "bank": cells, "counts": {t: {s: {g: len(v) for g, v in r.items()} for s, r in d.items()} for t, d in cells.items()},
        "calibration": [m for m in bank["calibration"]["markers"] if m["n"] >= 10],
        "texts": texts, "notes": notes,
    }
    path = HERE / "data" / "personas.json"
    path.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{len(notes)} notes, {len(texts)} texts, {path.stat().st_size // 1024} KB -> {path.relative_to(HERE)}")


if __name__ == "__main__":
    main()
