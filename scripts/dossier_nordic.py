"""Every wealth breakdown we use from Statistics Iceland and Statistics Finland (PxWeb), into inequality/<country>/figures.csv.

One row per published number with its table; for Finland only the tables
ranked by net wealth, in nominal euros. Columns named after the table's own variables are joined into `labels`. Nothing is calculated.
"""
import csv
import itertools
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "inequality"
FIELDS = ["table", "year", "labels", "value"]
IS = "https://px.hagstofa.is/pxen/api/v1/en/Samfelag/lifskjor/5_skuldastada_heimili/1_skuldir_eignir/"
FI = "https://pxdata.stat.fi/PxWeb/api/v1/en/StatFin/vtutk/"
TABLES = {
    "iceland": {name: IS + name + ".px" for name in ("THJ09005", "THJ09003", "THJ09007", "THJ09008")},
    "finland": {name: FI + name + ".px" for name in ("152a", "151v")},
}


def get(url, query=None):
    request = urllib.request.Request(url, json.dumps(query).encode() if query else None, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=90) as r:
        answer = json.load(r)
    time.sleep(2)  # both offices limit how fast a client may ask
    return answer


def read(table, url):
    meta = get(url)
    years = next(v["code"] for v in meta["variables"] if all(t[:4].isdigit() for t in v["valueTexts"][:3]))
    size = 1
    for v in meta["variables"]:
        size *= len(v["values"])
    # ask for one year at a time when the whole table is more than a query may return
    chunks = [[y] for y in next(v["values"] for v in meta["variables"] if v["code"] == years)] if size > 40000 else [None]
    for chunk in chunks:
        query = [{"code": v["code"], "selection": {"filter": "item", "values": chunk if chunk and v["code"] == years else v["values"]}}
                 for v in meta["variables"]]
        data = get(url, {"query": query, "response": {"format": "json-stat2"}})
        labels = []
        for d in data["id"]:
            category = data["dimension"][d]["category"]
            labels.append([category["label"][k].strip() for k, _ in sorted(category["index"].items(), key=lambda x: x[1])])
        for combo, value in zip(itertools.product(*labels), data["value"]):
            if value is None:
                continue
            cell = dict(zip(data["id"], combo))
            yield dict(table=table, year=cell[years][:4], labels=" | ".join(cell[d] for d in data["id"] if d != years), value=value)


def main():
    for country, tables in TABLES.items():
        rows = [r for table, url in tables.items() for r in read(table, url)]
        rows = [r for r in rows if "in real terms" not in r["labels"]]
        out = ROOT / country / "figures.csv"
        with open(out, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print(f"{len(rows)} rows written to {out}")


if __name__ == "__main__":
    main()
