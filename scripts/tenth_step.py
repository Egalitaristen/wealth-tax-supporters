"""The two poorest tenths where a country publishes only the poorest fifth's average. Used by that country's dossier script.

Start: the middle of the survey's limits (inequality/tenth_limits.csv) for the poorest tenth; the second tenth gets what is left of the fifth.
Steps: the fifth's, except the debt the survey misses, which is placed where a source with tenths finds it: the poorest tenth's part of the
fifth's consumer debt. "Every household the same" stays one of the cases. Two kinds of fifth, two functions for the debt:
- by_case: the fifth's two cases are the same amount for every household, or in proportion to the debt each fifth reports (Germany, France);
- by_size: the fifth's cases differ in how large the missed debt is (Belgium).
"""
import csv
import math
from pathlib import Path

LIMITS = Path(__file__).resolve().parent.parent / "inequality" / "tenth_limits.csv"
PUBLISHED = "Published by the survey"
START = "Modelled from the survey's limits"
DEBT = "Debt the survey misses"
GROUPS = ("0-10%", "10-20%")


def hundred(value):
    """To the nearest hundred, halves upward."""
    return math.floor(value / 100 + 0.5) * 100


def by_case(fifth, evenly, in_proportion, poorest_share):
    """Missed debt for the two tenths, {group: [deepest, central, shallowest]}. Each takes the larger and the smaller of the two cases.
    fifth: the poorest fifth's steps. evenly, in_proportion: the two cases per household of the fifth, to the hundred."""
    poorest = hundred(2 * in_proportion * poorest_share)
    debt = {}
    for group, placed in zip(GROUPS, (poorest, 2 * in_proportion - poorest)):
        low, high = sorted([evenly, placed])
        debt[group] = [0.0 - v for v in (high, hundred((low + high) / 2), low)]
    debt[GROUPS[1]][1] = 2 * fifth[DEBT][1] - debt[GROUPS[0]][1]  # the two centres average to the fifth's
    return debt


def by_size(fifth, poorest_share):
    """The same for a fifth whose deepest, central and shallowest cases are three sizes of missed debt: each size is taken either evenly or
    split, the deepest and shallowest take whichever goes further, and the centre is halfway between the two."""
    deep, central, shallow = (-v for v in fifth[DEBT])
    debt = {}
    for group, times in zip(GROUPS, (2 * poorest_share, 2 - 2 * poorest_share)):
        debt[group] = [0.0 - hundred(v) for v in (deep * max(1, times), central * (1 + times) / 2, shallow * min(1, times))]
    debt[GROUPS[1]][1] = 2 * fifth[DEBT][1] - debt[GROUPS[0]][1]
    return debt


def rows(code, year, fifth, debt):
    """Estimate rows for the two tenths. code: the country in tenth_limits.csv. fifth: the poorest fifth's steps,
    {step: (deepest, central, shallowest)}, to the hundred. debt: from by_case or by_size."""
    with open(LIMITS, encoding="utf-8", newline="") as f:
        limit = next(r for r in csv.DictReader(f) if r["country"] == code)
    lowest, highest = float(limit["lowest"]), float(limit["highest"])
    middle = round((lowest + highest) / 2, -2)
    both = 2 * fifth[PUBLISHED][1]
    start = dict(zip(GROUPS, ((lowest, middle, highest), (both - highest, both - middle, both - lowest))))
    for group in GROUPS:
        steps = [(START, start[group]) if step == PUBLISHED else (step, debt[group] if step == DEBT else values)
                 for step, values in fifth.items() if step != "Our estimate"]
        total = [sum(values[i] for _, values in steps) for i in range(3)]
        for step, (deep, central, shallow) in steps + [("Our estimate", total)]:
            yield dict(year=year, group=group, step=step, deepest=float(deep), central=float(central), shallowest=float(shallow))
