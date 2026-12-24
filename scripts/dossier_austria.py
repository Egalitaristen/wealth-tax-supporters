"""Austria's household wealth figures into inequality/austria/figures.csv, and our estimate for the two poorest tenths into estimate.csv.

Run: python scripts/dossier_austria.py FOLDER. The folder holds the Austrian National Bank's two survey reports as `hfcs2023.pdf` and
`hfcs2021.pdf`, and the ECB's distributional wealth accounts for Austria as `dwa_at.csv` (fetched if missing). Needs pymupdf.
The 2021 tenths are a printed table. The 2023 tenths are not printed: they are measured off the drawn bars of chart 6 in the 2023 report.
Figures from the text of the reports and from WID's data page are typed in below with their source.
"""
import csv
import io
import sys
import urllib.request
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent / "inequality"
OUT = ROOT / "austria"
DWA = "https://data-api.ecb.europa.eu/service/data/DWA/Q.AT........?startPeriod=2023-Q4&endPeriod=2023-Q4&format=csvdata"
FIELDS = ["table", "year", "group", "item", "measure", "value"]
# chart 6 of the 2023 report: fill colour of each series
BARS = {(0.0, 0.29, 0.57): "main residence", (0.93, 0.88, 0.73): "business", (0.27, 0.68, 0.69): "other real assets",
        (0.55, 0.68, 0.52): "risky financial assets", (0.71, 0.49, 0.23): "other financial assets",
        (0.41, 0.37, 0.54): "secured debt", (0.82, 0.43, 0.39): "unsecured debt"}
# 2023 report, table 1: share of households holding the item (percent) and mean among holders (euros)
HOLD = {"vehicles": (80.5, 17600), "other valuables": (18.0, 10100), "voluntary pension plans": (6.1, 24800),
        "life insurance": (30.4, 18400), "secured debt": (15.1, 104300), "unsecured debt": (18.0, 10000)}
# Each tenth's mean as a multiple of the all-household mean. Not published for Austria: pensions and life insurance (lower, higher) from
# the German survey's fifths, valuables from the Spanish survey's quarters, as in the Belgian file
PATTERN = {"0-10%": ((0.037, 0.053), 0.118), "10-20%": ((0.157, 0.231), 0.294)}
LOWER_HALF = ("0-10%", "10-20%", "20-30%", "30-40%", "40-50%")
# 2023 report: text and tables
TEXT23 = [("all", "mean net wealth", "euro", 336000), ("all", "median net wealth", "euro", 125000), ("all", "households with debt", "percent", 30),
          ("unsecured debt only", "households below zero", "percent", 25.1), ("secured debt", "households below zero", "percent", 0.7),
          ("bottom 50%", "share of net wealth", "percent", 3.8), ("top 10%", "share of net wealth", "percent", 51.4),
          ("top 1%", "share of net wealth", "percent", 16.8)]
# Kennickell, Lindner and Schuerz (2021), table 2: 2017 survey, rich households added and totals scaled to national accounts, 12 variants
MOP = [("bottom 50%", "share, survey as published", 2.48), ("bottom 50%", "share, lowest variant", -2.4), ("bottom 50%", "share, highest variant", 1.0),
       ("top 1%", "share, survey as published", 23.67), ("top 1%", "share, lowest variant", 30.6), ("top 1%", "share, highest variant", 50.7)]
# asb, Schuldenreport 2026 (the year 2025)
ASB = [("first consultations", "count", 21599), ("people supported", "count", 61221), ("private bankruptcies opened", "count", 8768),
       ("debt of first-time clients", "euro, mean", 56432)]
# WID data page, net personal wealth, average per adult (equal split), euros: poorest tenth, second, bottom half, top tenth, all adults
WID = {2010: (-87608, 1872, 5490, 1481106, 241750), 2011: (-80952, 2059, 7125, 1468620, 241323), 2012: (-71917, 2233, 8842, 1451157, 238941),
       2013: (-61720, 2501, 11072, 1442161, 238287), 2014: (-57248, 2779, 12696, 1454827, 241642), 2015: (-56255, 3099, 12987, 1469060, 242247),
       2016: (-55708, 3692, 14370, 1518845, 250511), 2017: (-49196, 4411, 16057, 1553219, 254003), 2018: (-49926, 4478, 16312, 1592756, 259545),
       2019: (-50771, 4556, 16605, 1619537, 264035), 2020: (-52421, 4707, 17161, 1660684, 271590), 2021: (-55157, 4952, 18052, 1772455, 288238),
       2022: (-54254, 4871, 17763, 1738932, 283121), 2023: (-51766, 4648, 16948, 1671442, 271359), 2024: (-50503, 4535, 16535, 1637418, 265416)}
