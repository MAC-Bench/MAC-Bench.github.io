# MAC-Bench project site

Source of the project site, to be served at https://mac-bench.github.io once published. One self-contained page.

```bash
python build.py                          # index.html (the one-page site, src/site/) and archive.html (the earlier site, every view)
python build.py --sync ../MAC-benchmark  # refresh data/ from the code repository's build/ first
python tools/export_shopping.py ../MAC-benchmark  # refresh Shopping task data and regenerate the run logs
python tools/export_travel.py ../MAC-benchmark    # refresh the measure of the travel tasks from the code's main branch
python tools/export_report.py --code ../MAC-benchmark --runs <runs>  # refresh the report's tasks and results (code at the set's commit)
PYTHONPATH=../MAC-benchmark/src python tools/export_personas.py --code ../MAC-benchmark  # refresh the note builder of the person's card
PYTHONPATH=<code>/src python tools/export_tutorial.py --updated "21 Dec 2026"  # refresh the figures of How it works (code: the rebuilt environment)
python tools/export_leaderboard.py --code <code> --runs <row>=<folder> --updated "22 Dec 2026"  # refresh the board and the results (one --runs a row played here)
```

To refresh both GPT-6.2 Sol rows on the rebuilt 18-task board while keeping other published trials, use

```bash
python tools/export_leaderboard.py --code ../MAC-benchmark --keep-existing \
    --runs sol-max=../results/12.21-gpt/6.2-sol-max \
    --runs sol-low=../results/12.21-gpt/6.2-sol-low --updated "22 Dec 2026"
python build.py
```

The exporter joins each archived `epoch_1` through `epoch_3` to its API-equivalent cost in `trials.csv`.
It requires both `end.all_pass` and `completion.all`. On `tk-rf4-01`, Sol Max epoch 2 missed the required
sell-out recovery, so the board counts 38 passes instead of the 39 in the completion column.

For the earlier GPT-6.2 Sol low-effort results, the report exporter expects
`<runs>/set18_sol_20261217/sollow-C-<task>/<task>/trial-<n>/attempt-0/`.
Use the 51 original trials that passed the tool check and the three checked reruns for trial 1
of `tk-f3-02`, `tk-x9-01` and `tk-r1-01`. Generate `informed.json` alongside each score with
`tools/rescore_informed.py` from MAC-benchmark commit `85c8bb0` before exporting.
Only the trial metrics go into the public results file.

| Path | Content |
|---|---|
| `src/site/page.py`, `src/site/hero.html`, `src/site/site.css`, `src/site/site.js` | The one-page site (index.html): the title and a reference itinerary, See it run, then the report |
| `src/site/live.py`, `src/site/live.css`, `src/site/live.js`, `assets/app/` | See it run: the online app in seven pictures (one person's day, a flight booked, the airline moving it, the call behind a page), one step at a time, and the link to the app with its access code. The pictures are taken in a browser from the app on a world with made-up flights; the app does not let itself be framed by another site |
| `src/site/report.html`, `src/site/report.css`, `src/site/report.js` | The report: At a glance (trials by kind of task), Framework (who produces what, one episode in order, the agency's actions), Persona card (nine axes, eight representative profiles, how a note is built), Tasks (three kinds: conflict of interest, conditional commitment, scarce resource; each task's setup opens at `#task-<id>`, e.g. `#task-f3-01`), Metrics and artifacts, Results (a table of every task). Reads `data/report_results.json` and `data/report_tasks.json` |
| `src/site/how.html`, `src/site/tutorial.js`, `src/site/tutorial.css`, `data/tutorial.json` | How it works, in three layers: the environment and the interaction (`how.html`) and the person (in `report.html`). Each layer gives its structure in a few points, one or two figures, and a table of what it follows and what is ours. The figures (fares that move, an airline's change, one purchase in nine steps, what a plan costs a person, four people under one plan) read `data/tutorial.json`, which `tools/export_tutorial.py` writes by playing one small invented world with the environment's own code; `world.costs` there is the scorer's own table of what every flight comes to for every person |
| `src/site/kinds.py` | The six types of task at the head of the section Tasks: a card each with a drawing made here, and the name, sentence and tasks read from `kinds` in `data/leaderboard.json`. A type and its tasks are written by hand in `data/leaderboard_source.json`; the two files are changed alike, and every type needs its drawing |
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
| `src/site/board.js`, `src/site/board.css`, `data/leaderboard_source.json`, `data/leaderboard.json` | The board and the results of the set measured on the rebuilt environment. Figure 1 has three tabs: one bar a row with pass^3 (tasks passed in all three trials), pass@3 (tasks passed at least once) and pass@1 (trials passed, with its 95% interval); pass@1 against the cost of an episode on a log scale, with the frontier; the same against its time. Then the eighteen tasks (Table 1), what the measures count (Figure 11: one stored trial of `tk-f3-01`, person by person, and one row of the board counted three ways; the measures are defined in Table 3, in `report.html`) and every task in one line (Table 4). `leaderboard_source.json` is written by hand: the rows (each with its maker and colour), the kinds of task, a line for each task, and for trials that came without a record the passes of three by task and what a group of tasks cost and took in all. A row carries its maker's mark, drawn from the Simple Icons set (CC0 1.0; the marks themselves belong to their owners). `leaderboard.json` is written by `tools/export_leaderboard.py`, which adds every trial that has a result file (people served, tickets, the two readings, the ending, seconds, list-price cost, calls) and refuses to write a flight or a path |
| `data/report_tasks.json`, `data/report_results.json` | The report's data: the setup of every task of the set of eighteen (travellers, profiles, values, the plans that matter, how the scripts end), read from the code's task files and task docs; and every trial of every task and model, with the code each ran on. Written by `tools/export_report.py`. The page shows the tasks of that set, folded under the present one; since 21 December it no longer shows its results, and `data/report_results.json` is not read by `build.py` |
