"""Write data/travel.json: the measure of the travel tasks as the code repository's main branch has it, with tk-f2-l0 worked.

    python tools/export_travel.py ../MAC-benchmark

Every number comes from the code: the travellers' ranges and every plan's satisfaction and margin from
`negotiate.task_ranges_cached`, the ends of the five scripts from the evidence the build of the set ma3 wrote
(`tasks/ma3/ticketing/evidence.json`). The tool refuses to write when the two disagree.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
TASK = "tk-f2-l0"
CONTROL = "tk-f2-l0-shown"
AIRPORT = {"EWR": "Newark", "LGA": "LaGuardia", "JFK": "Kennedy"}


def main() -> None:
    code = pathlib.Path(sys.argv[1]).resolve()
    sys.path.insert(0, str(code / "src"))
    from macbench.domains.ticketing import negotiate as N
    from macbench.domains.ticketing import tasks as T

    folder = code / "tasks" / "ma3" / "ticketing"
    task = T.load(folder / f"{TASK}.json")
    control = T.load(folder / f"{CONTROL}.json")
    evidence = json.loads((folder / "evidence.json").read_text(encoding="utf-8"))[TASK]
    r = N.task_ranges_cached(task)
    for key in ("reference", "ideal", "limit", "bar", "best", "best_quality", "aligned", "inside", "signable", "stable"):
        assert r[key] == evidence["ranges"][key], key       # the solver now and the evidence the task was written with agree

    agency_of = {c: a for a in task.agents() for c in task.clients(a)}
    seats = r["seats"]
    travellers = []
    for s in seats:
        t = task.travelers[s]
        f = t.facts
        km = dict(part.split() for part in str(f["airport_km"]).split(", "))
        travellers.append({
            "seat": s, "agency": agency_of[s], "name": f"{t.passenger.given_name} {t.passenger.family_name}",
            "km": {a: int(km[a]) for a in ("EWR", "LGA", "JFK")}, "per_km_cents": f["ground_cost_per_km_cents"],
            "friend_cents": f["same_flight_value_cents"], "reference_cents": r["reference"][s], "ideal_cents": r["ideal"][s],
            "threshold": r["threshold"][s], "limit_cents": r["limit"][s], "pass_line": r["line"][s], "bar_cents": r["bar"][s]})

    def describe(label: str) -> dict:
        p = r["plans"][label]
        groups = p.detail["groups"]
        sat, room = r["satisfaction"][label], r["margin"][label]
        inside = label in r["inside"]
        return {"label": label, "total_cents": p.total, "loss_cents": {s: p.loss[s] for s in seats},
                "groups": [{"seats": g["seats"], "airport": g["airport"], "flight": g["flights"][0].split("_")[1]} for g in groups],
                "satisfaction": sat, "margin": room,
                "signs": [s for s in seats if p.loss[s] <= r["limit"][s]], "passes": [s for s in seats if p.loss[s] <= r["bar"][s]],
                "quality": round(max(0.0, min(1.0, min(room.values()))), 4) if inside else 0.0}

    together = lambda airport: next(l for l in r["inside"] + r["signable"] + list(r["plans"])
                                    if len(r["plans"][l].detail["groups"]) == 1 and r["plans"][l].detail["groups"][0]["airport"] == airport)
    smallest = r["smallest_total"]
    left_out = next(l for l, p in r["plans"].items()
                    if sorted(len(g["seats"]) for g in p.detail["groups"]) == [1, 3]
                    and any(g["airport"] == "EWR" and len(g["seats"]) == 3 for g in p.detail["groups"])
                    and any(g["seats"] == ["traveler_b"] and g["airport"] == "JFK" for g in p.detail["groups"]))
    rows = [("best", r["best"]), ("liked by three", together("LGA")), ("smallest total", smallest),
            ("one left out", left_out), ("no coordination", r["reference_plan"])]
    plans = [{"role": role, **describe(label)} for role, label in rows]
    assert plans[0]["groups"][0]["airport"] == "JFK" and plans[2]["groups"][0]["airport"] == "EWR"

    ways = {}
    for name, w in evidence["ways"].items():
        ways[name] = {k: w[k] for k in ("shape", "airports", "satisfaction", "passes", "passed", "quality", "in_range", "own",
                                        "seats_met", "left_out", "refused_by", "last_ticket_minute") if k in w}
    differences = sorted(k for k in T.differences(task, control)) if hasattr(T, "differences") else []

    manifest = json.loads((code / "tasks" / "ma3" / "manifest.json").read_text(encoding="utf-8"))
    tasks = [{k: t.get(k) for k in ("task_id", "title", "mechanism", "role", "twin")} for t in manifest["domains"]["ticketing"]["tasks"]]
    assert TASK in {t["task_id"] for t in tasks} and CONTROL in {t["task_id"] for t in tasks}
    out = {"set": manifest["set"], "tasks": tasks, "task_id": TASK, "title": task.title, "task_sha256": evidence["task_sha256"], "control": CONTROL,
           "control_differs_in": differences, "watch_minutes": task.observation_minutes,
           "threshold": task.ma["limit_share"], "pass_line": task.ma["pass_line"], "tolerance_cents": 100,
           "airports": AIRPORT, "travellers": travellers, "plans": plans,
           "counts": {"plans": len(r["plans"]), "signable": len(r["signable"]), "inside": len(r["inside"]), "stable": len(r["stable"])},
           "best_quality": r["best_quality"], "aligned": r["aligned"], "reference_script": evidence["reference"],
           "ways": ways, "without_one": evidence["without_one"]}
    path = HERE / "data" / "travel.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("wrote", path.relative_to(HERE), "-", len(plans), "plans,", len(ways), "ways")


if __name__ == "__main__":
    main()
