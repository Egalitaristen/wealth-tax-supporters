"""Adds to a country's figures.csv WID's figure for it rebuilt, for countries where WID has no wealth data. The models' own rows are written by
the other scripts (pof_tenths.py for Brazil, eph_tenths.py for Argentina, ecv_tenths.py for Colombia, efh_tenths.py for Chile, enaho_tenths.py for Peru, enighur_tenths.py for
Ecuador, ses_tenths.py for Thailand).

WID averages the countries where it has data, by how close their pre-tax income inequality is to the country's, and moves the top up for
billionaires (scripts/dossier_mexico.py, impute). The folder holds two exports from wid.world/data, as for Mexico: wid_wealth.zip (net wealth
shares of the observed countries) and wid_income.zip (the pre-tax income share of the richest 10%, these countries included). The country's own
WID figures are read from inequality/wid.csv.

Run: python scripts/dossier_imputed.py <country> <folder of the two exports>
"""
import csv
import sys
from pathlib import Path

from dossier_mexico import impute, wid_export

ROOT = Path(__file__).resolve().parent.parent / "inequality"
CODES = {"argentina": "AR", "brazil": "BR", "chile": "CL", "colombia": "CO", "ecuador": "EC", "peru": "PE", "thailand": "TH"}
YEARS = {"chile": (2024,)}  # the latest year of ours, where it is not 2025


def main(country, folder):
    code, out = CODES[country], ROOT / country / "figures.csv"
    wealth, income = wid_export(Path(folder) / "wid_wealth.zip"), wid_export(Path(folder) / "wid_income.zip")
    with open(ROOT / "wid.csv", encoding="utf-8", newline="") as f:
        wealth.update({(code, r["group"], int(r["year"])): float(r["share_pct"]) / 100 for r in csv.DictReader(f) if r["country"] == country})
    with open(out, encoding="utf-8", newline="") as f:
        header, *rows = list(csv.reader(f))
    rows = [r for r in rows if r[0] != "WID-imputation"] + [list(r) for r in impute(wealth, income, code, YEARS.get(country, (2025,)))]
    with open(out, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([header, *rows])
    print(f"{sum(r[0] == 'WID-imputation' for r in rows)} rows of WID's imputation")


if __name__ == "__main__":
    main(*sys.argv[1:])
