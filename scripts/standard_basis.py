"""Writes inequality/standard_basis.csv: what to take out of each published or computed tenth so it matches our standard, which leaves out
pensions, savings-type life insurance, jewellery and other valuables. Only countries whose source gives the item by tenth are listed; the
tenths keep their published ranking. Run after fetch_inequality.py and the dossier scripts.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "inequality"
read = lambda name: list(csv.DictReader(open(ROOT / name, encoding="utf-8", newline="")))


def finland():
    # individual pensions and savings insurance, by household tenth, taken out before the split among adults (scripts/finland_tenths.py)
    import finland_tenths
    for country, year, tenth, removed, what in finland_tenths.standard_rows(finland_tenths.read_figures()):
        yield country, str(year), str(tenth), removed, what


def south_korea():
    # savings-type insurance and pensions sit inside savings, and valuables inside other physical assets, neither split: an assumed share of
    # each, from the fifth the tenth is in (what each net worth group owns is published by fifth only)
    figures = read("south-korea/figures.csv")
    value = {(r["group"], r["item"]): float(r["value"]) for r in figures if r["table"] in ("MODS-appendix", "BOK-funds")}
    insurance = value[("all", "insurance and pension reserves, share of financial assets")] / 100
    for t in range(1, 11):
        fifth = f"fifth {(t + 1) // 2}"
        total = value[(fifth, "savings")] * insurance + value[(fifth, "other physical assets")] * 0.1
        yield ("south-korea", "2026", str(t), total * 1e4,
               "savings-type insurance and pensions (an assumed share of savings) and valuables (an assumed tenth of other physical assets)")


def japan():
    # life and other insurance savings are published by tenth; household goods are not in the survey's net worth at all
    for r in read("japan/figures.csv"):
        if r["table"] == "ESTAT-4-21-2" and r["item"] == "life and other insurance" and r["group"] != "all":
            yield ("japan", "2024", r["group"], float(r["value"]) * 1000, "life insurance and other insurance savings")


def denmark():
    # each tenth's pensions, taken out so that the tenths are ranked without them (scripts/denmark_tenths.py)
    import denmark_tenths
    for country, year, tenth, removed, what in denmark_tenths.standard_rows(denmark_tenths.read_figures()):
        yield country, str(year), str(tenth), removed, what


def main():
    rows = [dict(country=c, year=y, tenth=t, removed_per_household=round(v), what=w)
            for source in (finland, south_korea, japan, denmark) for c, y, t, v, w in source()]
    with open(ROOT / "standard_basis.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written")


if __name__ == "__main__":
    main()
