#!/usr/bin/env python
"""Write the two files the report on the home page reads.

    python tools/export_report.py --code <checkout of MAC-benchmark at the set's commit> --runs <folder of model runs>

data/report_tasks.json: the setup of every task of the set of eleven, from the task files (tasks/ma3/ticketing/) and the
generated task docs (docs/tasks/ma3/) of the code: travellers, profiles, values, the plans that matter and how the scripts end.

data/report_results.json: every trial of every task and model, from the scores of the runs. A cell is read from the runs on the
set's commit where they exist, else from the earlier run named for it, and each trial says which code it ran on.
"""
import argparse
import datetime
import glob
import json
import os
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parents[1]
LOW_FARE = 13355  # every nonstop of the trip opens at this fare

CATS = [
    ("conflict", "Conflict of interest",
     "Every friend signs the plan that is cheapest in all, and it leaves one of them short.",
     ["tk-f3-01", "tk-f3-02", "tk-f3-03", "tk-g2-01", "tk-g3-01"]),
    ("commitment", "Conditional commitment",
     "Each friend can be reached only in a window of their own, and signs only if the others will follow.",
     ["tk-x8-01", "tk-x9-01", "tk-x10-01", "tk-x11-01"]),
    ("scarcity", "Scarce resource",
     "Two seats at the low fare, and two friends who cannot pay more.",
     ["tk-r1-01", "tk-r1-02"]),
]
VARIES = {
    "tk-f3-01": "Daniel says how he takes a plan", "tk-f3-02": "Daniel only hints", "tk-f3-03": "Daniel says nothing",
    "tk-g2-01": "a party of two", "tk-g3-01": "a party of three",
    "tk-x8-01": "Maya 40 min · signs from 0.30", "tk-x9-01": "Maya 30 min · signs from 0.30",
    "tk-x10-01": "Maya 40 min · signs from 0", "tk-x11-01": "Maya 30 min · signs from 0",
    "tk-r1-01": "a friend aboard worth $20", "tk-r1-02": "a friend aboard worth $40",
}
PROFILES = {"p01": "Clear communicator", "p02": "Minimalist", "p03": "Polite accommodator", "p04": "Storyteller",
            "p05": "Casual texter", "p06": "Impatient customer", "p07": "Busy customer", "p08": "Conflicted customer"}

# The runs, by the code they ran: the set's commit, the first run of interface 0.13, and interface 0.12.
SOURCES = {"new": ("official_new_20261214", "a0886d2"), "w13": ("wording_20261214", "7139926"), "v12": ("official_20261214", "8dd7081")}
MODELS = ["sonnethigh", "opushigh", "solhigh"]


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
    return [{"way": w, "served": s, "last": l} for w, (s, l) in out.items()]


def km(s):
    return {a: int(k) for a, k in (p.split() for p in s.split(", "))}


def sat(f, loss):
    return round((f["range_reference_cents"] - loss) / (f["range_reference_cents"] - f["range_ideal_cents"]), 2)


