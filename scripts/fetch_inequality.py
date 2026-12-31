"""Net wealth by tenth, from statistics offices and the US Survey of Consumer Finances, into inequality/tenths.csv.

Run it when an office publishes a new year: `python scripts/fetch_inequality.py`. Nothing here is estimated: each row is a published
figure, or a mean or share worked out from published totals; for the US it is our own tabulation of the survey's public records. Tenth 1 is the poorest tenth, ranked by net wealth. Negative values are kept.
"""
import csv
import io
import itertools
import json
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "tenths.csv"
FIELDS = ["country", "year", "tenth", "households", "mean", "share_pct", "total_m", "basis"]
# basis is empty for the source's own definition of net wealth; "narrow" leaves out account-type retirement savings (cars stay in)
SCF = "https://www.federalreserve.gov/econres/files/scfp{year}excel.zip"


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


def row(country, year, tenth, households, mean, share, total_m, basis=""):
    return dict(country=country, year=year, tenth=tenth, households=round(households), mean=round(mean), share_pct=round(share, 2),
                total_m=round(total_m, 1), basis=basis)


def tenths_of(records):
    """Weighted tenths of (value, weight) records, poorest first; a record on a boundary is split between the two tenths."""
    records = sorted(records)
    step = sum(w for _, w in records) / 10
    weight, total, i, room = [0.0] * 10, [0.0] * 10, 0, step
    for value, w in records:
        while w > 0:
            part = w if i == 9 else min(w, room)
            weight[i] += part
            total[i] += part * value
            w -= part
            room -= part
            if room <= 1e-9 and i < 9:
                i, room = i + 1, step
    return weight, total


def united_states(year=2025):
    request = urllib.request.Request(SCF.format(year=year), headers={"User-Agent": "household-wealth-fetch/1.0"})  # the Fed refuses the library default
    with urllib.request.urlopen(request, timeout=120) as r:
        archive = zipfile.ZipFile(io.BytesIO(r.read()))
    name = next(n for n in archive.namelist() if n.lower().endswith(".csv"))
    with archive.open(name) as f:  # five rows per family (the survey's implicates), each carrying a fifth of its weight
        families = [(float(x["NETWORTH"]), float(x["RETQLIQ"]), float(x["WGT"])) for x in csv.DictReader(io.TextIOWrapper(f, "utf-8"))]
    for basis, records in (("", [(net, w) for net, _, w in families]), ("narrow", [(net - retirement, w) for net, retirement, w in families])):
        weight, total = tenths_of(records)
        for i in range(10):
            yield row("united-states", year, i + 1, weight[i], total[i] / weight[i], 100 * total[i] / sum(total), total[i] / 1e6, basis)


def norway():
    """Norway, 2010-2024: tenths of adults, each with an equal share of their household's net wealth, converted by scripts/norway_tenths.py from
    Statistics Norway's household tables (inequality/norway/figures.csv, filled by scripts/dossier_norway.py). The households column holds the
    number of adults."""
    import norway_tenths
    for year, tenths in norway_tenths.results(norway_tenths.read_figures())[2].items():
        for t, (adults, mean, share) in enumerate(tenths, 1):
            yield row("norway", year, t, adults, mean, share, adults * mean / 1e6)


def switzerland():
    """Switzerland, 2003-2023: tenths of adults, married couples split, from the wealth tax statistic's classes by scripts/switzerland_tenths.py
    (inequality/switzerland/figures.csv, filled by scripts/dossier_switzerland.py). Debts beyond assets are zero here, as the statistic enters
    them; the certificates of loss are in adjustments.csv. The households column holds the number of adults."""
    import switzerland_tenths
    for year, tenths in switzerland_tenths.results(switzerland_tenths.read_figures())[2].items():
        for t, (adults, mean, share) in enumerate(tenths, 1):
            yield row("switzerland", year, t, adults, mean, share, adults * mean / 1e6)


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