WID_GROUPS = (("p0p10", 0.1), ("p10p20", 0.1), ("p0p50", 0.5), ("p90p100", 0.1))
WID_DEBT, WID_FINANCIAL = 31532, 122047  # WID, average household debt and financial assets per adult, 2023
# 2021 report, table A6b: mortgages on the main home against its value
LTV = [("median loan-to-value", "percent", 19.2), ("loan-to-value 90 percent or more", "percent of holders", 3.6)]


# ECB survey statistical tables, wave 2017 (tables A2, B1, B2, C1, C2, D1, D2, E1, E2, E3, F1, F2, F3): what the 2017 simulation is built from
_P, _M, _S, _E = "percent holding", "thousand euro, median among holders", "percent", "thousand euro"
ECB17 = [(g, i, m, v) for i, g, m, v in [
    ("mean total assets", "all", _E, 269.0), ("mean debt", "indebted", _E, 57.3), ("households with debt", "all", _S, 32.7),
    ("mean net wealth", "all", _E, 250.3), ("real assets in all assets", "all", _S, 85.6), ("financial assets in all assets", "all", _S, 14.4),
    ("main residence in real assets", "all", _S, 57.7), ("other property in real assets", "all", _S, 16.8),
    ("vehicles in real assets", "all", _S, 4.5), ("business in real assets", "all", _S, 20.0),
    ("main residence", "all", _P, 45.9), ("other property", "all", _P, 13.0), ("vehicles", "all", _P, 78.7),
    ("business", "all", _P, 7.0), ("financial assets", "all", _P, 99.7), ("home mortgage", "all", _P, 15.6),
    ("non-mortgage debt", "all", _P, 20.3), ("main residence", "all", _M, 250.0), ("other property", "all", _M, 123.7),
    ("vehicles", "all", _M, 8.0), ("business", "all", _M, 108.1), ("financial assets", "all", _M, 15.5),
    ("home mortgage", "all", _M, 64.8), ("non-mortgage debt", "all", _M, 2.3), ("home mortgage in all debt", "all", _S, 81.9),
    ("non-mortgage debt in all debt", "all", _S, 11.9), ("median loan-to-value, home", "all", _S, 24.0),
    ("90th percentile loan-to-value, home", "all", _S, 67.9), ("households below zero", "all", _S, 3.9),
    ("net wealth, P10", "all", _E, 2.0), ("net wealth, P20", "all", _E, 8.4),
    ("net wealth, mean", "0-20%", _E, -2.9), ("net wealth, mean", "20-40%", _E, 19.4)]]


# WID data page 2017: the poorest tenth percentile by percentile, euros per adult
WID_PERCENTILES = (-327930, -80851, -38790, -22499, -13276, -6279, -2347, -420, 23, 404)


def row(table, year, group, item, measure, value):
    return dict(table=table, year=year, group=group, item=item, measure=measure, value=value)


def chart(folder):
    page = pymupdf.open(folder / "hfcs2023.pdf")[10]
    ticks = {w[4]: (w[1] + w[3]) / 2 for w in page.get_text("words") if w[4] in ("0", "1,800") and w[0] < 110}
    per_point = 1_800_000 / (ticks["0"] - ticks["1,800"])
    found = {}
    for drawing in page.get_drawings():
        name = BARS.get(tuple(round(c, 2) for c in drawing["fill"])) if drawing.get("fill") else None
        rects = [i[1] for i in drawing["items"] if i[0] == "re"]
        if name and len(rects) > 1:  # a single rectangle is the legend key
            found[name] = rects
    columns = sorted({round(r.x0) for r in found["main residence"]})
    assert len(columns) == 10 and len(found) == len(BARS), "chart 6 not as expected"
    for tenth, x in enumerate(columns):
        parts = {n: sum(r.height for r in rects if round(r.x0) == x) * per_point for n, rects in found.items()}
        net = sum(-v if n.endswith("debt") else v for n, v in parts.items())
        for name, value in list(parts.items()) + [("net wealth", net)]:
            yield row("OeNB HFCS 2023", 2023, f"{tenth * 10}-{tenth * 10 + 10}%", name, "euro, mean, read from chart", round(value, -2))


