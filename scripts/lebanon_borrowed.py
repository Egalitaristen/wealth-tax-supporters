"""Lebanon's two poorest tenths, borrowed from countries where, as in Lebanon, more than half of households have debt.

No Lebanese wealth survey was found. Assessments of 2024, as Oxfam reports them, find 63% of Lebanese households and 88% of Syrian
refugee households in debt. We borrow from every country here whose files record between a half and three quarters of households with
debt. Central is the median of their central shares; deep and shallow are the lowest and highest of those. Figures are percentages of
an average household's wealth, never money.

Run: python scripts/lebanon_borrowed.py     rewrites inequality/lebanon/estimate.csv and prints what the choice rests on.
"""
import csv
from pathlib import Path
from statistics import median

import nigeria_borrowed
import tunisia_borrowed

OUT = Path(__file__).resolve().parent.parent / "inequality" / "lebanon"
PEERS = ("estonia", "mexico", "turkiye", "china", "ireland")
STEP = "Median of five countries where more than half have debt"
YEAR = 2024
BAND = (50, 75)  # percent of households with debt


def lebanese_with_debt():
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return next(float(r["value"]) for r in csv.DictReader(f) if r["item"] == "households in debt" and r["group"] == "Lebanese")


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
    print(f"Lebanon: {lebanese_with_debt():.0f}% of Lebanese households in debt")
    for slug, tenths in nigeria_borrowed.shares(PEERS).items():
        debt = tunisia_borrowed.debt_share(slug)
        assert BAND[0] <= debt <= BAND[1], f"{slug}: {debt}% of households have debt"
        print(f"{slug:8} debt {debt:4.1f}%   tenth 1: {tenths[0][1]:6.2f}%   tenth 2: {tenths[1][1]:6.2f}%")
    rows = estimate()
    with open(OUT / "estimate.csv", "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    for r in rows:
        if r["step"] == "Our estimate":
            print(r["group"], r["deepest"], r["central"], r["shallowest"], "% of average household wealth")


if __name__ == "__main__":
    main()
