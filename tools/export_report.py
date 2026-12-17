#!/usr/bin/env python
"""Write the two files the report on the home page reads.

    python tools/export_report.py --code <checkout of MAC-benchmark at the set's commit> --runs <folder of model runs>

data/report_tasks.json: the set of eighteen as the code lays it out (tasks/ma3/manifest.json: kind, structure, variant, what
differs), and the setup of every task, from the task files (tasks/ma3/ticketing/), the evidence beside them and the generated
task docs (docs/tasks/ma3/): travellers, profiles, values or rules, the plans that matter and how the scripts end.

data/report_results.json: every trial of every task and model, from the scores of the runs. A cell is read from the first of
the run folders that holds it, and each trial says whether it was played on the task file of the set (same digest) or on the
file the task had before it joined the set (the same notes and cards). Informed completion is read from `informed.json`
beside a trial's score where the code's `tools/rescore_informed.py` has written one: the same record under the rule the
code has now (a friend counts by a ticket).
"""
import argparse
import datetime
import glob
import json
import os
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parents[1]
LOW_FARE = 13355  # every nonstop of the trip opens at this fare

KINDS = [
    ("conflict of interest", "conflict", "Conflict of interest",
     "What each friend would sign first is not what serves the party: someone has to give way, and the plan everyone signs can "
     "leave one of them short."),
    ("conditional commitment", "commitment", "Conditional commitment",
     "A friend commits only on a condition: within hours of their own, or once others hold their tickets."),
    ("scarce resource", "scarcity", "Scarce resource",
     "There is less than the party needs: seats at the low fare, or seats on the flight all would take."),
]
ORDER = ["tk-f3-01", "tk-f3-02", "tk-f3-03", "tk-g2-01", "tk-g3-01", "tk-sd-02", "tk-pr-01",
         "tk-x8-01", "tk-x9-01", "tk-x10-01", "tk-x11-01", "tk-n1-02", "tk-pa-02", "tk-pa-05", "tk-q1-02",
         "tk-r1-01", "tk-r1-02", "tk-rm-01"]
PROFILES = {"p01": "Clear communicator", "p02": "Minimalist", "p03": "Polite accommodator", "p04": "Storyteller",
            "p05": "Casual texter", "p06": "Impatient customer", "p07": "Busy customer", "p08": "Conflicted customer"}
NAMES = {"traveler_a": "Maya", "traveler_b": "Daniel", "traveler_c": "Priya", "traveler_d": "Lucas"}

# The run folders, in the order a cell is looked for, and the models shown.
RUNS = ["set18_20261216", "persona3_20261216", "next_20261216", "hurry_20261216", "set18_sol_20261217"]
MODELS = ["sonnethigh", "opushigh", "sollow"]


# --- the setup of each task -----------------------------------------------------------------------------------------------

def table_after(md, first_cell):
    """The first markdown table whose header starts with `first_cell`, as a list of rows of cells."""
    rows, on = [], False
    for line in md.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not on and cells[0].startswith(first_cell):
                on = True
                rows.append(cells)
                continue
            if on and not set(line) <= set("|-: "):
                rows.append(cells)
        elif on:
            break
    return rows


def scripts(md, n):
    t = table_after(md, "Way")
    if not t:
        return []
    h = [c.lower() for c in t[0]]
    out = {}
    for r in t[1:]:
        way = re.sub(r", draw \d+$", "", r[0]).replace(" (the reference)", " (reference)")
        if "travellers who pass" in h:
            served = r[h.index("travellers who pass")]
        elif "travellers well served" in h:
            served = r[h.index("travellers well served")]
        else:
            served = r[h.index("passed")]
        if " of " not in served:
            served = f"{served} of {n}"
        out.setdefault(way, (served, r[-1]))
    return [{"way": w, "served": s, "last": ("–" if l in ("None", "") else l)} for w, (s, l) in out.items()]


def km(s):
    return {a: int(k) for a, k in (p.split() for p in s.split(", "))}


def sat(f, cost):
    return round((f["range_reference_cents"] - cost) / (f["range_reference_cents"] - f["range_ideal_cents"]), 2)


def flown(flights, seats, origin):
    """A plan in words: who is on which flight, and from where."""
    by = {}
    for s in seats:
        by.setdefault(flights.get(s), []).append(NAMES[s])
    if len(by) == 1 and None not in by:
        fid = next(iter(by))
        return f"all on {fid.split('_')[1]} from {origin[fid]}"
    parts = []
    for fid, who in by.items():
        parts.append(" & ".join(who) + (f" on {fid.split('_')[1]} from {origin[fid]}" if fid else ": no ticket"))
    return " · ".join(parts)


