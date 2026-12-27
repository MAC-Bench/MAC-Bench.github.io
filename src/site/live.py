"""See it run: the online app in seven pictures, one step at a time, and the way in to the app itself.

The pictures (assets/app/) are of the app as it runs online, taken in a browser on a world with made-up flights: one person's
day, a flight booked, the airline moving it, and the call behind a page. The app itself is a website of its own and cannot be
framed here, so the section ends in a link. live.js moves through the steps; without it every step shows its words.
"""
from __future__ import annotations

from html import escape

APP, ACCESS = "https://patio-demo-production.up.railway.app/enter", "demo"

STEPS = (
    ("1-home", "Home", "A day in one person's apps",
     "Mail, calendar, messages, notes, files, contacts, tasks and a flight booking site, all on one simulated clock.",
     "The home page: eight app icons over cards of Maya's mail, calendar, flights, tasks and messages"),
    ("2-search", "Flights", "Look for a flight",
     "New York to Washington on December 17. Fares move and seats sell out as the clock runs.",
     "The booking site: 28 nonstop flights to Washington with filters, a price for each day and three invented airlines"),
    ("3-mail", "Mail", "The booking arrives by mail",
     "The reference, the times, the ticket and the receipt, as a booking site would send them.",
     "A booking confirmation in the inbox: flight YB144 from Newark to Washington, 9:45 to 10:45 AM"),
    ("4-calendar", "Calendar", "The flight joins the day",
     "It lands at 10:45 AM. The apartment viewing in Washington starts at 2:30 PM.",
     "The calendar of December 17: an early delivery, the flight and an apartment viewing"),
    ("5-airline", "Flights", "The airline changes its mind",
     "Later or earlier times, a cancellation, a gate, seats sold to others. In a task these events come by themselves; here you "
     "set them off.",
     "The trip page with a panel of things the airline can do to the flight, such as 45 minutes later or cancel"),
    ("6-new-times", "Mail", "She hears of it",
     "The new times reach her mail, and the calendar entry moves with them.",
     "A mail that puts the old times beside the new ones: 9:45 AM before, 10:30 AM now"),
    ("7-data", "Behind the page", "What an assistant gets",
     "A page holds no data. It calls a tool and shows the records that come back. An assistant that makes the same call gets the "
     "same answer.",
     "The calendar with a panel beside it: the call calendar.list, what was asked and the records it answered"),
)


def live() -> str:
    shots = "\n".join(
        f'        <img src="assets/app/{name}.webp" width="1600" height="1000" alt="{escape(alt)}" decoding="async"'
        f'{"" if i == 0 else " loading=" + chr(34) + "lazy" + chr(34)}{" class=" + chr(34) + "on" + chr(34) if i == 0 else ""}>'
        for i, (name, _, _, _, alt) in enumerate(STEPS))
    steps = "\n".join(
        f'        <li{" class=" + chr(34) + "on" + chr(34) if i == 0 else ""}><button type="button"{" aria-current=" + chr(34) + "step" + chr(34) if i == 0 else ""}>'
        f'<small>{escape(app)}</small><b>{escape(title)}</b></button><p>{escape(words)}</p></li>'
        for i, (_, app, title, words, _) in enumerate(STEPS))
    return f"""
<section class="runs" id="see-it-run" aria-labelledby="see-it-run-title">
  <div class="runs-head">
    <div><p class="eyebrow">Online</p><h2 id="see-it-run-title">See it run</h2>
      <p class="live-lead">The benchmark's app, from one person's side. People see pages; assistants reach the same data
        through tools.</p></div>
    <div class="live-door"><a class="btn" href="{APP}" target="_blank" rel="noopener">Open the live app <span aria-hidden="true">↗</span></a>
      <span>access code <code>{ACCESS}</code></span></div>
  </div>
  <div class="live" id="live">
    <figure class="live-win">
      <div class="live-bar"><i></i><i></i><i></i><span id="live-app">{escape(STEPS[0][1])}</span>
        <button type="button" id="live-toggle" hidden>Pause</button></div>
      <div class="live-shots">
{shots}
      </div>
    </figure>
    <ol class="live-steps">
{steps}
    </ol>
  </div>
  <p class="live-note">Each visit gets a world of its own. The flights in these pictures are made up. In the tasks of the
    board every person keeps apps like these, and their assistant can look things up in them.</p>
</section>""".strip()
