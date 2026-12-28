"""Belgium's household wealth figures into inequality/belgium/figures.csv, and our estimate for the two poorest fifths and tenths into
estimate.csv. Run scripts/sole_trader_step.py after it: it adds its step.

Read: the ECB's distributional wealth accounts for Belgium, 2023 (CSV; fetched unless a folder holding `dwa_be.csv` is given), and
../fifths.csv (the ECB household survey, 2023). Figures from the survey's statistical tables, the National Bank's credit register,
WID's data page and Kuypers and Marx's report on the 2010-2017 surveys are typed in below with their source.
"""
import csv
import io
import sys
import urllib.request
from pathlib import Path

import tenth_step

ROOT = Path(__file__).resolve().parent.parent / "inequality"
OUT = ROOT / "belgium"
DWA = "https://data-api.ecb.europa.eu/service/data/DWA/Q.BE........?startPeriod=2023-Q1&endPeriod=2023-Q4&format=csvdata"
FIELDS = ["table", "year", "group", "item", "measure", "value"]
# HFCS statistical tables, wave 2023, Belgium, all households: debt participation, mean debt among the indebted (table A2), debt types (E3)
HAS_DEBT, MEAN_DEBT, NON_MORTGAGE = 48.8, 107800, 5.9
# The same tables: mean total assets (A2); shares of real and financial assets (D1); valuables in real assets (D2); voluntary pensions and
# whole life insurance in financial assets (D3)
TOTAL_ASSETS, REAL, FINANCIAL, VALUABLES, PENSIONS = 464200, 75.2, 24.8, 0.8, 11.4
# No Belgian split by wealth group is published. Each group's mean as a multiple of the all-household mean, from the German survey's fifths
# (table annex 9) and the Spanish survey's quarters: pensions and life insurance (lower, higher), valuables (Spain only)
PATTERN = {"0-20%": ((0.037, 0.053), 0.118), "20-40%": ((0.157, 0.231), 0.294)}
# National Bank of Belgium, Central Credit Register for individuals, situation in February 2023
CCP = [("borrowers with a credit", "count", 6146895), ("borrowers in default", "count", 273068), ("amount in arrears", "million euro", 2130.33),
       ("collective debt settlements running", "count", 58715)]
# average net wealth per adult in the poorest tenth and the second, WID data page, euros
WID_MEAN = {"p0p10": 0, "p10p20": 0, "p20p30": 14}
# Kuypers and Marx (2020), CSB report 2020/02, survey waves 2010, 2014 and 2017: the poorest tenth of households by net wealth
KUYPERS = [("share of net wealth", "percent", "poorest tenth", (-0.1, -0.2, -0.1)),
           ("net wealth, mean", "euro", "all", (338600, 330300, 366200)),
           ("share of non-mortgage debt", "percent", "poorest half", (62.8, 47.3, 61.8))]
KUYPERS_2017 = [("net wealth below which the group falls", "euro", "poorest tenth", 2000),
                ("households with net wealth below zero", "percent", "all", 3.5)]


def studies():
    for item, measure, group, values in KUYPERS:
        for year, value in zip((2010, 2014, 2017), values):
            yield dict(table="CSB 2020/02", year=year, group=group, item=item, measure=measure, value=value)
    for item, measure, group, value in KUYPERS_2017:
        yield dict(table="CSB 2020/02", year=2017, group=group, item=item, measure=measure, value=value)


def french_share():
    """No Belgian source splits debt by tenth. The poorest tenth's part of the two poorest tenths' consumer debt, as in France (2015)."""
    with open(ROOT / "france" / "figures.csv", encoding="utf-8", newline="") as f:
        fr = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "RPM2018 overview"}
    owed = [fr[g, "Debt"] * sum(fr[g, f"Debt: {p}"] for p in ("vehicle", "refinancing", "other personal or consumer")) / 100
            for g in ("net tenth 1", "net tenth 2")]
    return owed[0] / sum(owed)


def accounts(text):
    for r in csv.DictReader(io.StringIO(text)):
        if r["OBS_VALUE"] and r["UNIT_MEASURE"] in ("EUR", "EUR_R_NH", "PT", "EUR_T"):
            yield dict(table="ECB DWA", year=r["TIME_PERIOD"], group=r["DWA_GRP"], item=f'{r["INSTR_ASSET"]} {r["ACCOUNT_ENTRY"]}',
                       measure=r["UNIT_MEASURE"], value=round(float(r["OBS_VALUE"]), 2))


