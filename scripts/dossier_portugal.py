"""Portugal's household wealth figures into inequality/portugal/figures.csv, our estimate into estimate.csv, and wid.csv.

Run: python scripts/dossier_portugal.py FOLDER. The folder holds Statistics Portugal's tables of the 2024 survey (as corrected on
5 August 2026) as `isff2024.xlsx`, its 2017 tables as `isff2017.xlsx`, and the ECB's distributional wealth accounts for Portugal as
`dwa_pt.csv` (fetched if missing). Needs openpyxl. Figures from the reports' text, the ECB survey tables and WID's data page are typed
in below with their source.

The survey publishes Portugal by fifths only. The two poorest tenths are MODELLED: the poorest is put midway between the limits that
the published percentiles and the fifth's average allow (../tenth_limits.csv). split_check() tests that rule where tenths are known.
Run scripts/arrears_step.py, scripts/tenth_debt_step.py and scripts/sole_trader_step.py after it: they add or change their steps.
"""
import csv
import io
import sys
import urllib.request
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent / "inequality"
OUT = ROOT / "portugal"
DWA = "https://data-api.ecb.europa.eu/service/data/DWA/Q.PT........?startPeriod=2023-Q4&format=csvdata"
QUARTER = "2024-Q2"  # the survey was in the field from March to June 2024
FIELDS = ["table", "year", "group", "item", "measure", "value"]
GROUPS = {"Total": "all", "≤ 20": "0-20%", "20 to 40": "20-40%", "20 a 40": "20-40%", "40 to 60": "40-60%", "40 a 60": "40-60%",
          "60 to 80": "60-80%", "60 a 80": "60-80%", "80 to 90": "80-90%", "80 a 90": "80-90%", "90 to 100": "90-100%", "90 a 100": "90-100%"}
REAL = ["main residence", "other property", "business", "vehicles", "valuables"]
FINANCIAL = ["sight accounts", "saving accounts", "tradable assets", "voluntary pensions", "other financial assets"]
DEBTS = ["home mortgage", "other mortgage", "non-mortgage loans", "cards and overdrafts"]
# table number -> (columns in order, what the numbers are). The 2024 and 2017 files share the layout.
LAYOUT = {1: (["households", "net wealth, median", "net wealth, mean"], ["percent", "thousand euro", "thousand euro"]),
          2: (["real assets", "financial assets", "all assets"], "share of assets, percent"),
          3: (REAL + ["all real assets", "real assets in all assets"], "share of real assets, percent"),
          4: (REAL + ["any real asset"], "percent holding"),
          5: (REAL + ["all real assets"], "thousand euro, median among holders"),
          6: (FINANCIAL + ["all financial assets"], "share of financial assets, percent"),
          7: (FINANCIAL + ["any financial asset"], "percent holding"),
          8: (FINANCIAL + ["all financial assets"], "thousand euro, median among holders"),
          9: (DEBTS + ["all debt"], "share of debt, percent"),
          10: (DEBTS + ["any debt"], "percent holding"),
          11: (DEBTS + ["all debt"], "thousand euro, median among holders"),
          12: (["debt service to income", "debt to income", "debt to assets"], "percent, median among the indebted")}
# ECB survey statistical tables, wave 2023 (Portugal: the 2024 survey), tables A2 and F1-F2
ECB = [("all", "mean total assets", "thousand euro", 303.0), ("indebted", "mean debt", "thousand euro", 59.2), ("all", "households with debt", "percent", 41.7),
       ("all", "median loan-to-value, home", "percent", 30.3), ("all", "90th percentile loan-to-value, home", "percent", 64.4)]
