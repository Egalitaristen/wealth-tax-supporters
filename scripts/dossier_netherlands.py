"""The Netherlands' source figures, from Statistics Netherlands' open data, into inequality/netherlands/figures.csv.

Run: python scripts/dossier_netherlands.py     (reads opendata.cbs.nl; every figure is a published one, nothing is calculated here except that
persons by household position are summed from age 20)

Tables: 83835NED (households, wealth by household type, money class and tenth), 71488ned (persons by age and household position, 1 January),
84476NED (the richest 10%, 1% and 0.1%), 83934NED (the limits between tenths), 83834NED (assets and debts by tenth) and 85889NED (wealth by
tenth on the national accounts, pension rights included).
"""
import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "netherlands" / "figures.csv"
API = "https://opendata.cbs.nl/ODataApi/odata/"
FIELDS = ["table", "year", "breakdown", "group", "item", "measure", "value"]
TYPES = {"Particuliere huishoudens": "all households", "Type: Eenpersoonshuishouden": "single", "Type: Paar, zonder kind": "couple without children",
         "Type: Paar, met kind(eren)": "couple with children", "Type: Eenoudergezin": "single parent",
         "Type: Meerpersoonshuishouden, overig": "other"}
CLASSES = {"Vermogen: tot -5 000 euro": "class under -5000", "Vermogen: -5 000 tot 0 euro": "class -5000 to 0",
           "Vermogen: 0 tot 1 000 euro": "class 0 to 1000", "Vermogen 1 000 tot 5 000 euro": "class 1000 to 5000",
           "Vermogen: 5 000 tot 10 000 euro": "class 5000 to 10000", "Vermogen: 10 000 tot 20 000 euro": "class 10000 to 20000",
           "Vermogen: 20 000 tot 50 000 euro": "class 20000 to 50000", "Vermogen: 50 000 tot 100 000 euro": "class 50000 to 100000",
           "Vermogen: 100 000 tot 200 000 euro": "class 100000 to 200000", "Vermogen: 200 000 tot 500 000 euro": "class 200000 to 500000",
           "Vermogen: 500 000 tot 1 miljoen euro": "class 500000 to 1000000", "Vermogen: 1 miljoen euro of meer": "class 1000000 and over",
           "Totaal": "total", **{f"Vermogen: {n}e 10%-groep": f"tenth {n}" for n in range(1, 11)}}
ITEMS = {"ParticuliereHuishoudens_1": ("households", "x 1 000"), "TotaalVermogen_2": ("total wealth", "billion euro"),
         "GemiddeldVermogen_3": ("mean wealth", "1 000 euro"), "MediaanVermogen_4": ("median wealth", "1 000 euro")}
POSITIONS = {"Alleenstaand_4": "living alone", "PartnerInNietGehuwdPaarZonderKi_6": "partner, unmarried, no children",
             "PartnerInGehuwdPaarZonderKinderen_7": "partner, married, no children",
             "PartnerInNietGehuwdPaarMetKinderen_8": "partner, unmarried, with children",
             "PartnerInGehuwdPaarMetKinderen_9": "partner, married, with children", "OuderInEenouderhuishouden_10": "single parent",
             "OverigLidHuishouden_11": "other member", "ThuiswonendKind_3": "child living at home",
             "TotaalInParticuliereHuishoudens_2": "all in private households"}
YOUNG = ("0 tot 5 jaar", "5 tot 10 jaar", "10 tot 15 jaar", "15 tot 20 jaar")
TYPED = [  # read by hand from the sources named in sources.csv
    ("ESB", 2026, "ratio", "all", "rich-list wealth over register wealth at the same rank", "ratio", 1.5),
    ("Quote-500", 2025, "list", "all", "net worth of the 500", "billion euro", 273),
    ("Quote-500", 2026, "list", "all", "net worth of the 500", "billion euro", 300),
    ("Quote-500", 2026, "list", "all", "least wealth on the list", "million euro", 140),
]


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "household-wealth-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=120) as r:
        out = json.load(r)["value"]
    time.sleep(0.5)
    return out


def table(name, keep):
    """Rows of a table, its dimension keys turned into titles, filtered to the titles `keep` accepts by dimension; and its measures' titles."""
    base = f"{API}{name}/"
    properties = get(base + "DataProperties")
    dims = [p["Key"] for p in properties if p["Type"] in ("Dimension", "TimeDimension", "GeoDimension")]
    titles = {d: {x["Key"]: x["Title"].strip() for x in get(base + d)} for d in dims}
    wanted = ["(" + " or ".join(f"{d} eq '{k}'" for k, t in titles[d].items() if test(t)) + ")" for d, test in keep.items()]
    url = base + "TypedDataSet" + ("?$filter=" + urllib.parse.quote(" and ".join(wanted)) if wanted else "")
    topics = {p["Key"]: p["Title"].strip() + (f' ({p["Unit"]})' if p.get("Unit") else "") for p in properties if p["Type"] == "Topic"}
    return [{**r, **{d: titles[d][r[d]] for d in dims}} for r in get(url)], topics


def wealth_by_type():
    rows, _ = table("83835NED", {"KenmerkenVanHuishoudens": lambda t: t in TYPES})
    for r in rows:
        for key, (item, measure) in ITEMS.items():
            if r.get(key) is not None and r["Vermogensklassen"] in CLASSES:
                yield "83835NED", int(r["Perioden"][:4]), TYPES[r["KenmerkenVanHuishoudens"]], CLASSES[r["Vermogensklassen"]], item, measure, r[key]