def estimate(figures):
    loans = {(r["group"], r["year"]): -r["value"] * 1000 for r in figures
             if r["table"] == "ECB DWA" and r["item"] == "F4X L" and r["measure"] == "EUR_R_NH"}
    quarters = ["2023-Q1", "2023-Q2", "2023-Q3", "2023-Q4"]
    everyone = sum(loans[("_Z", q)] for q in quarters) / 4
    half = sum(loans[("B50", q)] for q in quarters) / 4
    survey = MEAN_DEBT * HAS_DEBT / 100 * NON_MORTGAGE / 100  # non-mortgage debt per household, all households
    deep, shallow = everyone - survey, max(half - survey, 0)
    published = {r["group"]: float(r["mean"]) for r in csv.DictReader(open(ROOT / "fifths.csv", encoding="utf-8")) if r["country"] == "BE"}
    poorest = {}
    for fifth, label in (("0-20%", "Bottom 20%"), ("20-40%", "20-40%")):
        (less, more), valuables = PATTERN[fifth]
        pensions, goods = TOTAL_ASSETS * FINANCIAL / 100 * PENSIONS / 100, TOTAL_ASSETS * REAL / 100 * VALUABLES / 100 * valuables
        steps = [("Published by the survey", (published[label],) * 3),
                 ("Voluntary pensions and life insurance removed", (-pensions * more, -pensions * (less + more) / 2, -pensions * less)),
                 ("Jewellery and other valuables removed", (-goods,) * 3),
                 ("Debt the survey misses", (-deep, -(deep + shallow) / 2, -shallow))]
        steps.append(("Our estimate", tuple(sum(v[i] for _, v in steps) for i in range(3))))
        for step, (d, c, s) in steps:
            row = dict(year=2023, group=fifth, step=step, deepest=round(d, -2) or 0, central=round(c, -2) or 0, shallowest=round(s, -2) or 0)
            if fifth == "0-20%":
                poorest[step] = (row["deepest"], row["central"], row["shallowest"])
            yield row
    yield from tenth_step.rows("BE", 2023, poorest, tenth_step.by_size(poorest, french_share()))
    print(f"accounts: all {everyone:.0f}, poorest half {half:.0f}; survey {survey:.0f} per household")


def write(name, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT / name}")


def main():
    if len(sys.argv) > 1:
        text = (Path(sys.argv[1]) / "dwa_be.csv").read_text(encoding="utf-8")
    else:
        with urllib.request.urlopen(urllib.request.Request(DWA, headers={"User-Agent": "household-wealth-fetch/1.0"}), timeout=180) as r:
            text = r.read().decode("utf-8")
    figures = list(accounts(text))
    add = lambda table, year, group, item, measure, value: figures.append(dict(table=table, year=year, group=group, item=item, measure=measure, value=value))
    for item, measure, value in (("households with debt", "percent", HAS_DEBT), ("debt among the indebted", "euro, mean", MEAN_DEBT),
                                 ("non-mortgage share of all debt", "percent", NON_MORTGAGE)):
        add("HFCS tables", 2023, "all", item, measure, value)
    for item, value in (("mean total assets", TOTAL_ASSETS), ("real assets, share of total", REAL), ("financial assets, share of total", FINANCIAL),
                        ("valuables, share of real assets", VALUABLES), ("voluntary pensions and whole life, share of financial assets", PENSIONS)):
        add("HFCS tables", 2023, "all", item, "euro" if value > 1000 else "percent", value)
    for item, measure, value in CCP:
        add("BNB credit register", 2023, "all", item, measure, value)
    for group, value in WID_MEAN.items():
        add("wid-data", 2017, group, "average net wealth per adult", "euro", value)
    figures += list(studies())
    OUT.mkdir(parents=True, exist_ok=True)
    write("figures.csv", [{k: r[k] for k in FIELDS} for r in figures])
    write("estimate.csv", list(estimate(figures)))


if __name__ == "__main__":
    main()
