"""Every Dutch household wealth breakdown we use, all years, from Statistics Netherlands into inequality/netherlands/figures.csv.

One row per published number with its table. Nothing is calculated here.
"""
import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "netherlands" / "figures.csv"
API = "https://opendata.cbs.nl/ODataApi/odata/"
FIELDS = ["table", "year", "group", "item", "measure", "value"]
TENTHS = ["Vermogen: %de 10%%-groep"]
# table: the household groups to keep (dimension key, titles; None keeps everything), and fixed filters {dimension key: title}
TABLES = {
    "83835NED": ("Vermogensklassen", None, {"KenmerkenVanHuishoudens": "Particuliere huishoudens"}),
    "83834NED": ("KenmerkenVanHuishoudens", ["Particuliere huishoudens"] + [f"Vermogen: {n}e 10%-groep" for n in range(1, 11)], {}),
    "84476NED": ("KenmerkenVanHuishoudens", ["Particuliere huishoudens"], {"InkomensEnVermogensbegrippen": "Vermogen"}),
    "85889NED": ("Huishoudenskenmerken", ["Totaal"] + [f"Vermogenssaldo {n}e 10%-groep" for n in range(1, 11)], {}),
}


def get(url):
    with urllib.request.urlopen(url, timeout=120) as r:
        out = json.load(r)["value"]
    time.sleep(0.5)
    return out


def read(table, group_dim, groups, fixed):
    base = f"{API}{table}/"
    properties = get(base + "DataProperties")
    dims = [p["Key"] for p in properties if p["Type"] in ("Dimension", "TimeDimension")]
    topics = {p["Key"]: f'{p["Title"].strip()} ({p["Unit"]})' for p in properties if p["Type"] == "Topic"}
    titles = {d: {x["Key"]: x["Title"].strip() for x in get(base + d)} for d in dims}
    key_of = {d: {t: k for k, t in titles[d].items()} for d in dims}
    wanted = [f"{d} eq '{key_of[d][t]}'" for d, t in fixed.items()]
    if groups:
        wanted.append("(" + " or ".join(f"{group_dim} eq '{key_of[group_dim][g]}'" for g in groups) + ")")
    for row in get(base + "TypedDataSet?$filter=" + urllib.parse.quote(" and ".join(wanted))):
        year = int(row["Perioden"][:4])
        item = " / ".join(titles[d][row[d]] for d in dims if d not in ("Perioden", group_dim) and d not in fixed)
        for key, measure in topics.items():
            if row.get(key) is not None:
                yield dict(table=table, year=year, group=titles[group_dim][row[group_dim]], item=item, measure=measure, value=row[key])


def main():
    rows = [r for table, spec in TABLES.items() for r in read(table, *spec)]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT}")


if __name__ == "__main__":
    main()