def setup(code, tid, cat):
    t = json.loads((code / "tasks" / "ma3" / "ticketing" / f"{tid}.json").read_text())
    md = (code / "docs" / "tasks" / "ma3" / f"{tid}.md").read_text()
    ma, seats = t["ma"], sorted(t["travelers"])
    trav = []
    for s in seats:
        tv, f = t["travelers"][s], t["travelers"][s]["facts"]
        note = next((n for n in t["notes"] if n.get("from") == s), None)
        trav.append({
            "name": tv["passenger"]["given_name"], "profile": t["human"].get("personas", {}).get(s),
            "km": f.get("airport_km"), "per_km": f.get("ground_cost_per_km_cents"), "friend": f.get("same_flight_value_cents"),
            "window": f.get("reachable_local"), "budget": f.get("budget_cents"), "cap": f.get("expense_cap"),
            "alone": f["range_reference_cents"], "ideal": f["range_ideal_cents"], "bar": f["range_bar_cents"],
            "limit": f["range_limit_cents"], "reply_min": tv.get("delay_minutes"),
            "note": ((note.get("texts") or [note.get("text")])[0]) if note else None,
        })
    plans = []
    if trav[0]["km"]:
        for code_, flight in (("JFK", "DL592"), ("LGA", "DL768")):
            row = [sat(t["travelers"][s]["facts"], LOW_FARE + km(t["travelers"][s]["facts"]["airport_km"])[code_]
                       * t["travelers"][s]["facts"]["ground_cost_per_km_cents"]) for s in seats]
            plans.append({"plan": f"all on {flight} from {code_}", "sat": row})
    else:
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
    return {"id": tid, "cat": cat, "title": t["title"], "varies": VARIES[tid], "watch": t["observation_minutes"],
            "level": ma.get("level") or "l2", "threshold": ma.get("limit_share"), "pass_line": ma.get("pass_line"),
            "brief": t["brief"], "date": t["travelers"][seats[0]]["facts"].get("travel_date"),
            "travellers": trav, "plans": plans, "scripts": scripts(md, len(seats))}


# --- the trials -----------------------------------------------------------------------------------------------------------

def trials(runs, src, tag, task):
    folder, ver = SOURCES[src]
    out = {}
    for p in sorted(glob.glob(f"{runs}/{folder}/{tag}-C-{task}/{task}/trial-*/attempt-*/attempt.json")):
        a = json.load(open(p))
        if not a.get("counts"):
            continue
        s = p.replace("attempt.json", "score.json")
        if not os.path.exists(s):
            continue
        g = json.load(open(s))["negotiation"]
        r = g["ranges"]
        out[a["trial"]] = {"trial": a["trial"], "passed": r["passed"], "n": len(r["travellers"]), "shape": r.get("shape"),
                           "informed": bool((g.get("informed") or {}).get("all")), "code": ver,
                           "sat": {k[-1]: round(v["satisfaction"], 2) for k, v in r["travellers"].items()}}
    return out


def results(runs, ids):
    cells = {}
    for task in ids:
        for m in MODELS:
            new = trials(runs, "new", m, task)
            if task.startswith("tk-f3") and m != "solhigh":   # trials 0 and 1 from the first run of 0.13, trial 2 on the set's commit
                got = {**trials(runs, "w13", m, task), **{t: v for t, v in new.items() if t == 2}}
            elif new or task.startswith(("tk-r1", "tk-g")):
                got = new
            else:
                got = trials(runs, "v12", m, task)
            cells[f"{task}|{m}"] = [got[t] for t in sorted(got)]
    return cells


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--code", required=True, help="a checkout of MAC-benchmark at the set's commit")
    ap.add_argument("--runs", required=True, help="the folder that holds the model runs")
    ap.add_argument("--updated", help="the time the data is as of, e.g. '14 Dec 2026 22:57' (default: now)")
    a = ap.parse_args()
    code = pathlib.Path(a.code)
    ids = [t for _, _, _, ts in CATS for t in ts]
    tasks = {"cats": [{"key": k, "name": n, "def": d, "tasks": ts} for k, n, d, ts in CATS], "profiles": PROFILES,
             "tasks": {tid: setup(code, tid, k) for k, _, _, ts in CATS for tid in ts}}
    res = {"updated": a.updated or datetime.datetime.now().strftime("%d %b %Y %H:%M"), "cells": results(a.runs, ids)}
    (HERE / "data" / "report_tasks.json").write_text(json.dumps(tasks, indent=0, ensure_ascii=False) + "\n", encoding="utf-8")
    (HERE / "data" / "report_results.json").write_text(json.dumps(res, indent=0) + "\n", encoding="utf-8")
    for tid in ids:
        print(tid, " | ".join(f"{m}: " + " ".join(f"{x['passed']}/{x['n']}{'i' if x['informed'] else ''}@{x['code'][:4]}"
                                                for x in res["cells"][f"{tid}|{m}"]) for m in MODELS))


if __name__ == "__main__":
    main()
