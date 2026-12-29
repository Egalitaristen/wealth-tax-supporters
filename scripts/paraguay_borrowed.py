"""Paraguay's two poorest tenths, borrowed from Latin American countries, as Bolivia's shape is.

No Paraguayan wealth survey was found. We take the eight Latin American countries here with estimates of their own: central is the
median of their central shares, deep and shallow the lowest and highest of those. Figures are percentages of an average household's
wealth, never money.

Run: python scripts/paraguay_borrowed.py     rewrites inequality/paraguay/estimate.csv and prints the neighbours' shares.
"""
import csv
from pathlib import Path
from statistics import median

import bolivia_borrowed
import nigeria_borrowed

OUT = Path(__file__).resolve().parent.parent / "inequality" / "paraguay"
PEERS = bolivia_borrowed.PEERS
STEP = "Median of eight Latin American countries"
YEAR = 2024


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
    for slug, tenths in nigeria_borrowed.shares(PEERS).items():
        print(f"{slug:10} tenth 1: {tenths[0][1]:6.2f}%   tenth 2: {tenths[1][1]:6.2f}%")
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
