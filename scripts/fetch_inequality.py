"""Net wealth by tenth, every published year, from four statistics offices, into inequality/tenths.csv.

Run it when an office publishes a new year: `python scripts/fetch_inequality.py`. Nothing here is estimated: each row is a published
figure, or a mean or share worked out from published totals. Tenth 1 is the poorest tenth, ranked by net wealth. Negative values are kept.
"""
import csv
import itertools
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "tenths.csv"
FIELDS = ["country", "year", "tenth", "households", "mean", "share_pct", "total_m"]


def get(url, query=None):
    body = json.dumps(query).encode() if query else None
    req = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.load(r)
    time.sleep(1)  # the offices limit how fast a client may ask
    return out


def px(url, pick):
    """A PxWeb table as (labels, value) pairs. `pick(code, values, texts)` returns the values to ask for, or None for all of them."""
    meta = get(url)
    query = []
    for v in meta["variables"]:
        chosen = pick(v["code"], v["values"], v["valueTexts"])
        query.append({"code": v["code"], "selection": {"filter": "item", "values": chosen if chosen is not None else v["values"]}})
    r = get(url, {"query": query, "response": {"format": "json-stat2"}})
    labels = [[r["dimension"][d]["category"]["label"][k] for k, _ in sorted(r["dimension"][d]["category"]["index"].items(), key=lambda x: x[1])]
              for d in r["id"]]
    return [(dict(zip(r["id"], combo)), value) for combo, value in zip(itertools.product(*labels), r["value"])]


def only(texts, values, wanted):
    return [v for v, t in zip(values, texts) if t in wanted]


def row(country, year, tenth, households, mean, share, total_m):
    return dict(country=country, year=year, tenth=tenth, households=round(households), mean=round(mean), share_pct=round(share, 2),
                total_m=round(total_m, 1))


def norway():
    deciles = [f"Decile {n}" for n in range(1, 11)]
    data = px("https://data.ssb.no/api/v0/en/table/10318", lambda c, v, t: only(t, v, deciles) if c == "Desiler" else None)
    cells = {}
    for k, value in data:
        cells.setdefault((int(k["Tid"]), int(k["Desiler"].split()[1])), {})[k["ContentsCode"]] = value
    for (year, tenth), c in sorted(cells.items()):
        n, mean = c["Number of households"], c["Average estimated net wealth (NOK)"]
        if n is None or mean is None:
            continue
        yield row("norway", year, tenth, n, mean, c["Share of total net wealth (per cent)"], n * mean / 1e6)


def netherlands():
    base = "https://opendata.cbs.nl/ODataApi/odata/83835NED/"
    classes = {x["Key"]: x["Title"] for x in get(base + "Vermogensklassen")["value"]}
    tenth_of = {k: int(t.split()[1].rstrip("e")) for k, t in classes.items() if "10%-groep" in t}
    everyone = get(base + "KenmerkenVanHuishoudens")["value"][0]["Key"]
    rows = get(base + "TypedDataSet?$filter=" + urllib.parse.quote(f"KenmerkenVanHuishoudens eq '{everyone}'"))["value"]
    years = {}
    for r in rows:
        if r["Vermogensklassen"] in tenth_of and r["TotaalVermogen_2"] is not None:
            years.setdefault(int(r["Perioden"][:4]), {})[tenth_of[r["Vermogensklassen"]]] = r
    for year, tenths in sorted(years.items()):
        whole = sum(r["TotaalVermogen_2"] for r in tenths.values())
        for tenth, r in sorted(tenths.items()):
            yield row("netherlands", year, tenth, r["ParticuliereHuishoudens_1"] * 1000, r["GemiddeldVermogen_3"] * 1000,
                      100 * r["TotaalVermogen_2"] / whole, r["TotaalVermogen_2"] * 1000)


def iceland():
    url = "https://px.hagstofa.is/pxen/api/v1/en/Samfelag/lifskjor/5_skuldastada_heimili/1_skuldir_eignir/THJ09005.px"
    meta = get(url)
    kind = next(v["code"] for v in meta["variables"] if "Total Net Worth" in v["valueTexts"])
    data = px(url, lambda c, v, t: only(t, v, ["Total Net Worth", "Number in Group"]) if c == kind else None)
    group = next(v["code"] for v in meta["variables"] if "1st decile" in v["valueTexts"])
    year_code = next(v["code"] for v in meta["variables"] if "2025" in v["valueTexts"])
    cells = {}
    for k, value in data:
        cells.setdefault((int(k[year_code]), k[group]), {})[k[kind]] = value
    for (year, name), c in sorted(cells.items()):
        if name == "Total" or c.get("Total Net Worth") is None:
            continue
        tenth, n, total = int(name.split()[0][:-2]), c["Number in Group"], c["Total Net Worth"]
        yield row("iceland", year, tenth, n, total * 1e6 / n, 100 * total / cells[(year, "Total")]["Total Net Worth"], total)


def finland():
    wanted = ["Households in population", "Wealth share (%)", "Mean, in nominal euros"]
    data = px("https://pxdata.stat.fi/PxWeb/api/v1/en/StatFin/vtutk/152a.px",
              lambda c, v, t: only(t, v, ["Net wealth"]) if c.startswith("vtutk_varlaji") else only(t, v, wanted) if c == "contentscode" else None)
    roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
    cells = {}
    for k, value in data:
        group = next(x for c, x in k.items() if c.startswith("desiilit"))
        cells.setdefault((int(k["timeperiod_y"]), group.split()[0]), {})[k["contentscode"]] = value
    for (year, name), c in sorted(cells.items()):
        if name not in roman or c.get("Mean, in nominal euros") is None:
            continue
        tenth = roman.index(name) + 1
        n = cells[(year, "All")]["Households in population"] / 10
        mean = c["Mean, in nominal euros"]
        yield row("finland", year, tenth, n, mean, c["Wealth share (%)"], n * mean / 1e6)


def main():
    rows = [r for source in (norway, netherlands, iceland, finland) for r in source()]
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT}")


if __name__ == "__main__":
    main()
