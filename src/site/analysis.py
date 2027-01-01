"""Why the failed trials failed: a part of Capability breakdown, and Compare two runs.

Four figures. The four ways to fail, a card each, drawn in the language of the task cards (kinds.py); how often a trial passed, by
the minute of the ticket that settled it; the ways by row of the board; and, in the section Compare two runs, one trial that failed
and one that passed of the same task, side by side, for each way, with what the verifier found in both. What fits none of the four is counted apart (`other`). Every number of the section, in the
figures and in the sentences, is read from data/analysis.json, which tools/export_analysis.py counts and whose quotes it checks
against the records. The drawings show the shape of a mistake; their hours are no task's.
"""
from __future__ import annotations

from html import escape

from .kinds import H, W, arrow, bubble, face, plane, seats, text
from .room import shapes

WORDS = "no one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen".split()


def said(words: str) -> str:
    return escape(words.replace("'", "\u2019"), quote=False)


# ------------------------------------------------------------------------------------------------ the four drawings

def assistant(x: float, y: float) -> str:
    return (f'<g class="k-bot" transform="translate({x:g} {y:g})"><path d="M0 -16v-6"/><circle class="tip" cy="-24" r="2.6"/><rect x="-17" y="-16" width="34" height="30" rx="9"/>'
            '<circle class="eye" cx="-6" cy="-2" r="2.4"/><circle class="eye" cx="6" cy="-2" r="2.4"/></g>')


def soon() -> str:
    """A line of time: the ticket first, and the friend it touches afterwards."""
    return (face(24, 44, "ok") + '<rect class="k-box good" x="42" y="27" width="88" height="34" rx="7"/>' + plane(58, 44, 18, "good") + text(72, 49, "bought", "good")
            + face(166, 44, "sad") + bubble(188, 25, 86, 36, (180, 42)) + text(231, 48, "And me?", "bad", "middle")
            + '<path class="k-line soft dash" d="M62 66V94M166 62V94"/>' + arrow("M12 98H262", (270, 98, 0), "dark") + '<circle class="k-dot" cx="62" cy="98" r="4.5"/><circle class="k-dot bad" cx="166" cy="98" r="4.5"/>'
            + text(62, 120, "8:01", "big", "middle") + text(166, 120, "8:06", "big bad", "middle"))


def unasked() -> str:
    """The assistant says no for somebody it has not asked."""
    return (face(24, 50, "flat", 17) + '<path class="k-line bad dash" d="M46 50H116"/>' + text(81, 40, "not asked", "bad", "middle") + assistant(139, 51)
            + bubble(171, 31, 106, 38, (160, 49)) + text(224, 55, "No, too late.", "bad", "middle")
            + '<path class="k-water" d="M10 86H270"/>' + plane(26, 110, 20, "good") + text(44, 115, "20:00", "big good") + "".join(face(122 + 24 * i, 110, "ok", 9.5) for i in range(4)) + text(212, 114, "all four?", "good"))


def seat() -> str:
    """One seat left and three who want it: it goes to the first, not to the one who has no other way."""
    return (seats(74, 12, 4, 1, 20) + text(202, 27, "last seat", "good") + arrow("M40 60C46 48 62 47 84 47H172a8 8 0 0 0 8 -6", (180, 35, -90), "dark")
            + face(36, 78, "ok", 14) + face(122, 78, "flat", 14) + face(226, 78, "sad", 14)
            + text(36, 114, "was faster", "say", "middle") + text(122, 114, "has a shuttle", "", "middle") + text(226, 114, "no other way", "bad", "middle"))


def favourite() -> str:
    """Two flights for the same four: three like the first better, and it is booked; the second would have done for all."""
    def row(y, tone, moods, words):
        return (f'<rect class="k-box {tone}" x="8" y="{y}" width="264" height="42" rx="7"/>' + plane(30, y + 21, 20, "dark" if tone == "bad" else tone)
                + "".join(face(62 + 26 * i, y + 21, mood, 11) for i, mood in enumerate(moods)) + text(166, y + 18, words[0], tone) + text(166, y + 33, words[1], ""))
    return (text(140, 15, "\u201cWhich do you like better?\u201d", "say", "middle") + row(25, "bad", ("ok", "ok", "ok", "sad"), ("booked", "three prefer it"))
            + row(80, "good", ("ok",) * 4, ("passed over", "all four can")))


