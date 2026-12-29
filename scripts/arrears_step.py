"""One rule for unpaid tax and social security, applied to every estimate.csv from inequality/arrears.csv.

The rule: what individuals owe on record, less what the collector has written off, spread evenly over all households.
- high: all of it;
- low: nothing, or the small debts where they are published;
- central: the middle.
Where only a total for everyone is published, individuals are taken to owe INDIVIDUALS_SHARE of it (36% in Italy, 40% in Greece).

Run: python scripts/arrears_step.py     rewrites each country's estimate.csv and prints the figures. Running it again changes nothing.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "inequality"
STEP = "Unpaid tax and social security of individuals"
INDIVIDUALS_SHARE = 0.38
CASES = ("deepest", "central", "shallowest")
# countries whose estimate is an estimate.csv file (all European but New Zealand); the US is in adjustments.csv and the Netherlands' registers already hold tax debts
EUROPE = ("germany", "italy", "spain", "austria", "portugal", "greece", "ireland", "estonia", "lithuania", "latvia", "croatia", "slovenia", "cyprus", "czechia", "hungary", "luxembourg", "malta", "slovakia", "new-zealand", "singapore")


def rows():
    with open(ROOT / "arrears.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def per_household(country):
    """(high, central, low): what the rule adds to a household's debts, to the hundred, in the country's currency. None: no total found."""
    mine = [r for r in rows() if r["country"] == country]
    if not mine:
        return None
    households = float(mine[0]["households_million"])
    number = lambda r, key, default: float(r[key]) if r[key] else default
    high = sum(float(r["billion"]) * number(r, "individuals_share", 1) * (1 - number(r, "written_off_share", 0)) for r in mine) * 1000 / households
    low = sum(number(r, "small_billion", 0) for r in mine) * 1000 / households
    return tuple(int(round(x, -2)) for x in (high, (high + low) / 2, low))


def apply(country):
    """Put the step before "Our estimate" in every group of the country's estimate.csv and move the estimate by it."""
    path = ROOT / country / "estimate.csv"
    with open(path, encoding="utf-8", newline="") as f:
        table = list(csv.DictReader(f))
    fields = list(table[0])
    key = next(k for k in ("fifth", "tenth", "group") if k in fields)
    owed = dict(zip(CASES, per_household(country)))
    before = {r[key]: r for r in table if r["step"] == STEP}
    out = []
    for r in table:
        if r["step"] == STEP:
            continue
        if r["step"] == "Our estimate":
            old = before.get(r[key])
            out.append(dict(r, step=STEP, **{c: f"{-owed[c]:.1f}" for c in CASES}))
            r = dict(r, **{c: f"{float(r[c]) - (float(old[c]) if old else 0) - owed[c]:.1f}" for c in CASES})
        out.append(r)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    return [(r[key], *(float(r[c]) for c in CASES)) for r in out if r["step"] == "Our estimate"]


def check(country, estimate):
    """Problems, for a country's check.py: every group must carry the step the rule gives."""
    owed = per_household(country)
    key = next(k for k in ("fifth", "tenth", "group") if k in estimate[0])
    steps = {r[key]: tuple(int(-float(r[c])) for c in CASES) for r in estimate if r["step"] == STEP}
    return [f"{g}: unpaid tax is {steps.get(g)}, the rule gives {owed}" for g in sorted({r[key] for r in estimate}) if steps.get(g) != owed]


def main():
    for country in EUROPE:
        print(country, "owed per household, high/central/low:", per_household(country))
        for group, deep, central, shallow in apply(country):
            print(f"    {group:18} {deep:10,.0f} {central:10,.0f} {shallow:10,.0f}")


if __name__ == "__main__":
    main()
