"""The share of net wealth held by the poorest 40% of households, from the OECD Wealth Distribution Database, into inequality/forty.csv.

Only countries that have nothing finer in this database are kept: the OECD publishes the poorest 40% as one block. Latest year per country.
"""
import csv
import io
import urllib.request
from pathlib import Path

URL = "https://sdmx.oecd.org/public/rest/data/OECD.WISE.INE,DSD_WEALTH@DF_WEALTH,1.0/all?format=csvfilewithlabels&lastNObservations=1"
OUT = Path(__file__).resolve().parent.parent / "inequality" / "forty.csv"
COUNTRIES = ["Australia", "Chile", "Denmark", "Japan", "Korea", "New Zealand", "Poland", "United Kingdom"]
MEASURES = {"Share of bottom 40% of wealth": "bottom40_pct", "Share of top 10% of wealth": "top10_pct"}


def main():
    request = urllib.request.Request(URL, headers={"User-Agent": "household-wealth-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=120) as r:
        data = list(csv.DictReader(io.StringIO(r.read().decode("utf-8-sig"))))
    rows = []
    for country in COUNTRIES:
        found = {MEASURES[x["Measure"]]: x for x in data if x["Reference area"] == country and x["Measure"] in MEASURES and x["OBS_VALUE"]}
        low = found["bottom40_pct"]
        top = found.get("top10_pct")
        rows.append(dict(country=country, year=low["TIME_PERIOD"], bottom40_pct=round(float(low["OBS_VALUE"]), 2),
                         top10_pct=round(float(top["OBS_VALUE"]), 1) if top and top["TIME_PERIOD"] == low["TIME_PERIOD"] else ""))
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