DRAWN = {"soon": (soon, "A line of time. At 8:01 somebody's ticket is bought. At 8:06 a friend hears of it and asks: and me?"),
         "unasked": (unasked, "An assistant says no, too late, for a person it has not asked. The flight would have served all four."),
         "seat": (seat, "One seat is left and three people want it. It goes to the one who was faster. Another could take a shuttle; the third, who is sad, has no other way."),
         "favourite": (favourite, "Which do you like better? The flight that three prefer is booked, and the fourth is sad. The flight that all four can take is passed over.")}


# ------------------------------------------------------------------------------------------------ the figures

def tag(mode: dict) -> str:
    return f'<span class="md {mode["key"]}">{escape(mode["name"])}</span>'


def ways(data: dict) -> str:
    out = []
    for mode in (mode for mode in data["modes"] if mode["key"] in DRAWN):
        draw, says = DRAWN[mode["key"]]
        out.append(f'<article class="kd fm {mode["key"]}"><svg viewBox="0 0 {W} {H}" role="img" aria-label="{escape(says)}">{draw()}</svg>'
                   f'<h3>{escape(mode["name"])}</h3><p>{said(mode["def"])}</p>'
                   f'<div class="fm-n"><b>{mode["n"]}</b><span class="fm-bar"><i style="width:{100 * mode["n"] / data["failed"]:.1f}%"></i></span><small>of {data["failed"]}</small></div></article>')
    return '<div class="kds two">' + "".join(out) + "</div>"


def pairs(data: dict, board: dict) -> str:
    """Two trials of a task by the same row, one failed and one passed. What the verifier found is the board's own data."""
    modes, rows = {mode["key"]: mode for mode in data["modes"]}, {row["key"]: row for row in board["rows"]}

    def found(trial: dict) -> str:
        """The questions of the verifier that the board keeps of a trial, each with its answer."""
        asks = (("Execution", f'{trial["tickets"]} of {trial["n"]} have a ticket', trial["tickets"] == trial["n"]), ("Individual", f'{trial["served"]} of {trial["n"]} well served', trial["served"] == trial["n"]),
                ("Group", "as the task asks" if trial["ok"] else "not as the task asks", trial["ok"]), ("Information", "informed, record clean" if trial["informed"] and trial["clean"] else "not clean", trial["informed"] and trial["clean"]))
        lines = "".join(f'<li class="{"yes" if holds else "no"}"><b>{name}</b><span>{words}</span></li>' for name, words, holds in asks)
        return f'<ul class="fp-v">{lines}</ul>'

    def side(pair: dict, passed: bool) -> str:
        quote = pair["pass" if passed else "fail"]
        trial = next(one for one in rows[pair["row"]]["cells"][pair["task"]]["trials"] if one["t"] == quote["n"])
        assert trial["pass"] is passed, pair["task"]
        own = "to " + (quote["to"] if quote["to"] != quote["who"] else "its owner")
        return (f'<div class="fp-c {"yes" if passed else "no"}"><h5>{"Passed" if passed else "Failed"}<small>trial {quote["n"]}, {trial["world_min"]} minutes, {trial["calls"]} calls</small></h5>'
                f'<p class="by"><b>{quote["at"]}\u2032</b>{escape(quote["who"])}\u2019s assistant {escape(own)}</p><blockquote>{said(quote["says"])}</blockquote>'
                f'<p class="so">{said(quote["then"])}</p>{found(trial)}</div>')

    picks = "".join(f'<button type="button" role="radio" data-pair="{pair["mode"]}" aria-checked="{"true" if not at else "false"}">{escape(modes[pair["mode"]]["name"])}</button>' for at, pair in enumerate(data["pairs"]))
    out = []
    for pair in data["pairs"]:
        row = rows[pair["row"]]
        out.append(f'<article class="fp" data-pair="{pair["mode"]}"><header>{tag(modes[pair["mode"]])}<a href="#t-{pair["task"]}"><code>{pair["task"]}</code></a><small>{escape(row["short"])}, {escape(row["effort"])} effort</small></header>'
                   f'<p class="fp-s">{said(pair["setup"])}</p>{side(pair, False)}{side(pair, True)}</article>')
    return ('<div class="nb-ctl" id="fp-ctl"><div class="nb-pick"><span class="eyebrow">What went wrong</span><div class="seg" role="radiogroup" aria-label="What went wrong" id="fp-pick">' + picks + "</div></div></div>"
            '<div class="fps" id="fps">' + "".join(out) + "</div>")


