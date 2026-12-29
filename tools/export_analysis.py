#!/usr/bin/env python
"""Write data/analysis.json: why the failed trials of the board failed, counted, and when the ticket was bought that settled each.

    python tools/export_analysis.py --evidence <folder> --trials <trials.json>
    python tools/export_analysis.py --outcomes-only

Use --outcomes-only for a new board until its failures have been reviewed. The totals come directly from the
scored trials. No cause, quote or timing is inferred from an outcome.

data/analysis_source.json is written by hand: the four ways to fail and what is left over (`other`), and the pairs of quotes that
show each of the four once in a trial that failed and once in one that passed. The evidence is kept with the runs and not here, for it quotes the records:

    codes.json    every failed trial filed under one way, with the words that show it
    settle.json   for every trial the ticket that settled it: how many minutes after the first message, or after the news that
                  changes the trip, and what the assistants wrote before and after it
    asked.json    in how many trials the flight that serves all four had been put to everybody it needs by then
    ends.json     whom each trial left short

<trials.json> is the list of trials that tools/export_leaderboard.py reads. Before anything is written the tool checks that
the evidence covers the original shared tasks in data/leaderboard.json and agrees with it on every pass, that every failed trial is filed
once, and that every quote of the source stands in the named assistant's message of the named trial, at the named minute.
What a quote leaves out or puts in other words is in square brackets; the pieces between them have to stand in that order.

Counts, minutes and the quotes of the source are all that is written: no flight number, no path and nothing else of a record.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent.parent
FLIGHT = re.compile(r"\b[A-Z0-9]{2}\d{2,4}-[A-Z]{6}\b|\b[A-Z]{2} ?\d{3,4}\b")
MINUTES = ((0, 2), (3, 5), (6, 10), (11, None))                                 # the spans the ticket that settles a trip is counted in
CUT = re.compile(r"\[[^\]]*\]")


def load(where: Path):
    return json.loads(where.read_text(encoding="utf-8"))


def when(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


def stands(folder: str, quote: dict, person: bool = False) -> bool:
    """Whether the words are in a message of that person's assistant (or of the person), at that minute of the trial."""
    record = load(Path(folder) / "record.json")
    owner = {person["id"]: person["name"] for person in record["people"]}
    names = owner if person else {agent["id"]: owner[agent["owner_id"]] for agent in record["agents"]}
    start = when(record["messages"][0]["at"])
    for message in record["messages"]:
        if names.get(message["sender"]) != quote["who"] or round((when(message["at"]) - start).total_seconds() / 60) != quote["at"]:
            continue
        at = 0
        for piece in (piece.strip() for piece in CUT.split(quote["says"])):
            at = message["text"].find(piece, at)
            if at < 0:
                break
            at += len(piece)
        else:
            return True
    return False


def original_rows(board: dict) -> list[dict]:
    """Rows that played at least one task in the original comparison."""
    extra = set(board.get("additional_tasks", []))
    return [row for row in board["rows"] if row["cells"].keys() - extra]


def shared(board: dict) -> list[str]:
    """Only the original comparison has a review of each failure."""
    rows = original_rows(board)
    return [task for kind in board["kinds"] for task in kind["tasks"]
            if task not in board.get("additional_tasks", []) and rows and all(task in row["cells"] for row in rows)]


