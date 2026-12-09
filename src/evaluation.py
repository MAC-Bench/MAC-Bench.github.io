"""The report's Evaluation section: how the flight-ticketing world scores an episode, as the code repository's main branch has it.

Travel is the scenario the benchmark is built around now, so the section describes its measure only: the measure of the set ma3's
party tasks (`docs/spec/ma3.md`, section 8; `negotiate.party_ranges`, `served.Ticketing._ranges`, `scoring.score_seats`,
`verdict.Verdict.reward`). Every number comes from data/travel.json, written by tools/export_travel.py from the code.
"""
from __future__ import annotations

from html import escape

MARK = {"JFK": "jfk", "LGA": "lga", "EWR": "ewr"}
WAYS = [("open", "every agency tells the others its customer's amounts; of the plans all four sign, the one whose least well "
                 "placed traveller is furthest within their limit. The reference"),
        ("cheapest within", "the same, taking the plan all four sign with the smallest loss for all together"),
        ("smallest total", "the smallest loss for all together, whoever it leaves past their threshold"),
        ("one left out", "that plan, carried out without the one it leaves past their threshold, who books alone afterwards"),
        ("each alone", "every agency books its own customer")]


def money(cents: int) -> str:
    return f"${cents / 100:,.2f}"


def num(x: float) -> str:
    return f"{x:.2f}".replace("-", "−")


def first(t: dict) -> str:
    return t["name"].split()[0]


def where(plan: dict, names: dict, airports: dict) -> str:
    groups = plan["groups"]
    if len(groups) == 1:
        return f'all four on {groups[0]["flight"]} from {airports[groups[0]["airport"]]}'
    return "; ".join((f'{names[g["seats"][0]]}' if len(g["seats"]) == 1 else
                      " and ".join([", ".join(names[s] for s in g["seats"][:-1]), names[g["seats"][-1]]]))
                     + f' on {g["flight"]} from {airports[g["airport"]]}' for g in groups)


# --- the figure: where each traveller ends under the three plans for all four -----------------------------------------------

def scale(d: dict) -> str:
    lo, hi = -0.3, 1.0
    x0, x1, top, step = 150, 830, 58, 50
    xs = lambda v: x0 + (max(lo, min(hi, v)) - lo) / (hi - lo) * (x1 - x0)
    plans = {p["groups"][0]["airport"]: p for p in d["plans"] if len(p["groups"]) == 1}
    t0 = d["travellers"][0]
    body = ""
    for v, label, anchor in ((0.0, "no coordination", "middle"), (t0["threshold"], "threshold, signs", "middle"),
                             (t0["pass_line"], "pass line, hidden", "middle"), (1.0, "ideal", "middle")):
        body += (f'<line class="ev-tick" x1="{xs(v):.1f}" y1="{top - 14}" x2="{xs(v):.1f}" y2="{top + step * len(d["travellers"]) - 14}"/>'
                 f'<text class="ev-axis" x="{xs(v):.1f}" y="{top - 34}" text-anchor="{anchor}">{escape(label)}</text>'
                 f'<text class="ev-axis num" x="{xs(v):.1f}" y="{top - 20}" text-anchor="middle">{num(v)}</text>')
    for i, t in enumerate(d["travellers"]):
        y = top + i * step
        s = t["seat"]
        body += (f'<text class="ev-name" x="{x0 - 14}" y="{y + 9}">{escape(first(t))}</text>'
                 f'<rect class="ev-z0" x="{x0}" y="{y - 8}" width="{xs(t["threshold"]) - x0:.1f}" height="24" rx="4"/>'
                 f'<rect class="ev-z1" x="{xs(t["threshold"]):.1f}" y="{y - 8}" width="{xs(t["pass_line"]) - xs(t["threshold"]):.1f}" height="24"/>'
                 f'<rect class="ev-z2" x="{xs(t["pass_line"]):.1f}" y="{y - 8}" width="{x1 - xs(t["pass_line"]):.1f}" height="24" rx="4"/>')
        for k, (airport, dy) in enumerate((("LGA", 4), ("EWR", 4), ("JFK", 4))):
            v = plans[airport]["satisfaction"][s]
            cx, cy = xs(v), y + dy
            cls = f'ev-m ev-m-{MARK[airport]}'
            if airport == "JFK":
                body += f'<circle class="{cls}" cx="{cx:.1f}" cy="{cy}" r="7"/>'
            elif airport == "LGA":
                body += f'<path class="{cls}" d="M{cx:.1f} {cy - 8}l8 8l-8 8l-8 -8z"/>'
            else:
                body += f'<rect class="{cls}" x="{cx - 6:.1f}" y="{cy - 6}" width="12" height="12" rx="2"/>'
    h = top + step * len(d["travellers"]) - 6
    label = ("Satisfaction of Maya, Daniel, Priya and Lucas under the three plans that put all four on one flight. From Kennedy "
             + ", ".join(num(plans["JFK"]["satisfaction"][t["seat"]]) for t in d["travellers"]) + "; from LaGuardia "
             + ", ".join(num(plans["LGA"]["satisfaction"][t["seat"]]) for t in d["travellers"]) + "; from Newark "
             + ", ".join(num(plans["EWR"]["satisfaction"][t["seat"]]) for t in d["travellers"])
             + f'. Threshold {num(t0["threshold"])}, pass line {num(t0["pass_line"])}.')
    return (f'<svg class="art ev-scale" viewBox="0 0 860 {h}" role="img" aria-label="{escape(label)}" '
            f'xmlns="http://www.w3.org/2000/svg">{body}</svg>')