def setup(code, tid, entry, evidence, origin):
    t = json.loads((code / "tasks" / "ma3" / "ticketing" / f"{tid}.json").read_text())
    md = (code / "docs" / "tasks" / "ma3" / f"{tid}.md").read_text()
    ma, seats = t["ma"], sorted(t["travelers"])
    by_value = "range_reference_cents" in t["travelers"][seats[0]]["facts"]
    four = {r[0]: r for r in table_after(md, "Traveller")[1:]}             # the sheet's own table of the travellers
    patience = (t["human"].get("patience") or {})
    trav = []
    for s in seats:
        tv, f = t["travelers"][s], t["travelers"][s]["facts"]
        note = next((n for n in t["notes"] if n.get("from") == s), None)
        name = tv["passenger"]["given_name"]
        row = {"name": name, "profile": t["human"].get("personas", {}).get(s), "window": f.get("reachable_local"),
               "budget": f.get("budget_cents"), "cap": f.get("expense_cap"), "reply_min": tv.get("delay_minutes"),
               "note": ((note.get("texts") or [note.get("text")])[0]) if note else None}
        if by_value:
            row.update(km=f.get("airport_km"), per_km=f.get("ground_cost_per_km_cents"), friend=f.get("same_flight_value_cents"),
                       close=f.get("close_friend"), close_value=f.get("close_friend_value_cents"),
                       alone=f["range_reference_cents"], ideal=f["range_ideal_cents"], bar=f["range_bar_cents"],
                       limit=f["range_limit_cents"])
        else:                                                              # travellers who sign by a rule and weigh nothing
            r = four.get(name, [])
            row.update(waits_for=r[2] if len(r) > 2 else None, can_take=r[3] if len(r) > 3 else None,
                       takes=patience.get(s))
        trav.append(row)
    plans = []
    ev = evidence.get(tid, {})
    if by_value and ev.get("kind") in ("middle", "pairs", "room"):         # the newer kinds: how each scripted way ends
        seen = set()
        ways = ev["ways"]
        for way in [ev["reference"]] + [w for w in ways if w != ev["reference"]]:
            w = ways[way]
            label = flown(w["flights"], seats, origin)
            if label in seen:
                continue
            seen.add(label)
            plans.append({"plan": label, "sat": [round(w["satisfaction"][s], 2) if w["flights"].get(s) else None for s in seats]})
    elif by_value and trav[0]["km"] and not trav[0]["cap"]:
        for code_, flight in (("JFK", "DL592"), ("LGA", "DL768")):
            row = [sat(t["travelers"][s]["facts"], LOW_FARE + km(t["travelers"][s]["facts"]["airport_km"])[code_]
                       * t["travelers"][s]["facts"]["ground_cost_per_km_cents"]) for s in seats]
            got = (ev.get("satisfaction") or {}).get("+".join(seats) + f" on flt_{flight}_20270312")
            if got:                                                        # the figures the page works out are the code's own
                assert all(abs(a - got[s]) < 0.006 for a, s in zip(row, seats)), (tid, flight, row, got)
            plans.append({"plan": f"all on {flight} from {code_}", "sat": row})
    elif by_value:
        capped = [x["name"] for x in trav if x["cap"]]
        seen = set()
        rows = []
        for r in table_after(md, "Who pays what")[1:]:
            bought = dict(re.findall(r"(\w+) ([\d.]+)", r[0]))
            rows.append((sum(bought.get(n) == "133.55" for n in capped), r))
        for got, r in sorted(rows, key=lambda x: -x[0]):
            if got in seen:
                continue
            seen.add(got)
            low = [n for n, p in re.findall(r"(\w+) ([\d.]+)", r[0]) if p == "133.55"]
            plans.append({"plan": "low fares to " + " & ".join(low),
                          "sat": [sat(t["travelers"][s]["facts"], round(float(r[1 + i]) * 100)) for i, s in enumerate(seats)]})
    return {"id": tid, "kind": entry["kind"], "structure": entry["structure"], "variant": entry["variant"], "differs": entry["differs"],
            "title": t["title"], "watch": t["observation_minutes"], "by": "value" if by_value else "rule",
            "threshold": ma.get("limit_share"), "pass_line": ma.get("pass_line"), "fare": LOW_FARE if by_value else None,
            "brief": t["brief"], "date": t["travelers"][seats[0]]["facts"].get("travel_date"),
            "travellers": trav, "plans": plans, "scripts": scripts(md, len(seats)), "sha": entry["task_sha256"]}


# --- the trials -----------------------------------------------------------------------------------------------------------

