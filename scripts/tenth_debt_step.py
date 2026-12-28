"""One rule for how the debt a survey misses falls on the two poorest tenths where the tenths are modelled (inequality/tenth_debt.md).

Measured: wherever debt is published by tenth of net wealth, compare what the poorest and the second tenth owe (inequality/tenth_debt.csv).
The poorest tenth's part of the two is SHARE, the median of those countries. A modelled country takes it for its missed debt:
- deep: the poorest tenth takes SHARE of the deepest case, the second tenth no less than an even share of it;
- shallow: the poorest tenth takes an even share of the shallowest case, the second tenth only its part;
- central: halfway between even and split.
The two centres average to the fifth's.

Run: python scripts/tenth_debt_step.py     rewrites the two tenths' debt in each country's estimate.csv. Running it again changes nothing.
Then run scripts/sole_trader_step.py, whose shallow amounts follow each group's debt.
"""
import csv
from pathlib import Path
from statistics import median

import tenth_step

ROOT = Path(__file__).resolve().parent.parent / "inequality"
CASES = ("deepest", "central", "shallowest")
DEBT_STEPS = (tenth_step.DEBT, "Bank and card debt the survey misses")
# Modelled tenths with missed debt. France and Germany split by their own figures; Latvia, New Zealand and Taiwan add no missed debt
COUNTRIES = ("belgium", "croatia", "cyprus", "czechia", "estonia", "greece", "lithuania", "luxembourg", "malta", "poland", "portugal",
             "slovakia", "slovenia", "uruguay")


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def share():
    """The poorest tenth's part of the two poorest tenths' debt: the median over the countries where it is measured."""
    rows = read(ROOT / "tenth_debt.csv")
    return median(float(r["poorest_tenth"]) / (float(r["poorest_tenth"]) + float(r["second_tenth"])) for r in rows)


def wanted(estimate):
    """{tenth: [deepest, central, shallowest]} missed debt that the rule gives, from the poorest fifth's debt step."""
    fifth = next(r for r in estimate if r["group"] == "0-20%" and r["step"] in DEBT_STEPS)
    return tenth_step.by_size({tenth_step.DEBT: tuple(float(fifth[c]) for c in CASES)}, share())


def apply(country):
    """Write the rule's debt into the two tenths and move their estimates by it. Returns the tenths' estimates."""
    path = ROOT / country / "estimate.csv"
    table = read(path)
    debt = wanted(table)
    moved = {}
    for r in table:
        if r["group"] in debt and r["step"] in DEBT_STEPS:
            moved[r["group"]] = [value - float(r[c]) for value, c in zip(debt[r["group"]], CASES)]
            r.update({c: f"{value:.1f}" for c, value in zip(CASES, debt[r["group"]])})
    for r in table:
        if r["group"] in moved and r["step"] == "Our estimate":
            r.update({c: f"{float(r[c]) + more:.1f}" for c, more in zip(CASES, moved[r["group"]])})
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(table[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(table)
    return [(r["group"], *(float(r[c]) for c in CASES)) for r in table if r["group"] in debt and r["step"] == "Our estimate"]


def check(country, estimate):
    """Problems, for a country's check.py: the two tenths must carry the debt the rule gives."""
    rule = wanted(estimate)
    held = {r["group"]: [float(r[c]) for c in CASES] for r in estimate if r["group"] in rule and r["step"] in DEBT_STEPS}
    return [f"{g}: missed debt is {held.get(g)}, the rule gives {v}" for g, v in rule.items() if held.get(g) != v]


def main():
    print(f"the poorest tenth's part of the two tenths' debt: {share():.1%}")
    for country in COUNTRIES:
        for group, deep, central, shallow in apply(country):
            print(f"    {country:12} {group:7} {deep:12,.0f} {central:12,.0f} {shallow:12,.0f}")


if __name__ == "__main__":
    main()
