"""Türkiye's two poorest tenths, from what the central bank's household survey publishes: limits and debts, not the tenths themselves.

The survey (2019-20) puts P10 and P20 of net wealth at about EUR 100 or below. That bounds the second tenth and caps the poorest. How far
below zero the poorest tenth sits rests on how common debt is and what the median debtor owes:
- shallow: the tenth owes nothing beyond what it owns (the P10 limit);
- central: its households are in debt as often as all households, each debtor owing the median debt beyond what they own;
- deep: every one of them owes the median debt beyond what it owns.

Run: python scripts/turkiye_model.py     rewrites inequality/turkiye/estimate.csv.
"""
import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "turkiye"
YEAR = 2019
MODEL = "Modelled from the survey's limits and debts"
MISSED = "Debt the survey misses"


def figures():
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return {r["item"]: float(r["value"]) for r in csv.DictReader(f)}


def estimate():
    """Rows of estimate.csv: (deepest, central, shallowest) euros a household, to the hundred."""
    v = figures()
    hundred = lambda x: float(math.floor(x / 100 + 0.5) * 100)
    median_debt = 1000 * v["debt of an indebted household, median"]
    limit = 1000 * v["net wealth P20, printed as below"]
    tenths = {"0-10%": (-median_debt, -v["households with debt"] / 100 * median_debt, 1000 * v["net wealth P10, printed as below"]),
              "10-20%": (-limit, 0.0, limit)}
    missed = max(0.0, v["household debt at banks, December 2019"] - v["household debt in the survey"])
    assert not missed, "the banks now report more debt than the survey: add the difference"
    rows = []
    for group, values in tenths.items():
        for step, taken in ((MODEL, values), (MISSED, (0, 0, 0)), ("Our estimate", values)):
            rows.append(dict(year=YEAR, group=group, step=step, deepest=hundred(taken[0]), central=hundred(taken[1]), shallowest=hundred(taken[2])))
    return rows


def main():
    rows = estimate()
    with open(OUT / "estimate.csv", "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    mean = 1000 * figures()["net wealth mean"]
    for r in rows:
        if r["step"] == "Our estimate":
            share = [round(r[k] / (10 * mean) * 100, 2) for k in ("deepest", "central", "shallowest")]
            print(r["group"], r["deepest"], r["central"], r["shallowest"], "share %", share)


if __name__ == "__main__":
    main()
