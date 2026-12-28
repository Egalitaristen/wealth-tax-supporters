"""France's household wealth breakdowns into inequality/france/figures.csv, and our estimate for the two poorest fifths and tenths into
estimate.csv.

Read: INSEE's Insee Focus 371 workbook and seven tables from its 2023-2024 wealth survey (Excel, needs openpyxl), and the ECB's
distributional wealth accounts for France (CSV). The published fifths come from ../fifths.csv (the same survey, as the ECB tabulates it).
With a folder as argument the files are read from it instead of being fetched. The Banque de France figures are typed in from its
2025 over-indebtedness report, and INSEE's figures by tenth of net wealth from the 2018 edition of Les revenus et le patrimoine des menages
(PDF: overview, household wealth, figure 6 and its text; sheet 2.7).
"""
import csv
import io
import sys
import urllib.request
from pathlib import Path

import openpyxl

import tenth_step

ROOT = Path(__file__).resolve().parent.parent / "inequality"
OUT = ROOT / "france"
FOCUS = "https://www.insee.fr/fr/statistiques/fichier/8672665/IF371.xlsx"
TABLE = "https://www.insee.fr/fr/statistiques/fichier/8736842/{}.xlsx"
TABLES = ["hvp_mtmoymed_patbrut_patnet", "hvp_mtpatbrut_composante", "hvp_mtpatbrut_composante_det", "hvp_distrib_composante",
          "hvp_txdetention", "hvp_mtendett_composante_det", "hvp_partmenage_endett_motif"]
DWA = "https://data-api.ecb.europa.eu/service/data/DWA/Q.FR........?startPeriod=2023-Q2&endPeriod=2024-Q1&format=csvdata"
# Valuables, which the ECB's definition keeps: national mean from its 2023 tables (A2 total assets, D1 real share, D2 valuables share of real
# assets); each fifth's multiple of it is the Spanish survey's for the matching quarter
VALUABLES = 375900 * 0.783 * 0.046
VALUABLES_PATTERN = {"0-20%": 0.118, "20-40%": 0.294}
FIELDS = ["table", "year", "group", "item", "measure", "value"]
TENTHS = ["G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8", "G9", "G10"]  # tenths of GROSS wealth
# Banque de France, over-indebtedness 2025 (households filing for debt relief)
FILINGS = {("filings", "count"): 148013, ("debt excluding property loans, median", "euro"): 17951, ("debt excluding property loans, mean", "euro"): 30746,
           ("total debt", "million euro"): 5000, ("consumer debt, share of total", "percent"): 44}
# INSEE, 2018 edition, survey of 2014-2015: the two poorest tenths of NET wealth. Debt by purpose is measured off the bars of figure 6
NET_TENTHS = {"net tenth 1": (-3200, 12500, 15700, 38), "net tenth 2": (6000, 9300, 3300, 27)}  # net, gross, debt (euro); percent in debt
PURPOSES = {"main home": (22.9, 53.6), "other property or land": (39.0, 9.8), "major works": (2.6, 0.2), "vehicle": (4.0, 19.7),
            "refinancing": (5.5, 6.4), "other personal or consumer": (16.6, 8.6), "business": (9.4, 1.7)}
CONSUMER = ("vehicle", "refinancing", "other personal or consumer")
THRESHOLDS_2015 = {"D1": 3000, "D2": 10100}


def net_tenths():
    for i, (group, values) in enumerate(NET_TENTHS.items()):
        for item, measure, v in zip(("Net wealth", "Gross wealth", "Debt", "Households in debt"),
                                    ("euro, mean", "euro, mean", "euro, mean", "percent"), values):
            yield dict(table="RPM2018 overview", year=2015, group=group, item=item, measure=measure, value=v)
        for purpose, pair in PURPOSES.items():
            yield dict(table="RPM2018 overview", year=2015, group=group, item=f"Debt: {purpose}", measure="percent of the group's debt", value=pair[i])
    yield dict(table="RPM2018 overview", year=2015, group="all", item="Households with negative net wealth", measure="percent", value=2.2)
    for group, v in THRESHOLDS_2015.items():
        yield dict(table="RPM2018 sheet 2.7", year=2015, group=group, item="Net wealth", measure="euro, threshold", value=v)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "household-wealth-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=180) as r:
        return r.read()


def book(data):
    return openpyxl.load_workbook(io.BytesIO(data), data_only=True)


def clean(v):
    return " ".join(str(v).split())


def by_gross_tenth(data, name):
    """The sheet split by tenth of gross wealth: every block of it, one row per group and column."""
    sheet = book(data)[("PATBRUT")]
    header, seen = None, 0
    for r in sheet.iter_rows(values_only=True):
        cells = [c for c in r if c not in (None, "")]
        if len(cells) < 2:
            continue
        if isinstance(cells[0], str) and all(isinstance(c, str) for c in cells):
            header = [clean(c) for c in cells]
            continue
        label, values = clean(cells[0]), cells[1:]
        if header is None or not all(isinstance(v, (int, float)) for v in values):
            continue
        columns = header[-len(values):]
        if label.startswith("Entre le 9") and "95" in label:
            group = "P90-P95"
        elif label.startswith("Entre le 95"):
            group = "P95-P99"
        elif "99" in label:
            group = "top 1%"
        elif label == "Ensemble":
            group = "all"
        else:
            group = TENTHS[seen % 10]
            seen += 1
        for column, v in zip(columns, values):
            yield dict(table=name, year=2024, group=group, item=column, measure="as published", value=round(v, 2))