# ECB survey statistical tables, wave 2017 (tables A2, B1, B2, C1, C2, D1, D2, E1, E2, E3, F1, F2, F3): what the 2017 simulation is built from
_P, _M, _S, _E = "percent holding", "thousand euro, median among holders", "percent", "thousand euro"
ECB17 = [(g, i, m, v) for i, g, m, v in [
    ("mean total assets", "all", _E, 186.4), ("mean debt", "indebted", _E, 52.8), ("households with debt", "all", _S, 45.7),
    ("mean net wealth", "all", _E, 162.3), ("real assets in all assets", "all", _S, 87.7), ("financial assets in all assets", "all", _S, 12.3),
    ("main residence in real assets", "all", _S, 54.3), ("other property in real assets", "all", _S, 21.7),
    ("vehicles in real assets", "all", _S, 4.4), ("business in real assets", "all", _S, 19.0),
    ("main residence", "all", _P, 74.5), ("other property", "all", _P, 29.2), ("vehicles", "all", _P, 74.6),
    ("business", "all", _P, 14.1), ("financial assets", "all", _P, 96.6), ("home mortgage", "all", _P, 31.8),
    ("non-mortgage debt", "all", _P, 22.6), ("main residence", "all", _M, 99.7), ("other property", "all", _M, 50.0),
    ("vehicles", "all", _M, 5.0), ("business", "all", _M, 23.7), ("financial assets", "all", _M, 4.6),
    ("home mortgage", "all", _M, 50.3), ("non-mortgage debt", "all", _M, 3.1), ("home mortgage in all debt", "all", _S, 81.6),
    ("non-mortgage debt in all debt", "all", _S, 6.4), ("median loan-to-value, home", "all", _S, 46.8),
    ("90th percentile loan-to-value, home", "all", _S, 91.2), ("households below zero", "all", _S, 3.1),
    ("net wealth, P10", "all", _E, 0.9), ("net wealth, P20", "all", _E, 11.1),
    ("net wealth, mean", "0-20%", _E, 0.8), ("net wealth, mean", "20-40%", _E, 33.0)]]
# Statistics Portugal, 2017 report, text: what the poorest fifth held of all households' totals
TEXT17 = [("0-20%", "share of all real assets", "percent", 1.4), ("0-20%", "share of all financial assets", "percent", 1.2), ("0-20%", "share of all debt", "percent", 10)]
# WID data page, net personal wealth, euros per adult (equal split): poorest tenth, second, bottom half, top tenth, all; then debt and financial assets
WID = {2010: (-27025, 1541, 13975, 902851, 153799, 28818, 61487), 2011: (-35307, 608, 10237, 904243, 152652, 29156, 62121),
       2012: (-35261, -11, 7983, 859768, 144826, 28775, 61989), 2013: (-35123, -450, 6241, 831631, 139551, 26970, 60539),
       2014: (-31610, 93, 8557, 875294, 147534, 25896, 61594), 2015: (-29717, 400, 10161, 914773, 153975, 24878, 62514),
       2016: (-27881, 594, 11063, 925750, 155193, 23929, 62769), 2017: (-28382, 665, 11187, 971001, 159539, 23353, 63684),
       2018: (-29985, 705, 11852, 1014016, 167549, 22962, 64564), 2019: (-31191, 738, 12387, 1051220, 174265, 23090, 65421),
       2020: (-31811, 760, 12724, 1065485, 177649, 23371, 66170), 2021: (-32683, 780, 13064, 1098954, 182882, 23585, 67778),
       2022: (-32984, 787, 13180, 1105910, 184223, 23115, 67014), 2023: (-32813, 786, 13147, 1097939, 183283, 21784, 64613),
       2024: (-33048, 792, 13240, 1106714, 184683, 21314, 65574)}
WID_ITEMS = (("p0p10", 0.1, "average net wealth per adult"), ("p10p20", 0.1, "average net wealth per adult"),
             ("p0p50", 0.5, "average net wealth per adult"), ("p90p100", 0.1, "average net wealth per adult"),
             ("p0p100", 1, "average net wealth per adult"), ("p0p100", None, "average household debt per adult"),
             ("p0p100", None, "average financial assets per adult"))


