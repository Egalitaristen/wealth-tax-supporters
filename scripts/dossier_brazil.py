"""Adds to inequality/brazil/figures.csv WID's figure for Brazil rebuilt. The model's own rows are written by scripts/pof_tenths.py.

WID has no Brazilian wealth data: it averages the countries where it has, by how close their pre-tax income inequality is to Brazil's, and moves
the top up for billionaires (scripts/dossier_mexico.py, impute). The folder holds two exports from wid.world/data, as for Mexico: wid_wealth.zip
(net wealth shares of the observed countries) and wid_income.zip (the pre-tax income share of the richest 10%, Brazil included). Brazil's own
WID figures are read from inequality/wid.csv.

Run: python scripts/dossier_brazil.py <folder of the two exports>
"""
import csv
import sys
from pathlib import Path

from dossier_mexico import impute, wid_export

ROOT = Path(__file__).resolve().parent.parent / "inequality"
OUT = ROOT / "brazil" / "figures.csv"
YEARS = (2025,)


def main(folder):
    wealth, income = wid_export(Path(folder) / "wid_wealth.zip"), wid_export(Path(folder) / "wid_income.zip")
    with open(ROOT / "wid.csv", encoding="utf-8", newline="") as f:
        wealth.update({("BR", r["group"], int(r["year"])): float(r["share_pct"]) / 100 for r in csv.DictReader(f) if r["country"] == "brazil"})
    with open(OUT, encoding="utf-8", newline="") as f:
        header, *rows = list(csv.reader(f))
    rows = [r for r in rows if r[0] != "WID-imputation"] + [list(r) for r in impute(wealth, income, "BR", YEARS)]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([header, *rows])
    print(f"{sum(r[0] == 'WID-imputation' for r in rows)} rows of WID's imputation")


if __name__ == "__main__":
    main(sys.argv[1])