def thresholds(data):
    for r in book(data)["Figure 1"].iter_rows(values_only=True):
        cells = [c for c in r if c not in (None, "")]
        if len(cells) == 3 and isinstance(cells[1], (int, float)):
            for item, v in zip(("Gross wealth", "Net wealth"), cells[1:]):
                yield dict(table="IF371 fig 1", year=2024, group=clean(cells[0]), item=item, measure="euro, threshold", value=v)


def accounts(data):
    for r in csv.DictReader(io.StringIO(data.decode("utf-8"))):
        if r["OBS_VALUE"] and r["UNIT_MEASURE"] in ("EUR", "EUR_R_NH", "PT", "EUR_T"):
            unit = {"EUR": "million euro", "EUR_R_NH": "thousand euro per household", "PT": "percent", "EUR_T": "thousand euro, threshold"}[r["UNIT_MEASURE"]]
            yield dict(table="ECB DWA", year=r["TIME_PERIOD"], group=r["DWA_GRP"], item=f'{r["INSTR_ASSET"]} {r["ACCOUNT_ENTRY"]}', measure=unit,
                       value=round(float(r["OBS_VALUE"]), 2))


def estimate(figures):
    rows = {(r["table"], r["group"], r["item"]): float(r["value"]) for r in figures if r["table"] != "ECB DWA"}
    find = lambda table, group, *words: next(v for (t, g, i), v in rows.items() if t == table and g == group and all(w in i for w in words))
    det, debt = "hvp_mtpatbrut_composante_det", "hvp_mtendett_composante_det"
    consumer, retirement = {}, {}
    for g in TENTHS[:5]:
        consumer[g] = find(debt, g, "Montant moyen") * find(debt, g, "pour la consommation") / 100
        retirement[g] = find(det, g, "Montant moyen") * (find(det, g, "épargne retraite") + find(det, g, "assurance-vie")) / 100
    survey_half = sum(consumer.values()) / 5
    dwa = {(r["year"], r["item"], r["measure"]): float(r["value"]) for r in figures if r["table"] == "ECB DWA" and r["group"] == "B50"}
    quarters = ["2023-Q2", "2023-Q3", "2023-Q4", "2024-Q1"]
    loans = -sum(dwa[(q, "F4X L", "thousand euro per household")] for q in quarters) / 4 * 1000
    gap = loans - survey_half
    published = {r["group"]: float(r["mean"]) for r in csv.DictReader(open(ROOT / "fifths.csv", encoding="utf-8")) if r["country"] == "FR"}
    poorest = {}
    for fifth, label, tenths in (("0-20%", "Bottom 20%", TENTHS[:2]), ("20-40%", "20-40%", TENTHS[2:4])):
        as_survey = gap * sum(consumer[g] for g in tenths) / 2 / survey_half
        low, high = sorted([gap, as_survey])
        pension = sum(retirement[g] for g in tenths) / 2
        base = published[label]
        steps = [("Published by the survey", base, base, base), ("Retirement savings and life insurance removed", -pension, -pension, -pension),
                 ("Jewellery and other valuables removed", *(-VALUABLES * VALUABLES_PATTERN[fifth],) * 3),
                 ("Debt the survey misses", -high, -(low + high) / 2, -low)]
        for item, deep, central, shallow in steps + [("Our estimate", *[sum(s[i] for s in steps) for i in (1, 2, 3)])]:
            row = dict(year=2024, group=fifth, step=item, deepest=round(deep, -2) or 0, central=round(central, -2) or 0, shallowest=round(shallow, -2) or 0)
            if fifth == "0-20%":
                poorest[item] = (row["deepest"], row["central"], row["shallowest"])
                cases = (tenth_step.hundred(gap), tenth_step.hundred(as_survey))
            yield row
    owed = [rows["RPM2018 overview", g, "Debt"] * sum(rows["RPM2018 overview", g, f"Debt: {p}"] for p in CONSUMER) / 100 for g in NET_TENTHS]
    print(f"poorest fifth's consumer debt in its poorest tenth, 2015: {owed[0] / sum(owed):.0%}")
    yield from tenth_step.rows("FR", 2024, poorest, tenth_step.by_case(poorest, *cases, owed[0] / sum(owed)))
    print(f"bottom half: accounts {loans:.0f}, survey {survey_half:.0f}, gap {gap:.0f} per household")


def write(name, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT / name}")


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    read = lambda name, url: (folder / name).read_bytes() if folder else fetch(url)
    figures = list(thresholds(read("IF371.xlsx", FOCUS)))
    for name in TABLES:
        if name != "hvp_distrib_composante":
            figures += list(by_gross_tenth(read(name + ".xlsx", TABLE.format(name)), name))
    header = None
    for r in book(read("hvp_distrib_composante.xlsx", TABLE.format("hvp_distrib_composante"))).worksheets[0].iter_rows(values_only=True):
        cells = [c for c in r if c not in (None, "")]
        if cells and clean(cells[0]) == "Indicateur":
            header = [clean(c) for c in cells]
        elif header and len(cells) == len(header) and isinstance(cells[1], (int, float)):
            figures += [dict(table="hvp_distrib_composante", year=2024, group=clean(cells[0]), item=c, measure="as published", value=v)
                        for c, v in zip(header[1:], cells[1:])]
    figures += list(accounts(read("dwa_fr.csv", DWA)))
    figures += [dict(table="BdF 2025", year=2025, group="households filing for debt relief", item=item, measure=unit, value=v)
                for (item, unit), v in FILINGS.items()]
    figures += list(net_tenths())
    OUT.mkdir(parents=True, exist_ok=True)
    write("figures.csv", [{k: r[k] for k in FIELDS} for r in figures])
    write("estimate.csv", list(estimate(figures)))


if __name__ == "__main__":
    main()
