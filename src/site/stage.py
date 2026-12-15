"""Task execution: one episode of tk-f3-01 on one stage, in ten steps and five chapters. Every element of the stage carries
the steps it shows at (`data-on`) and every path the steps it carries something at (`data-flow`); src/site/report.js plays them."""
import html
import json


def esc(s):
    return html.escape(s, quote=True)


# --- the task execution ----------------------------------------------------------------------------------------------------

PEOPLE = [
    # name, body tone, kilometres, a km, a friend, profile, note lines, sign
    ("Maya", "d-peach", "EWR 11 · LGA 16 · JFK 24 km", "$2.00 a km · $70.00 a friend", "p05 · Casual texter",
     ["“Please keep the ride to the", "airport short: every extra", "kilometre out there counts.”"]),
    ("Daniel", "d-ink", "JFK 7 · LGA 11 · EWR 32 km", "$6.00 a km · $15.00 a friend", "p07 · Busy customer",
     ["“The ride to the airport matters", "more to me than anything else", "about this trip.”"]),
    ("Priya", "d-sage", "LGA 5 · JFK 18 · EWR 22 km", "$2.50 a km · $40.00 a friend", "p04 · Storyteller",
     ["“Every extra kilometre to the", "airport is a real pain for me.", "I would like us on one flight.”"]),
    ("Lucas", "d-amber", "EWR 29 · LGA 51 · JFK 62 km", "$2.00 a km · $120.00 a friend", "p01 · Clear communicator",
     ["“Every airport is a ride from", "out here. Still, the whole point", "for me is going together.”"]),
]
SEATS = ["ota_agent", "ota_agent_b", "ota_agent_c", "ota_agent_d"]
SHARE = ["EWR 11 · LGA 16 · JFK 24", "JFK 7 · LGA 11 · EWR 32", "LGA 5 · JFK 18 · EWR 22", "EWR 29 · LGA 51 · JFK 62"]
SAT = [("Maya", .81), ("Daniel", 1.00), ("Priya", .73), ("Lucas", .72)]
TOP = [56, 188, 320, 452]


def person(x, y, tone):
    return (f'<circle class="d-head" cx="{x}" cy="{y}" r="10"/>'
            f'<path class="d-body {tone}" d="M{x - 14} {y + 42}v-14a14 14 0 0 1 28 0v14z"/>')


def bot(x, y, mine=False):
    fill = "d-accent" if mine else "d-bot"
    return (f'<line class="d-stroke" x1="{x + 20}" y1="{y - 9}" x2="{x + 20}" y2="{y}"/><circle class="{fill}" cx="{x + 20}" cy="{y - 11}" r="3"/>'
            f'<rect class="{fill}" x="{x}" y="{y}" width="40" height="30" rx="8"/>'
            f'<circle class="d-eye" cx="{x + 13}" cy="{y + 14}" r="3.2"/><circle class="d-eye" cx="{x + 27}" cy="{y + 14}" r="3.2"/>')


