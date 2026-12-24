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
WID_DEBT = 31532  # WID, average household debt per adult, 2023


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


def estimate(figures):
    loans = [r for r in figures if r["table"] == "ECB DWA" and r["item"] == "F4X L" and r["measure"] == "EUR_R_NH"]
    everyone, half = (next(-r["value"] * 1000 for r in loans if r["group"] == g) for g in ("_Z", "B50"))
    mean = lambda item: HOLD[item][0] / 100 * HOLD[item][1]
    survey = mean("unsecured debt")
    deep, shallow = everyone - survey, max(half - survey, 0)
    net = {r["group"]: r["value"] for r in figures if r["table"] == "OeNB HFCS 2023" and r["item"] == "net wealth"}
    pensions = mean("voluntary pension plans") + mean("life insurance")
    for tenth, ((less, more), goods) in PATTERN.items():
        goods *= mean("other valuables")
        steps = [("Published by the survey", (net[tenth],) * 3),
                 ("Voluntary pensions and life insurance removed", (-pensions * more, -pensions * (less + more) / 2, -pensions * less)),
                 ("Jewellery and other valuables removed", (-goods,) * 3),
                 ("Debt the survey misses", (-deep, -(deep + shallow) / 2, -shallow))]
        steps.append(("Our estimate", tuple(sum(v[i] for _, v in steps) for i in range(3))))
        for step, (d, c, s) in steps:
            yield dict(year=2023, tenth=tenth, step=step, deepest=round(d, -2) or 0, central=round(c, -2) or 0, shallowest=round(s, -2) or 0)
    print(f"accounts: all {everyone:.0f}, poorest half {half:.0f}; survey {survey:.0f} per household")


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
    figures += [row("OeNB HFCS 2023", 2023, g, i, m, v) for g, i, m, v in TEXT23]
    for item, (share, value) in HOLD.items():
        figures += [row("OeNB HFCS 2023", 2023, "all", item, "percent holding", share), row("OeNB HFCS 2023", 2023, "all", item, "euro, mean among holders", value)]
    figures += [row("Kennickell et al 2021", 2017, g, i, "percent", v) for g, i, v in MOP]
    figures += [row("asb report", 2025, "over-indebted", i, m, v) for i, m, v in ASB]
    for year, values in WID.items():
        for (group, _), value in zip(WID_GROUPS + (("p0p100", 1),), values):
            figures.append(row("wid-data", year, group, "average net wealth per adult", "euro", value))
    figures.append(row("wid-data", 2023, "p0p100", "average household debt per adult", "euro", WID_DEBT))
    OUT.mkdir(parents=True, exist_ok=True)
    write("figures.csv", [{k: r[k] for k in FIELDS} for r in figures])
    write("estimate.csv", list(estimate(figures)))
    write("wid.csv", [dict(group=g, year=y, share_pct=round(v[i] * size / v[4] * 100, 2), wid_quality=0)
                      for i, (g, size) in enumerate(WID_GROUPS) for y, v in WID.items()])


if __name__ == "__main__":
    main()
