"""Tunisia's two poorest tenths, borrowed from countries whose households owe debts about as often.

No Tunisian wealth survey was found. A 2018 consumer institute survey, as reported, has about four households in ten repaying debts.
We borrow from every country here whose files record between a third and a half of households with debt. Central is the median of their
central shares; deep and shallow are the lowest and highest of those, since one country's own range is too wide to carry over.
Figures are percentages of an average household's wealth, never money.

Run: python scripts/tunisia_borrowed.py     rewrites inequality/tunisia/estimate.csv and prints what the choice rests on.
"""
import csv
from pathlib import Path
from statistics import mean, median

import nigeria_borrowed

ROOT = Path(__file__).resolve().parent.parent / "inequality"
OUT = ROOT / "tunisia"
PEERS = ("latvia", "germany", "slovakia", "poland", "portugal", "thailand", "cyprus", "south-africa", "belgium", "chile")
STEP = "Median of ten countries with a similar share in debt"
YEAR = 2024
BAND = (100 / 3, 50)  # percent of households with debt


def debt_share(slug):
    """Percent of households with debt in the newest year a country's figures record. Where only tenths are given, their mean."""
    with open(ROOT / slug / "figures.csv", encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f)
                if r["item"] in ("households with debt", "Debt") or (r["item"] == "total debt" and r["measure"] == "percent holding")]
    year = max(r["year"] for r in rows)
    rows = [r for r in rows if r["year"] == year]
    whole = [float(r["value"]) for r in rows if r["group"] in ("all", "all households")]
    tenths = [float(r["value"]) for r in rows if r["group"].startswith(("tenth ", "standard "))]
    if not whole:
        assert len(tenths) == 10, f"{slug}: no figure for all households"
    return whole[0] if whole else mean(tenths)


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
        debt = debt_share(slug)
        assert BAND[0] <= debt <= BAND[1], f"{slug}: {debt}% of households have debt"
        print(f"{slug:13} debt {debt:4.1f}%   tenth 1: {tenths[0][1]:6.2f}%   tenth 2: {tenths[1][1]:6.2f}%")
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