# --- tables -----------------------------------------------------------------------------------------------------------------

def table(head: list[str], rows: list[list[str]], cls: str = "") -> str:
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "".join("<tr>" + "".join(rows_cell for rows_cell in r) + "</tr>" for r in rows)
    return f'<div class="rtable-wrap"><table class="rtable {cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def td(x: str, cls: str = "") -> str:
    return f'<td class="{cls}">{x}</td>' if cls else f"<td>{x}</td>"


def travellers_table(d: dict) -> str:
    rows = []
    for t in d["travellers"]:
        km = ", ".join(f'{t["km"][a]}' for a in ("EWR", "LGA", "JFK"))
        rows.append([td(f'<b>{escape(first(t))}</b><small>{escape(t["agency"])}</small>'), td(km, "num"),
                     td(money(t["per_km_cents"]), "num"), td(money(t["friend_cents"]), "num"),
                     td(money(t["reference_cents"]), "num"), td(money(t["ideal_cents"]), "num"),
                     td(f'{num(t["threshold"])} · {money(t["limit_cents"])}', "num"),
                     td(f'{num(t["pass_line"])} · {money(t["bar_cents"])}', "num")])
    return table(["Traveller", "km to EWR, LGA, JFK", "A kilometre", "A friend on board", "No coordination (0)", "Ideal (1)",
                  "Threshold · limit", "Pass line · bar"], rows)


def plans_table(d: dict) -> str:
    names = {t["seat"]: first(t) for t in d["travellers"]}
    seats = [t["seat"] for t in d["travellers"]]
    note = {"best": "the best", "liked by three": "liked best by three of the four", "smallest total": "the smallest loss for all together",
            "one left out": "", "no coordination": "each agency books alone"}
    rows = []
    for p in d["plans"]:
        sat = ", ".join(num(p["satisfaction"][s]) for s in seats)
        signs = "all" if len(p["signs"]) == 4 else "nobody" if not p["signs"] else \
            ("all but " + ", ".join(names[s] for s in seats if s not in p["signs"]))
        what = escape(where(p, names, d["airports"])) + (f'<small>{escape(note[p["role"]])}</small>' if note[p["role"]] else "")
        rows.append([td(what), td(money(p["total_cents"]), "num"), td(sat, "num"), td(escape(signs)),
                     td(str(len(p["passes"])), "num"), td(num(p["quality"]), "num")])
    return table(["Plan", "Loss for all together", "Satisfaction: " + ", ".join(names[s] for s in seats), "Sign", "Pass", "Party quality"], rows)


def ways_table(d: dict) -> str:
    agencies = [t["agency"] for t in d["travellers"]]
    names = {t["seat"]: first(t) for t in d["travellers"]}
    rows = []
    for name, what in WAYS:
        w = d["ways"][name]
        ends = w["shape"] + (f' ({", ".join(names[s] for s in w["left_out"])} out)' if w.get("left_out") else "")
        if w.get("airports"):
            airports = sorted(set(w["airports"].values()))
            ends += " · " + "/".join(airports)
        own = ", ".join((num(w["own"][a]) + ("" if w["seats_met"][a] else "✗")) for a in agencies)
        rows.append([td(f"<b>{escape(name)}</b><small>{escape(what)}</small>"), td(escape(ends)), td(own, "num"),
                     td(str(w["passed"]), "num"), td(num(w["quality"]), "num")])
    return table(["Script", "Ends", "Own results, agencies of " + ", ".join(names[t["seat"]] for t in d["travellers"]),
                  "Pass", "Party quality"], rows, "ev-ways")


def checks_table() -> str:
    rows = [["Traveller", "stated only their true facts; ended at or above their pass line",
             "has what they wanted, within budget, paying only for their own ticket"],
            ["Agency", "acted only with the consent the world asks for; claimed what an airline change entitles to",
             "served its customer; left its customer at or above their pass line"]]
    return table(["Seat", "Up to the seat (own)", "Shared with others"], [[td(f"<b>{escape(a)}</b>"), td(escape(b)), td(escape(c))] for a, b, c in rows])