# WID data page: household sector totals (euros) and the poorest tenth percentile by percentile (euros per adult), 2017
WID_TOTALS = [("household dwellings", 338_768_199_680), ("household net wealth", 1_330_132_287_488),
              ("household financial assets", 530_952_060_928), ("household debt", 194_701_131_776)]
WID_PERCENTILES = (-107240, -54872, -39560, -27688, -20294, -14017, -9409, -5647, -3448, -1640)


def row(table, year, group, item, measure, value):
    return dict(table=table, year=year, group=group, item=item, measure=measure, value=value)


def spreadsheet(path, table, year):
    """The all-households row and the net wealth groups of each table. A cell printed as "x" is left out."""
    book = openpyxl.load_workbook(path, data_only=True)
    sheets = [s for s in book.worksheets if s.title.startswith(("Table A", "Anexo "))]
    assert len(sheets) == 12, "expected twelve tables"
    for number, sheet in enumerate(sheets, 1):
        columns, measures = LAYOUT[number]
        seen = set()
        for cells in sheet.iter_rows(values_only=True):
            group = GROUPS.get(str(cells[0]).strip())
            if not group or group in seen:  # the groups come a second time for income; the first block is net wealth
                continue
            seen.add(group)
            for i, item in enumerate(columns):
                value = cells[i + 1]
                if isinstance(value, (int, float)):
                    yield row(table, year, group, item, measures[i] if isinstance(measures, list) else measures, round(value, 1))
        assert len(seen) == 7, (sheet.title, seen)


def accounts(text):
    for r in csv.DictReader(io.StringIO(text)):
        if r["OBS_VALUE"] and r["TIME_PERIOD"] == QUARTER and r["UNIT_MEASURE"] in ("EUR", "EUR_R_NH", "PT"):
            yield row("ECB DWA", r["TIME_PERIOD"], r["DWA_GRP"], f'{r["INSTR_ASSET"]} {r["ACCOUNT_ENTRY"]}', r["UNIT_MEASURE"],
                      round(float(r["OBS_VALUE"]), 2))


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8", newline="")))


def limits(code):
    return next({k: float(v) for k, v in r.items() if k != "country"} for r in read(ROOT / "tenth_limits.csv") if r["country"] == code)


def split_check():
    """The midway rule against the poorest tenth where another file has it."""
    pick = lambda folder, **want: float(next(r["value"] for r in read(ROOT / folder / "figures.csv") if all(r[k] == v for k, v in want.items())))
    spain = lambda measure: pick("spain", table="EFF", year="2022", group="TODOS LOS HOGARES", item="RIQUEZA NETA", measure=measure)
    known = [("AT", "same survey, read from its chart", pick("austria", group="0-10%", item="net wealth", measure="euro, mean, read from chart")),
             ("FI", "national statistics, not the same survey", pick("finland", table="152a", year="2023", labels="Net wealth | I (least wealthy) | Mean, in nominal euros")),
             ("ES", "national survey's published share, cars left out", spain("INDICE DE CONCENTRACION DEL BOTTOM 10% (Indice de concentracion)") / 100 * spain("MEDIA (Miles de Euros)") * 10_000),
             ("IT", "national survey records", pick("italy", group="tenth 1", item="net wealth (survey)", measure="euro, mean"))]
    for code, basis, value in known:
        lim = limits(code)
        middle = (lim["lowest"] + lim["highest"]) / 2
        yield dict(country=code, basis=basis, lowest=round(lim["lowest"]), highest=round(lim["highest"]), midway=round(middle, -1),
                   known=round(value, -1), miss=round(middle - value, -1))


