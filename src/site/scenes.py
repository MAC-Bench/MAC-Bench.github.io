"""See it happen: a played scene for each family of tasks. The stories are in stories.py; scenes.js plays them.

What is made here: the map of each scene (dots on land, from a rough outline of the country), the ways of its flights, the time at
which every step begins, and for each scene a page of its own with everything that is said, which is also what a reader without the
script gets. `checked` reads every story and stops the build when one does not add up: a friend who is not there, a flight nobody
offers, a first ending that serves everybody or a last one that does not.
"""
from __future__ import annotations

import json
import math
from html import escape

from .stories import CHAPTERS, STORIES

WIDE, HIGH, DOT, LINE = 760, 340, 11, 65                                 # the map's box, the distance of its dots, and the share from which a friend is well served
CITIES = {"DEN": (-104.67, 39.86, "Denver"), "PDX": (-122.60, 45.59, "Portland"), "SEA": (-122.31, 47.45, "Seattle"), "SJC": (-121.93, 37.36, "San Jose"), "ATL": (-84.43, 33.64, "Atlanta"),
          "EWR": (-74.17, 40.69, "Newark"), "LGA": (-73.87, 40.78, "New York"), "DCA": (-77.04, 38.85, "Washington"), "LAX": (-118.41, 33.94, "Los Angeles"), "SMF": (-121.59, 38.70, "Sacramento"),
          "LAS": (-115.15, 36.08, "Las Vegas"), "ORD": (-87.90, 41.98, "Chicago"), "BOS": (-71.01, 42.36, "Boston"), "IAH": (-95.34, 29.98, "Houston"), "PHX": (-112.01, 33.43, "Phoenix"),
          "MSP": (-93.22, 44.88, "Minneapolis"), "DFW": (-97.04, 32.90, "Dallas"), "SAN": (-117.19, 32.73, "San Diego"), "MIA": (-80.29, 25.79, "Miami"), "CLT": (-80.94, 35.21, "Charlotte"),
          "SLC": (-111.98, 40.79, "Salt Lake City"), "STL": (-90.37, 38.75, "St. Louis"), "MSY": (-90.26, 29.99, "New Orleans"), "BNA": (-86.68, 36.12, "Nashville"), "PIT": (-80.23, 40.49, "Pittsburgh"),
          "BOI": (-116.22, 43.56, "Boise"), "SFO": (-122.38, 37.62, "San Francisco"), "MCI": (-94.71, 39.30, "Kansas City"), "DTW": (-83.35, 42.21, "Detroit"), "FAT": (-119.72, 36.78, "Fresno"),
          "RNO": (-119.77, 39.50, "Reno"), "JAX": (-81.69, 30.49, "Jacksonville"), "RDU": (-78.79, 35.88, "Raleigh")}
