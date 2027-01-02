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
    # savings-type insurance and valuables, by tenth of adults (scripts/south_korea_tenths.py)
    import south_korea_tenths
    for country, year, tenth, removed, what in south_korea_tenths.standard_rows(south_korea_tenths.read_figures()):
        yield country, str(year), str(tenth), removed, what


def sweden():
    # funded pensions and insurance savings, by tenth of adults, every year (scripts/sweden_tenths.py)
    import sweden_tenths
    for country, year, tenth, removed, what in sweden_tenths.standard_rows(sweden_tenths.read_figures()):
        yield country, str(year), str(tenth), removed, what


def japan():
    # life and other insurance savings, by tenth of adults (scripts/japan_tenths.py)
    import japan_tenths
    for country, year, tenth, removed, what in japan_tenths.standard_rows(japan_tenths.read_figures()):
        yield country, str(year), str(tenth), removed, what


def denmark():
    # each tenth's pensions, taken out so that the tenths are ranked without them (scripts/denmark_tenths.py)
    import denmark_tenths
    for country, year, tenth, removed, what in denmark_tenths.standard_rows(denmark_tenths.read_figures()):
        yield country, str(year), str(tenth), removed, what


def main():
    rows = [dict(country=c, year=y, tenth=t, removed_per_household=round(v), what=w)
            for source in (finland, south_korea, japan, sweden, denmark) for c, y, t, v, w in source()]
    with open(ROOT / "standard_basis.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written")


if __name__ == "__main__":
    main()