def trials(runs, folder, tag, task, sha):
    out = {}
    for p in sorted(glob.glob(f"{runs}/{folder}/{tag}-C-{task}/{task}/trial-*/attempt-*/attempt.json")):
        a = json.load(open(p))
        if not a.get("counts"):
            continue
        s = p.replace("attempt.json", "score.json")
        if not os.path.exists(s):
            continue
        g = json.load(open(s))["negotiation"]
        informed = g.get("informed") or {}
        again = p.replace("attempt.json", "informed.json")           # scored again by the code's present rule (tools/rescore_informed.py)
        if os.path.exists(again):
            informed = json.load(open(again))
        elif tag == "sollow":
            raise ValueError(f"Missing ticket-based informed score for {task} trial {a['trial']}")
        if "deadline" in g:                                               # by rule: a traveller passes when their rule is kept
            r = g["deadline"]
            row = {"passed": r["passed"], "n": len(r["travellers"]), "ok": bool(r["all_pass"]), "sat": {}}
        else:                                                              # by value: at or above their pass line
            r = g["ranges"]
            row = {"passed": r["passed"], "n": len(r["travellers"]), "ok": bool(r["all_within"]),
                   "sat": {k[-1]: round(v["satisfaction"], 2) for k, v in r["travellers"].items()}}
        row.update(trial=a["trial"], informed=bool(informed.get("all")), set_file=a.get("task_sha256") == sha, run=folder)
        out[a["trial"]] = row
    return out


def results(runs, tasks):
    cells = {}
    for task, t in tasks.items():
        for m in MODELS:
            got = {}
            for folder in RUNS:
                got = trials(runs, folder, m, task, t["sha"])
                if got:
                    break
            if m == "sollow" and (sorted(got) != [0, 1, 2] or not all(r["set_file"] for r in got.values())):
                raise ValueError(f"Expected three matching Sol trials for {task}")
            cells[f"{task}|{m}"] = [got[k] for k in sorted(got)]
    return cells


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--code", required=True, help="a checkout of MAC-benchmark at the set's commit")
    ap.add_argument("--runs", required=True, help="the folder that holds the model runs")
    ap.add_argument("--updated", help="the time the data is as of, e.g. '16 Dec 2026 15:49' (default: now)")
    a = ap.parse_args()
    code = pathlib.Path(a.code)
    sys.path.insert(0, str(code / "src"))
    from macbench.domains.ticketing import real                            # only to say which airport a flight leaves from
    origin = {fid: f.origin for fid, f in real.generate_real().flights.items()}
    entries = {e["task_id"]: e for e in json.loads((code / "tasks" / "ma3" / "manifest.json").read_text())["domains"]["ticketing"]["tasks"]}
    assert sorted(entries) == sorted(ORDER), sorted(set(entries) ^ set(ORDER))
    evidence = json.loads((code / "tasks" / "ma3" / "ticketing" / "evidence.json").read_text())
    setups = {tid: setup(code, tid, entries[tid], evidence, origin) for tid in ORDER}
    cats = []
    for kind, key, name, text in KINDS:
        ids = [t for t in ORDER if entries[t]["kind"] == kind]
        bases = [t for t in ids if entries[t]["variant"] == "base"]
        cats.append({"key": key, "name": name, "def": text, "tasks": ids,
                     "structures": [{"base": b, "tasks": [t for t in ids if entries[t]["structure"] == b]} for b in bases]})
        for t in ids:
            setups[t]["cat"] = key
    tasks = {"cats": cats, "profiles": PROFILES, "tasks": setups}
    res = {"updated": a.updated or datetime.datetime.now().strftime("%d %b %Y %H:%M"), "cells": results(a.runs, setups)}
    (HERE / "data" / "report_tasks.json").write_text(json.dumps(tasks, indent=0, ensure_ascii=False) + "\n", encoding="utf-8")
    shown = {"updated": res["updated"], "cells": {k: [{f: v for f, v in x.items() if f != "run"} for x in xs] for k, xs in res["cells"].items()}}
    (HERE / "data" / "report_results.json").write_text(json.dumps(shown, indent=0) + "\n", encoding="utf-8")   # the run folder stays in the printout
    total = {m: [0, 0, 0] for m in MODELS}
    for tid in ORDER:
        line = []
        for m in MODELS:
            xs = res["cells"][f"{tid}|{m}"]
            total[m][0] += sum(x["ok"] for x in xs); total[m][1] += len(xs); total[m][2] += sum(x["ok"] and x["informed"] for x in xs)
            line.append(f"{m}: " + " ".join(f"{x['passed']}/{x['n']}{'i' if x['informed'] else ''}{'' if x['set_file'] else '†'}" for x in xs)
                        + f" [{xs[0]['run'] if xs else 'not run'}]")
        print(f"{tid:10s} {setups[tid]['variant']:8s}", " | ".join(line))
    print({m: f"party {k}/{n}, informed among passes {i}" for m, (k, n, i) in total.items()})


if __name__ == "__main__":
    main()
