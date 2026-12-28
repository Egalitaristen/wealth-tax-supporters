"""Germany's household wealth breakdowns into inequality/germany/figures.csv, and our estimate for the two poorest fifths and tenths into
estimate.csv. Run scripts/arrears_step.py and scripts/sole_trader_step.py after it: they add their steps.

Two files are read: the table annex to the Bundesbank's report on its 2023 household survey (PHF, Excel, needs openpyxl) and the ECB's
distributional wealth accounts for Germany, 2023 (CSV). With a folder as argument, `annex.xlsx` and `dwa_de_2023.csv` are read from it
instead of being fetched. The DIW figures are typed in from the paper's tables 5 and 6, and from DIW Weekly Report 40/2019.
"""
import csv
import io
import sys
import urllib.request
from pathlib import Path

import openpyxl

import tenth_step

OUT = Path(__file__).resolve().parent.parent / "inequality" / "germany"
ANNEX = "https://publikationen.bundesbank.de/caas/v1/media/955436/data/dbdce1fbc3b7f0ac7fc8b3727c17112a"
DWA = "https://data-api.ecb.europa.eu/service/data/DWA/Q.DE........?startPeriod=2023-Q1&endPeriod=2023-Q4&format=csvdata"
FIELDS = ["table", "year", "group", "item", "measure", "value"]
FIFTHS = ["0-20%", "20-40%", "40-60%", "60-80%", "80-90%", "90-100%"]
# annex sheet: the items its columns describe, in order, and the measures repeated for each item
SHEETS = {
    "Tabelle 2": (["Gross wealth", "Net wealth", "Debt"], None),
    "Tabelle 3": (["Real assets", "Financial assets"], ["share holding", "mean among holders", "median among holders"]),
    "Tabelle 4": (["Main residence", "Other property"], None),
    "Tabelle 5": (["Business assets", "Vehicles and valuables"], None),
    "Tabelle 6": (["Current accounts", "Savings accounts", "of which building society savings"], None),
    "Tabelle 7": (["Fund units", "Shares", "Bonds"], None),
    "Tabelle 8": (["Other financial assets", "Money owed to the household"], None),
    "Tabelle 9": (["Private pensions and life insurance", "of which Riester and Ruerup"], None),
    "Tabelle 10": (["Mortgage on main residence", "Mortgage on other property", "Unsecured debt"], None),
}
USUAL = ["share holding", "mean among holders", "median among holders"]
# DIW SOEPpaper 1114: individual adults, 2017, vehicles and student debt left out; SOEP with the top-shareholder sample added
# Jewellery and other valuables are inside "vehicles and valuables". The ECB's tables (HFCS 2023: A2 mean total assets, D1 real assets' share, D2
# valuables' share of real assets) give the national mean; each fifth's multiple of it is the Spanish survey's for the matching quarter
VALUABLES = 356800 * 0.755 * 0.009
VALUABLES_PATTERN = {"0-20%": 0.118, "20-40%": 0.294}
DIW = {"Net wealth share, top 10%": (58.9, 64.1), "Net wealth share, top 5%": (43.9, 50.6), "Net wealth share, top 1%": (21.6, 29.0),
       "Net wealth share, top 0.1%": (7.3, 12.8), "Net wealth, 1st percentile (euro)": (-22260, -22260), "Net wealth, 5th percentile (euro)": (-3000, -3000)}
# DIW Weekly Report 40/2019 (household panel 2017, adults): each tenth's share, and the consumer loans of the two poorest
DIW_SHARES = (-1.2, 0.0, 0.2, 0.7, 1.7, 3.8, 7.2, 12.0, 19.5, 56.1)


def diw_2019():
    row = lambda group, item, measure, value: dict(table="DIW-2019", year=2017, group=group, item=item, measure=measure, value=value)
    for i, v in enumerate(DIW_SHARES, 1):
        yield row(f"tenth {i}", "share of net wealth, without vehicles and student loans", "percent", v)
    yield row("tenth 1", "consumer loans per adult", "euro", 13000)
    yield row("tenth 2", "consumer loans per adult, at most", "euro", 1400)
    yield row("all", "net wealth without vehicles and student loans, mean per adult", "euro", 103000)
    yield row("all", "adults below zero", "percent", 6.4)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "household-wealth-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=180) as r:
        return r.read()


