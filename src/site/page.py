"""The site's one page: the online app in seven pictures (live.py), then the report.

Laid out after the report pages of research benchmarks: a title over a short lead, a contents column that follows the reader,
few words, and figures that carry the argument. The report (src/site/report.html) opens at a glance with the board, then says
how the benchmark works in three layers: the environment and the interaction (src/site/how.html) and the person
(src/site/person.html), and how a run is read (src/site/verifier.html, drawn by src/site/flows.py). Each layer gives its structure, one or two figures, and what it follows. The figures of the layers read
data/tutorial.json, which tools/export_tutorial.py writes by playing one small invented world with the code of the
environment (src/site/tutorial.js draws them), and those of the played people data/people.json, which
tools/export_people.py writes (src/site/people.js). The tasks (src/site/kinds.py), the board and the results (src/site/board.js)
read data/leaderboard.json, which tools/export_leaderboard.py writes; the section on why trials failed (src/site/analysis.py)
reads data/analysis.json, which tools/export_analysis.py writes.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .analysis import analysis as why, outcome_summary
from .flows import played, seven, sign, standing
from .kinds import cards, needs
from .live import live
from .room import faces, room

CODE = "https://github.com/MAC-Bench/MAC-benchmark"
HERE = Path(__file__).resolve().parent


def embed(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def render(tutorial: dict, people: dict, leaderboard: dict, failures: dict, prior_board: dict) -> str:
    hero = (HERE / "hero.html").read_text(encoding="utf-8").strip()
    report = (HERE / "report.html").read_text(encoding="utf-8").strip()
    for marker, name in (("<!--HOW-->", "how.html"), ("<!--PERSON-->", "person.html"), ("<!--VERIFIER-->", "verifier.html")):
        assert report.count(marker) == 1, marker
        report = report.replace(marker, (HERE / name).read_text(encoding="utf-8").rstrip())
    assert report.count("<!--ROOM-->") == 1
    colours = {row["vendor"]: row["color"] for row in prior_board["rows"] + leaderboard["rows"]}
    report = report.replace("<!--ROOM-->", room(colours))
    for marker, drawn in (("<!--PLAYED-->", lambda: played(people, colours)), ("<!--SEVEN-->", seven), ("<!--STANDING-->", standing)):
        assert report.count(marker) == 1, marker
        report = report.replace(marker, drawn())
    report = re.sub(r"<!--SIGN:([a-z-]+)-->", lambda found: sign(found[1]), report)
    for marker, drawn in (("<!--KINDS-->", cards), ("<!--NEEDS-->", needs)):
        assert report.count(marker) == 1, marker
        report = report.replace(marker, drawn(leaderboard))
    assert report.count("<!--ANALYSIS-->") == 1
    current = outcome_summary(failures) if "endings" in failures else why(failures, leaderboard)
    report = report.replace("<!--ANALYSIS-->", current)
    return f"""
<header class="bar"><div class="bar-in"><a class="brand" href="#"><i aria-hidden="true"></i>MAC-Bench</a>
  <nav aria-label="Main navigation"><a href="#how">How it works</a><a href="#results">Results</a><a href="#analysis">Analysis</a><a href="sim/">Simulation</a><a href="{CODE}" target="_blank" rel="noopener">Code <span aria-hidden="true">↗</span></a></nav></div></header>

{hero}

{live()}

{report}
{faces()}
<script type="application/json" id="tutorial-data">{embed(tutorial)}</script>
<script type="application/json" id="people-data">{embed(people)}</script>
<script type="application/json" id="board-data">{embed(leaderboard)}</script>
""".strip()