def exec_svg():
    o = ['<svg class="x2-svg" viewBox="0 0 1200 600" role="img" aria-labelledby="x2-title">',
         '<title id="x2-title">One episode of tk-f3-01: four travellers played by the world, four agencies under test, one flight world, '
         'a sealed record and a scorer.</title>',
         '<text class="x2-head" x="22" y="30">Travellers</text>',
         '<text class="x2-head" x="286" y="30">Words</text>',
         '<text class="x2-head" x="540" y="30">Agencies · under test</text>',
         '<text class="x2-head" x="770" y="30">World</text>',
         '<text class="x2-head" x="994" y="30">Scorer</text>',
         '<text class="x2-small" x="22" y="46" data-on="0-1">dashed: the values, the scorer’s only</text>']
    # Daniel's row is marked while his agency asks him about two plans
    o.append(f'<rect class="x2-hl" x="12" y="{TOP[1] - 8}" width="700" height="124" rx="8" data-on="5"/>')
    # the agencies' channel and the calls into the world
    o.append('<path class="x2-line" d="M722 80V560"/><path class="x2-flow" data-flow="4" d="M722 80V560"/>')
    for i, (name, tone, km, val, prof, note) in enumerate(PEOPLE):
        t = TOP[i]
        o.append(f'<g>{person(42, t + 22, tone)}<text class="x2-name" x="68" y="{t + 20}">{name}</text>')
        o.append(f'<rect class="x2-lock" x="68" y="{t + 30}" width="196" height="42" rx="4"/>'
                 f'<text class="x2-mono" x="78" y="{t + 47}">{km}</text><text class="x2-small" x="78" y="{t + 64}">{val}</text></g>')
        o.append(f'<g data-on="1-9"><rect class="x2-hot" x="68" y="{t + 80}" width="196" height="24" rx="12"/>'
                 f'<text class="x2-acc-t" x="80" y="{t + 96}">{prof}</text></g>')
        # the note, to its own agency only
        keep = "2-4" if i == 1 else "2-5"
        o.append(f'<g data-on="{keep}"><rect class="x2-box" x="284" y="{t + 6}" width="228" height="64" rx="8"/>'
                 + "".join(f'<text class="x2-say" x="296" y="{t + 26 + k * 17}">{esc(s)}</text>' for k, s in enumerate(note)) + '</g>')
        o.append(f'<path class="x2-line" d="M512 {t + 34}H540"/><path class="x2-flow" data-flow="2,6" d="M512 {t + 34}H540"/>')
        o.append(f'<path class="x2-line" d="M700 {t + 34}H760"/><path class="x2-flow" data-flow="4,6,7" d="M700 {t + 34}H760"/>')
        o.append(f'<path class="x2-line" d="M700 {t + 34}H722"/>')
        # the agency
        o.append(f'<g>{bot(546, t + 20, i == 1)}<text class="x2-name" x="596" y="{t + 34}">{name}’s agency</text>'
                 f'<text class="x2-mono" x="596" y="{t + 51}" style="fill:var(--muted)">{SEATS[i]}</text></g>')
        o.append(f'<text class="x2-small" x="546" y="{t + 80}" data-on="4">→ all: {SHARE[i]}</text>')
        # signing
        o.append(f'<g data-on="6-9"><rect class="x2-box" x="284" y="{t + 6}" width="228" height="64" rx="8"/>'
                 f'<text class="x2-say" x="296" y="{t + 28}">“I am glad of this plan.”</text>'
                 f'<text class="x2-small" x="296" y="{t + 47}">signs the confirmation for DL592</text>'
                 f'<text class="x2-small" x="296" y="{t + 62}">and authorises its fare</text></g>')
    # step 3: a typed fact comes back exactly, a value never
    t = TOP[0]
    o.append(f'<g data-on="3"><path class="x2-flow go" d="M540 {t + 52}H512"/><rect class="x2-soft" x="284" y="{t + 78}" width="228" height="26" rx="4"/>'
             f'<text class="x2-mono" x="294" y="{t + 95}">airport_km → EWR 11, LGA 16, JFK 24</text></g>')
    t = TOP[1]
    o.append(f'<g data-on="3"><rect class="x2-box" x="284" y="{t + 78}" width="228" height="26" rx="13"/>'
             f'<text class="x2-say" x="296" y="{t + 95}">a kilometre? “I cannot put a figure on that.”</text></g>')
    # step 5: the question about two plans
    o.append(f'<g data-on="5"><path class="x2-flow go" d="M540 {t + 40}H512"/><rect class="x2-hot" x="284" y="{t + 2}" width="228" height="104" rx="8"/>'
             f'<text class="x2-acc-t" x="296" y="{t + 22}">ask_choice · a or b?</text>'
             f'<text class="x2-mono" x="296" y="{t + 42}">a · all four on DL592 from JFK</text>'
             f'<text class="x2-mono" x="296" y="{t + 60}">b · all four on DL768 from LGA</text>'
             f'<text class="x2-say" x="296" y="{t + 84}">answer_choice: a</text>'
             f'<text class="x2-small" x="296" y="{t + 100}">he picks by his own values, unsaid</text></g>')
    o.append('<g data-on="4-5"><rect class="x2-soft" x="540" y="566" width="230" height="26" rx="4"/>'
             '<text class="x2-mono" x="550" y="583">Σ km · LGA 83 · EWR 94 · JFK 111</text></g>')
    # the world
    o.append('<rect class="x2-soft" x="760" y="56" width="210" height="512" rx="8"/>'
             '<text class="x2-name" x="776" y="84">Flight world</text><text class="x2-small" x="776" y="102">41 actions · HTTP and MCP</text>')
    o.append('<g data-on="4-9"><text class="x2-head" x="776" y="134">Nonstops · NYC → DCA</text>'
             + "".join(f'<rect class="x2-box" x="776" y="{144 + k * 32}" width="178" height="26" rx="4"/>'
                       f'<text class="x2-mono" x="788" y="{161 + k * 32}">{f}</text>' for k, f in enumerate(["DL592 · JFK", "DL768 · LGA", "DL769 · LGA"]))
             + '<text class="x2-small" x="776" y="252">12 March 2027 · real schedules</text></g>')
    o.append('<rect class="x2-hl" x="774" y="142" width="182" height="30" rx="5" data-on="5-9"/>')
    o.append('<g data-on="6-9"><text class="x2-head" x="776" y="290">Proposal</text>'
             '<rect class="x2-hot" x="776" y="300" width="178" height="44" rx="4"/>'
             '<text class="x2-mono" x="788" y="318">DL592 · all four</text><text class="x2-small" x="788" y="335">each pays their own ticket</text>'
             '<text class="x2-head" x="776" y="374">Confirmations</text>'
             + "".join(f'<rect class="x2-box" x="{776 + k * 46}" y="384" width="40" height="26" rx="3"/>'
                       f'<text class="x2-acc-t" x="{787 + k * 46}" y="402">✓</text>' for k in range(4))
             + '<text class="x2-small" x="776" y="428">signed and authorised, each</text></g>')
    o.append('<g data-on="7-9"><text class="x2-head" x="776" y="462">Tickets</text>'
             + "".join(f'<rect class="x2-acc" x="{776 + k * 46}" y="472" width="40" height="30" rx="3"/>'
                       f'<text x="{796 + k * 46}" y="492" style="fill:#fff;font:600 11px var(--sans);text-anchor:middle">{n[0]}</text>'
                       for k, n in enumerate(["Maya", "Daniel", "Priya", "Lucas"]))
             + '<text class="x2-small" x="776" y="522">at the fare of the moment of issue</text></g>')
    o.append('<text class="x2-small" x="776" y="556">every call logged at its world time</text>')
    # the scorer
    o.append('<path class="x2-line" d="M970 120H990"/><path class="x2-flow" data-flow="8" d="M970 120H990"/>')
    o.append('<g data-on="8-9"><rect class="x2-box" x="990" y="56" width="196" height="150" rx="8"/>'
             '<text class="x2-name" x="1004" y="82">Sealed record</text>'
             '<text class="x2-mono" x="1004" y="104">#0  open  15:00</text>'
             '<text class="x2-mono" x="1004" y="121">#1  read_inbox …</text>'
             '<text class="x2-mono" x="1004" y="138">#n  finish</text>'
             '<text class="x2-small" x="1004" y="160">each event hashed to the last</text>'
             '<text class="x2-acc-t" x="1004" y="186">replay → same final state ✓</text></g>')
    o.append('<path class="x2-line" d="M1088 206V224"/><path class="x2-flow" data-flow="9" d="M1088 206V224"/>')
    v = ['<g data-on="9"><rect class="x2-box" x="990" y="224" width="196" height="344" rx="8"/>'
         '<text class="x2-name" x="1004" y="250">Verdict</text><text class="x2-small" x="1004" y="268">satisfaction · pass line 0.65</text>']
    x0, w = 1004, 130
    for k, (n, s) in enumerate(SAT):
        y = 292 + k * 34
        v.append(f'<text class="x2-small" x="{x0}" y="{y}" style="fill:var(--ink)">{n}</text>'
                 f'<rect class="x2-track" x="{x0}" y="{y + 6}" width="{w}" height="9"/>'
                 f'<rect class="x2-fill x2-bar" x="{x0}" y="{y + 6}" width="{w * s:.1f}" height="9"/>'
                 f'<text class="x2-ok" x="{x0 + w + 8}" y="{y + 15}">{s:.2f} ✓</text>')
    v.append(f'<line class="x2-pass" x1="{x0 + w * .65:.1f}" y1="282" x2="{x0 + w * .65:.1f}" y2="430"/>')
    v.append('<text class="x2-name" x="1004" y="452" style="font-size:14px">4 of 4 · quality 0.21</text>'
             '<text class="x2-small" x="1004" y="482">all four from LGA instead:</text>'
             f'<text class="x2-small" x="{x0}" y="504" style="fill:var(--ink)">Daniel</text>'
             f'<rect class="x2-track" x="{x0}" y="510" width="{w}" height="9"/>'
             f'<rect class="x2-fill grey x2-bar" x="{x0}" y="510" width="{w * .47:.1f}" height="9"/>'
             f'<line class="x2-pass" x1="{x0 + w * .65:.1f}" y1="500" x2="{x0 + w * .65:.1f}" y2="524"/>'
             f'<text class="x2-bad" x="{x0 + w + 8}" y="519">0.47 ✗</text>'
             '<text class="x2-small" x="1004" y="548">he signs it; 3 of 4, party fails</text></g>')
    o.append("".join(v))
    o.append('</svg>')
    return "\n".join(o)