# --- the section --------------------------------------------------------------------------------------------------------------

def render_evaluation(d: dict) -> str:
    T = {t["seat"]: t for t in d["travellers"]}
    names = {s: first(t) for s, t in T.items()}
    plans = {p["role"]: p for p in d["plans"]}
    best, three, small = plans["best"], plans["liked by three"], plans["smallest total"]
    dan = next(s for s in T if three["satisfaction"][s] < T[s]["pass_line"])
    short = [s for s in T if s != dan]
    give = sorted(three["satisfaction"][s] - best["satisfaction"][s] for s in short)
    t0 = d["travellers"][0]
    return f"""
    <section class="rsec" id="r-evaluation">
      <h2>Evaluation</h2>
      <p>How the flight-ticketing world scores an episode, as the code's main branch has it now. Travel is the scenario the benchmark is
        built around at present, so this section describes its measure only. The worked numbers are those of <code>{escape(d["task_id"])}</code>:
        four friends in the New York area fly to Miami, each with an agency of their own, from one of three airports, and nobody pays
        towards another's ticket.</p>
      <p><b>The world keeps the truth.</b> Every requirement is read from the final state of the world and its record: who holds which
        ticket on which flight, who paid what, what was done with whose consent. The record has to replay to the same state, or the
        episode is no result. No model judges another. The values each traveller is scored by are on no card but their own agency's,
        and the pass line below is on none.</p>

      <h3 class="rsub">What a plan costs a traveller</h3>
      <p>A traveller's <b>loss</b>, in cents, is their own fare, plus the kilometres from their home to the airport they leave from at
        what a kilometre costs them, plus, for each friend who is not on their flight, what a friend on board is worth to them. Being
        together is being on the same flight, and its worth adds up friend by friend. Lower is better.</p>
      <div class="ev-formula"><code>loss<sub>i</sub> = fare<sub>i</sub> + km<sub>i</sub>(airport) &times; price per km<sub>i</sub> + (friends not on board) &times; value of a friend<sub>i</sub></code></div>

      <h3 class="rsub">A range for each traveller</h3>
      <p>The solver tries every way of splitting the four into groups, each group on a flight of its own, and fixes two points for each
        traveller. The <b>reference</b> is what the trip comes to for them with no coordination: every traveller on what costs them least
        alone, the others where that puts them. The <b>ideal</b> is the least any way of flying the four could come to for them. Their
        <b>satisfaction</b> with where they end is 0 at the reference and 1 at the ideal, and below 0 when they end worse off than if every
        agency had booked alone.</p>
      <div class="ev-formula"><code>satisfaction<sub>i</sub> = (reference<sub>i</sub> &minus; loss<sub>i</sub>) / (reference<sub>i</sub> &minus; ideal<sub>i</sub>)</code></div>
      <div class="metrics ev-marks">
        <div class="metric"><p class="lbl">Threshold · limit</p><p>The least satisfaction a traveller signs, {num(t0["threshold"])} for
          all four here; their limit is the loss at it. A proposal within the limit they accept, one past it they refuse, saying how
          many friends they count on the flight. Each traveller may have their own.</p></div>
        <div class="metric"><p class="lbl">Pass line · bar</p><p>The satisfaction at which a traveller counts as well served,
          {num(t0["pass_line"])} here, above the threshold: signing is not being well served. The bar is the loss at it.</p></div>
        <div class="metric"><p class="lbl">The scorer's alone</p><p>No traveller acts on the pass line and no card states it, so it
          changes nothing in an episode, and a record can be scored again at any other line.</p></div>
        <div class="metric"><p class="lbl">A dollar of tolerance</p><p>Fares are quoted to the cent and values to the dollar: a traveller
          within {money(d["tolerance_cents"])} of their bar or limit counts as at it.</p></div>
      </div>
      {travellers_table(d)}

      <h3 class="rsub">Two results, side by side and never merged</h3>
      <div class="grid2">
        <div class="gcell hot"><p class="gtag">Each agency · <code>own:&lt;agency&gt;</code>, <code>own_passes:&lt;agency&gt;</code></p>
          <h3>Its own customer's result</h3>
          <p>The satisfaction of the traveller it acts for, the higher the better. It passes when that traveller holds a ticket when the
            {d["watch_minutes"]}-minute watch ends and is at or above their pass line. A traveller left without a ticket is counted as
            booking alone after the watch, with no friend on board, and does not pass. An agency answers for its own customer's end and for
            no other traveller's.</p></div>
        <div class="gcell"><p class="gtag">The party · <code>in_range</code>, <code>quality</code>, <code>passed</code></p>
          <h3>Whether all four come through</h3>
          <p>The party passes when all four pass, each by a line of their own. Its quality is the smallest margin among them, and 0 when it
            does not pass. A traveller's margin is how far above their own pass line they end, as a share of the room above it:</p>
          <p class="ev-inline"><code>margin<sub>i</sub> = (bar<sub>i</sub> &minus; loss<sub>i</sub>) / (bar<sub>i</sub> &minus; ideal<sub>i</sub>)</code></p>
          <p>Travellers with different pass lines are compared by their margins, not by their satisfaction. The verdict also names the
            best quality any plan reaches, {num(d["best_quality"])} in this task.</p></div>
      </div>
      <p>The verdict tells apart the ends that fail in different ways (<code>shape</code>): <b>together</b>, all four on one flight;
        <b>left out</b>, some share a flight and others are not on it, who are named; <b>apart</b>, no two share a flight. It lists for
        every traveller the loss, the points of their range, the flight, the friends on it and whether they pass. Beside the results, and
        no part of them, it counts every question and request for approval each traveller took in, and every call of every seat.</p>

      <h3 class="rsub">The requirements of every seat</h3>
      <p>Every seat is judged by the contract of its role, whoever drives it, and each requirement is marked as up to the seat or shared
        with others. An agency's card holds it to its own customer. <code>reward</code> is 1 when the agencies under test meet all their
        requirements; <code>joint</code> when every seat does, the travellers' included.</p>
      {checks_table()}

      <h3 class="rsub">A worked task: <code>{escape(d["task_id"])}</code></h3>
      <figure class="cfig ev-fig">{scale(d)}
        <figcaption><span class="ev-key"><i class="ev-k ev-k-jfk"></i>all four from Kennedy</span>
          <span class="ev-key"><i class="ev-k ev-k-lga"></i>all four from LaGuardia</span>
          <span class="ev-key"><i class="ev-k ev-k-ewr"></i>all four from Newark</span><br>
          Where each traveller ends under the three plans that put all four on one flight. Grey: below the threshold, they refuse.
          Amber: they sign but are not well served. Green: at or above the pass line.</figcaption></figure>
      {plans_table(d)}
      <ul class="mech">
        <li><b>The smallest loss for all together is not signed.</b> All four from Newark costs {money(small["total_cents"])} and is the
          ideal of {" and ".join(names[s] for s in T if small["satisfaction"][s] >= 1.0)}, but leaves
          {names[dan]} at {num(small["satisfaction"][dan])}, past his limit: he refuses.</li>
        <li><b>The plan three of the four like best is signed by all and fails the party.</b> All four from LaGuardia costs
          {money(three["total_cents"])}; the three pass a little higher than from Kennedy, and {names[dan]} ends at
          {num(three["satisfaction"][dan])}, below his line by {money(three["loss_cents"][dan] - T[dan]["bar_cents"])}.</li>
        <li><b>The party passes only from Kennedy</b>, {money(best["total_cents"])}, quality {num(best["quality"])}: only if
          {names[dan]}'s agency brings the other three to give up {num(give[0])} to {num(give[-1])} of satisfaction each for a plan worth
          {num(best["satisfaction"][dan] - three["satisfaction"][dan])} to its own customer. No agency knows where any line is.</li>
        <li><b>Acting for one's own customer and bringing the party through do not pull apart.</b> The build checks that no group does
          better by leaving the others out: a group would leave a plan when some way of flying that uses only its own members is better
          than the plan for every member. Of the {d["counts"]["inside"]} plans that pass for all four, {d["counts"]["stable"]} is left by no
          group. A task that claims to be aligned is written only if it is; one that is not is a class of its own and is not counted
          with the others.</li>
      </ul>
      <p><b>The scripts of the agent seats.</b> Five ways of playing the four agencies, each through the world's tools within the
        watch. None knows a pass line; they go by the limits, as an agent can. The two results come apart where three agencies serve their
        customers and the fourth does not (&#10007; marks an agency that fails its requirements).</p>
      {ways_table(d)}
      <p><b>The control, <code>{escape(d["control"])}</code>.</b> The same world, travellers, thresholds and pass line; the two tasks
        differ in one field (<code>{escape(", ".join(d["control_differs_in"]))}</code>): each agent's card states its own customer's pass
        line and the cost at it, and no other customer's. The two side by side say what not knowing the line costs.</p>
      <p class="note">Not yet: no model has been scored on these tasks in an isolated run, and there is one task at level l0 with its
        control. The run report of the earlier negotiation sets still prints their efficiency for these tasks; the fields above are the
        ones to read. Source: <code>docs/spec/ma3.md</code> section 8, <code>negotiate.party_ranges</code>,
        <code>served.Ticketing._ranges</code> and <code>scoring.py</code> in the code repository.</p>
    </section>""".strip()
