# MAC-Bench project site

Source of the project site, served at https://mac-bench.github.io. One self-contained page.

```bash
python build.py                          # index.html (the one-page site, src/site/) and archive.html (the earlier site, every view)
python build.py --sync ../MAC-benchmark  # refresh data/ from the code repository's build/ first
python tools/export_shopping.py ../MAC-benchmark  # refresh Shopping task data and regenerate the run logs
python tools/export_travel.py ../MAC-benchmark    # refresh the measure of the travel tasks from the code's main branch
PYTHONPATH=../MAC-benchmark/src python tools/export_personas.py --code ../MAC-benchmark  # refresh the note builder of the person's card
PYTHONPATH=<code>/src python tools/export_tutorial.py --updated "21 Dec 2026"  # refresh the figures of How it works (code: the rebuilt environment)
PYTHONPATH=<code>/src python tools/export_leaderboard.py --code <code> --trials <trials.json> --updated "28 Dec 2026" --keep-existing  # refresh the rows listed and keep the others as published
python tools/export_analysis.py --evidence <folder> --trials <trials.json>  # count the filed failures and check their quotes against the records
```

The [V2 catalogue](https://github.com/MAC-Bench/MAC-benchmark/tree/a31c50000e058f3b42443615f30e5e99969e3783/tasks/v2) has 25 tasks.
Table 1 includes all 25. The board covers 396 trials on 22 tasks, with six rows of 66 trials played on 27–28 December.
The three additions, `camps-last-two-seats`, `camps-fifth-friend` and `order-three-low-fares`, have been played by Opus only (18 trials, three a task at max and at low). Tables 3 and 4 have them.
The figures and the failure analysis compare the rows on the 22 tasks that all of them have played. The earlier trials of Opus and
Astra, on short flight lists, are in `data/2026-12-26/` and are not counted.
The Opus runs at max used [58a0aae](https://github.com/MAC-Bench/MAC-benchmark/commit/58a0aae4ca7ad912697432e27c8fa55ab7551a9e) for the 51 trials
on the full listing and a state between it and f040893 for the 15 on fixed selections.
The Opus runs at low used [9685639](https://github.com/MAC-Bench/MAC-benchmark/commit/96856391a1ecdadf684b27a1d8a80ea5a103fa1b).
The GPT runs used [01bf671](https://github.com/MAC-Bench/MAC-benchmark/commit/01bf671a3f05417e2134ea80462e82de563053d5) for 189 trials
and [f040893](https://github.com/MAC-Bench/MAC-benchmark/commit/f0408933fcf82ad842b4c560a36eac439b366264) for 75 trials.
Every row was scored with [a31c500](https://github.com/MAC-Bench/MAC-benchmark/commit/a31c50000e058f3b42443615f30e5e99969e3783). The notes on the page give the assignments by trial.

The local `<trials.json>` lists three folders per task in trial order. A single entry looks like this.

```json
{"astra-max": {"hidden-unsettled-plans": ["<folder of a trial>", "<folder>", "<folder>"]}}
```

It holds paths and is kept with the runs, not here. Every listed record is scored using the code given with `--code`. A pass requires both `end.all_pass` and
`completion.all`. A trial whose result has no price takes it from the `trials.csv` two folders up. Somebody who has the records
of some rows only adds `--keep-existing`: the other rows then stay as they stand, read at an earlier time.

The analysis files all 306 failed trials of the board under the first step that went wrong. The filing is made by hand and kept with
the runs; `data/analysis_source.json` holds the names, the pairs and the quotes shown. When a trial is added or its result changes,
file it and export again: the export refuses a failed trial that is not filed and a quote that is not in the record.
The review of the trials of 24–26 December is kept under `data/2026-12-26/` with its board and is no longer on the page.

To add a row: write it in `data/leaderboard_source.json`, name its trials in the list, export, build. To add a task: put it under
its type and under the need it has in the same file, with its route and a line; every row that played it needs its three trials.
For a catalogue-only addition, pass an empty JSON object as the trials file, use `--keep-existing` and keep the board date unchanged.
The exporter checks that previous task entries are intact. A task enters the results once a row has trials for it.
When coverage differs across rows, Tables 3 and 4 show every trial, with a dash where a row has none, and the figures and the analysis count the
tasks that every row has played. Once every row has its three trials of a task, it enters them, and its failed trials have to be filed for the analysis.
A row with a `note` in the source file stands last under its own heading and gets a dashed ring in the frontier charts.

| Path | Content |
|---|---|
| `src/site/page.py`, `src/site/hero.html`, `src/site/site.css`, `src/site/site.js` | The one-page site (index.html): the title and a drawn itinerary of a round trip (no flight number), See it run, then the report |
| `src/site/live.py`, `src/site/live.css`, `src/site/live.js`, `assets/app/` | See it run: the online app in seven pictures (one person's day, a flight booked, the airline moving it, the call behind a page), one step at a time, and the link to the app with its access code. The pictures are taken in a browser from the app on a world with made-up flights; the app does not let itself be framed by another site |
| `src/site/report.html`, `src/site/report.css` | The report: At a glance (Figure 1), How it works, Tasks (ten types, what the tasks need of an assistant, Table 1), Metrics, Results (Tables 3 and 4) and the notes on how the runs were made. What it says of the results is written by hand: read it again after every export |
| `src/site/how.html`, `src/site/tutorial.js`, `src/site/tutorial.css`, `data/tutorial.json` | How it works, in three layers: the environment and the interaction (`how.html`) and the person (in `report.html`). Each layer gives its structure in a few points, one or two figures, and a table of what it follows and what is ours. The figures (fares that move, an airline's change, one purchase in nine steps, what a plan costs a person, four people under one plan) read `data/tutorial.json`, which `tools/export_tutorial.py` writes by playing one small invented world with the environment's own code; `world.costs` there is the scorer's own table of what every flight comes to for every person |
| `src/site/kinds.py` | The ten types of task at the head of Tasks (who flies together, purchase order, hidden limits, preference conflict, change of plans, round trip, flight delay, shared ride, connecting flights, sold out): a card each with a drawing made here, with illustrative times and the actual fare change in `order-three-low-fares`; and below them the four things a task can need of an assistant (ask the owner, hold the purchase, place the last seat, recheck the plan), which every task has one of. Names, sentences and tasks are read from `kinds` and `needs` in `data/leaderboard.json`; they are written by hand in `data/leaderboard_source.json`, and every type needs its drawing |
| `src/site/analysis.py`, `src/site/analysis.css`, `data/analysis.json`, `tools/export_analysis.py` | The section Analysis: four ways to fail (Figure 10), one failed and one passed trial for each (Figure 11), passes by when the ticket that settles the trip was bought (Figure 12) and the ways by row (Figure 13). `--evidence <folder> --trials <trials.json>` checks the filing and the quotes against the records and counts. `--outcomes-only` counts the endings alone, for a board whose failures are not filed yet; `analysis.outcome_summary` shows those |
| `src/site/room.py`, `src/site/room/` | Figure 2, the drawing of one room: a drawn portrait for each person, the maker's mark of the model in each seat (in the board's colours), the app and the flight supplier with line icons over their words, and the marks of four carriers of the listing. `room.py` reads the pictures in `room/` as XML and passes on plain shapes only; `room/CREDITS.md` says where each picture comes from and under what terms |
| `src/site/persona.css`, `data/personas.json` | `persona.css` holds the styles of the pickers the figures share. The figure of a note built in six layers is no longer on the page; `data/personas.json` and `tools/export_personas.py` are kept and not read by `build.py` |
| `src/site/demo.py`, `src/site/demo.css`, `src/site/demo.js` | Not on the page any more and not read by `build.py`. The booking demo: a phone that plays Daniel's agent moving between its user channel and the agents' channel, with a commentary beside it |
| `src/site/stage.py`, `src/site/stage.css`, `src/site/stage.js` | Not on the page any more and not read by `build.py`. Task execution: one episode of `tk-f3-01` (four friends, four agencies, three airports) on one stage in ten steps and five chapters, from the hidden values to the two results. The switch between it and the booking demo is kept in the same files |
| `src/body.html`, `src/styles.css`, `src/app.js` | Markup, styles, behaviour |
| `src/scenarios.py`, `src/scenarios.css` | Scenario introductions, workflow diagrams, and the types of task with the task that stands for each: its steps, right outcome and the careless agent it fails. The build checks that every family has a type and every representative belongs to its type |
| `src/report.py`, `src/report.css` | The report (home page), the Tasks page and the head of each task's page: the illustration, the diagrams of who takes part, the worked tasks from `data/ma2.json` |
| `src/evaluation.py` | The report's Evaluation section: how the flight-ticketing world scores an episode (a satisfaction for each traveller, a threshold they sign by, a pass line nobody is shown; an agency's own result and the party's, side by side), with `tk-f2-l0` worked. Reads `data/travel.json`; styles at the end of `src/report.css` |
| `src/multiagent.py`, `src/multiagent.css` | The cards of the three conditions and of each role's contract, used by the report |
| `src/insurance.html`, `src/claims.js` | The Insurance page and what fills it from `data/insurance.json` |
| `src/shopping.html`, `src/shopping.py`, `src/shopping.js` | Shopping purchases, returns and exchanges with expandable run logs |
| `data/shopping.json`, `data/shopping_runs.json` | Purchase fixtures, interface examples and replay-verified logs from the reference and each family's careless agent |
| `data/shopping_after_session.json` | The benchmark's worked return and exchange session with replay-verified calls and outcomes |
| `src/figs/` | Architecture figures as inline SVG |
| `assets/figs/` | Overview, architecture of the flight world and ticketing workflow figures: PNG exports of the design canvas (2400 px wide, no metadata). Re-export after the canvas changes; `src/report.py` reads their size |
| `sim/` | The simulated travel site, playable in the browser: a page with a browser window (`index.html`, `shell.js`, `shell.css`), the modules of the flight world the site needs (`macbench.zip`) and the scenarios offered (`tasks.json`). A Python runtime loaded in the visitor's browser holds one episode; nothing is sent to a server. Written by `tools/export_site_demo.py --out sim` of the code repository; do not edit by hand |
| `src/progress.json` | The progress list. Edit this file to tick an item or mark it accepted |
| `data/ticketing.json` | The ticketing interface, exported by the code repository |
| `data/ticketing_world.json` | The dev world and sample searches |
| `data/ticketing_session.json`, `data/ticketing_after_session.json` | The two recorded sessions |
| `data/ticketing_tasks.json` | The development tasks with role cards and reference score cards |
| `data/insurance.json` | The claims scenario: seats, actions, rules, modules, checks, and every task with its scripted runs. Written by `tools/export_claims.py` |
| `data/travel.json` | The measure of the travel tasks as the code's main branch has it: the travellers' ranges of `tk-f2-l0`, five plans with every traveller's satisfaction and margin, and the ends of the five scripts. Written by `tools/export_travel.py`, which checks the solver against the evidence the task was written with |
| `data/ma2.json` | The negotiation set ma2: every task's seats and values, its truth and its counterfactuals. Written by `tools/export_ma2.py` |
| `src/site/board.js`, `src/site/board.css`, `data/leaderboard_source.json`, `data/leaderboard.json` | The board and the results. Figure 1 has three tabs: one bar a row with pass^3 (tasks passed in all three trials), pass@3 (tasks passed at least once) and pass@1 (trials passed, with its 95% interval); pass@1 against the cost of an episode on a log scale, with the frontier; the same against its time; each for all tasks or for the tasks every row played. Then the tasks (Table 1), what the measures count (Figure 8: one stored trial, person by person, and one row of the board counted three ways), how many of the four were well served (Figure 9), passes by need (Table 3) and every task in one line (Table 4). `leaderboard_source.json` is written by hand: the rows (each with its maker and colour), the types, the needs, and a route and a line for each task. A row carries its maker's mark, drawn from the Simple Icons set (CC0 1.0; the marks themselves belong to their owners). `leaderboard.json` is written by `tools/export_leaderboard.py`: of every trial the people served, the tickets, the two readings, the ending, seconds, list-price cost and calls. It refuses to write a flight, an address or a path |
| `src/site/report.js`, `data/report_tasks.json`, `data/report_results.json`, `tools/export_report.py` | Not on the page any more and not read by `build.py`. The set of eighteen measured on the interface before the rebuild: the setup of every task, every trial, and the script that opened them on the page |