def canada():
    """Statistics Canada table 11-10-0075 (Survey of Financial Security) through its web data service: net worth by published tenth."""
    url = "https://www150.statcan.gc.ca/t1/wds/rest/getDataFromCubePidCoordAndLatestNPeriods"
    # coordinate: Canada, net worth, tenth (1 is all, 2 to 11 the tenths), statistic (1 total, 3 number, 6 average), estimate
    query = [{"productId": 11100075, "coordinate": f"1.9.{d}.{s}.1.0.0.0.0.0", "latestN": 10} for d in range(1, 12) for s in (1, 3, 6)]
    request = urllib.request.Request(url, json.dumps(query).encode(), {"Content-Type": "application/json", "User-Agent": "household-wealth-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=60) as r:
        answer = json.load(r)
    cells = {}
    for item in answer:
        o = item["object"]
        _, _, tenth, stat = (int(x) for x in o["coordinate"].split(".")[:4])
        for point in o["vectorDataPoint"]:
            if point["value"] is not None:
                cells.setdefault(int(point["refPer"][:4]), {})[(tenth, stat)] = point["value"] * 10 ** point["scalarFactorCode"]
    for year, c in sorted(cells.items()):
        for d in range(2, 12):
            yield row("canada", year, d - 1, c[(d, 3)], c[(d, 6)], 100 * c[(d, 1)] / c[(1, 1)], c[(d, 1)] / 1e6)


def united_kingdom():
    """Great Britain, April 2020 to March 2022, from the figures taken off the ONS tables (inequality/united-kingdom/figures.csv).
    The tenths are ranked by the ONS total, which counts private pensions and household goods; standard_basis.py takes those out."""
    with open(OUT.parent / "united-kingdom" / "figures.csv", encoding="utf-8", newline="") as f:
        table = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "ONS total wealth 2.2"}
    whole = sum(table[(str(t), "total wealth")] for t in range(1, 11))
    for t in map(str, range(1, 11)):
        total, households = table[(t, "total wealth")], table[(t, "households")]
        yield row("united-kingdom", 2021, int(t), households, total * 1e6 / households, 100 * total / whole, total)


def south_korea():
    """Korea's 2026 survey: net worth by tenth, from the figures taken off the statistics portal (inequality/south-korea/figures.csv).
    The number of households is the official projection; the tenths are the survey's own ranking, savings-type insurance and valuables in."""
    with open(OUT.parent / "south-korea" / "figures.csv", encoding="utf-8", newline="") as f:
        table = {(r["table"], r["group"], r["item"], r["measure"]): float(r["value"]) for r in csv.DictReader(f)}
    households = table[("Households", "all", "projected households", "households")] / (
        1 + table[("Households", "all", "growth from 2026", "percent")] / 100)
    means = [table[("KOSIS-tenths", str(t), "net worth", "mean per household, 10,000 won")] * 1e4 for t in range(1, 11)]
    for t, mean in enumerate(means, 1):
        yield row("south-korea", 2026, t, households / 10, mean, 100 * mean / sum(means), mean * households / 10 / 1e6)


def japan():
    """Japan's 2024 survey: net worth by tenth of households, from the figures taken off e-Stat table 4-21-2 (inequality/japan/figures.csv).
    Cars are not in the survey's net worth and insurance savings are; standard_basis.py and adjustments.csv deal with both."""
    with open(OUT.parent / "japan" / "figures.csv", encoding="utf-8", newline="") as f:
        table = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "ESTAT-4-21-2"}
    whole = sum(table[(str(t), "net worth")] for t in range(1, 11))
    for t in map(str, range(1, 11)):
        mean, households = table[(t, "net worth")] * 1000, table[(t, "households")]
        yield row("japan", 2024, int(t), households, mean, 100 * table[(t, "net worth")] / whole, mean * households / 1e6)


def south_africa():
    """South Africa's 2017 household panel: tenths of net worth as the survey counts it and to our standard, each ranked from the household
    records by scripts/nids_tenths.py (inequality/south-africa/figures.csv). The records themselves are not in the repository."""
    with open(OUT.parent / "south-africa" / "figures.csv", encoding="utf-8", newline="") as f:
        value = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "NIDS-W5"}
    for basis, label in (("", "survey"), ("narrow", "standard")):
        totals = [value[(f"{label} {t}", "net worth, all households of the tenth")] for t in range(1, 11)]
        for t in range(1, 11):
            group = f"{label} {t}"
            yield row("south-africa", 2017, t, value[(group, "households")], value[(group, "net worth")], 100 * totals[t - 1] / sum(totals),
                      totals[t - 1], basis)


def chile():
    """Chile's 2024 household finance survey: tenths of net worth, ranked from the household records by scripts/efh_tenths.py
    (inequality/chile/figures.csv). The records themselves are not in the repository."""
    with open(OUT.parent / "chile" / "figures.csv", encoding="utf-8", newline="") as f:
        value = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "EFH-2024"}
    totals = [value[(f"tenth {t}", "net worth, all households of the tenth")] for t in range(1, 11)]
    for t in range(1, 11):
        yield row("chile", 2024, t, value[(f"tenth {t}", "households")], value[(f"tenth {t}", "net worth")], 100 * totals[t - 1] / sum(totals),
                  totals[t - 1])