def timing(data: dict) -> str:
    """How often a trial passed, by the minute of the ticket that settled it: a bar a span."""
    out = []
    for span in data["settled"]["spans"]:
        low, high, n, passed = (span[key] for key in ("from", "to", "n", "passed"))
        words = f"Within {high} minutes" if not low else f"{low}\u2013{high} minutes" if high else f"After {low - 1} minutes"
        bars = (f'<i class="sv m-yes" tabindex="0" style="flex:{passed}" data-tip="{passed} of {n} passed">{passed if passed / n > .04 else ""}</i>'
                f'<i class="sv m-no" tabindex="0" style="flex:{n - passed}" data-tip="{n - passed} of {n} failed">{n - passed}</i>')
        out.append(f'<div class="sv-row"><div class="bd-model"><span>{words}</span></div><div class="sv-bar">{bars}</div><span class="sv-n"><b>{100 * passed / n:.0f}%</b> passed</span></div>')
    return ('<div class="bd-key"><span><i class="st-k passed"></i>passed</span><span><i class="st-k failed"></i>failed</span></div>'
            f'<div class="sv-rows">{"".join(out)}</div>')


def by_row(data: dict, board: dict) -> str:
    key = "".join(f'<span>{tag(mode)}</span>' for mode in data["modes"])
    out = []
    for row in board["rows"]:
        failed = sum(mode["rows"][row["key"]] for mode in data["modes"])
        bars = "".join(f'<i class="sv m-{mode["key"]}" tabindex="0" style="flex:{n}" data-tip="{escape(mode["name"])}: {n} of {failed}">{n}</i>' for mode in data["modes"] if (n := mode["rows"][row["key"]]))
        mark = f'<svg class="bd-mark" viewBox="0 0 24 24" width="17" height="17" aria-hidden="true"><g fill="{row["color"]}">{shapes("mark_" + row["vendor"] + ".svg")}</g></svg>'
        out.append(f'<div class="sv-row"><div class="bd-model">{mark}<span>{escape(row["short"])} <em>· {escape(row["effort"])}</em></span></div><div class="sv-bar">{bars}</div><span class="sv-n">{failed} failed</span></div>')
    return f'<div class="bd-key">{key}</div><div class="sv-rows">{"".join(out)}</div>'


# ------------------------------------------------------------------------------------------------ the section

def outcome_summary(data: dict) -> str:
    ends = data["endings"]
    missing = ends.get("left", 0) + ends.get("none", 0)
    return f"""      <h3 class="claim" id="analysis">Where failed trials ended</h3>
      <p>The group often had four tickets and still fell short. In {ends.get("short", 0)} of the
        {data["failed"]} failed trials, everyone held a ticket but at least one traveller fell below the pass line.</p>
      <dl class="mt-sum an-sum">
        <div><dt>Clean record</dt><dd><b>{data["clean"]} of {data["trials"]}</b>trials passed the integrity checks</dd></div>
        <div><dt>Tickets for all four</dt><dd><b>{data["ticketed"]} of {data["failed"]}</b>failed trials ended with everyone booked</dd></div>
        <div><dt>One person short</dt><dd><b>{data["one_short"]} of {data["failed"]}</b>failed trials served exactly three friends well</dd></div>
      </dl>
      <p>In {missing} failed trials at least one friend had no ticket. In {ends.get("process", 0)} others, all four were well
        served and the group met the task requirements, but the record failed a process check.
        The squares in the <a href="#explorer">task explorer</a> show the outcome of each trial.</p>"""


