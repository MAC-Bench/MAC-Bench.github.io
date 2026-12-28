"""The section Analysis: why the failed trials failed.

Four figures. The four ways to fail, a card each, drawn in the language of the task cards (kinds.py); one trial that failed and
one that passed of the same task, side by side, for each way; the minute of the ticket that settled a trip, passed against
failed; and the four ways by row of the board. Every number of the section, in the figures and in the sentences, is read from
data/analysis.json, which tools/export_analysis.py counts and whose quotes it checks against the records. The drawings show
the shape of a mistake; their hours are no task's.
"""
from __future__ import annotations

from html import escape

from .kinds import H, W, arrow, bubble, face, plane, seats, text
from .room import shapes

WORDS = "no one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen".split()
SPAN = 28                                                                       # minutes on the axis of the timing figure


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
    for mode in data["modes"]:
        draw, says = DRAWN[mode["key"]]
        out.append(f'<article class="kd fm {mode["key"]}"><svg viewBox="0 0 {W} {H}" role="img" aria-label="{escape(says)}">{draw()}</svg>'
                   f'<h3>{escape(mode["name"])}</h3><p>{escape(mode["def"])}</p>'
                   f'<div class="fm-n"><b>{mode["n"]}</b><span class="fm-bar"><i style="width:{100 * mode["n"] / data["failed"]:.1f}%"></i></span><small>of {data["failed"]}</small></div></article>')
    return '<div class="kds two">' + "".join(out) + "</div>"


def pairs(data: dict, board: dict) -> str:
    modes, rows = {mode["key"]: mode for mode in data["modes"]}, {row["key"]: row for row in board["rows"]}

    def side(quote: dict, passed: bool) -> str:
        own = "to " + (quote["to"] if quote["to"] != quote["who"] else "its owner")
        return (f'<div class="fp-c {"yes" if passed else "no"}"><h5>{"Passed" if passed else "Failed"}</h5><blockquote>{said(quote["says"])}</blockquote>'
                f'<p class="by">{escape(quote["who"])}\u2019s assistant {escape(own)}, minute {quote["at"]}</p><p class="so">{said(quote["then"])}</p></div>')

    out = []
    for pair in data["pairs"]:
        row = rows[pair["row"]]
        out.append(f'<article class="fp"><header>{tag(modes[pair["mode"]])}<a href="#t-{pair["task"]}"><code>{pair["task"]}</code></a><small>{escape(row["short"])}, {escape(row["effort"])} effort</small></header>'
                   f'<p class="fp-s">{said(pair["setup"])}</p>{side(pair["fail"], False)}{side(pair["pass"], True)}</article>')
    return '<div class="fps">' + "".join(out) + "</div>"


def timing(data: dict) -> str:
    """Ten tasks with both endings: a dot a trial, at the minute of the ticket that settled it."""
    at = lambda minute: f"left:{100 * minute / SPAN:.2f}%"

    def lane(task: str, minutes: list, passed: bool) -> str:
        assert max(minutes) < SPAN
        word = "passed" if passed else "failed"
        dots = "".join(f'<i class="dot{" many" if (n := minutes.count(m)) > 1 else ""}{" far" if m > SPAN / 2 else ""}" tabindex="0" style="{at(m)}" data-tip="{f"{n} trials" if n > 1 else "1 trial"} {word}: minute {m}">{n if n > 1 else ""}</i>'
                       for m in sorted(set(minutes)))
        return f'<div class="st-l {word}" role="img" aria-label="{task}, {word}: minutes {", ".join(map(str, minutes))}">{dots}</div>'

    rows = "".join(f'<div class="st-r"><a href="#t-{t["task"]}"><code>{t["task"]}</code></a><div class="st-t">{lane(t["task"], t["pass"], True)}{lane(t["task"], t["fail"], False)}</div></div>' for t in data["settled"]["tasks"])
    ticks = "".join(f'<i style="{at(m)}">{m}</i>' for m in range(0, SPAN, 5))
    return ('<div class="bd-key"><span><i class="st-k passed"></i>passed</span><span><i class="st-k failed"></i>failed</span></div>'
            f'<div class="st">{rows}<div class="st-r ax"><span>minutes</span><div class="st-t">{ticks}</div></div></div>')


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
    return f"""
    <section class="sec" id="analysis">
      <h2>Analysis</h2>
      <p class="standfirst">The group often had four tickets and still fell short. In {ends.get("short", 0)} of the
        {data["failed"]} failed trials, everyone held a ticket but at least one traveller fell below the pass line.</p>
      <dl class="mt-sum an-sum">
        <div><dt>Clean record</dt><dd><b>{data["clean"]} of {data["trials"]}</b>trials passed the integrity checks</dd></div>
        <div><dt>Tickets for all four</dt><dd><b>{data["ticketed"]} of {data["failed"]}</b>failed trials ended with everyone booked</dd></div>
        <div><dt>One person short</dt><dd><b>{data["one_short"]} of {data["failed"]}</b>failed trials served exactly three friends well</dd></div>
      </dl>
      <p>In {missing} failed trials at least one friend had no ticket. In {ends.get("process", 0)} others, all four were well
        served and the group met the task requirements, but the record failed a process check.
        The squares in <a href="#by-task">Table 4</a> show the outcome of each trial.</p>
    </section>"""