def russia():
    """Russia's household finance survey, waves 2022 and 2024: tenths of net worth, ranked from the Bank of Russia's published answers by
    scripts/rosfin_tenths.py (inequality/russia/figures.csv). The answers themselves are not in the repository."""
    with open(OUT.parent / "russia" / "figures.csv", encoding="utf-8", newline="") as f:
        value = {(int(r["year"]), r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"].startswith("CBR-")}
    for year in (2022, 2024):
        totals = [value[(year, f"tenth {t}", "net worth, all households of the tenth")] for t in range(1, 11)]
        for t in range(1, 11):
            yield row("russia", year, t, round(value[(year, f"tenth {t}", "households")]), value[(year, f"tenth {t}", "net worth")],
                      100 * totals[t - 1] / sum(totals), totals[t - 1])


def mexico():
    """Mexico's household finance survey (ENFIH), 2019 and 2023: tenths of net worth on our standard, ranked from INEGI's public records by
    scripts/enfih_tenths.py (inequality/mexico/figures.csv). The records themselves are not in the repository."""
    with open(OUT.parent / "mexico" / "figures.csv", encoding="utf-8", newline="") as f:
        value = {(int(r["year"]), r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"].startswith("ENFIH-")}
    for year in (2019, 2023):
        totals = [value[(year, f"tenth {t}", "net worth, all households of the tenth")] for t in range(1, 11)]
        for t in range(1, 11):
            yield row("mexico", year, t, round(value[(year, f"tenth {t}", "households")]), value[(year, f"tenth {t}", "net worth")],
                      100 * totals[t - 1] / sum(totals), totals[t - 1])


def brazil():
    """Brazil has no survey of household wealth: tenths of net worth that scripts/pof_tenths.py models from IBGE's household budget survey
    (POF 2024-2025) and the central bank's loan tables (inequality/brazil/figures.csv). The records themselves are not in the repository."""
    with open(OUT.parent / "brazil" / "figures.csv", encoding="utf-8", newline="") as f:
        value = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "POF-2025"}
    totals = [value[(f"tenth {t}", "net worth, all households of the tenth")] for t in range(1, 11)]
    for t in range(1, 11):
        yield row("brazil", 2025, t, round(value[(f"tenth {t}", "households")]), value[(f"tenth {t}", "net worth")],
                  100 * totals[t - 1] / sum(totals), totals[t - 1])


def argentina():
    """Argentina has no survey of household wealth: tenths of net worth that scripts/argentina_tenths.py models from INDEC's household surveys
    and the central bank's debt figures (inequality/argentina/figures.csv). The records themselves are not in the repository."""
    with open(OUT.parent / "argentina" / "figures.csv", encoding="utf-8", newline="") as f:
        value = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "EPH-2026T2"}
    totals = [value[(f"tenth {t}", "net worth, all households of the tenth")] for t in range(1, 11)]
    for t in range(1, 11):
        yield row("argentina", 2026, t, round(value[(f"tenth {t}", "households")]), value[(f"tenth {t}", "net worth")],
                  100 * totals[t - 1] / sum(totals), totals[t - 1])


def colombia():
    """Colombia has no survey of household wealth: tenths of net worth that scripts/colombia_tenths.py models from DANE's quality-of-life survey
    (ECV 2025) and national totals for debt and deposits (inequality/colombia/figures.csv). The records themselves are not in the repository."""
    with open(OUT.parent / "colombia" / "figures.csv", encoding="utf-8", newline="") as f:
        value = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "ECV-2025"}
    totals = [value[(f"tenth {t}", "net worth, all households of the tenth")] for t in range(1, 11)]
    for t in range(1, 11):
        yield row("colombia", 2025, t, round(value[(f"tenth {t}", "households")]), value[(f"tenth {t}", "net worth")],
                  100 * totals[t - 1] / sum(totals), totals[t - 1])


def peru():
    """Peru has no survey of household wealth: tenths of net worth that scripts/peru_tenths.py models from INEI's household survey (ENAHO 2025)
    and the banking supervisor's and central bank's totals (inequality/peru/figures.csv). The records themselves are not in the repository."""
    with open(OUT.parent / "peru" / "figures.csv", encoding="utf-8", newline="") as f:
        value = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "ENAHO-2025"}
    totals = [value[(f"tenth {t}", "net worth, all households of the tenth")] for t in range(1, 11)]
    for t in range(1, 11):
        yield row("peru", 2025, t, round(value[(f"tenth {t}", "households")]), value[(f"tenth {t}", "net worth")],
                  100 * totals[t - 1] / sum(totals), totals[t - 1])


