"""Statistics Canada's assets and debts by net worth tenth (table 11-10-0075), every item, statistic and survey year, into
inequality/canada/figures.csv, through its web data service."""
import csv
import json
import time
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "canada" / "figures.csv"
API = "https://www150.statcan.gc.ca/t1/wds/rest/"
TABLE = 11100075
FIELDS = ["table", "year", "item", "tenth", "statistic", "value"]


def post(method, body):
    request = urllib.request.Request(API + method, json.dumps(body).encode(),
                                     {"Content-Type": "application/json", "User-Agent": "household-wealth-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=90) as r:
        answer = json.load(r)
    time.sleep(1)
    return answer


def main():
    meta = post("getCubeMetadata", [{"productId": TABLE}])[0]["object"]
    names = {d["dimensionPositionId"]: {m["memberId"]: m["memberNameEn"] for m in d["member"]} for d in meta["dimension"]}
    # coordinate: geography (1 Canada), item, tenth, statistic, estimate (1) and not the confidence bounds
    queries = [{"productId": TABLE, "coordinate": f"1.{i}.{d}.{s}.1.0.0.0.0.0", "latestN": 10}
               for i in names[2] for d in names[3] for s in names[4]]
    rows = []
    for start in range(0, len(queries), 250):
        for item in post("getDataFromCubePidCoordAndLatestNPeriods", queries[start:start + 250]):
            if item["status"] != "SUCCESS":
                continue
            o = item["object"]
            _, i, d, s = (int(x) for x in o["coordinate"].split(".")[:4])
            for point in o["vectorDataPoint"]:
                if point["value"] is not None:
                    rows.append(dict(table="11-10-0075", year=point["refPer"][:4], item=names[2][i], tenth=names[3][d],
                                     statistic=names[4][s], value=point["value"] * 10 ** point["scalarFactorCode"]))
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT}")
    for note in meta.get("footnote", []):
        print("*", note["footnotesEn"][:600])


if __name__ == "__main__":
    main()
