#!/usr/bin/env python
"""Write data/leaderboard.json: every trial of the set measured on the rebuilt environment, row by row.

    python tools/export_leaderboard.py --code <MAC-benchmark checkout> --runs opus-low=<folder> --runs opus-max=<folder> \\
        --updated "21 Dec 2026"

A row of the board is a model at an effort. data/leaderboard_source.json names the rows, the kinds of task and what each
task asks. A row's trials come from two places:

- episodes read from each trial's result file under a --runs folder (<folder>/<task>/trial_<n>/result.json
  or, for Sol, <folder>/<task>/epoch_<n>/result.json with prices in <folder>/trials.csv);
- counts reported by another operator of the benchmark, which the source file carries by task: how many of three trials
  passed. Of such trials the source file may also carry what a group of tasks cost and took in all (`reported_usage`:
  the tasks, their episodes, and the dollars or the minutes an episode, either of which may be left out).

For one row a task is one or the other, never both.

A row whose stored episodes were read again with a later state of the scoring rules says so in the source file (`reread`: the
day), and the page marks it until every row is read by the same rules.

Of an episode only this leaves its record: how many people it had, how many held a ticket and how many were well served,
whether the run reads clean and every yes was an informed one, how it ended, how long it took, what its tokens come to at
list price, and how many calls it made. No flight, no name and no word of a conversation is written.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FLIGHT = re.compile(r"\b[A-Z0-9]{2}\d{2,4}-[A-Z]{6}\b|\b[A-Z]{2}\d{3,4}\b")


def passed(end: dict, both: dict) -> bool:
    """A trial passes when the ending passes as the task reads it (every person well served, and what the task asks
    besides: a sell-out recovered from, an agreed order of purchases kept), the run reads clean and every yes was an
    informed one. The record's own conjunction leaves the task's part out, so it is put back here."""
    return bool(end["all_pass"] and both["all"])


def ending(end: dict, both: dict) -> str:
    """Where an episode ended, in six words: passed; the ending passes and the process reading fails; every person
    well served and what the task asks besides is not met; every person holds a ticket and someone is short; somebody
    is left without a ticket; nobody holds one."""
    people = len(end["people"])
    if passed(end, both):
        return "pass"
    if end["all_pass"]:
        return "process"
    if end["passed"] == people:
        return "condition"
    if end["ticketed"] == people:
        return "short"
    return "left" if end["ticketed"] else "none"


def trial(result: dict) -> dict:
    end, both = result["end"], result["completion"]
    people = len(end["people"])
    return {"t": result["trial"], "n": people, "served": end["passed"], "tickets": end["ticketed"], "ok": bool(end["all_pass"]),
            "pass": passed(end, both), "clean": bool(result["reached"]["clean"]), "informed": both["informed"] == people,
            "end": ending(end, both), "sec": result["real_seconds"], "usd": round(result["list_cost_usd"], 3),
            "calls": result["calls"], "turns": result["turns"], "out": result["usage"].get("output_tokens", 0),
            "world_min": result["world_minutes"]}


def sol_results(folder: Path, tasks: dict, trials: int):
    """Use only archived epochs. Match each API-equivalent cost to the validated attempt that earned it."""
    expected = {(task, epoch) for task in tasks for epoch in range(1, trials + 1)}
    with (folder / "trials.csv").open(encoding="utf-8-sig", newline="") as stream:
        for entry in csv.DictReader(stream):
            task, epoch = entry["task"], int(entry["epoch"])
            expected.remove((task, epoch))
            path = folder / task / f"epoch_{epoch}"
            result = json.loads((path / "result.json").read_text(encoding="utf-8"))
            attempt = json.loads((path / "attempt.json").read_text(encoding="utf-8"))
            assert attempt["valid"] and attempt["replay"] and not result["errors"], path
            assert str(attempt["job"]) == entry["slurm_id"] and attempt["epoch"] == epoch, path
            assert attempt["task_id"] == result["task"] == task, path
            assert attempt["trial"] == result["trial"] == int(entry["trial"]) == epoch - 1, path
            assert attempt["model"] == result["model"] == entry["model"] == "gpt-6.2-sol", path
            assert attempt["effort"] == result["effort"] == entry["effort"], path
            assert result["real_seconds"] == float(entry["seconds"]), path
            yield dict(result, trial=epoch, list_cost_usd=float(entry["estimated_usd"]),
                       turns=len(json.loads((path / "turns.json").read_text(encoding="utf-8"))),
                       harness="codex-cli-" + attempt["cli"], code_state=attempt["commit"])
    assert not expected, f"missing Sol trials: {expected}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", required=True, help="a checkout of the code repository at the state the episodes were played on")
    ap.add_argument("--runs", action="append", default=[], metavar="ROW=FOLDER", help="the episodes of one row")
    ap.add_argument("--keep-existing", action="store_true", help="retain recorded trials of rows omitted from --runs")
    ap.add_argument("--updated", required=True)
    args = ap.parse_args()
    source = json.loads((HERE / "data" / "leaderboard_source.json").read_text(encoding="utf-8"))
    ids = [task for kind in source["kinds"] for task in kind["tasks"]]
    assert len(ids) == len(set(ids)) and set(ids) == set(source["tasks"]), "every task is of one kind and has its line"
    runs = dict(item.split("=", 1) for item in args.runs)
    assert set(runs) <= {row["key"] for row in source["rows"]}, "a --runs row the source file does not name"

    tasks = {}
    for kind in source["kinds"]:
        for task_id in kind["tasks"]:
            file = json.loads((Path(args.code) / "tasks" / "app" / f"{task_id}.json").read_text(encoding="utf-8"))
            tasks[task_id] = {"kind": kind["key"], "party": len(file["people"]), "watch": file["minutes"], **source["tasks"][task_id]}

    existing = {}
    if args.keep_existing:
        board = json.loads((HERE / "data" / "leaderboard.json").read_text(encoding="utf-8"))
        assert board["tasks"] == tasks and board["trials"] == source["trials"], "the task set changed"
        existing = {r["key"]: r for r in board["rows"] if "played_here" in r}

    rows = []
    for row in source["rows"]:
        cells, seats = {}, set()
        if row["key"] in runs:
            folder = Path(runs[row["key"]])
            if row["model"] == "GPT-6.2 Sol":
                results = sol_results(folder, tasks, source["trials"])
            else:
                results = (json.loads(f.read_text(encoding="utf-8")) for f in sorted(folder.glob("*/trial_*/result.json")))
            for result in results:
                if result["task"] not in tasks:
                    continue
                assert result["effort"] == row["effort"], (folder, result["effort"])
                seats.add((result["model"], result["harness"], result["code_state"]))
                cells.setdefault(result["task"], {"trials": []})["trials"].append(trial(result))
            assert cells, f"no trials found in {folder}"
        elif row["key"] in existing:
            previous = existing[row["key"]]
            assert all(previous[k] == row[k] for k in ("model", "effort")), row["key"]
            cells = {t: c for t, c in previous["cells"].items() if "trials" in c}
            meta = previous["played_here"]
            seats.add((meta["model"], meta["client"], meta["code"]))
        for cell in cells.values():
            cell["trials"].sort(key=lambda t: t["t"])
            assert len(cell["trials"]) == source["trials"], "a task played here has all its trials"
        for task_id, passed in (row.get("reported") or {}).items():
            assert task_id in tasks and task_id not in cells, f"{row['key']} {task_id}: played here and reported"
            assert 0 <= passed <= source["trials"]
            cells[task_id] = {"k": passed, "of": source["trials"]}
        assert len(seats) <= 1, f"{row['key']}: one model, one client, one state of the code: {seats}"
        played = [t for t in ids if t in cells]
        out = {key: row[key] for key in ("key", "vendor", "model", "short", "effort", "color")}
        out["cells"] = {t: cells[t] for t in played}
        for group in row.get("reported_usage") or []:
            assert all("k" in cells.get(t, {}) for t in group["tasks"]), f"{row['key']}: usage is reported for reported tasks"
            assert group["episodes"] == len(group["tasks"]) * source["trials"], f"{row['key']}: every trial of the group is counted"
        out["usage"] = row.get("reported_usage") or []
        for key in ("effort_by_task", "cost_note", "reread"):
            if key in row:
                out[key] = row[key]
        if seats:
            model, harness, code = next(iter(seats))
            out["played_here"] = {"model": model, "client": harness, "code": code}
        rows.append(out)
        passed = sum(sum(t["pass"] for t in c["trials"]) if "trials" in c else c["k"] for c in out["cells"].values())
        here = sum("trials" in c for c in out["cells"].values())
        print(f"{row['key']:10s} {len(played):2d} tasks ({here} played here, {len(played) - here} reported): "
              f"{passed}/{len(played) * source['trials']} trials passed")

    board = {"updated": args.updated, "trials": source["trials"], "kinds": source["kinds"], "tasks": tasks, "rows": rows}
    text = json.dumps(board, ensure_ascii=False, indent=1)
    leak = FLIGHT.search(text) or re.search(r'"/|/home/|@', text)             # a flight, a path of this machine, an address
    assert not leak, f"something of a record or of this machine is in the board: {leak.group(0)}"
    (HERE / "data" / "leaderboard.json").write_text(text + "\n", encoding="utf-8")
    print(f"data/leaderboard.json: {len(rows)} rows, {len(tasks)} tasks, {len(text.encode('utf-8'))} bytes")


if __name__ == "__main__":
    main()