def table2021(folder):
    lines = [l.strip() for p in pymupdf.open(folder / "hfcs2021.pdf") for l in p.get_text().splitlines() if l.strip()]
    text = "\n".join(lines)
    table = text[:text.index("In the first net wealth decile")].splitlines()
    starts = [i for i, l in enumerate(table) if l.endswith("net wealth decile") or l == "decile"]
    cells = [table[i + 1:i + 5] for i in starts[-10:]]
    assert all(c[0] == "10" for c in cells), "table A1d not as expected"
    for tenth, (_, share, mean, median) in enumerate(cells):
        for item, measure, value in (("share of net wealth", "percent", float(share)), ("net wealth", "euro, mean", round(float(mean) * 1000)),
                                     ("net wealth", "euro, median", round(float(median) * 1000))):
            yield row("OeNB HFCS 2021", 2021, f"{tenth * 10}-{tenth * 10 + 10}%", item, measure, value)


def accounts(text):
    for r in csv.DictReader(io.StringIO(text)):
        if r["OBS_VALUE"] and r["TIME_PERIOD"] == "2023-Q4" and r["UNIT_MEASURE"] in ("EUR", "EUR_R_NH", "PT"):
            yield row("ECB DWA", r["TIME_PERIOD"], r["DWA_GRP"], f'{r["INSTR_ASSET"]} {r["ACCOUNT_ENTRY"]}', r["UNIT_MEASURE"],
                      round(float(r["OBS_VALUE"]), 2))


def half_of_households(figures):
    """Non-mortgage debt per household in the poorest half: the accounts' figure, and the survey's from the five lower tenths."""
    accounts_half = next(-r["value"] * 1000 for r in figures if r["table"] == "ECB DWA" and r["group"] == "B50"
                         and r["item"] == "F4X L" and r["measure"] == "EUR_R_NH")
    survey_half = sum(r["value"] for r in figures if r["item"] == "unsecured debt" and r["measure"] == "euro, mean, read from chart"
                      and r["group"] in LOWER_HALF) / 5
    return accounts_half, survey_half


def reconstruction(figures):
    """The accounts' own poorest tenth. They publish only its debt as a share of its assets; assets are split with the survey's help."""
    value = lambda group, item, measure: next(r["value"] for r in figures if r["table"] == "ECB DWA" and r["group"] == group
                                              and r["item"] == item and r["measure"] == measure and r["year"] == "2023-Q4")
    ratio = {f"D{i}": value(f"D{i}", "ADA _Z", "PT") / 100 for i in range(1, 6)}
    assets, debts = value("B50", "F_NNA A", "EUR") * 1e6, -value("B50", "F_NNA L", "EUR") * 1e6
    households = -value("B50", "F4X L", "EUR") / -value("B50", "F4X L", "EUR_R_NH") * 1000  # in the poorest half
    gross = [sum(r["value"] * (1 if r["item"] in ("net wealth", "secured debt", "unsecured debt") else 0) for r in figures
                 if r["measure"] == "euro, mean, read from chart" and r["group"] == g) for g in LOWER_HALF]
    shape = [g / sum(gross) for g in gross]
    # way 1: all five tenths split as in the survey. Way 2: tenths two to five split as in the survey, the first solved from the debt total
    first = shape[0] * assets
    rest = sum(shape[1:])
    per_unit = sum(ratio[f"D{i + 1}"] * shape[i] for i in range(1, 5)) / rest
    solved = (debts - per_unit * assets) / (ratio["D1"] - per_unit)
    for way, a in (("assets split as in the survey", first), ("assets solved from the debt total", solved)):
        yield row("ECB DWA", "2023-Q4", "D1", f"net wealth, our reconstruction, {way}", "euro per household",
                  round(a * (1 - ratio["D1"]) / (households / 5), -2))


