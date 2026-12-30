"""Kenya's two poorest tenths, borrowed from countries where, as in Kenya, more than half of households have debt.

No Kenyan wealth survey was found. The 2024 FinAccess survey, which asks one person aged 16 or over in each sampled household, finds 64%
of adults using credit, so at least about that many households have a borrower. We borrow from the same five countries as Lebanon's file.
Figures are percentages of an average household's wealth, never money.

Run: python scripts/kenya_borrowed.py     rewrites inequality/kenya/estimate.csv and prints what the choice rests on.
"""
import csv
from pathlib import Path
from statistics import median

import lebanon_borrowed
import nigeria_borrowed
import tunisia_borrowed

OUT = Path(__file__).resolve().parent.parent / "inequality" / "kenya"
PEERS, BAND, STEP = lebanon_borrowed.PEERS, lebanon_borrowed.BAND, lebanon_borrowed.STEP
YEAR = 2024


def adults_with_credit():
    """Percent of adults using credit in the 2024 survey."""
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return next(float(r["value"]) for r in csv.DictReader(f) if r["year"] == str(YEAR) and r["item"] == "use credit")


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
    debt = adults_with_credit()
    assert debt >= BAND[0], f"Kenya: only {debt}% of adults use credit"
    for slug in PEERS:
        share = tunisia_borrowed.debt_share(slug)
        assert BAND[0] <= share <= BAND[1], f"{slug}: {share}% of households have debt"
    rows = estimate()
    with open(OUT / "estimate.csv", "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    print(f"Kenya: {debt}% of adults use credit")
    for r in rows:
        if r["step"] == "Our estimate":
            print(r["group"], r["deepest"], r["central"], r["shallowest"], "% of average household wealth")


if __name__ == "__main__":
    main()
