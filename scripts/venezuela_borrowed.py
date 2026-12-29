"""Venezuela's two poorest tenths, borrowed as Algeria's are: few households there owe banks either.

No Venezuelan wealth survey was found. In 2021, 4.3% of adults interviewed had borrowed from a bank or other institution in a year,
and bank lending had all but vanished. So Venezuela takes the shares Algeria takes, from the countries with under one household in
four in debt. Figures are percentages of an average household's wealth, never money.

Run: python scripts/venezuela_borrowed.py     rewrites inequality/venezuela/estimate.csv.
"""
import csv
from pathlib import Path

import algeria_borrowed

OUT = Path(__file__).resolve().parent.parent / "inequality" / "venezuela"
YEAR = 2024


def bank_borrowers():
    """Percent of adults interviewed who had borrowed from a bank or other institution in the past year."""
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return next(float(r["value"]) for r in csv.DictReader(f) if r["item"] == "borrowed from a financial institution")


def estimate():
    """Rows of estimate.csv: Algeria's, which are the four countries' median, lowest and highest."""
    return [dict(r, year=YEAR) for r in algeria_borrowed.estimate()]


def main():
    assert bank_borrowers() < algeria_borrowed.LIMIT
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