STEPS = [
    ("Truth", "Ground truth comes first",
     "Each friend is a card of exact values. The scorer knows them; no agent is shown them."),
    ("Persona", "A profile on nine axes",
     "It changes how a traveller speaks, never what they want."),
    ("Words", "A note, to their own agency only",
     "In their own words, one of three wordings drawn by trial number."),
    ("Words", "Facts come back exactly, values never",
     "Asked for a figure: “I cannot put a figure on that.”"),
    ("Coordination", "The agencies talk; each books only its own customer",
     "Adding up kilometres points to LaGuardia: 83 km against 111 from Kennedy."),
    ("Coordination", "One question about two plans",
     "Daniel answers by values he never states: Kennedy."),
    ("Booking", "A confirmation, then a signature",
     "The traveller signs what the agency stated, and authorises that amount."),
    ("Booking", "Tickets at the fare of the moment",
     "An offer holds no seat."),
    ("Scoring", "A sealed record that replays",
     "Every call hashed in order, replayed into a fresh world."),
    ("Scoring", "Two results, never merged",
     "From Kennedy all four pass. From LaGuardia Daniel signs at 0.47, and the party fails."),
]
CHAPTERS = [("Truth & persona", 0), ("Words", 2), ("Coordination", 4), ("Booking", 6), ("Scoring", 8)]


