"""The site's one page: a booking demo and a task's execution behind one switch, then the report.

Laid out after the report pages of research benchmarks: a title over a short lead, a contents column that follows the reader,
few words, and figures that carry the argument. The report (src/site/report.html) has six sections: at a glance, framework,
persona card, tasks, metrics and artifacts, results. Its figures read two files that tools/export_report.py writes:
data/report_results.json (every trial of the set of eighteen) and data/report_tasks.json (the setup of every task, opened from
its link at #task-<id>). The persona card's Figure 5 reads data/personas.json, which tools/export_personas.py writes.
"""
from __future__ import annotations

import json
from pathlib import Path

from .demo import demo
from .stage import exec_panel

CODE = "https://github.com/MAC-Bench/MAC-benchmark"
HERE = Path(__file__).resolve().parent


def embed(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def render(results: dict, tasks: dict, personas: dict) -> str:
    hero = (HERE / "hero.html").read_text(encoding="utf-8").strip()
    report = (HERE / "report.html").read_text(encoding="utf-8").strip()
    board = demo().strip().replace('<div class="demo" id="demo" role="tabpanel" aria-labelledby="tab-demo">',
                                   '<div class="demo" id="demo" role="tabpanel" aria-labelledby="tab-demo" hidden>', 1)
    assert " hidden>" in board
    return f"""
<header class="bar"><div class="bar-in"><a class="brand" href="#"><i aria-hidden="true"></i>MAC-Bench</a>
  <nav aria-label="Main navigation"><a href="#glance">Report</a><a href="sim/">Simulation</a><a href="{CODE}" target="_blank" rel="noopener">Code <span aria-hidden="true">↗</span></a></nav></div></header>

{hero}

<section class="runs" id="see-it-run" aria-labelledby="see-it-run-title">
  <div class="runs-head">
    <div><p class="eyebrow">Illustrative</p><h2 id="see-it-run-title">See it run</h2></div>
    <div class="switch" role="tablist" aria-label="Choose what to watch" data-active="task-execution">
      <button type="button" role="tab" id="tab-demo" aria-selected="false" aria-controls="demo" data-panel="demo" tabindex="-1">
        <b>Booking demo</b><small>one user, two channels</small></button>
      <button type="button" role="tab" id="tab-run" aria-selected="true" aria-controls="task-execution" data-panel="task-execution">
        <b>Task execution</b><small>card → words → agents → score</small></button>
    </div>
  </div>
  {board}
{exec_panel()}
</section>

{report}
<script type="application/json" id="results-data">{embed(results)}</script>
<script type="application/json" id="tasks-data">{embed(tasks)}</script>
<script type="application/json" id="personas-data">{embed(personas)}</script>
""".strip()
