# SPDX-License-Identifier: Apache-2.0
"""A story clock (build plan 2026-12-03, FC5).

The host gives each chapter (or scene) a WHEN — a day index and a time of
day — and each place its travel times. This module finds, by arithmetic
only:

* **two places at once** — the same character in different places on the
  same day at the same time of day;
* **too fast** — a character who moves between two places in fewer days
  than the author's own travel time between them;
* **elapsed time** — an opening like "three days later" that disagrees
  with the clock's gap from the chapter before;
* **ages** — two stated ages for one character that disagree with the
  days between them.

Unset times are allowed and REPORTED (`unset`), never guessed. No host
import, no Qt, no model.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

TIMES = ("dawn", "morning", "noon", "afternoon", "evening", "night")

_NUMBERS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4,
            "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
            "ten": 10, "eleven": 11, "twelve": 12, "fourteen": 14,
            "twenty": 20, "thirty": 30}
_UNITS = {"day": 1, "days": 1, "week": 7, "weeks": 7, "fortnight": 14,
          "month": 30, "months": 30, "year": 365, "years": 365}
_ELAPSED = re.compile(
    r"\b(a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|"
    r"twelve|fourteen|twenty|thirty|\d+)\s+(days?|weeks?|fortnight|"
    r"months?|years?)\s+(later|after|on|passed|went by)\b", re.I)
_NEXT_DAY = re.compile(r"\b(the next (morning|day|evening|night)|"
                       r"the following (morning|day|evening)|by morning|"
                       r"the morning after)\b", re.I)


@dataclass
class Event:
    """One chapter or scene on the clock."""
    label: str                     # "ch 3" / "3.2"
    order: int                     # reading order
    day: int | None = None
    time: str = ""                 # one of TIMES, or ""
    place: str = ""
    people: list = field(default_factory=list)
    opening: str = ""              # the first lines, for elapsed phrases


@dataclass
class Conflict:
    kind: str                      # two places | too fast | elapsed | age
    labels: list
    detail: str


def parse_when(text: str) -> tuple:
    """"day 3 evening", "3, night", "Day 12" → (day or None, time)."""
    low = (text or "").lower()
    m = re.search(r"(?:day\s*)?(-?\d+)", low)
    day = int(m.group(1)) if m else None
    time = next((t for t in TIMES if t in low), "")
    return day, time


def elapsed_days(text: str) -> list:
    """[(phrase, days)] stated in `text`: "three days later" → 3,
    "the next morning" → 1."""
    out = []
    for m in _ELAPSED.finditer(text or ""):
        n = m.group(1).lower()
        count = int(n) if n.isdigit() else _NUMBERS.get(n, 0)
        out.append((m.group(0), count * _UNITS[m.group(2).lower()]))
    out += [(m.group(0), 1) for m in _NEXT_DAY.finditer(text or "")]
    return out


def _low(s) -> str:
    return " ".join(str(s or "").lower().split())


def check(events, *, travel=None, ages=()) -> tuple:
    """(conflicts, unset labels). `travel`: {(place_a, place_b): days},
    either order. `ages`: [(name, age, day, label)]."""
    travel = {tuple(sorted((_low(a), _low(b)))): float(d)
              for (a, b), d in (travel or {}).items()}
    events = sorted(events, key=lambda e: e.order)
    unset = [e.label for e in events if e.day is None]
    timed = [e for e in events if e.day is not None]
    out = []

    # -- two places at once ------------------------------------------------
    for i, a in enumerate(timed):
        for b in timed[i + 1:]:
            if a.day != b.day or not a.time or a.time != b.time or \
                    not a.place or not b.place or \
                    _low(a.place) == _low(b.place):
                continue
            both = sorted({_low(p) for p in a.people} &
                          {_low(p) for p in b.people})
            if both:
                out.append(Conflict(
                    "two places", [a.label, b.label],
                    f"{', '.join(both)} at {a.place} ({a.label}) and at "
                    f"{b.place} ({b.label}) on day {a.day}, {a.time}"))

    # -- too fast ----------------------------------------------------------
    last: dict = {}
    for e in timed:
        for person in e.people:
            key = _low(person)
            prev = last.get(key)
            if prev is not None and prev.place and e.place and \
                    _low(prev.place) != _low(e.place):
                need = travel.get(tuple(sorted((_low(prev.place),
                                                _low(e.place)))))
                took = e.day - prev.day
                if need is not None and took < need:
                    out.append(Conflict(
                        "too fast", [prev.label, e.label],
                        f"{person} goes from {prev.place} to {e.place} in "
                        f"{took} day(s); you say the journey takes "
                        f"{need:g}"))
            if e.place:
                last[key] = e

    # -- elapsed-time phrases ----------------------------------------------
    for prev, e in zip(events, events[1:]):
        if prev.day is None or e.day is None:
            continue
        gap = e.day - prev.day
        for phrase, days in elapsed_days(e.opening):
            if days != gap:
                out.append(Conflict(
                    "elapsed", [prev.label, e.label],
                    f"{e.label} opens “{phrase}” ({days} day(s)) but the "
                    f"clock has {gap} since {prev.label}"))

    # -- ages ----------------------------------------------------------------
    by_name: dict = {}
    for name, age, day, label in ages or ():
        by_name.setdefault(_low(name), []).append((day, age, label))
    for name, rows in by_name.items():
        rows.sort()
        for (d1, a1, l1), (d2, a2, l2) in zip(rows, rows[1:]):
            expect = (d2 - d1) / 365.0
            if abs((a2 - a1) - expect) > 1.0:
                out.append(Conflict(
                    "age", [l1, l2],
                    f"{name} is {a1} in {l1} and {a2} in {l2}, "
                    f"{d2 - d1} day(s) later"))
    return out, unset