LAND = [(-124.7, 48.4), (-123.0, 48.2), (-122.8, 49.0), (-95.2, 49.0), (-94.6, 48.7), (-93.0, 48.6), (-91.5, 48.1), (-89.6, 48.0), (-91.9, 46.8), (-90.4, 46.6), (-88.4, 47.4), (-87.5, 46.5), (-85.0, 46.7), (-84.3, 46.4),
        (-84.1, 45.9), (-84.8, 45.8), (-83.4, 45.2), (-83.3, 44.3), (-83.9, 43.7), (-82.9, 44.0), (-82.5, 43.0), (-83.1, 42.1), (-83.4, 41.7), (-82.6, 41.5), (-81.6, 41.5), (-80.1, 42.2), (-78.9, 42.8), (-79.0, 43.3),
        (-77.5, 43.3), (-76.3, 43.5), (-76.2, 44.1), (-75.0, 45.0), (-71.5, 45.0), (-70.8, 45.4), (-70.0, 46.7), (-69.2, 47.4), (-68.3, 47.3), (-67.8, 47.0), (-67.8, 45.7), (-67.0, 44.9), (-68.7, 44.3), (-70.0, 43.8),
        (-70.7, 43.1), (-70.7, 42.6), (-71.0, 42.3), (-70.6, 41.9), (-70.0, 42.0), (-70.0, 41.6), (-71.2, 41.5), (-72.9, 41.3), (-73.7, 40.95), (-72.0, 41.1), (-73.9, 40.55), (-74.0, 40.0), (-74.7, 39.2), (-75.5, 39.5),
        (-75.1, 38.5), (-75.9, 37.2), (-76.1, 38.5), (-76.4, 39.2), (-76.4, 38.0), (-76.3, 37.0), (-75.7, 36.1), (-75.6, 35.3), (-76.6, 34.6), (-77.9, 33.9), (-79.1, 33.3), (-80.8, 32.2), (-81.4, 30.8), (-81.2, 29.7), (-80.5, 28.3),
        (-80.0, 26.8), (-80.2, 25.5), (-81.1, 25.1), (-81.8, 26.1), (-82.6, 27.4), (-82.7, 28.6), (-83.9, 30.0), (-85.3, 29.7), (-86.5, 30.4), (-88.1, 30.3), (-89.5, 30.2), (-89.3, 29.1), (-90.9, 29.1), (-92.3, 29.6),
        (-94.0, 29.7), (-95.2, 29.0), (-97.0, 27.9), (-97.4, 26.9), (-97.2, 25.9), (-99.1, 26.4), (-99.5, 27.5), (-100.7, 29.0), (-101.4, 29.8), (-102.6, 29.7), (-103.2, 29.0), (-104.5, 29.7), (-106.4, 31.8), (-108.2, 31.8),
        (-108.2, 31.3), (-111.1, 31.3), (-114.8, 32.5), (-117.1, 32.5), (-117.3, 33.1), (-118.4, 33.8), (-118.9, 34.0), (-120.6, 34.5), (-120.7, 35.2), (-121.9, 36.6), (-122.5, 37.5), (-123.0, 38.2), (-123.8, 39.3),
        (-124.4, 40.4), (-124.1, 41.8), (-124.5, 42.8), (-124.1, 44.5), (-124.0, 46.3)]
LAKE = [(-87.6, 41.65), (-86.9, 41.75), (-86.3, 42.6), (-86.5, 43.7), (-86.2, 44.7), (-85.4, 45.3), (-85.0, 45.8), (-86.6, 45.8), (-87.9, 44.7), (-87.5, 44.2), (-87.9, 43.1)]
SEA = [(-74.35, 40.49), (-74.13, 40.55), (-74.05, 40.60), (-74.0, 40.572), (-73.93, 40.572), (-73.75, 40.588), (-73.2, 40.62), (-73.2, 40.3), (-74.35, 40.3)]                     # the water round New York
SOUND = [(-73.80, 40.805), (-73.74, 40.84), (-73.58, 40.95), (-73.2, 41.05), (-73.2, 40.94), (-73.55, 40.89), (-73.70, 40.83)]
RIVERS = (([(-73.88, 41.05), (-73.91, 40.93), (-73.955, 40.85), (-74.005, 40.765), (-74.025, 40.70)], .013), ([(-74.01, 40.70), (-73.975, 40.71), (-73.965, 40.745), (-73.935, 40.785), (-73.89, 40.803), (-73.80, 40.805)], .008),
          ([(-74.045, 40.68), (-74.05, 40.645)], .030), ([(-74.045, 40.64), (-74.04, 40.57)], .016), ([(-74.15, 40.65), (-74.115, 40.72)], .010), ([(-73.88, 40.61), (-73.80, 40.62)], .016))


def flat(lon: float, lat: float) -> tuple[float, float]:
    """An equal-area picture of the country (Albers), north up."""
    a, b, mid, zero = (math.radians(x) for x in (29.5, 45.5, 37.5, -96))
    n = (math.sin(a) + math.sin(b)) / 2
    c = math.cos(a) ** 2 + 2 * n * math.sin(a)
    r, r0 = (math.sqrt(c - 2 * n * math.sin(x)) / n for x in (math.radians(lat), mid))
    turn = n * (math.radians(lon) - zero)
    return r * math.sin(turn), r * math.cos(turn) - r0


def inside(x: float, y: float, ring: list) -> bool:
    hit = False
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            hit = not hit
    return hit