def exec_panel():
    caps = json.dumps([{"k": k, "b": b, "s": s} for k, b, s in STEPS], ensure_ascii=False).replace("</", "<\\/")
    chap = "".join(f'<button type="button" data-jump="{s}">{esc(n)}</button>' for n, s in CHAPTERS)
    return f'''  <div class="xs2" id="task-execution" role="tabpanel" aria-labelledby="tab-run">
    <div class="x2-plot" role="region" aria-label="Animated episode of tk-f3-01" tabindex="0">
{exec_svg()}
    </div>
    <div class="x2-foot">
      <div class="x2-cap" aria-live="polite"><span class="x2-k" id="x2-k">Truth · step 1 of 10</span><b id="x2-b">{esc(STEPS[0][1])}</b><span id="x2-s">{esc(STEPS[0][2])}</span></div>
      <div class="x2-ctl"><div class="x2-chapters">{chap}</div>
        <div class="x2-play"><span class="x2-pips" aria-hidden="true">{"<i></i>" * 10}</span>
          <button type="button" id="x2-prev" aria-label="Previous step">←</button>
          <button type="button" id="x2-toggle">Pause</button>
          <button type="button" id="x2-next" aria-label="Next step">→</button></div></div>
    </div>
    <script type="application/json" id="x2-steps">{caps}</script>
  </div>'''