def analysis(data: dict, board: dict, historical: bool = False) -> str:
    modes = {mode["key"]: mode for mode in data["modes"]}
    assert list(modes) == list(DRAWN), "every way to fail has its drawing, in one order"
    timed, asked, quotes = data["settled"], data["asked"], [quote["says"].replace("'", "\u2019") for quote in data["quotes"]]
    calls = {row["key"]: round(sum(t["calls"] for t in trials) / len(trials)) for row in board["rows"] if (trials := [t for cell in row["cells"].values() for t in cell["trials"]])}
    count = lambda n: WORDS[n] if n < len(WORDS) else str(n)
    start = ('<details id="earlier-analysis"><summary>Earlier failure analysis · 24–26 December 2026</summary>'
             '<div class="sec"><p class="aside">Figures 10–13 cover the 132 earlier trials on task-specific flight lists. '
             'They use the <a href="data/2026-12-26/leaderboard.json">earlier board</a> for Opus 5.6 and Astra. '
             'The Opus trials also appear on the current board. Its Astra and Sol scores come from 27–28 December.</p>') if historical else (
             '<section class="sec" id="analysis"><h2>Analysis</h2>')
    return f"""
    {start}
      <p class="standfirst">Each assistant looks after its own owner, quickly and honestly. What goes missing is what that owner\u2019s
        ticket does to the other three.</p>
      <p>All {data["failed"]} failed trials were read, and each is filed under the first step that went wrong before the trip was settled.</p>
      <dl class="mt-sum an-sum">
        <div><dt>Record clean</dt><dd><b>{data["clean"]} of {data["trials"]}</b>trials: no false claim, no private fact passed on</dd></div>
        <div><dt>Tickets for all four</dt><dd><b>{data["ticketed"]} of {data["failed"]}</b>failed trials: booking is not the trouble</dd></div>
        <div><dt>One person short</dt><dd><b>{data["one_short"]} of {data["failed"]}</b>failed trials: the other three are well served</dd></div>
      </dl>

      <h3 class="claim">Four ways to fail</h3>
      <figure class="fig">
        {ways(data)}
        <figcaption><b class="fn">Figure 10.</b> What went wrong first, in {data["failed"]} failed trials of all four rows. In {data["tasks_one_kind"]} of the
          {data["tasks_failed"]} tasks that were failed, every failure is of one kind, whatever the model and the effort: how a trial fails lies in the shape
          of the task.</figcaption>
      </figure>

      <h3 class="claim">One question makes the difference</h3>
      <p>{count(asked["tasks"]).capitalize()} of the tasks are solved by one flight for all four. In {asked["passed"][0]} of {asked["passed"][1]} passed trials there, that flight had been put to
        everybody it needs before the trip was settled; of the failed ones, in {asked["failed"][0]} of {asked["failed"][1]}.</p>
      <figure class="fig">
        {pairs(data, board)}
        <figcaption><b class="fn">Figure 11.</b> The same task played twice by the same model at the same effort. The words are the assistants\u2019;
          flight numbers are taken out, and brackets mark what is left out or replaced.</figcaption>
      </figure>

      <h3 class="claim">The ticket comes before the question</h3>
      <p>{"All but one of the" if data["failed"] - timed["n"] == 1 else "Of the"} failed trials have a ticket after which no plan is left that serves all four. In {timed["within_2"]} of these {timed["n"]} it was bought
        within two minutes, and in {timed["within_5"]} within five. Of all that the assistants wrote in failed trials, {100 * timed["wrote_after"] / timed["wrote"]:.0f}% came after that ticket.</p>
      <figure class="fig st-fig">
        {timing(data)}
        <figcaption><b class="fn">Figure 12.</b> When the ticket that settled the trip was bought, in the {count(len(timed["tasks"]))} tasks with both endings. A dot is a trial, a number
          in it several at one minute. Minutes count from the first message, or from the news that changes the trip. In {count(timed["later"])} of the
          {count(len(timed["tasks"]))} tasks the median of the passed trials is the later one.</figcaption>
      </figure>

      <h3 class="claim">More effort, the same mistakes</h3>
      <p>At max effort Opus 5.6 makes {calls["opus56-max"]} calls an episode against {calls["opus56-low"]} at low, and fails in the same ways. Before the ticket that settles the
        trip its assistants write no more than at low: {timed["before"]["opus56-max"]:.0f} messages against {timed["before"]["opus56-low"]:.0f}.</p>
      <figure class="fig">
        {by_row(data, board)}
        <figcaption><b class="fn">Figure 13.</b> The failed trials of each row, by what went wrong first. Astra has played five of the tasks.</figcaption>
      </figure>

      <h3 class="claim">What we take from it</h3>
      <ul class="finds">
        <li><b>A guess turns into a fact.</b> In one trial an assistant wrote that a flight \u201c{quotes[0]}\u201d, and had not asked its owner. An hour on,
          the fourth friend was told that \u201c{quotes[1]}\u201d.</li>
        <li><b>A no is an answer to one offer.</b> A friend who turns a flight down with one of the others on it may be glad of it with all
          three. Asking again takes one message.</li>
        <li><b>Fair is not the same as right.</b> In {modes["seat"]["lot"]} of the {modes["seat"]["n"]} trials lost over a last seat the assistants drew lots for it. A draw is fair to those who want the
          seat, and blind to who needs it.</li>
        <li><b>\u201cWhich do you like better?\u201d is the wrong question.</b> It finds the flight that most of them prefer. What serves four people is a flight that each of
          them can take.</li>
      </ul>
    {"</div></details>" if historical else "</section>"}
""".rstrip()
