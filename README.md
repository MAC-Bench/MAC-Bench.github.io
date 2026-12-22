# MAC-Bench project site

Source of the project site, to be served at https://mac-bench.github.io once published. One self-contained page.

```bash
python build.py                          # index.html (the one-page site, src/site/) and archive.html (the earlier site, every view)
python build.py --sync ../MAC-benchmark  # refresh data/ from the code repository's build/ first
python tools/export_shopping.py ../MAC-benchmark  # refresh Shopping task data and regenerate the run logs
python tools/export_travel.py ../MAC-benchmark    # refresh the measure of the travel tasks from the code's main branch
python tools/export_report.py --code ../MAC-benchmark --runs <runs>  # refresh the report's tasks and results (code at the set's commit)
PYTHONPATH=../MAC-benchmark/src python tools/export_personas.py --code ../MAC-benchmark  # refresh the note builder of the person's card
PYTHONPATH=<code>/src python tools/export_tutorial.py --updated "20 Dec 2026"  # refresh How it works (code: the rebuilt environment)
python tools/export_leaderboard.py --code <code> --runs <row>=<folder> --updated "21 Dec 2026"  # refresh the board and the results (one --runs a row played here)
```

For the GPT-6.2 Sol low-effort results, the report exporter expects
`<runs>/set18_sol_20261217/sollow-C-<task>/<task>/trial-<n>/attempt-0/`.
Use the 51 original trials that passed the tool check and the three checked reruns for trial 1
of `tk-f3-02`, `tk-x9-01` and `tk-r1-01`. Generate `informed.json` alongside each score with
`tools/rescore_informed.py` from MAC-benchmark commit `85c8bb0` before exporting.
Only the trial metrics go into the public results file.

| Path | Content |
|---|---|
| `src/site/page.py`, `src/site/hero.html`, `src/site/site.css`, `src/site/site.js` | The one-page site (index.html): the title and a reference itinerary, See it run (a switch between the booking demo and the task execution; `#demo`, `#task-execution` open either), then the report |
| `src/site/report.html`, `src/site/report.css`, `src/site/report.js` | The report: At a glance (trials by kind of task), Framework (who produces what, one episode in order, the agency's actions), Persona card (nine axes, eight representative profiles, how a note is built), Tasks (three kinds: conflict of interest, conditional commitment, scarce resource; each task's setup opens at `#task-<id>`, e.g. `#task-f3-01`), Metrics and artifacts, Results (a table of every task). Reads `data/report_results.json` and `data/report_tasks.json` |
| `src/site/how.html`, `src/site/how_events.html`, `src/site/tutorial.js`, `src/site/tutorial.css`, `data/tutorial.json` | How it works: seven steps through the rebuilt environment (the room, flights and fares, one purchase, turns and the clock, the person, when flights change, reading a run). Steps 5 and 7 are in `report.html`. Every figure reads `data/tutorial.json`, which `tools/export_tutorial.py` writes by playing one small invented world (six flights of two invented airlines, four friends) with the environment's own code: the example and its three ways, three fares and a fare ladder, one purchase in nine steps, the episode round by round with what each stand-in was told and called, what one person answers to thirteen things, what an order may do after an airline's change, and the cards of the example at each yes. No row of the project's listing of real flights is in it |
| `src/site/persona.js`, `src/site/persona.css`, `data/personas.json` | The persona card's Figure 4: a traveller's note built one axis at a time (register, opening, candour, draw, warmth, care), with the bank of natural sentences by topic, strength and register and what the traveller says in the episode. `data/personas.json` is written by `tools/export_personas.py` from the code's `profiles.layers`, which checks that the last step is the note the code's traveller writes |
| `src/site/demo.py`, `src/site/demo.css`, `src/site/demo.js` | The booking demo: a phone that plays Daniel's agent moving between its user channel and the agents' channel, with a commentary beside it |
| `src/site/stage.py` | Task execution: one episode of `tk-f3-01` (four friends, four agencies, three airports) on one stage in ten steps and five chapters, from the hidden values to the two results; played by `src/site/report.js` |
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
| `src/site/board.js`, `src/site/board.css`, `data/leaderboard_source.json`, `data/leaderboard.json` | The board and the results of the set measured on the rebuilt environment. Figure 1 has three tabs: one bar a row with pass^3 (tasks passed in all three trials), pass@3 (tasks passed at least once) and pass@1 (trials passed, with its 95% interval); pass@1 against the cost of an episode on a log scale, with the frontier; the same against its time. Then the eighteen tasks (Table 5), how episodes end (Figure 17) and every task in one line (Table 7). `leaderboard_source.json` is written by hand: the rows (each with its maker and colour), the kinds of task, a line for each task, and for trials that came without a record the passes of three by task and what a group of tasks cost and took in all. A row carries its maker's mark, drawn from the Simple Icons set (CC0 1.0; the marks themselves belong to their owners). `leaderboard.json` is written by `tools/export_leaderboard.py`, which adds every trial that has a result file (people served, tickets, the two readings, the ending, seconds, list-price cost, calls) and refuses to write a flight or a path |
| `data/report_tasks.json`, `data/report_results.json` | The report's data: the setup of every task of the set of eighteen (travellers, profiles, values, the plans that matter, how the scripts end), read from the code's task files and task docs; and every trial of every task and model, with the code each ran on. Written by `tools/export_report.py`. The page shows the tasks of that set, folded under the present one; since 21 December it no longer shows its results, and `data/report_results.json` is not read by `build.py` |