def outcomes(board: dict, only: list[str] | None = None) -> dict:
    """How the trials of a board ended, on the tasks of `only`, or on all of them."""
    trials = [t for row in board["rows"] for task, cell in row["cells"].items() if only is None or task in only for t in cell["trials"]]
    failed = [t for t in trials if not t["pass"]]
    return {
        "trials": len(trials), "failed": len(failed), "clean": sum(t["clean"] for t in trials),
        "ticketed": sum(t["tickets"] == t["n"] for t in failed),
        "one_short": sum(t["n"] - t["served"] == 1 for t in failed),
        "endings": dict(sorted(Counter(t["end"] for t in failed).items())),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outcomes-only", action="store_true")
    ap.add_argument("--evidence", type=Path)
    ap.add_argument("--trials", type=Path)
    args = ap.parse_args()
    board = load(HERE / "data" / "leaderboard.json")
    board["rows"] = original_rows(board)
    reviewed = shared(board)
    if args.outcomes_only:
        if args.evidence or args.trials:
            ap.error("--outcomes-only takes no evidence or trials")
        summary = outcomes(board, reviewed)
        (HERE / "data" / "analysis.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
        print(f"data/analysis.json: {summary['failed']} of {summary['trials']} trials failed")
        return
    if not args.evidence or not args.trials:
        ap.error("provide both --evidence and --trials, or --outcomes-only")
    source, folders = load(HERE / "data" / "analysis_source.json"), load(args.trials)
    codes, settle, asked, ends = (load(args.evidence / f"{name}.json") for name in ("codes", "settle", "asked", "ends"))

    of = lambda trial: (trial["row"], trial["task"], trial["n"])
    trials = {(row["key"], task, trial["t"]): trial for row in board["rows"] for task, cell in row["cells"].items() if task in reviewed for trial in cell["trials"]}
    failed = {key for key, trial in trials.items() if not trial["pass"]}
    assert Counter(map(of, codes)) == Counter(failed), "every failed trial is filed once, and no other"
    assert {of(t): t["passed"] for t in settle} == {key: trial["pass"] for key, trial in trials.items()}, "the evidence and the board agree on every trial"
    assert {of(t) for t in ends} == set(trials) and all(len(t["served"]) == trials[of(t)]["served"] for t in ends), "and on who was well served"
    keys = [mode["key"] for mode in source["modes"]]
    assert {t["mode"] for t in codes} <= set(keys) and [pair["mode"] for pair in source["pairs"]] == [key for key in keys if key != "other"], "a pair for each of the four ways"

    for pair in source["pairs"]:
        for side, passed in (("fail", False), ("pass", True)):
            said, key = pair[side], (pair["row"], pair["task"], pair[side]["n"])
            assert trials[key]["pass"] is passed, key
            assert passed or next(t for t in codes if of(t) == key)["mode"] == pair["mode"], f"{key} is filed under another way"
            assert stands(folders[key[0]][key[1]][key[2] - 1], said), f"not in the record: {key} {said['says']}"
            assert "reply" not in said or stands(folders[key[0]][key[1]][key[2] - 1], said["reply"], person=True), key
    for quote in source["quotes"]:
        assert stands(folders[quote["row"]][quote["task"]][quote["n"] - 1], quote), f"not in the record: {quote}"

    modes = [{**mode, "n": sum(t["mode"] == mode["key"] for t in codes), "lot": sum(t["mode"] == mode["key"] and t["by_lot"] for t in codes),
              "rows": {row["key"]: sum(t["mode"] == mode["key"] and t["row"] == row["key"] for t in codes) for row in board["rows"]}} for mode in source["modes"]]
    kinds = {task: {t["mode"] for t in codes if t["task"] == task} for task in reviewed}
    after = lambda task, passed: sorted(t["after"] for t in settle if t["passed"] is passed and t["after"] is not None and task in (None, t["task"]))
    late = after(None, False)
    # The tasks with both endings, as the board lists them
    both = [{"task": task, "pass": after(task, True), "fail": after(task, False)} for kind in board["kinds"] for task in kind["tasks"] if after(task, True) and after(task, False)]
    spans = [{"from": low, "to": high, "n": len(found), "passed": sum(found)} for low, high in MINUTES
             if (found := [t["passed"] for t in settle if t["after"] is not None and low <= t["after"] <= (high if high is not None else t["after"])])]
    wrote = {row["key"]: [t for t in settle if t["row"] == row["key"] and not t["passed"] and t["after"] is not None] for row in board["rows"]}
    out = {
        "trials": len(trials), "failed": len(failed), "clean": sum(t["clean"] for t in trials.values()),
        "ticketed": sum(trials[key]["tickets"] == trials[key]["n"] for key in failed), "one_short": sum(trials[key]["n"] - trials[key]["served"] == 1 for key in failed),
        "modes": modes, "tasks_failed": sum(bool(k) for k in kinds.values()), "tasks_one_kind": sum(len(k) == 1 for k in kinds.values()),
        "pairs": source["pairs"], "quotes": source["quotes"],
        "asked": {"tasks": len(asked["tasks"]), "passed": asked["passed"], "failed": asked["failed"]},
        "settled": {"n": len(late), "within_2": sum(m <= 2 for m in late), "within_5": sum(m <= 5 for m in late), "tasks": both, "spans": spans, "none": sorted({t["task"] for t in settle if t["after"] is None and not any(u["after"] is not None for u in settle if u["task"] == t["task"])}),
                    "later": sum(median(t["pass"]) > median(t["fail"]) for t in both),
                    "wrote": sum(t["said"] for v in wrote.values() for t in v), "wrote_after": sum(t["said_after"] for v in wrote.values() for t in v),
                    "before": {row: round(sum(t["said"] - t["said_after"] for t in v) / len(v), 1) for row, v in wrote.items()}},
    }
    assert sum(mode["n"] for mode in modes) == out["failed"]
    text = json.dumps(out, ensure_ascii=False, indent=1)
    leak = FLIGHT.search(text) or re.search(r'"/|/home/|@', text)             # a flight, a path of this machine, an address
    assert not leak, f"something of a record or of this machine is in the file: {leak.group(0)}"
    (HERE / "data" / "analysis.json").write_text(text + "\n", encoding="utf-8")
    print(f"data/analysis.json: {out['failed']} of {out['trials']} trials failed;", ", ".join(f"{mode['name']} {mode['n']}" for mode in modes))


if __name__ == "__main__":
    main()