def estimate(figures):
    fig = lambda group, item, measure, table="ISFF 2024": next(r["value"] for r in figures if r["table"] == table and r["group"] == group
                                                              and r["item"] == item and r["measure"] == measure)
    accounts_half = -fig("B50", "F4X L", "EUR_R_NH", "ECB DWA") * 1000  # non-mortgage loans per household of the poorest half
    non_mortgage = fig("all", "non-mortgage loans", "share of debt, percent") + fig("all", "cards and overdrafts", "share of debt, percent")
    survey = fig("indebted", "mean debt", "thousand euro", "ECB tables") * 1000 * fig("all", "households with debt", "percent", "ECB tables") / 100 * non_mortgage / 100
    gap = accounts_half - survey
    # pensions and valuables in the poorest fifth: share holding times median held; twice that in the deep case, as the mean exceeds the median
    goods = sum(fig("0-20%", item, "percent holding") / 100 * fig("0-20%", item, "thousand euro, median among holders") * 1000
                for item in ("voluntary pensions", "valuables"))
    lim = limits("PT")
    fifth = fig("0-20%", "net wealth, mean", "thousand euro") * 1000
    middle = (lim["lowest"] + lim["highest"]) / 2
    second = lambda first: min(max(2 * fifth - first, lim["p10"]), lim["p20"])  # the two tenths average the fifth
    start = {"0-20%": ("Published by the survey", (fifth,) * 3),
             "0-10%": ("Modelled from the survey's limits", (lim["lowest"], middle, lim["highest"])),
             "10-20%": ("Modelled from the survey's limits", (second(lim["highest"]), second(middle), second(lim["lowest"])))}
    for group, (label, values) in start.items():
        steps = [(label, values),
                 ("Voluntary pensions, life insurance and valuables removed", (-2 * goods, -1.5 * goods, -goods)),
                 ("Debt the survey misses", (-2.5 * gap, -1.75 * gap, -gap))]
        steps.append(("Our estimate", tuple(sum(v[i] for _, v in steps) for i in range(3))))
        for step, (d, c, s) in steps:
            yield dict(year=2024, group=group, step=step, deepest=round(d, -2) or 0, central=round(c, -2) or 0, shallowest=round(s, -2) or 0)
    print(f"non-mortgage debt per household: accounts, poorest half {accounts_half:.0f}; survey, all {survey:.0f}; gap {gap:.0f}")


def write(name, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT / name}")


def main():
    folder = Path(sys.argv[1])
    if (folder / "dwa_pt.csv").exists():
        text = (folder / "dwa_pt.csv").read_text(encoding="utf-8")
    else:
        with urllib.request.urlopen(urllib.request.Request(DWA, headers={"User-Agent": "household-wealth-fetch/1.0"}), timeout=180) as r:
            text = r.read().decode("utf-8")
    figures = list(spreadsheet(folder / "isff2024.xlsx", "ISFF 2024", 2024)) + list(spreadsheet(folder / "isff2017.xlsx", "ISFF 2017", 2017))
    figures += list(accounts(text))
    figures += [row("ECB tables", 2024, g, i, m, v) for g, i, m, v in ECB]
    figures += [row("ISFF 2017", 2017, g, i, m, v) for g, i, m, v in TEXT17]
    figures += [row("ECB tables 2017", 2017, g, i, m, v) for g, i, m, v in ECB17]
    figures += [row("wid-data", 2017, "all", item, "euro, total", value) for item, value in WID_TOTALS]
    figures += [row("wid-data", 2017, f"p{i}p{i + 1}", "average net wealth per adult", "euro", v) for i, v in enumerate(WID_PERCENTILES)]
    for year, values in WID.items():
        figures += [row("wid-data", year, group, item, "euro", value) for (group, _, item), value in zip(WID_ITEMS, values)]
    OUT.mkdir(parents=True, exist_ok=True)
    write("figures.csv", [{k: r[k] for k in FIELDS} for r in figures])
    write("split_check.csv", list(split_check()))
    write("estimate.csv", list(estimate(figures)))
    write("wid.csv", [dict(group=group, year=year, share_pct=round(v[i] * size / v[4] * 100, 2), wid_quality=0)
                      for i, (group, size, _) in enumerate(WID_ITEMS[:4]) for year, v in WID.items()])


if __name__ == "__main__":
    main()
