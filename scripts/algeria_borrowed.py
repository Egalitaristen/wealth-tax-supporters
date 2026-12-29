"""Algeria's two poorest tenths, borrowed from countries where, as in Algeria, few households owe debts.

No Algerian wealth survey was found. What official sources give: most households own their home, and at most 17.5% have a bank loan.
So we borrow from every country here whose files record a survey finding fewer than one household in four with any debt. Central is the
median of their shares, deep the lowest of their deep ends and shallow the highest of their shallow ends. Figures are percentages of an
average household's wealth, never money.

Run: python scripts/algeria_borrowed.py     rewrites inequality/algeria/estimate.csv and prints what the choice rests on.
"""
import csv
from pathlib import Path
from statistics import mean, median

import nigeria_borrowed

ROOT = Path(__file__).resolve().parent.parent / "inequality"
OUT = ROOT / "algeria"
PEERS = ("lithuania", "greece", "russia", "czechia")
STEP = "Share held in Lithuania, Greece, Russia and Czechia"
YEAR = 2024
LIMIT = 25  # percent of households with debt below which a country is borrowed from


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def peers_with_debt():
    """{country: percent of households its survey finds with any debt}. Russia publishes it by tenth, so it is the mean of the ten."""
    out = {}
    for slug in PEERS:
        rows = [r for r in read(ROOT / slug / "figures.csv") if r["item"] == "households with debt"]
        total = [float(r["value"]) for r in rows if r["group"] == "all"]
        tenths = [float(r["value"]) for r in rows if r["table"] == "CBR-2024" and r["group"].startswith("tenth ")]
        out[slug] = total[0] if total else mean(tenths)
    return out


def bank_debt_ceiling():
    """The most that the share of Algerian households with a bank loan can be: borrowers today against the households of 2011."""
    v = {(r["table"], r["item"]): float(r["value"]) for r in read(OUT / "figures.csv")}
    return 100 * v["BoA-2024", "households with a bank loan"] / v["ONS-2011", "households"]


def estimate():
    """Rows of estimate.csv: (deepest, central, shallowest) as percent of an average household's wealth, to one decimal."""
    peers = nigeria_borrowed.shares(PEERS)
    rows = []
    for i, group in enumerate(("0-10%", "10-20%")):
        deep, central, shallow = zip(*(s[i] for s in peers.values()))
        values = [round(10 * x, 1) for x in (min(deep), median(central), max(shallow))]
        for step in (STEP, "Our estimate"):
            rows.append(dict(year=YEAR, group=group, step=step, deepest=values[0], central=values[1], shallowest=values[2]))
    return rows


def main():
    ceiling, debt = bank_debt_ceiling(), peers_with_debt()
    print(f"Algeria: at most {ceiling:.1f}% of households have a bank loan")
    for slug, tenths in nigeria_borrowed.shares(PEERS).items():
        assert debt[slug] < LIMIT, f"{slug}: {debt[slug]}% of households have debt"
        print(f"{slug:10} debt {debt[slug]:4.1f}%", "   ".join(f"tenth {i + 1}: {c:6.2f}% ({lo:.2f} to {hi:.2f})" for i, (lo, c, hi) in enumerate(tenths)))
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
