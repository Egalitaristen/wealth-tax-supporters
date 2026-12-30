"""Bangladesh's two poorest tenths, borrowed from countries whose households owe debts about as often.

No record of Bangladeshi households' net wealth could be used. The statistics bureau's 2022 household survey finds 37% of households
took a loan in the past year, from a lender, a friend or anyone else. So we borrow from the same ten countries as Tunisia's file, where a
third to a half of households have debt. Figures are percentages of an average household's wealth, never money.

Run: python scripts/bangladesh_borrowed.py     rewrites inequality/bangladesh/estimate.csv and prints what the choice rests on.
"""
import csv
from pathlib import Path
from statistics import median

import nigeria_borrowed
import tunisia_borrowed

ROOT = Path(__file__).resolve().parent.parent / "inequality"
OUT = ROOT / "bangladesh"
PEERS, BAND, STEP = tunisia_borrowed.PEERS, tunisia_borrowed.BAND, tunisia_borrowed.STEP
YEAR = 2022


def debt_share():
    """Percent of Bangladeshi households that took a loan from anyone in the twelve months before the 2022 survey."""
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return next(float(r["value"]) for r in csv.DictReader(f)
                    if r["group"] == "all" and r["item"] == "households that took a loan in the past year")


def estimate():
    """Rows of estimate.csv: (deepest, central, shallowest) as percent of an average household's wealth, to one decimal."""
    peers = nigeria_borrowed.shares(PEERS)
    rows = []
    for i, group in enumerate(("0-10%", "10-20%")):
        central = [s[i][1] for s in peers.values()]
        values = [round(10 * x, 1) for x in (min(central), median(central), max(central))]
        for step in (STEP, "Our estimate"):
            rows.append(dict(year=YEAR, group=group, step=step, deepest=values[0], central=values[1], shallowest=values[2]))
    return rows


def main():
    debt = debt_share()
    assert BAND[0] <= debt <= BAND[1], f"Bangladesh: {debt}% of households took a loan"
    for slug in PEERS:
        share = tunisia_borrowed.debt_share(slug)
        assert BAND[0] <= share <= BAND[1], f"{slug}: {share}% of households have debt"
    rows = estimate()
    with open(OUT / "estimate.csv", "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    print(f"Bangladesh: {debt}% of households took a loan in the past year")
    for r in rows:
        if r["step"] == "Our estimate":
            print(r["group"], r["deepest"], r["central"], r["shallowest"], "% of average household wealth")


if __name__ == "__main__":
    main()
