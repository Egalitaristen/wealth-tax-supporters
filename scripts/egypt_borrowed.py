"""Egypt's two poorest tenths: the middle of the countries that have wealth data of their own, as for Morocco.

No Egyptian wealth survey was found, and nothing read counts how many households owe money: the 2023 labour panel is reported only for
households that had a shock. So no narrower set can be chosen on an Egyptian fact, and the figures are Morocco's: the median share over
the countries listed in scripts/morocco_borrowed.py, between their quartiles. Percentages of an average household's wealth, never money.

Run: python scripts/egypt_borrowed.py     rewrites inequality/egypt/estimate.csv.
"""
import csv
from pathlib import Path

import morocco_borrowed

OUT = Path(__file__).resolve().parent.parent / "inequality" / "egypt"
STEP = morocco_borrowed.STEP
YEAR = 2023


def estimate():
    """Rows of estimate.csv: (deepest, central, shallowest) as percent of an average household's wealth, to one decimal."""
    return [dict(row, year=YEAR) for row in morocco_borrowed.estimate()]


def main():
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