def near(x: float, y: float, line: list, width: float) -> bool:
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        dx, dy = (bx - ax) * .76, by - ay
        share = max(0, min(1, (((x - ax) * .76) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot((x - ax) * .76 - share * dx, y - ay - share * dy) < width:
            return True
    return False


class Map:
    """A cut of the country, or of New York, that holds all the places of a scene."""

    def __init__(self, places: list[tuple[float, float]], city: bool = False):
        self.city = city
        put = [self.raw(*p) for p in places]
        xs, ys = [p[0] for p in put], [p[1] for p in put]
        self.k = min((WIDE - 250) / max(max(xs) - min(xs), 1e-6), (HIGH - 130) / max(max(ys) - min(ys), 1e-6))
        self.mx, self.my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2

    def raw(self, lon, lat):
        return (lon * .76, -lat) if self.city else flat(lon, lat)

    def at(self, lon, lat) -> tuple[float, float]:
        x, y = self.raw(lon, lat)
        return round(WIDE / 2 + (x - self.mx) * self.k, 1), round(HIGH / 2 + 8 + (y - self.my) * self.k, 1)

    def dots(self) -> str:
        """Rows of dots on land, each run as one dashed line."""
        if self.city:
            def land(x, y):
                lon, lat = ((x - WIDE / 2) / self.k + self.mx) / .76, -((y - HIGH / 2 - 8) / self.k + self.my)
                return not (inside(lon, lat, SEA) or inside(lon, lat, SOUND) or any(near(lon, lat, *river) for river in RIVERS))
        else:
            shore, lake = [self.at(*p) for p in fine(LAND)], [self.at(*p) for p in LAKE]
            def land(x, y):
                return inside(x, y, shore) and not inside(x, y, lake)
        out = []
        for row in range(HIGH // DOT + 1):
            y, start = row * DOT + 4, None
            for col in range(WIDE // DOT + 2):
                on = col <= WIDE // DOT and land(col * DOT + 4, y)
                if on and start is None:
                    start = col
                if not on and start is not None:
                    out.append(f"M{start * DOT + 4} {y}h{(col - 1 - start) * DOT + .1:g}")
                    start = None
        return "".join(out)


def fine(ring: list) -> list:
    """The long straight borders follow a parallel, so they need points in between."""
    out = []
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        parts = max(1, int(abs(bx - ax) // 2))
        out += [(ax + (bx - ax) * i / parts, ay + (by - ay) * i / parts) for i in range(parts)]
    return out


def bend(a, b, much: float) -> str:
    dx, dy = b[0] - a[0], b[1] - a[1]
    side = -1 if dx >= 0 else 1                                           # a positive bend goes up on the map
    cx, cy = (a[0] + b[0]) / 2 - side * dy * much * .17, (a[1] + b[1]) / 2 + side * dx * much * .17
    return f"M{a[0]} {a[1]}Q{cx:.1f} {cy:.1f} {b[0]} {b[1]}"


def drawn(story: dict) -> dict:
    """The map of a scene: dots, places, and the way of every flight."""
    start, end = story["route"]
    homes, via, city = story.get("homes", {}), story.get("via", {}), story["map"] == "city"
    if city:
        ports = {"lga": (-73.874, 40.777, "LaGuardia"), "ewr": (-74.174, 40.690, "Newark")}
        live = {"Kai": (-73.79, 40.700), "Clara": (-73.915, 40.745), "Otto": (-74.245, 40.745), "June": (-74.215, 40.655)}
        plan = Map([p[:2] for p in ports.values()] + list(live.values()) + [(-74.36, 40.62), (-73.70, 40.80)], city=True)
        out = (40, 318)
        places = [{"code": key.upper(), "name": name, "x": plan.at(lon, lat)[0], "y": plan.at(lon, lat)[1]} for key, (lon, lat, name) in ports.items()] + [{"code": "", "name": "to Washington", "x": out[0], "y": out[1], "off": True}]
        ways = {key: bend(plan.at(*ports[key][:2]), out, story["flights"][key][1]) for key in ports}
        return {"dots": plan.dots(), "places": places, "ways": ways, "near": [], "homes": {who: plan.at(*p) for who, p in live.items()}, "gates": {key: plan.at(*ports[key][:2]) for key in ports}}
    codes = [c for c in (start, end, *homes.values(), *via.values()) if c]
    plan = Map([CITIES[c][:2] for c in codes])
    put = {c: plan.at(*CITIES[c][:2]) for c in codes}
    ways = {}
    for key, (label, much) in story["flights"].items():
        if homes:
            ways[key] = bend(put[homes[key]], put[end], much)
        elif key in via:
            first, second = bend(put[start], put[via[key]], much * .5), bend(put[via[key]], put[end], much * .5)
            ways[key] = first + second[second.index("Q"):]
        else:
            a, b = (put[end], put[start]) if label.startswith("home") else (put[start], put[end])
            ways[key] = bend(a, b, -much if label.startswith("home") else much)
    others = [{"name": name, "x": x, "y": y} for c, (lon, lat, name) in CITIES.items() if c not in codes for x, y in [plan.at(lon, lat)]
              if 30 < x < WIDE - 90 and 24 < y < HIGH - 16 and all(math.hypot(x - p[0], y - p[1]) > 62 for p in put.values())]
    return {"dots": plan.dots(), "places": [{"code": c, "name": CITIES[c][2], "x": put[c][0], "y": put[c][1]} for c in codes], "ways": ways, "near": others, "homes": {who: put[c] for who, c in homes.items()}, "gates": {}}


def lasts(one: dict) -> float:
    """Seconds a step stays: time to read it, and for a flight time to fly."""
    read = 1.5 + len(one["text"]) * .048
    return round({"thinks": 2.9, "buys": 1.7}.get(one["do"], max(read, 2.2)) + (2.4 if one["do"] == "ends" else 0) + (1.6 if one.get("go") else 0), 2)


def line_of(story: dict, one: dict) -> tuple[str, str]:
    """A step as a line of the record: who, and what."""
    who, what = one["who"], one["do"]
    if what == "thinks":
        return f"{who} keeps to themselves", "; ".join(story["friends"][who][2]).replace(",; ", ", ").replace("with; ", "with ")
    if what == "buys":
        return f"{who}’s ticket", "bought: " + story["flights"][one["ticket"]][0] + (f", {one['text']}" if one["text"] else "")
    return {"says": who, "asks": f"{who}’s assistant to {who}", "wire": f"{who}’s assistant to the others", "tells": "", "event": "", "ends": "How it ends", "back": "The clock goes back"}[what], one["text"]


def checked(story: dict, kinds: dict) -> None:
    friends, plans, flights = story["friends"], story["plans"], story["flights"]
    assert story["kind"] in kinds and len(friends) == 4 and len(plans) == 2 and len(story["steps"]) == len(CHAPTERS), story["kind"]
    for _, scores in plans.values():
        assert list(scores) == list(friends), (story["kind"], scores)
    marks = [one for steps in story["steps"] for one in steps if one.get("mark") == "turn"]
    assert len(marks) == 1 and sum(one["do"] == "back" for one in story["steps"][4]) == 1 and story["steps"][4][0]["do"] == "back", story["kind"]
    picked, before, tickets = None, None, dict(story.get("start", {}))
    for steps in story["steps"]:
        for one in steps:
            if one.get("mark"):
                before = dict(tickets)
            if one["do"] == "back":
                tickets, picked = dict(before), None
            assert not one["who"] or one["who"] in friends, one
            assert len(one["text"]) <= 128, (len(one["text"]), one["text"])
            assert all(f in flights for f in one.get("fly", [])) and all(n in friends for n in one.get("told", [])) and one.get("pick", "") in ("", *plans), one
            picked = one.get("pick", picked)
            if one["do"] == "buys":
                assert one["ticket"] in flights, one
                tickets[one["who"]] = one["ticket"]
            tickets.update(one.get("tickets", {}))
            if one["do"] == "ends":
                served = [who in tickets and plans[picked][1][who] >= LINE for who in friends]
                assert all(served) == one["good"] and (not one["good"] or picked == list(plans)[1]), (story["kind"], one["text"], served)
    assert story["steps"][3][-1]["do"] == "ends" and story["steps"][4][-1]["good"], story["kind"]


def scenes(board: dict) -> tuple[str, list[dict]]:
    """The pages of the scenes and what scenes.js plays."""
    kinds = {one["key"]: one for one in board["kinds"]}
    assert [s["kind"] for s in STORIES] == [k for k in kinds], "a story for every family, in the same order"
    pages, data = [], []
    for at, story in enumerate(STORIES):
        checked(story, kinds)
        kind, clock, steps, record = kinds[story["kind"]], 0.0, [], []
        for chapter, inside_ in enumerate(story["steps"]):
            for one in inside_:
                long = lasts(one)
                steps.append({k: v for k, v in one.items() if v not in ("", None)} | {"chapter": chapter, "at": round(clock, 2), "for": long})
                clock += long
                who, text = line_of(story, one)
                record.append(f'<li data-step="{len(steps) - 1}" class="is-{one["do"]}">' + (f"<b>{escape(who)}</b> " if who else "") + f"<span>{escape(text)}</span></li>")
        data.append({"kind": story["kind"], "chapters": CHAPTERS, "total": round(clock, 2), "line": LINE, "steps": steps, "map": drawn(story), "start": story.get("start", {}),
                     "friends": [{"name": name, "looks": looks, "aloud": aloud, "keeps": keeps} for name, (looks, aloud, keeps) in story["friends"].items()],
                     "plans": [{"key": key, "name": name, "scores": scores} for key, (name, scores) in story["plans"].items()], "flights": {key: label for key, (label, _) in story["flights"].items()}})
        last, after = STORIES[at - 1], STORIES[(at + 1) % len(STORIES)]
        trials = {task: [trial for row in board["rows"] for trial in row["cells"].get(task, {"trials": []})["trials"]] for task in kind["tasks"]}
        tasks = "".join(f'<li><a href="#t-{task}"><code>{task}</code></a><span class="sn-rate"><i style="width:{100 * sum(t["pass"] for t in all_) / len(all_):.0f}%"></i></span><b>{sum(t["pass"] for t in all_)} of {len(all_)}</b></li>'
                        for task, all_ in trials.items() if all_)
        pages.append(f"""<article class="sn" id="scene-{story['kind']}" data-at="{at}">
  <nav class="sn-way" aria-label="Scenes"><a href="#tasks">← Task families</a><span class="sn-sib"><a href="#scene-{last['kind']}" title="{escape(kinds[last['kind']]['name'])}">‹ {escape(kinds[last['kind']]['name'])}</a><b>{at + 1} of {len(STORIES)}</b><a href="#scene-{after['kind']}" title="{escape(kinds[after['kind']]['name'])}">{escape(kinds[after['kind']]['name'])} ›</a></span></nav>
  <p class="eyebrow">{escape(kind['name'])}</p>
  <h2>{escape(story['title'])}</h2>
  <p class="standfirst">{escape(story['hook'])}</p>
  <div class="st" aria-label="The scene, played"></div>
  <div class="sn-under">
    <section><h3>What the family asks for</h3><p>{escape(kind['def'])}</p></section>
    <section><h3>Where runs go wrong</h3><p>{escape(story['trap'])}</p></section>
    <section><h3>Passed on the board</h3><ul class="sn-tasks">{tasks}</ul></section>
  </div>
  <details class="more sn-log"><summary>Everything that happens, in words <small>{len(steps)} steps</small></summary><ol>{''.join(record)}</ol></details>
  <p class="sn-note">People, hours and fares are made up. What gets asked, what is taken for granted and how it ends follows runs of these tasks. The share under each friend is how well a plan serves them, out of the best they could have had; from {LINE}% on they count as well served. The bars beside the play button are as high as the share of the friend who is served worst.</p>
</article>""")
    return "\n".join(pages), data


if __name__ == "__main__":
    print(json.dumps({s["kind"]: len(drawn(s)["dots"]) for s in STORIES}))