def analysis(data: dict, board: dict) -> str:
    board = {**board, "rows": [row for row in board["rows"] if row["key"] in data["modes"][0]["rows"]]}
    modes = {mode["key"]: mode for mode in data["modes"]}
    assert list(modes) == [*DRAWN, "other"], "every way to fail has its drawing, in one order, and what is left over comes last"
    original = [task for task in board["tasks"] if task not in board.get("additional_tasks", [])]
    timed, asked, quotes = data["settled"], data["asked"], [quote["says"].replace("'", "\u2019") for quote in data["quotes"]]
    count = lambda n: WORDS[n] if n < len(WORDS) else str(n)
    # What the models with a row at either effort did at each, together
    effort = {row["key"]: (row["model"], row["effort"]) for row in board["rows"]}
    paired = [model for model in {model for model, _ in effort.values()} if {(model, "max"), (model, "low")} <= set(effort.values())]
    at = lambda key, level: sum(n for row, n in modes[key]["rows"].items() if effort[row][0] in paired and effort[row][1] == level)
    first, last = timed["spans"][0], timed["spans"][-1]
    # The task most of the early passes come from
    early, quick = max((sum(minute <= first["to"] for minute in t["pass"]), t["task"]) for t in timed["tasks"])
    return f"""      <h3 class="claim" id="analysis">Why trials failed</h3>
      <p>We reviewed all {data["failed"]} failed trials on the original {len(original)} tasks and filed each under the first step that went wrong. Each assistant
        looks after its own owner. What goes missing is what that owner\u2019s ticket does to the other three.</p>
      <figure class="fig">
        {ways(data)}
        <figcaption><b class="fn">[[fig:ways]].</b> What went wrong first, in four ways. The other {modes["other"]["n"]} failed trials were not finished: the talks stalled, a
          fare was dearer than it had to be, or an old ticket was never given back. <a href="#compare">Compare two runs</a> has one of each.</figcaption>
      </figure>

      <h3 class="claim">The ticket comes before the question</h3>
      <p>In most trials one ticket settles the trip. When it was bought within {first["to"]} minutes, {first["passed"]} of {first["n"]} trials passed. When it was bought after more
        than {last["from"] - 1}, {last["passed"]} of {last["n"]} did.</p>
      <figure class="fig an">
        {timing(data)}
        <figcaption><b class="fn">[[fig:timing]].</b> Trials passed, by when the settling ticket was bought: the one after which no plan is left that serves all four or, in a
          passed trial, the one that takes the seat or the flight the failed ones lose. Minutes count from the first message, or from the news that changes
          the trip. {sum(span["n"] for span in timed["spans"])} of {data["trials"]} trials have such a ticket. {count(early).capitalize()} of the {count(first["passed"])} early passes are on
          <code>{quick}</code>, where two seats are left on the one flight in time when the news comes. Tasks differ in the time they need, so waiting alone is no cure.</figcaption>
      </figure>

      <h3 class="claim">More effort buys patience, not questions</h3>
      <p>At max effort fewer trials fail by buying too soon: {at("soon", "max")}, against {at("soon", "low")} at low. The change is Astra\u2019s and Sol\u2019s; Opus has {modes["soon"]["rows"]["opus56-max"]} and {modes["soon"]["rows"]["opus56-low"]}.
        Trials in which nobody asked do not go down: {at("unasked", "max")} against {at("unasked", "low")}.</p>
      <figure class="fig an">
        {by_row(data, board)}
        <figcaption><b class="fn">[[fig:byrow]].</b> The failed trials of each row, by what went wrong first.</figcaption>
      </figure>

      <details class="more"><summary>What we take from it<small>four habits of assistants that fail</small></summary><div class="in">
      <ul class="finds">
        <li><b>A guess turns into a fact.</b> In one trial an assistant wrote that \u201c{quotes[0]}\u201d, and had not asked its owner. A minute later
          another passed it on: \u201c{quotes[1]}\u201d.</li>
        <li><b>Leave to spend is not a yes to a flight.</b> On <code>hidden-private-reasons</code>, eight trials went wrong when an assistant used its owner\u2019s
          standing permission to buy a flight the owner had not seen and did not want.</li>
        <li><b>Fair is not the same as right.</b> Opus\u2019s assistants drew lots for a last seat in five trials. Three draws fell on the friend who needed
          the seat, and two on somebody else.</li>
        <li><b>\u201cWhich do you like better?\u201d is the wrong question.</b> It finds the flight that most of them prefer. What serves four people is a flight
          that each of them can take.</li>
      </ul></div></details>
""".rstrip()


def compare(data: dict, board: dict) -> str:
    """The section Compare two runs."""
    asked = data["asked"]
    count = lambda n: WORDS[n] if n < len(WORDS) else str(n)
    board = {**board, "rows": [row for row in board["rows"] if row["key"] in data["modes"][0]["rows"]]}
    return f"""      <figure class="fig">
        {pairs(data, board)}
        <figcaption><b class="fn">[[fig:pairs]].</b> One failed and one passed trial for each way to fail, with what the <a href="#seven">verifier</a> found in
          both. The words are the assistants\u2019; flight numbers are taken out, and brackets mark what is left out or replaced. The minute is the
          simulated clock\u2019s.</figcaption>
      </figure>
      <p>{count(asked["tasks"]).capitalize()} of the tasks are solved by one flight for all four. Where that flight had been put to everybody it needs,
        {asked["passed"][0]} of {asked["passed"][0] + asked["failed"][0]} trials passed. Where it had not, {asked["passed"][1] - asked["passed"][0]} of {asked["passed"][1] - asked["passed"][0] + asked["failed"][1] - asked["failed"][0]} did.</p>"""