def estimate(figures):
    accounts_half, survey_half = half_of_households(figures)
    gap = accounts_half - survey_half  # non-mortgage debt the survey misses, per household of the poorest half
    mean = lambda item: HOLD[item][0] / 100 * HOLD[item][1]
    # shallow: the gap falls evenly on the poorest half. Deep: all of it on the poorest tenth, or on the poorest fifth for the second
    deepest_share = {"0-10%": 5, "10-20%": 2.5}
    net = {r["group"]: r["value"] for r in figures if r["table"] == "OeNB HFCS 2023" and r["item"] == "net wealth"}
    pensions = mean("voluntary pension plans") + mean("life insurance")
    for tenth, ((less, more), goods) in PATTERN.items():
        goods *= mean("other valuables")
        steps = [("Published by the survey", (net[tenth],) * 3),
                 ("Voluntary pensions and life insurance removed", (-pensions * more, -pensions * (less + more) / 2, -pensions * less)),
                 ("Jewellery and other valuables removed", (-goods,) * 3),
                 ("Debt the survey misses", (-gap * deepest_share[tenth], -gap * (deepest_share[tenth] + 1) / 2, -gap))]
        steps.append(("Our estimate", tuple(sum(v[i] for _, v in steps) for i in range(3))))
        for step, (d, c, s) in steps:
            yield dict(year=2023, tenth=tenth, step=step, deepest=round(d, -2) or 0, central=round(c, -2) or 0, shallowest=round(s, -2) or 0)
    print(f"poorest half, non-mortgage debt per household: accounts {accounts_half:.0f}, survey {survey_half:.0f}")


def write(name, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT / name}")


def main():
    folder = Path(sys.argv[1])
    if (folder / "dwa_at.csv").exists():
        text = (folder / "dwa_at.csv").read_text(encoding="utf-8")
    else:
        with urllib.request.urlopen(urllib.request.Request(DWA, headers={"User-Agent": "household-wealth-fetch/1.0"}), timeout=180) as r:
            text = r.read().decode("utf-8")
    figures = list(chart(folder)) + list(table2021(folder)) + list(accounts(text))
    figures += list(reconstruction(figures))
    figures += [row("OeNB HFCS 2023", 2023, g, i, m, v) for g, i, m, v in TEXT23]
    figures += [row("OeNB HFCS 2021", 2021, "mortgage holders", i, m, v) for i, m, v in LTV]
    for item, (share, value) in HOLD.items():
        figures += [row("OeNB HFCS 2023", 2023, "all", item, "percent holding", share), row("OeNB HFCS 2023", 2023, "all", item, "euro, mean among holders", value)]
    figures += [row("Kennickell et al 2021", 2017, g, i, "percent", v) for g, i, v in MOP]
    figures += [row("ECB tables 2017", 2017, g, i, m, v) for g, i, m, v in ECB17]
    figures += [row("asb report", 2025, "over-indebted", i, m, v) for i, m, v in ASB]
    figures += [row("wid-data", 2017, f"p{i}p{i + 1}", "average net wealth per adult", "euro", v) for i, v in enumerate(WID_PERCENTILES)]
    for year, values in WID.items():
        for (group, _), value in zip(WID_GROUPS + (("p0p100", 1),), values):
            figures.append(row("wid-data", year, group, "average net wealth per adult", "euro", value))
    figures.append(row("wid-data", 2023, "p0p100", "average household debt per adult", "euro", WID_DEBT))
    figures.append(row("wid-data", 2023, "p0p100", "average financial assets per adult", "euro", WID_FINANCIAL))
    OUT.mkdir(parents=True, exist_ok=True)
    write("figures.csv", [{k: r[k] for k in FIELDS} for r in figures])
    write("estimate.csv", list(estimate(figures)))
    write("wid.csv", [dict(group=g, year=y, share_pct=round(v[i] * size / v[4] * 100, 2), wid_quality=0)
                      for i, (g, size) in enumerate(WID_GROUPS) for y, v in WID.items()])


if __name__ == "__main__":
    main()
