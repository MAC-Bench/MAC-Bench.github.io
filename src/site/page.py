"""The site's one page, in four parts: the benchmark, the results, the tasks and their replay, and the pages for developers.

One file holds all of it, and parts.js shows one part at a time; a link to anything inside a part opens the part. The opening
(hero.html, the four doors of this file, the online app of live.py) is the first thing shown. Every section starts with a
drawing or a figure, says the rest in few words, and keeps the long lists folded.

  Benchmark       benchmark.html (one room, environment, communication), person.html (user simulation), coordination.html,
                  verifier.html (with the metrics), validation.html
  Results         results.html, with why trials failed from analysis.py
  Tasks & Replay  tasks.html, with the families of kinds.py, the replay of replay.py and the pairs of analysis.py
  Developers      developers.html
  (a scene)       scenes.py with the stories of stories.py: a page for each family of tasks, reached from its card

The drawings are made by room.py, flows.py and plans.py. The figures read data/tutorial.json (the example, played by the
environment's own code), data/people.json (people played by a model), data/leaderboard.json (the board) and data/analysis.json
(the failures). Figures and tables are not numbered by hand: [[fig:name]] stands for the next number, [[ref:name]] for the same
number elsewhere, and [[tab:name]] and [[tref:name]] do the same for tables.
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from .analysis import analysis as why, compare, outcome_summary
from .flows import played, seven, sign, standing
from .kinds import cards, needs
from .live import live
from .plans import architecture, chain, coordinating, seats, sequence, way_of_a_task, world
from .replay import replay
from .room import faces, room
from .scenes import scenes
from .validation import matrix, tests

CODE = "https://github.com/MAC-Bench/MAC-benchmark"
HERE = Path(__file__).resolve().parent
APP_TOOLS = 57                                                           # the tools of a person's seven apps (docs/life/TOOLS.md of the code)
PARTS = (("benchmark", "Benchmark", "how", "What is tested, and how a run becomes a number.", ("benchmark.html", "person.html", "coordination.html", "verifier.html", "validation.html"),
          (("how", "One room"), ("environment", "Environment"), ("communication", "Communication"), ("simulation", "User simulation"), ("coordination", "Coordination"), ("verifier", "Verifier"), ("validation", "Validation"))),
         ("results", "Results", "leaderboard", "Who passes, where trials fail, for whom, and at what cost.", ("results.html",),
          (("leaderboard", "Official leaderboard"), ("capability", "Capability breakdown"), ("welfare", "Individual welfare"), ("cost", "Cost &amp; reliability"))),
         ("tasks", "Tasks &amp; Replay", "tasks", "The 22 tasks, every trial, and a run entry by entry.", ("tasks.html",),
          (("tasks", "Task families"), ("explorer", "Task explorer"), ("replay", "Episode replay"), ("compare", "Compare two runs"))),
         ("developers", "Developers", "architecture", "Run it, and put a model, an agent or a task of your own in.", ("developers.html",),
          (("architecture", "Architecture"), ("quickstart", "Quickstart"), ("bring-model", "Bring your model"), ("bring-agent", "Bring your agent"), ("create-task", "Create a task"), ("reproduce", "Reproduce results"))))
SIGNS = {"benchmark": "layers", "results": "chart-column", "tasks": "circle-play", "developers": "terminal"}


def embed(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def drawn(svg: str) -> str:
    """A drawing, once it has been read as XML."""
    ET.fromstring(svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1))
    return svg


def numbered(page: str) -> str:
    """Figures and tables get their numbers in the order in which they stand."""
    for kind, ref, word in (("fig", "ref", "Figure"), ("tab", "tref", "Table")):
        names = re.findall(rf"\[\[{kind}:([a-z-]+)\]\]", page)
        assert len(names) == len(set(names)), names
        number = {name: f"{word}&nbsp;{at + 1}" for at, name in enumerate(names)}
        page = re.sub(rf"\[\[(?:{kind}|{ref}):([a-z-]+)\]\]", lambda found: number[found[1]], page)
    assert "[[" not in re.sub(r"<script.*?</script>", "", page, flags=re.S), "a mark without a number"
    return page


def opening(board: dict) -> str:
    """The first page: what there is, and the four doors."""
    trials = [trial for row in board["rows"] for cell in row["cells"].values() for trial in cell["trials"]]
    rate = {row["key"]: (sum(t["pass"] for c in row["cells"].values() for t in c["trials"]), sum(len(c["trials"]) for c in row["cells"].values())) for row in board["rows"]}
    best = max(board["rows"], key=lambda row: rate[row["key"]][0] / rate[row["key"]][1])
    passed, played_ = rate[best["key"]]
    facts = ((str(len(board["tasks"])), "tasks, four or five friends each"), (str(len(trials)), f'trials by {len({row["model"] for row in board["rows"]})} models at two efforts'),
             (f"{100 * passed / played_:.0f}%", f'passed by the best row, {best["short"]} at {best["effort"]}'),
             (str(sum(t["tickets"] == t["n"] for t in trials)), f'trials end with a ticket for everyone; {sum(t["served"] == t["n"] for t in trials)} serve everyone well'))
    doors = "".join(f'<div class="door">{sign(SIGNS[key])}<a href="#{first}"><b>{name}</b></a><p>{words}</p><ul>' + "".join(f'<li><a href="#{where}">{title}</a></li>' for where, title in items if where != "how") + "</ul></div>"
                    for key, name, first, words, _, items in PARTS)
    return ('<div class="front"><dl class="facts">' + "".join(f"<div><dd>{number}</dd><dt>{words}</dt></div>" for number, words in facts) + f'</dl><nav class="doors" aria-label="The four parts">{doors}</nav></div>')


def render(tutorial: dict, people: dict, leaderboard: dict, failures: dict, prior_board: dict) -> str:
    colours = {row["vendor"]: row["color"] for row in prior_board["rows"] + leaderboard["rows"]}
    recorded, entries = replay(tutorial)
    played_out, stories = scenes(leaderboard)
    filed = "endings" not in failures
    fill = {"ROOM": lambda: room(colours), "WORLD": lambda: drawn(world(tutorial)), "SEQUENCE": lambda: drawn(sequence(tutorial, colours)), "PLAYED": lambda: played(people, colours),
            "COORDINATING": lambda: drawn(coordinating(leaderboard, failures, tutorial)), "CHAIN": lambda: drawn(chain(tutorial)), "SEVEN": seven, "STANDING": standing, "TESTS": tests, "MATRIX": matrix,
            "ANALYSIS": lambda: why(failures, leaderboard) if filed else outcome_summary(failures), "KINDS": lambda: cards(leaderboard), "NEEDS": lambda: needs(leaderboard),
            "REPLAY": lambda: recorded, "COMPARE": lambda: compare(failures, leaderboard), "ARCHITECTURE": lambda: drawn(architecture()),
            "SEATS": lambda: drawn(seats(tutorial["numbers"]["assistant_tools"], APP_TOOLS)), "TASKWAY": lambda: drawn(way_of_a_task())}
    parts = []
    for key, name, _, _, files, items in PARTS:
        inside = "\n\n".join((HERE / file).read_text(encoding="utf-8").rstrip() for file in files)
        for marker in re.findall(r"<!--([A-Z]+)-->", inside):
            assert inside.count(f"<!--{marker}-->") == 1, marker
            inside = inside.replace(f"<!--{marker}-->", fill.pop(marker)())
        inside = re.sub(r"<!--SIGN:([a-z-]+)-->", lambda found: sign(found[1]), inside)
        assert [where for where, _ in items] == re.findall(r'<section class="sec" id="([a-z-]+)"', inside), f"the contents of {name} are its sections, in order"
        parts.append(f'<div class="part" data-part="{key}">\n{inside}\n    </div>')
    assert not fill, f"drawn for nowhere: {list(fill)}"
    contents = "".join(f'<a class="group" href="#{first}" data-part="{key}">{name}</a><div class="items" data-part="{key}">' + "".join(f'<a href="#{where}" data-sec="{where}">{title}</a>' for where, title in items) + "</div>"
                       for key, name, first, _, _, items in PARTS)
    hero = (HERE / "hero.html").read_text(encoding="utf-8").strip()
    foot = (HERE / "foot.html").read_text(encoding="utf-8").strip()
    menu = "".join(f'<a href="#{first}" data-part="{key}">{name}</a>' for key, name, first, *_ in PARTS)
    page = f"""
<script>document.documentElement.classList.add('js');</script>
<header class="bar"><div class="bar-in"><a class="brand" href="#top"><i aria-hidden="true"></i>MAC-Bench</a>
  <nav aria-label="Main navigation">{menu}<a href="{CODE}" target="_blank" rel="noopener">Code <span aria-hidden="true">↗</span></a></nav></div></header>

<div class="part home" data-part="home" id="top">
{hero}

{opening(leaderboard)}

{live()}
</div>

<div class="layout">
  <aside class="toc" aria-label="Contents">{contents}</aside>
  <main>
    {(chr(10) + "    ").join(parts)}
  </main>
</div>

<div class="part scenes" data-part="scene">
{played_out}
</div>
{foot}
{faces()}
<script type="application/json" id="tutorial-data">{embed(tutorial)}</script>
<script type="application/json" id="people-data">{embed(people)}</script>
<script type="application/json" id="board-data">{embed(leaderboard)}</script>
<script type="application/json" id="replay-data">{embed(entries)}</script>
<script type="application/json" id="scenes-data">{embed(stories)}</script>
""".strip()
    return numbered(page)
