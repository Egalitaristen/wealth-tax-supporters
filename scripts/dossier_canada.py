"""The source figures behind Canada's page, into inequality/canada/figures.csv.

Statistics Canada's tables come through its web data service: assets and debts by net worth tenth (11-10-0075, every item kept in
extracts/11-10-0075.csv), by family type and age (11-10-0016) and the population by age (17-10-0005). The top comes from the Parliamentary
Budget Officer's High-net-worth Family Database, of which only the distribution inside the richest tenth of families is kept, in 22 steps.
The files, from the PBO's site: HFD_2016_en.csv and HFD_2019_en.csv (inside the zips of report RP-2021-007-S; open OPBO licence) and
hfd-2023.xlsx ("HFD 2023" under report RP-2526-009-S). A few figures are typed in from reports; they are listed below.

Run: python scripts/dossier_canada.py <folder with the three HFD files> [--saved <folder with 11100016.json and 17100005.json>]
     [--refetch]    also rewrites extracts/11-10-0075.csv
"""
import csv
import json
import sys
import time
import urllib.request
from pathlib import Path

import per_adult
from per_adult import np

OUT = Path(__file__).resolve().parent.parent / "inequality" / "canada"
API = "https://www150.statcan.gc.ca/t1/wds/rest/"
FIELDS = ["table", "year", "breakdown", "group", "item", "measure", "value"]
YEARS = (1999, 2005, 2012, 2016, 2019, 2023)
TENTH_NAMES = ["Lowest", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth", "Highest"]
ITEMS = {"Net worth (total assets less total debt)": "net worth", "Private pension assets": "private pension assets",
         "Non-mortgage debt": "non-mortgage debt"}
STATISTICS = {"Total values": "total", "Number holding asset or debt": "families", "Percentage holding asset or debt": "per cent holding",
              "Median value for those holding asset or debt": "median", "Average value for those holding asset or debt": "mean"}
KINDS = {"Persons not in an economic family": "unattached", "Economic families": "families"}
AGES = {"Under 35 years": "under 35", "35 to 44 years": "35 to 44", "45 to 54 years": "45 to 54", "55 to 64 years": "55 to 64",
        "65 years and older": "65 and over"}
POPULATION = ("All ages", "0 to 4 years", "5 to 9 years", "10 to 14 years", "15 to 19 years")
# where the steps inside the richest tenth of families end, as shares of all families from the poorest
STEPS = (0.90, 0.92, 0.94, 0.95, 0.96, 0.97, 0.98, 0.985, 0.99, 0.992, 0.994, 0.995, 0.996, 0.997, 0.998, 0.9985, 0.999, 0.9995, 0.9998,
         0.9999, 0.99995, 0.99998, 1.0)

# typed in from the reports named in sources.csv: (table, year, breakdown, group, item, measure, value)
SHARE = "share of net wealth held by the richest tenth, pensions included"
TYPED = [("36-10-0580", 2023, "household sector", q, "consumer credit", "CAD", v)
         for q, v in (("second quarter", 606995e6), ("third quarter", 613418e6))]
TYPED += [("36-10-0580", 2023, "household sector", "second quarter", "other non-mortgage loans", "CAD", 131641e6),
          ("CRA-debt", 2023, "", "all", "collectible tax debt", "CAD", 68.9e9),
          ("CRA-ratio", 2023, "", "all", "collectible tax debt to total net receipts", "per cent", 20.8),
          ("PBO-2020", 2016, SHARE, "survey", "net worth", "per cent", 47.6),
          ("PBO-2020", 2016, SHARE, "with rich list", "net worth", "per cent", 56.4),
          ("PBO-2025", 2023, SHARE, "survey", "net worth", "per cent", 44.0),
          ("PBO-2025", 2023, SHARE, "with rich list", "net worth", "per cent", 52.7)]
# PBO-2025, tables 2 and 3: (group, families in thousands, total in billions, per cent of all wealth, begins at in millions)
GROUPS = (("top 10%", 1685.3, 8601, 52.7, 2.0), ("top 5%", 842.9, 6584, 40.3, 2.8), ("top 1%", 169.4, 3893, 23.8, 7.4),
          ("top 0.1%", 16.9, 1856, 11.4, 35.8), ("top 0.01%", 1.7, 873, 5.3, 171.5))
AMOUNTS = ((1_000_000, 4439.8, 12498), (2_500_000, 1145.4, 7383), (5_000_000, 297.6, 4661), (10_000_000, 108.0, 3371),
           (25_000_000, 28.3, 2191), (50_000_000, 10.3, 1577), (100_000_000, 3.7, 1132))
for name, families, total, share, begins in GROUPS:
    for measure, value in (("families", families * 1e3), ("total", total * 1e9), ("per cent", share), ("begins at", begins * 1e6)):
        TYPED.append(("PBO-2025", 2023, "published top groups, pensions included", name, "net worth", measure, value))
for line, families, total in AMOUNTS:
    for measure, value in (("families", families * 1e3), ("total", total * 1e9)):
        TYPED.append(("PBO-2025", 2023, "published amounts, pensions included", str(line), "net worth", measure, value))


def post(method, body):
    request = urllib.request.Request(API + method, json.dumps(body).encode(),
                                     {"Content-Type": "application/json", "User-Agent": "household-wealth-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=90) as r:
        answer = json.load(r)
    time.sleep(1)
    return answer


def names_of(meta):
    return {d["dimensionNameEn"]: {m["memberId"]: m["memberNameEn"] for m in d["member"]} for d in meta["dimension"]}


def fetch_tenths():
    """Every item and statistic of 11-10-0075, into extracts/."""
    names = names_of(post("getCubeMetadata", [{"productId": 11100075}])[0]["object"])
    items, tenths, statistics = list(names.values())[1:4]
    # coordinate: geography (1 Canada), item, tenth, statistic, estimate (1) and not the confidence bounds
    queries = [{"productId": 11100075, "coordinate": f"1.{i}.{d}.{s}.1.0.0.0.0.0", "latestN": 10} for i in items for d in tenths for s in statistics]
    rows = []
    for start in range(0, len(queries), 250):
        for item in post("getDataFromCubePidCoordAndLatestNPeriods", queries[start:start + 250]):
            if item["status"] != "SUCCESS":
                continue
            o = item["object"]
            _, i, d, s = (int(x) for x in o["coordinate"].split(".")[:4])
            for point in o["vectorDataPoint"]:
                if point["value"] is not None:
                    rows.append(("11-10-0075", point["refPer"][:4], items[i], tenths[d], statistics[s], point["value"] * 10 ** point["scalarFactorCode"]))
    with open(OUT / "extracts" / "11-10-0075.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["table", "year", "item", "tenth", "statistic", "value"])
        w.writerows(rows)


def saved_or_fetched(folder, product, queries):
    """{"meta": dimension names, "data": the service's answer}, from a saved copy if there is one."""
    if folder and (Path(folder) / f"{product}.json").exists():
        return json.load(open(Path(folder) / f"{product}.json", encoding="utf-8"))
    meta = names_of(post("getCubeMetadata", [{"productId": product}])[0]["object"])
    return {"meta": meta, "data": post("getDataFromCubePidCoordAndLatestNPeriods", queries(meta))}


def points(answer):
    """(member ids, year, value) for every figure in an answer."""
    for item in answer["data"]:
        if item["status"] != "SUCCESS":
            continue
        o = item["object"]
        ids = [int(x) for x in o["coordinate"].split(".")]
        for p in o["vectorDataPoint"]:
            if p["value"] is not None:
                yield ids, int(p["refPer"][:4]), p["value"] * 10 ** p["scalarFactorCode"]


def ids_of(meta, dimension):
    return {name: int(i) for i, name in meta[dimension].items()}


def by_id(meta, dimension):
    return {int(i): name for i, name in meta[dimension].items()}


def family_rows(saved):
    def queries(meta):
        net = ids_of(meta, "Assets and debts")["Net worth (total assets less total debt)"]
        return [{"productId": 11100016, "coordinate": f"1.{net}.{age}.{kind}.{stat}.1.0.0.0.0", "latestN": 10}
                for age in meta["Age group"] for kind in meta["Economic family type"] for stat in meta["Statistics"]]

    answer = saved_or_fetched(saved, 11100016, queries)
    ages, kinds, statistics = (by_id(answer["meta"], d) for d in ("Age group", "Economic family type", "Statistics"))
    for c, year, value in points(answer):
        age, kind, measure = ages[c[2]], kinds[c[3]], STATISTICS.get(statistics[c[4]])
        if age in AGES and kind in KINDS and measure not in (None, "total"):
            yield "11-10-0016", year, "family type and age of main earner", f"{KINDS[kind]}, {AGES[age]}", "net worth", measure, value


def population_rows(saved):
    def queries(meta):
        age = ids_of(meta, "Age group")
        return [{"productId": 17100005, "coordinate": f"1.1.{age[n]}.0.0.0.0.0.0.0", "latestN": 30} for n in POPULATION]

    answer = saved_or_fetched(saved, 17100005, queries)
    names = by_id(answer["meta"], "Age group")
    for c, year, value in points(answer):
        if year in YEARS:
            yield "17-10-0005", year, "age", names[c[2]], "population", "persons", value


def tenth_rows():
    with open(OUT / "extracts" / "11-10-0075.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["item"] not in ITEMS or r["statistic"] not in STATISTICS:
                continue
            first = r["tenth"].split()[0]
            group = f"tenth {TENTH_NAMES.index(first) + 1}" if first in TENTH_NAMES else "total"
            item, measure = ITEMS[r["item"]], STATISTICS[r["statistic"]]
            if measure != "per cent holding" if item == "net worth" else measure == "total":
                yield "11-10-0075", int(r["year"]), "net worth tenth", group, item, measure, float(r["value"])


def family_file(path):
    """(net worth, weight) of one PBO file, poorest first."""
    if path.suffix == ".csv":
        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = [(float(r["FNETWTH"]), float(r["FWEIGHT"])) for r in csv.DictReader(f)]
    else:
        import openpyxl
        sheet = openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets[0]
        rows = [r[:2] for r in sheet.iter_rows(min_row=2, values_only=True) if isinstance(r[0], (int, float))]
    values, weights = np.array(sorted(rows), dtype=float).T
    return values, weights


def top_rows(folder, families_2023):
    for year, name in ((2016, "HFD_2016_en.csv"), (2019, "HFD_2019_en.csv"), (2023, "hfd-2023.xlsx")):
        values, weights = family_file(Path(folder) / name)
        if year == 2023:  # the 2023 file holds only families above about CAD 1 million; the rest of them stand below
            values = np.concatenate([[0.0], values])
            weights = np.concatenate([[families_2023 - weights.sum()], weights])
        number = weights.sum()
        held, lowest = per_adult.between(values, weights, list(STEPS))
        for i, (start, end) in enumerate(zip(STEPS, STEPS[1:])):
            for measure, value in (("mean", held[i] / (number * (end - start))), ("lowest", lowest[i])):
                yield f"PBO-HFD-{year}", year, "richest tenth of families, from this share up", f"{start:.5f}", "net worth", measure, value


def main(args):
    folder = args[0]
    saved = args[args.index("--saved") + 1] if "--saved" in args else None
    (OUT / "extracts").mkdir(exist_ok=True)
    if "--refetch" in args or not (OUT / "extracts" / "11-10-0075.csv").exists():
        fetch_tenths()
    rows = list(tenth_rows())
    families = next(r[6] for r in rows if r[1] == 2023 and r[3] == "total" and r[4:6] == ("net worth", "families"))
    rows += list(family_rows(saved)) + list(population_rows(saved)) + list(top_rows(folder, families)) + TYPED
    with open(OUT / "figures.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        w.writerows((*r[:6], round(float(r[6]), 1)) for r in rows)
    print(f"{len(rows)} rows written to {OUT / 'figures.csv'}")


if __name__ == "__main__":
    main(sys.argv[1:])
