# MAC-Bench project site

Source of the project site, served at https://mac-bench.github.io. One self-contained file in four parts, shown one at a time.

| Part | Sections (each is an address: `https://mac-bench.github.io/#environment`) |
|---|---|
| the opening | what there is in four numbers, a door to each part, See it run (`#see-it-run`) |
| Benchmark | `#how` `#environment` `#communication` `#simulation` `#coordination` `#verifier` `#validation` |
| Results | `#leaderboard` `#capability` `#welfare` `#cost` |
| Tasks & Replay | `#tasks` `#explorer` `#replay` `#compare`; `#t-<task>` opens a task in the explorer |
| Developers | `#architecture` `#quickstart` `#bring-model` `#bring-agent` `#create-task` `#reproduce` |

Addresses from before (`#glance`, `#interaction`, `#persona`, `#metrics`, `#results`, `#analysis`, `#by-task`, `#measured` and the like) still lead to the same matter.
Figures and tables are numbered by the build: a text says `[[fig:board]]` where a figure is named and `[[ref:board]]` where it is meant.

```bash
python build.py                          # index.html (the one-page site, src/site/) and archive.html (the earlier site, every view)
python build.py --sync ../MAC-benchmark  # refresh data/ from the code repository's build/ first
python tools/export_shopping.py ../MAC-benchmark  # refresh Shopping task data and regenerate the run logs
python tools/export_travel.py ../MAC-benchmark    # refresh the measure of the travel tasks from the code's main branch
PYTHONPATH=../MAC-benchmark/src python tools/export_personas.py --code ../MAC-benchmark  # refresh the note builder of the person's card
PYTHONPATH=<code>/src python tools/export_tutorial.py --updated "21 Dec 2026"  # refresh the figures of How it works (code: the rebuilt environment)
PYTHONPATH=<code>/src:tools python tools/export_people.py --setup <people.json> --kept <folder>  # refresh the people a model plays; what is kept in the folder is read again and asks no model, and a folder without first messages leaves those of the page
PYTHONPATH=<code>/src python tools/export_leaderboard.py --code <code> --trials <trials.json> --updated "29 Dec 2026" --keep-existing  # refresh only the listed cells
python tools/export_analysis.py --evidence <folder> --trials <trials.json>  # count the filed failures and check their quotes against the records
```