def annex(data):
    book = openpyxl.load_workbook(io.BytesIO(data), data_only=True)
    cells = lambda sheet: [[c for c in r if c not in (None, "")] for r in book[sheet].iter_rows(values_only=True)]
    for r in cells("Tabelle 1"):
        label = str(r[0]).strip() if r else ""
        if "Perzentil" in label.title() or label.startswith("Mittelwert"):
            group = "mean" if label.startswith("Mittelwert") else "p" + label.split(".")[0]
            for item, v in zip(["Gross wealth", "Net wealth", "Debt", "Real assets", "Financial assets", "Gross income", "Net income"], r[1:]):
                yield dict(table="PHF annex 1", year=2023, group=group, item=item, measure="euro", value=round(v))
    for sheet, (items, _) in SHEETS.items():
        rows = cells(sheet)
        start = next(i for i, r in enumerate(rows) if r and str(r[0]).startswith("Nettovermögen (Quantile)"))
        wanted = [next(r for r in rows if r and str(r[0]).strip() == "Alle Haushalte")] + rows[start + 1:start + 7]
        assert [str(r[0]) for r in wanted[1:]] == FIFTHS, (sheet, wanted)
        for r in wanted:
            group = "all" if r[0] == "Alle Haushalte" else r[0]
            values = r[1:]
            if sheet == "Tabelle 2":
                columns = [("Gross wealth", "mean"), ("Gross wealth", "median"), ("Net wealth", "mean"), ("Net wealth", "median"),
                           ("Debt", "share holding"), ("Debt", "mean among holders"), ("Debt", "median among holders")]
            else:
                columns = [(item, m) for item in items for m in USUAL]
            assert len(values) == len(columns), (sheet, group, values)
            for (item, measure), v in zip(columns, values):
                if isinstance(v, (int, float)):
                    share = measure == "share holding"
                    yield dict(table=sheet.replace("Tabelle", "PHF annex"), year=2023, group=group, item=item,
                               measure="percent" if share else f"euro, {measure}", value=round(100 * v, 1) if share else round(v))


def accounts(data):
    for r in csv.DictReader(io.StringIO(data.decode("utf-8"))):
        if r["OBS_VALUE"] and r["UNIT_MEASURE"] in ("EUR", "EUR_R_NH", "PT", "EUR_T"):
            unit = {"EUR": "million euro", "EUR_R_NH": "thousand euro per household", "PT": "percent", "EUR_T": "thousand euro, threshold"}[r["UNIT_MEASURE"]]
            yield dict(table="ECB DWA", year=r["TIME_PERIOD"], group=r["DWA_GRP"], item=f'{r["INSTR_ASSET"]} {r["ACCOUNT_ENTRY"]}', measure=unit,
                       value=round(float(r["OBS_VALUE"]), 2))


def estimate(figures):
    f = {(r["table"], r["year"], r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
    phf = lambda table, group, item, measure: f.get((f"PHF annex {table}", 2023, group, item, measure), 0)
    owed = {g: phf(10, g, "Unsecured debt", "percent") / 100 * phf(10, g, "Unsecured debt", "euro, mean among holders") for g in FIFTHS[:3]}
    quarters = ["2023-Q2", "2023-Q3", "2023-Q4"]
    mean = lambda item, unit: sum(f[("ECB DWA", q, "B50", item, unit)] for q in quarters) / 3
    households = -mean("F4X L", "million euro") * 1e6 / (-mean("F4X L", "thousand euro per household") * 1e3)  # in the bottom half
    survey_half = (owed["0-20%"] * 0.2 + owed["20-40%"] * 0.2 + owed["40-60%"] * 0.1) / 0.5
    gap = -mean("F4X L", "thousand euro per household") * 1e3 - survey_half  # per bottom-half household
    poorest = {}
    for group in ("0-20%", "20-40%"):
        as_survey = gap * owed[group] / survey_half  # the half's gap split as the survey splits this debt
        low, high = sorted([gap, as_survey])
        published = phf(2, group, "Net wealth", "euro, mean")
        pensions = phf(9, group, "Private pensions and life insurance", "percent") / 100 * phf(9, group, "Private pensions and life insurance", "euro, mean among holders")
        steps = [("Published by the survey", published, published, published), ("Private pensions and life insurance removed", -pensions, -pensions, -pensions),
                 ("Debt the survey misses", -high, -(low + high) / 2, -low)]
        steps.insert(2, ("Jewellery and other valuables removed", *(-VALUABLES * VALUABLES_PATTERN[group],) * 3))
        for item, deep, central, shallow in steps + [("Our estimate", *[sum(s[i] for s in steps) for i in (1, 2, 3)])]:
            row = dict(year=2023, group=group, step=item, deepest=round(deep, -2), central=round(central, -2), shallowest=round(shallow, -2))
            if group == "0-20%":
                poorest[item] = (row["deepest"], row["central"], row["shallowest"])
                cases = (tenth_step.hundred(gap), tenth_step.hundred(as_survey))
            yield row
    # the panel finds at most a tenth as much consumer debt in the second tenth: all of the fifth's share in proportion goes on the poorest
    yield from tenth_step.rows("DE", 2023, poorest, tenth_step.by_case(poorest, *cases, 1.0))
    print(f"bottom half: {households / 1e6:.1f} million households, survey debt {survey_half:.0f}, accounts gap {gap:.0f} per household")


def write(name, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT / name}")


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    read = lambda name, url: (folder / name).read_bytes() if folder else fetch(url)
    figures = list(annex(read("annex.xlsx", ANNEX))) + list(accounts(read("dwa_de_2023.csv", DWA)))
    figures += [dict(table="DIW SP1114", year=2017, group=who, item=item, measure="percent" if "share" in item else "euro", value=v)
                for item, pair in DIW.items() for who, v in zip(("survey", "survey with top sample"), pair)]
    figures += list(diw_2019())
    OUT.mkdir(parents=True, exist_ok=True)
    write("figures.csv", [{k: r[k] for k in FIELDS} for r in figures])
    write("estimate.csv", list(estimate(figures)))


if __name__ == "__main__":
    main()