def adults():
    rows, _ = table("71488ned", {"Geslacht": lambda t: t == "Mannen en vrouwen", "RegioS": lambda t: t == "Nederland"})
    for year in sorted({int(r["Perioden"][:4]) for r in rows}):
        mine = [r for r in rows if int(r["Perioden"][:4]) == year]
        total = next(r for r in mine if r["Leeftijd"] == "Totaal")
        for key, position in POSITIONS.items():
            if total.get(key) is not None:
                older = total[key] - sum(r.get(key) or 0 for r in mine if r["Leeftijd"] in YOUNG)
                yield "71488ned", year, "persons 20 and over", position, "persons", "number", int(older)


def top_groups():
    rows, _ = table("84476NED", {"KenmerkenVanHuishoudens": lambda t: t == "Particuliere huishoudens",
                                 "InkomensEnVermogensbegrippen": lambda t: t == "Vermogen"})
    for r in rows:
        year = int(r["Perioden"][:4])
        for key, group in (("TotaalBedrag_11", "all"), ("TotaalBedragTop10_12", "top 10%"), ("TotaalBedragTop1_13", "top 1%"),
                           ("TotaalBedragTop01_14", "top 0.1%")):
            if r.get(key) is not None:
                yield "84476NED", year, "top", group, "total wealth", "billion euro", r[key]


def limits():
    rows, _ = table("83934NED", {})
    for r in rows:
        if r.get("PercentielVermogen_5") is not None:
            population = "without students" if "excl" in r["Populatie"] else "with students"
            yield ("83934NED", int(r["Perioden"][:4]), population, r["Percentielen"].split("e")[0], "wealth limit", "1 000 euro",
                   r["PercentielVermogen_5"])


def components():
    wanted = {"Particuliere huishoudens": "all", **{f"Vermogen: {n}e 10%-groep": f"tenth {n}" for n in range(1, 11)}}
    rows, topics = table("83834NED", {"KenmerkenVanHuishoudens": lambda t: t in wanted})
    extra = [d for d in rows[0] if d not in ("ID", "KenmerkenVanHuishoudens", "Perioden") and d not in topics]
    for r in rows:
        item = " / ".join(r[d] for d in extra)
        for key, measure in topics.items():
            if r.get(key) is not None:
                yield "83834NED", int(r["Perioden"][:4]), "components", wanted[r["KenmerkenVanHuishoudens"]], item, measure, r[key]


def national_accounts():
    wanted = {"Totaal": "all", **{f"Vermogenssaldo {n}e 10%-groep": f"tenth {n}" for n in range(1, 11)}}
    rows, _ = table("85889NED", {"Huishoudenskenmerken": lambda t: t in wanted})
    for r in rows:
        for key, item in (("Vermogenssaldo_1", "net wealth"), ("VerzekeringsPensioenregelingen_7", "insurance and pension rights")):
            yield "85889NED", int(r["Perioden"][:4]), "national accounts", wanted[r["Huishoudenskenmerken"]], item, "million euro", r[key]


def wid_recipe(rows):
    """WID's own recipe for the Netherlands, as far as published tables can follow it: the registers by household (the note by WID's authors,
    technical note 2023/13, sets its wealth shares against the number of households, not adults), then pension rights added. The office's
    national-accounts table does that for 2021 to 2023; WID's authors spread pensions by pension payments instead, which cannot be repeated."""
    v = {(r[0], r[1], r[2], r[3], r[4]): float(r[6]) for r in rows if r[0] in ("83835NED", "84476NED", "85889NED")}
    groups = (("poorest tenth", (1,)), ("bottom half", (1, 2, 3, 4, 5)), ("top 10%", (10,)))
    for year in sorted({k[1] for k in v if k[0] == "85889NED"}):
        registers = [v["83835NED", year, "all households", f"tenth {t}", "total wealth"] for t in range(1, 11)]
        accounts = [v["85889NED", year, "national accounts", f"tenth {t}", "net wealth"] for t in range(1, 11)]
        whole = v["85889NED", year, "national accounts", "all", "net wealth"]
        for name, values, total in (("the registers per household, as published", registers, sum(registers)),
                                    ("pension rights added, on the national accounts", accounts, whole)):
            for group, tenths in groups:
                yield "WID-recipe", year, name, group, "share of all net wealth", "per cent", round(100 * sum(values[t - 1] for t in tenths) / total, 2)
        yield ("WID-recipe", year, "the registers per household, as published", "top 1%", "share of all net wealth", "per cent",
               round(100 * v["84476NED", year, "top", "top 1%", "total wealth"] / v["84476NED", year, "top", "all", "total wealth"], 2))
        yield ("WID-recipe", year, "pension rights", "all", "share of net wealth on the national accounts", "per cent",
               round(100 * v["85889NED", year, "national accounts", "all", "insurance and pension rights"] / whole, 1))


def main():
    rows = [r for source in (wealth_by_type, adults, top_groups, limits, components, national_accounts) for r in source()] + TYPED
    rows += list(wid_recipe(rows))
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT}")


if __name__ == "__main__":
    main()