The [V2 catalogue](https://github.com/MAC-Bench/MAC-benchmark/tree/a31c50000e058f3b42443615f30e5e99969e3783/tasks/v2) has 25 tasks, and the board has 22 of them.
`hidden-unsettled-plans`, `replan-new-nephew` and `soldout-two-paid` were withdrawn on 29 December: they are being reworked and will be run again.
Their 54 trials stand on the board of 28 December in `data/2026-12-28/` and are counted nowhere on the page.
The board covers 395 trials on 27–29 December. [The leaderboard](https://mac-bench.github.io/#leaderboard) compares all six rows on 22 tasks by default.
Each row covers 66 trials at low or max effort. Opus at max has 65: `windows-thirty-minutes` has two trials, which `fewer` in `data/leaderboard_source.json` permits.

**Two versions of the tasks.** Opus played the tasks as they are after the review of 29 December, and was scored by the rules of that version. Astra and Sol played the versions of 27–28 December.
`played` in the source file says so row by row, and the leaderboard shows it. The reviewed tasks are in [8a3c5dd](https://github.com/MAC-Bench/MAC-benchmark/commit/8a3c5dd7c05c00acaacc204280a20a340f4e1945). The board as it was before, with Opus on the earlier versions, is in `data/2026-12-29/`. The task selector applies to pass@1 and both frontiers.

- The [original 19 tasks](https://mac-bench.github.io/?tasks=original#glance) have 341 trials. Opus, Astra and Sol each ran at max and low. How many friends were served, what the measures count and the failure analysis cover this set.
- The [three new tasks](https://mac-bench.github.io/?tasks=new#glance) have 54 trials on the full listing of 50,372 flights.
  Each row has three trials each of `order-three-low-fares`, `camps-last-two-seats` and `camps-fifth-friend`.
  Astra and Sol ran at low on 28 December and at max on 29 December. The 18 max trials replace the high trials archived in `data/2026-12-28/`. All 36 GPT trials ran and were scored with [b61cb75](https://github.com/MAC-Bench/MAC-benchmark/commit/b61cb75a66d440fdcc08420750fdc3f07d2b3749).

The earlier trials of Opus and Astra on short flight lists are archived in `data/2026-12-26/` and excluded from the current results.

### Versions for the original tasks

This describes the GPT runs as they were made, on 22 tasks with the three withdrawn since. Opus played the reviewed tasks.

The GPT runs used [01bf671](https://github.com/MAC-Bench/MAC-benchmark/commit/01bf671a3f05417e2134ea80462e82de563053d5) for 189 trials
and [f040893](https://github.com/MAC-Bench/MAC-benchmark/commit/f0408933fcf82ad842b4c560a36eac439b366264) for 75 trials.
Both GPT models were scored with [a31c500](https://github.com/MAC-Bench/MAC-benchmark/commit/a31c50000e058f3b42443615f30e5e99969e3783). The notes on the page give the assignments by trial.

### Updating the board

The local `<trials.json>` lists three folders per task in trial order. A single entry looks like this.

```json
{"astra-max": {"order-three-low-fares": ["<folder of a trial>", "<folder>", "<folder>"]}}
```

It holds paths and is kept with the runs, not here. Every listed record is scored using the code given with `--code`. A pass requires both `end.all_pass` and
`completion.all`. A trial whose result has no price takes it from the `trials.csv` two folders up.
Use `--keep-existing` to replace only the listed model, effort and task combinations. This preserves earlier tasks in the same row.

The analysis covers the 246 failed trials on the original 19 tasks. Reviewers classified each by the first step that went wrong.
The evidence stays with the runs. `data/analysis_source.json` holds the names, the pairs and the quotes shown.
When a reviewed trial changes, update its evidence and export again. The exporter checks every failed trial and quote.
The review of the trials of 24–26 December is kept under `data/2026-12-26/` with its board and is no longer on the page.

To add a row: write it in `data/leaderboard_source.json`, name its trials in the list, export, build. To add a task: put it under
its type and under the need it has in the same file, with its route and a line; every row that played it needs its three trials, or an entry under `fewer`.
To take a task off the board: copy the four data files to `data/<date>/`, delete the task from its type, its need and `tasks` in the source file, name it under
`withdrawn`, export with an empty JSON object as the trials file and `--keep-existing`, take its trials out of the evidence and export the analysis.
Then read the page's sentences again. For a catalogue-only addition, pass an empty JSON object as the trials file, use `--keep-existing` and keep the board date unchanged.
The exporter checks that previous task entries are intact. A task enters the results once a row has trials for it.
The `additional_tasks` list in `data/leaderboard_source.json` defines the new tasks of the leaderboard. The chart defaults to all tasks when every row covers them.
The original comparison includes tasks shared by all rows that played at least one original task.
The tables by need and by task show a dash for each combination without trials.
A row with a `note` in the source file stands last under its own heading and gets a dashed ring in the frontier charts.

| Path | Content |
|---|---|
| `src/site/page.py`, `src/site/hero.html`, `src/site/foot.html`, `src/site/site.css`, `src/site/parts.css`, `src/site/parts.js` | The page: the list of parts and sections (`PARTS`), the opening with its four doors, and where each drawing goes. The build stops when the sections of a part are not those of the list, when a drawing has no place, or when a figure is named that does not exist. `parts.js` shows the part a link leads into; without script all parts stand one below the other |
| `src/site/live.py`, `src/site/live.css`, `src/site/live.js`, `assets/app/` | See it run: the online app in seven pictures (one person's day, a flight booked, the airline moving it, the call behind a page), one step at a time, and the link to the app with its access code. The pictures are taken in a browser from the app on a world with made-up flights; the app does not let itself be framed by another site |
| `src/site/benchmark.html`, `src/site/person.html`, `src/site/coordination.html`, `src/site/verifier.html`, `src/site/validation.html` | The text of Benchmark. Every section starts with a drawing; long lists are folded (`details class="more"`). Maya, Daniel, Priya and Lucas with their flights XA103 and XA101 are the example of every section |
| `src/site/plans.py` | The seven drawings of structure: the world, the sequence of messages between two people and their assistants, the five steps of coordination, the way from a record to the board with what each step was tested with, the architecture, three ways to take a seat, and the way of a task. Prices, hours and satisfactions come from `data/tutorial.json`, the counts of failures from `data/analysis.json` |
| `src/site/validation.py` | The twelve tests and the table that puts each question of the verifier beside an example, its metric and its test. The counts are written by hand from section 5 of the code's `docs/DESIGN.md` and from `docs/tasks/RUBRIC.md`: read them again when those change |
| `src/site/tutorial.js`, `src/site/tutorial.css`, `data/tutorial.json` | The figures one can turn: fares that move, an airline's change, one purchase in nine steps, what a plan costs a person, four people under one plan. They read `data/tutorial.json`, which `tools/export_tutorial.py` writes by playing one small invented world with the environment's own code; `world.costs` there is the scorer's own table of what every flight comes to for every person |
| `src/site/results.html`, `src/site/tasks.html`, `src/site/developers.html`, `src/site/report.css` | The text of Results, Tasks & Replay and Developers, with the notes on how the runs were made. What they say of the results is written by hand: read it again after every export. The commands of Developers that ask no model were run on 1 January 2027; of the others only the options were checked |
| `src/site/kinds.py` | The ten families of tasks (who flies together, purchase order, hidden limits, preference conflict, change of plans, round trip, flight delay, shared ride, connecting flights, sold out): a card each with a drawing made here, with illustrative times and the actual fare change in `order-three-low-fares`; and below them the four things a task can need of an assistant (ask the owner, hold the purchase, place the last seat, recheck the plan), which every task has one of. Names, sentences and tasks are read from `kinds` and `needs` in `data/leaderboard.json`; they are written by hand in `data/leaderboard_source.json`, and every family needs its drawing |
| `src/site/replay.py`, `src/site/replay.js` | Episode replay: the recorded run of the example (`data/tutorial.json`), entry by entry, with how each person stands; and the choice of pairs in Compare two runs. No run of a task is replayed, because those hold real flights |
| `src/site/analysis.py`, `src/site/analysis.css`, `data/analysis.json`, `tools/export_analysis.py` | Why trials failed: four ways to fail, passes by when the ticket that settles the trip was bought, and the ways by row, all in Capability breakdown; and one failed and one passed trial for each way in Compare two runs, with what the verifier found in both, taken from the board. `--evidence <folder> --trials <trials.json>` checks the filing and the quotes against the records and counts. `--outcomes-only` counts the endings alone, for a board whose failures are not filed yet; `analysis.outcome_summary` shows those |
| `src/site/room.py`, `src/site/room/` | The drawing of one room: a drawn portrait for each person, the maker's mark of the model in each seat (in the board's colours), the app and the flight supplier with line icons over their words, and the marks of four carriers of the listing. `room.py` reads the pictures in `room/` as XML and passes on plain shapes only; `room/CREDITS.md` says where each picture comes from and under what terms |
| `src/site/flows.py`, `src/site/verifier.css`, `src/site/verifier.js` | The drawings that say who decides what, from the same pictures: a person played and checked (with an answer of `data/people.json`; the build stops if its first draft is no longer one that was sent back), the seven questions and the one pass, and the way from the rules to a pass with four made-up runs to follow. Its small functions draw the boxes, lines and tags of `plans.py` too. Grey is code, blue a model, a black line a person who reads, a dashed line what is not in use yet. The counts of the seven questions are written by hand at the head of `flows.py`: they are of 44 test trials of 31 December 2026 that are not on the board |
| `src/site/people.js`, `src/site/people.css`, `data/people.json`, `tools/export_people.py` | The person, played by a model: how a figure of the card gets into a first message, one message through hearing, deciding, writing and checking with every draft, and the eight kinds of typing. `tools/export_people.py` has the four friends of the invented world played by a model with the environment's own code and writes `data/people.json`: messages, drafts and objections are as they were made, and no task of the benchmark is in it. The trials on the board were played with people whose words were scripted; the notes on the runs say so |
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
| `src/site/board.js`, `src/site/board.css`, `data/leaderboard_source.json`, `data/leaderboard.json` | The board and everything counted from it. The leaderboard: one bar a row with pass^3 (tasks passed in all three trials), pass@3 (tasks passed at least once) and pass@1 (trials passed, with its 95% interval). pass@1 against the cost of an episode on a log scale, with the frontier, and against its time. Both for the selected set of tasks. Then the verifier's questions and the needs row by row, how many of the four were well served, how often a task is solved again, the explorer (every task in one line, a square a trial, with filters; a line opens on what is hard and on each trial) and what the measures count (one stored trial, person by person, and one row of the board counted three ways). `leaderboard_source.json` is written by hand: the rows (each with its maker and colour), the types, the needs, and a route and a line for each task. A row carries its maker's mark, drawn from the Simple Icons set (CC0 1.0; the marks themselves belong to their owners). `leaderboard.json` is written by `tools/export_leaderboard.py`: of every trial the people served, the tickets, the two readings, the ending, seconds, list-price cost and calls. It refuses to write a flight, an address or a path |
| `src/site/report.js`, `data/report_tasks.json`, `data/report_results.json`, `tools/export_report.py` | Not on the page any more and not read by `build.py`. The set of eighteen measured on the interface before the rebuild: the setup of every task, every trial, and the script that opened them on the page |
