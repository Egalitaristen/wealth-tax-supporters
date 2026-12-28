"""Malaysia's two poorest tenths: the shape borrowed from Southeast Asian neighbours, under a ceiling from Malaysia's own study.

The one wealth study read (Khalid 2011, on the 2007 income survey) counts homes, land and financial assets per person, and no debts: the
poorest tenth has 0.0% of them and the second 0.1%. Central is the median of the neighbours' shares, deep the lowest of their central figures,
shallow what the study says the tenth owns. Figures are percentages of an average household's wealth, never money.

Run: python scripts/malaysia_borrowed.py     rewrites inequality/malaysia/estimate.csv.
"""
import csv
from pathlib import Path
from statistics import median

import nigeria_borrowed

OUT = Path(__file__).resolve().parent.parent / "inequality" / "malaysia"
PEERS = ("thailand", "indonesia", "philippines")
STEP = "Share held in Thailand, Indonesia and the Philippines"
YEAR = 2007


def figures():
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f)}


def estimate():
    """Rows of estimate.csv: (deepest, central, shallowest) as percent of an average household's wealth, to one decimal."""
    v, peers = figures(), nigeria_borrowed.shares(PEERS)
    rows = []
    for i, (group, name) in enumerate((("0-10%", "poorest tenth"), ("10-20%", "second tenth"))):
        central = [tenths[i][1] for tenths in peers.values()]
        ceiling = v[name, "share of property and financial assets"]
        values = [round(10 * x, 1) for x in (min(central), min(median(central), ceiling), ceiling)]
        for step in (STEP, "Our estimate"):
            rows.append(dict(year=YEAR, group=group, step=step, deepest=values[0], central=values[1], shallowest=values[2]))
    return rows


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
