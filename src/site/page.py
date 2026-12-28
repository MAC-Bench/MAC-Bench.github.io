"""The site's one page: the online app in seven pictures (live.py), then the report.

Laid out after the report pages of research benchmarks: a title over a short lead, a contents column that follows the reader,
few words, and figures that carry the argument. The report (src/site/report.html) opens at a glance with the board, then says
how the benchmark works in three layers: the environment and the interaction (src/site/how.html) and the person (in
report.html). Each layer gives its structure, one or two figures, and what it follows. The figures of the layers read
data/tutorial.json, which tools/export_tutorial.py writes by playing one small invented world with the code of the
environment (src/site/tutorial.js draws them). The tasks (src/site/kinds.py), the board and the results (src/site/board.js)
read data/leaderboard.json, which tools/export_leaderboard.py writes; the section on why trials failed (src/site/analysis.py)
reads data/analysis.json, which tools/export_analysis.py writes.
"""
from __future__ import annotations

import json
from pathlib import Path

from .analysis import analysis as why, outcome_summary
from .kinds import cards, needs
from .live import live
from .room import room

CODE = "https://github.com/MAC-Bench/MAC-benchmark"
HERE = Path(__file__).resolve().parent


def embed(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def render(tutorial: dict, leaderboard: dict, failures: dict, prior_board: dict, prior_analysis: dict) -> str:
    hero = (HERE / "hero.html").read_text(encoding="utf-8").strip()
    report = (HERE / "report.html").read_text(encoding="utf-8").strip()
    for marker, name in (("<!--HOW-->", "how.html"),):
        assert report.count(marker) == 1, marker
        report = report.replace(marker, (HERE / name).read_text(encoding="utf-8").rstrip())
    assert report.count("<!--ROOM-->") == 1
    colours = {row["vendor"]: row["color"] for row in prior_board["rows"] + leaderboard["rows"]}
    report = report.replace("<!--ROOM-->", room(colours))
    for marker, drawn in (("<!--KINDS-->", cards), ("<!--NEEDS-->", needs)):
        assert report.count(marker) == 1, marker
        report = report.replace(marker, drawn(leaderboard))
    assert report.count("<!--ANALYSIS-->") == 1
    current = outcome_summary(failures) if "endings" in failures else why(failures, leaderboard)
    report = report.replace("<!--ANALYSIS-->", current + why(prior_analysis, prior_board, historical=True))
    return f"""
<header class="bar"><div class="bar-in"><a class="brand" href="#"><i aria-hidden="true"></i>MAC-Bench</a>
  <nav aria-label="Main navigation"><a href="#how">How it works</a><a href="#results">Results</a><a href="#analysis">Analysis</a><a href="sim/">Simulation</a><a href="{CODE}" target="_blank" rel="noopener">Code <span aria-hidden="true">↗</span></a></nav></div></header>

{hero}

{live()}

{report}
<script type="application/json" id="tutorial-data">{embed(tutorial)}</script>
<script type="application/json" id="board-data">{embed(leaderboard)}</script>
""".strip()
