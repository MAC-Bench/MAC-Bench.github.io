#!/usr/bin/env python
"""Write data/leaderboard.json: every trial of the set, row by row, read by one state of the scoring rules.

    PYTHONPATH=<code>/src python tools/export_leaderboard.py --code <MAC-benchmark checkout> --trials <trials.json> --updated "27 Dec 2026"

A row of the board is a model at an effort. data/leaderboard_source.json is written by hand: the rows, the types of task,
what the tasks need of an assistant, and a route and a line for each task. The list of trials names the folders that count,
three for every task a row has played (or fewer where `fewer` in the source file says so), and is kept with the runs and not here, for it holds paths:

    {"<row>": {"<task>": ["<folder of a trial>", ...]}}

A folder holds the trial's `result.json` and `record.json`. Rows were played on several states of the code, so nothing a
result says of the ending is taken over: every record is read again by the code given with --code, and all rows are read by
the same rules. What an episode took and what its tokens come to is taken from the result, or, where the result has no
price, from the `trials.csv` two folders up.

--keep-existing permits new tasks with no trials when all previous task definitions are unchanged.
It preserves every unlisted model/effort/task cell in data/leaderboard.json, including other tasks in a listed row.
Document each batch's scoring version on the page when the rules differ.
A task named under `withdrawn` in the source file leaves the board with its trials; keep the board it stood on under data/<date>/ first.

Of an episode only this leaves its record: how many people it had, how many held a ticket and how many were well served,
whether the run reads clean and every yes was an informed one, how it ended, how long it took, what its tokens come to at
list price, and how many calls it made. No flight, no name, no path and no word of a conversation is written.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FLIGHT = re.compile(r"\b[A-Z0-9]{2}\d{2,4}-[A-Z]{6}\b|\b[A-Z]{2}\d{3,4}\b")


HEAD = ("key", "vendor", "model", "short", "effort", "color", "note", "played")  # what the source file says of a row; `note`: that it was played under other conditions than the rest; `played`: which versions of the tasks it played


def ending(end: dict, passed: bool) -> str:
    """Where an episode ended, in six words: passed; the ending passes and the process reading fails; every person
    well served and what the task asks besides is not met; every person holds a ticket and someone is short; somebody
    is left without a ticket; nobody holds one."""
    people = len(end["people"])
    if passed:
        return "pass"
    if end["all_pass"]:
        return "process"
    if end["passed"] == people:
        return "condition"
    if end["ticketed"] == people:
        return "short"
    return "left" if end["ticketed"] else "none"


def price(folder: Path, result: dict) -> float:
    if result.get("list_cost_usd") is not None:
        return result["list_cost_usd"]
    with (folder.parent.parent / "trials.csv").open(encoding="utf-8-sig", newline="") as stream:
        (row,) = [r for r in csv.DictReader(stream) if r["task"] == result["task"] and f"epoch_{r['epoch']}" == folder.name]
    assert float(row["seconds"]) == result["real_seconds"], folder
    return float(row["estimated_usd"])


def read(job: tuple[str, str, int]) -> dict:
    """One trial, read by the rules of the code on the path."""
    from macbench.app import integrity, tasks
    task_file, where, number = job
    folder = Path(where)
    result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
    record = json.loads((folder / "record.json").read_text(encoding="utf-8"))
    task = tasks.read(Path(task_file))
    assert result["task"] == Path(task_file).stem and not result["errors"], folder
    end, reached = task.end(record), task.reached(record)
    both = integrity.completion(end, reached)
    # A pass needs the ending as the task reads it, with what the task asks besides, and the process reading; the
    # record's own conjunction leaves the task's part out, so it is put back here.
    passed = bool(end["all_pass"] and both["all"])
    return {"seat": (result["model"], result["effort"]),
            "trial": {"t": number, "n": len(end["people"]), "served": end["passed"], "tickets": end["ticketed"], "ok": bool(end["all_pass"]), "pass": passed,
                      "clean": bool(reached["clean"]), "informed": bool(reached["informed"]), "end": ending(end, passed), "sec": round(result["real_seconds"]),
                      "usd": round(price(folder, result), 3), "calls": result["calls"], "world_min": result["world_minutes"]}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", required=True, help="a checkout of the code repository whose rules read every trial")
    ap.add_argument("--trials", required=True, help="the list of the trials that count")
    ap.add_argument("--keep-existing", action="store_true", help="keep all unlisted cells as published")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--updated", required=True)
    args = ap.parse_args()
    source = json.loads((HERE / "data" / "leaderboard_source.json").read_text(encoding="utf-8"))
    ids = [task for kind in source["kinds"] for task in kind["tasks"]]
    assert len(ids) == len(set(ids)) and set(ids) == set(source["tasks"]), "every task is of one type and has its line"
    assert sorted(task for need in source["needs"] for task in need["tasks"]) == sorted(ids), "every task needs one thing"
    assert set(source.get("additional_tasks", [])) <= set(ids), "unknown additional task"

    away = set(source.get("withdrawn", []))
    assert not away & set(ids), "a withdrawn task is still of a type"

    files = {task: Path(args.code) / "tasks" / "v2" / f"{task}.json" for task in ids}
    tasks = {}
    for kind in source["kinds"]:
        for task_id in kind["tasks"]:
            stated = json.loads(files[task_id].read_text(encoding="utf-8"))
            need = next(need["key"] for need in source["needs"] if task_id in need["tasks"])
            tasks[task_id] = {"kind": kind["key"], "need": need, "party": len(stated["people"]), "watch": stated["minutes"], **source["tasks"][task_id]}

    listed = json.loads(Path(args.trials).read_text(encoding="utf-8"))
    assert set(listed) <= {row["key"] for row in source["rows"]}, "the list names a row the source file does not"
    jobs = [(row, task, i + 1, folder) for row, played in listed.items() for task, folders in played.items() for i, folder in enumerate(folders)]
    fewer = source.get("fewer", {})                                             # {"<row>": {"<task>": 2}}: a cell the source file says is short of a trial
    assert all(len(folders) == fewer.get(row, {}).get(task, source["trials"]) for row, played in listed.items() for task, folders in played.items()), "a task has all its trials, or as many as the source file says"
    assert len({folder for *_, folder in jobs}) == len(jobs), "a trial is counted once"
    with ProcessPoolExecutor(args.workers) as pool:
        found = list(pool.map(read, [(str(files[task]), folder, number) for _, task, number, folder in jobs]))

    before = json.loads((HERE / "data" / "leaderboard.json").read_text(encoding="utf-8")) if args.keep_existing else {"rows": []}
    previous = {row["key"]: row for row in before["rows"]}
    if args.keep_existing:
        assert all(tasks.get(k) == spec for k, spec in before["tasks"].items() if k not in away), "a previous task changed or disappeared"
        assert previous.keys() <= {r["key"] for r in source["rows"]}, "a previous row disappeared"
        assert before["trials"] == source["trials"], "the number of trials changed"
    rows = []
    for row in source["rows"]:
        mine = [(task, got) for (key, task, _, _), got in zip(jobs, found) if key == row["key"]]
        old = previous.get(row["key"])
        assert mine or old, f"{row['key']}: no trials"
        if old:
            assert all(old[k] == row[k] for k in ("vendor", "model", "effort")), f"{row['key']}: row identity changed"
        if mine:
            seats = {got["seat"] for _, got in mine}
            assert len(seats) == 1 and next(iter(seats))[1] == row["effort"], f"{row['key']}: one model at one effort: {seats}"
        out = {key: row[key] for key in HEAD if key in row}
        out["cells"] = {task: cell for task, cell in old["cells"].items() if task not in away} if old else {}
        for task in listed.get(row["key"], {}):
            out["cells"][task] = {"trials": [got["trial"] for t, got in mine if t == task]}
        rows.append(out)
        trials = [trial for cell in out["cells"].values() for trial in cell["trials"]]
        print(f"{row['key']:10s} {len(out['cells']):2d} tasks: {sum(t['pass'] for t in trials)}/{len(trials)} trials passed")

    board = {"updated": args.updated, "trials": source["trials"], "kinds": source["kinds"], "needs": source["needs"], "tasks": tasks, "rows": rows}
    if "additional_tasks" in source:
        board["additional_tasks"] = source["additional_tasks"]
    text = json.dumps(board, ensure_ascii=False, indent=1)
    leak = FLIGHT.search(text) or re.search(r'"/|/home/|@', text)             # a flight, a path of this machine, an address
    assert not leak, f"something of a record or of this machine is in the board: {leak.group(0)}"
    (HERE / "data" / "leaderboard.json").write_text(text + "\n", encoding="utf-8")
    print(f"data/leaderboard.json: {len(rows)} rows, {len(tasks)} tasks, {len(text.encode('utf-8'))} bytes")


if __name__ == "__main__":
    main()