def ecuador():
    """Ecuador has no survey of household wealth: tenths of net worth that scripts/ecuador_tenths.py models from INEC's household income and
    expenditure survey (ENIGHUR 2024-2025) and national banking totals (inequality/ecuador/figures.csv). The records are not in the repository."""
    with open(OUT.parent / "ecuador" / "figures.csv", encoding="utf-8", newline="") as f:
        value = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "ENIGHUR-2025"}
    totals = [value[(f"tenth {t}", "net worth, all households of the tenth")] for t in range(1, 11)]
    for t in range(1, 11):
        yield row("ecuador", 2025, t, round(value[(f"tenth {t}", "households")]), value[(f"tenth {t}", "net worth")],
                  100 * totals[t - 1] / sum(totals), totals[t - 1])


def thailand():
    """Thailand's survey records wealth but its records are closed: tenths of net worth that scripts/thailand_tenths.py models from published
    results of the Socio-Economic Survey and lenders' totals (inequality/thailand/figures.csv)."""
    with open(OUT.parent / "thailand" / "figures.csv", encoding="utf-8", newline="") as f:
        value = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "SES-model"}
    totals = [value[(f"tenth {t}", "net worth, all households of the tenth")] for t in range(1, 11)]
    for t in range(1, 11):
        yield row("thailand", 2025, t, round(value[(f"tenth {t}", "households")]), value[(f"tenth {t}", "net worth")],
                  100 * totals[t - 1] / sum(totals), totals[t - 1])


def indonesia():
    """Indonesia's survey records need a registration: tenths of net worth that scripts/indonesia_tenths.py models from published results of
    the Indonesian Family Life Survey and lenders' totals (inequality/indonesia/figures.csv)."""
    with open(OUT.parent / "indonesia" / "figures.csv", encoding="utf-8", newline="") as f:
        value = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "IFLS-model"}
    totals = [value[(f"tenth {t}", "net worth, all households of the tenth")] for t in range(1, 11)]
    for t in range(1, 11):
        yield row("indonesia", 2014, t, round(value[(f"tenth {t}", "households")]), value[(f"tenth {t}", "net worth")],
                  100 * totals[t - 1] / sum(totals), totals[t - 1])


def philippines():
    """The Philippines' survey releases no records: tenths that scripts/philippines_tenths.py models from the central bank's report
    (inequality/philippines/figures.csv). The rows here are the published definition; adjustments.csv brings them to ours."""
    with open(OUT.parent / "philippines" / "figures.csv", encoding="utf-8", newline="") as f:
        value = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "CFS-model"}
    totals = [value[(f"tenth {t}", "net worth, as published")] * value[(f"tenth {t}", "households")] / 1e6 for t in range(1, 11)]
    for t in range(1, 11):
        yield row("philippines", 2022, t, round(value[(f"tenth {t}", "households")]), value[(f"tenth {t}", "net worth, as published")],
                  100 * totals[t - 1] / sum(totals), totals[t - 1])


def pakistan():
    """Pakistan's household economic survey, 2018-19 and 2024-25: tenths of adults, each with an equal share of their household's net worth,
    from the statistics bureau's public records by scripts/pakistan_tenths.py (inequality/pakistan/figures.csv). The households column holds
    the number of adults. The records themselves are not in the repository."""
    with open(OUT.parent / "pakistan" / "figures.csv", encoding="utf-8", newline="") as f:
        value = {(int(r["year"]), r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"].endswith("-adults")}
    for year in (2019, 2025):
        totals = [value[(year, f"tenth {t}", "net worth, all adults of the group")] for t in range(1, 11)]
        for t in range(1, 11):
            yield row("pakistan", year, t, round(value[(year, f"tenth {t}", "adults")]), value[(year, f"tenth {t}", "net worth")],
                      100 * totals[t - 1] / sum(totals), totals[t - 1])


def main():
    sources = (norway, netherlands, iceland, finland, united_states, canada, united_kingdom, south_korea, japan, south_africa, chile, russia, mexico, brazil, argentina, colombia, peru, ecuador, thailand, indonesia, philippines, pakistan, switzerland)
    rows = [r for source in sources for r in source()]
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT}")


if __name__ == "__main__":
    main()
