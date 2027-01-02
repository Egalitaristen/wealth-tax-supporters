"""Writes inequality/sweden/figures.csv and extracts/swedina-percentiles.csv from the files Sweden's figures come from.

The folder given holds three public files:
- aggregate.xlsx and figures.xlsx: SWEDINA Wealth Database 0.1.0, the aggregate data and the data behind the figures of Hammar, Roth, Stokke and
  Waldenström, "Rising Gaps, Falling Inequality: Wealth in Sweden, 1999-2020" (working paper, December 2026);
- wealth.xlsx: Statistics Sweden's wealth statistics (spreadsheet of 2017-03-08), household tenths 1999-2007 and household types 2007.
The household counts by type (Statistics Sweden's database, table HE0103C) and the Enforcement Authority's total debts by year are typed in below.

Run: python scripts/dossier_sweden.py <folder>
"""
import csv
import site
import sys
from pathlib import Path

sys.path.append(site.getusersitepackages())
import openpyxl  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "sweden"
YEARS = range(1999, 2021)
TENTHS = [f"tenth {t}" for t in range(1, 11)]
UPPER = [f"p{p}p{p + 1}" for p in range(90, 99)]
TOP = [f"p99.{i}p99.{i + 1}".replace("p99.0p", "p99p") for i in range(9)] + ["p99.9p100"]
GROUPS = TENTHS[:9] + UPPER + TOP  # the groups the distribution is rebuilt from
# Enforcement Authority, "statistikrobot", residents' total debts at the turn of each year, SEK
KFM = {2010: 57633311897, 2011: 54922298640, 2012: 59443642025, 2013: 62118113550, 2014: 62501947701, 2015: 63037914698, 2016: 63451144134,
       2017: 67163331253, 2018: 68396861926, 2019: 70009767073, 2020: 74084876360, 2021: 80197210507, 2022: 85842309225, 2023: 101162328725,
       2024: 117546879886, 2025: 130179168162}
# Statistics Sweden, HEK, households in thousands in 2007 by type (table HE0103C); "other households" have at least one more adult of 20 or over
HEK = {"living alone": 1920, "single with children": 235, "couple without children": 1135, "couple with children": 852, "other households": 226,
       "all households": 4367}
# the row of Statistics Sweden's table 18 for each of those types
TYPE_ROWS = {"living alone": ("Ensamstående", "utan barn"), "single with children": ("Ensamstående", "med barn 0-19"),
             "couple without children": ("Sammanboende", "utan barn"), "couple with children": ("Sammanboende", "med barn 0-19"),
             "other households": ("Övriga hushåll", None), "all households": ("Samtliga hushåll", None)}


def sheet(book, name):
    ws = next(w for w in book.worksheets if w.title == name or w.title.startswith(name))
    return [list(r) for r in ws.iter_rows(values_only=True)]


def data(book, name):
    """A figure's rows as dicts by the letters of its columns, from the row under the header."""
    out = []
    for r in sheet(book, name):
        cells = {openpyxl.utils.get_column_letter(i + 1): c for i, c in enumerate(r) if c not in (None, "")}
        if cells:
            out.append(cells)
    return out


def main(folder):
    folder = Path(folder)
    aggregate, figures, wealth = (openpyxl.load_workbook(folder / n, read_only=True, data_only=True)
                                  for n in ("aggregate.xlsx", "figures.xlsx", "wealth.xlsx"))
    rows = []
    add = lambda table, year, group, item, measure, value, breakdown="": rows.append([table, year, breakdown, group, item, measure, value])
    price = "SEK million, 2025 prices"

    # totals by year: current and 2025 prices
    totals = {r["A"]: r for r in data(aggregate, "Macro") if isinstance(r.get("A"), int)}
    for y in YEARS:
        r = totals[y]
        add("SWEDINA-AGG", y, "all", "adults", "number", r["B"])
        for item, column in (("net wealth", "K"), ("gross wealth", "L"), ("pension wealth", "Q"), ("debt", "R")):
            add("SWEDINA-AGG", y, "all", item, price, round(r[column] * 1000, 1))
        add("SWEDINA-AGG", y, "all", "price level", "current kronor for each krona of 2025", round(r["C"] / r["K"], 6))

    # the percentiles, kept whole in extracts and summed into the groups the distribution is rebuilt from
    percentiles = {}
    for r in data(aggregate, "Percentiles"):
        if isinstance(r.get("A"), int):
            low, high = (float(x) for x in r["B"][1:].split("p"))
            percentiles.setdefault(r["A"], []).append((low, high, r["B"], r["C"], r["G"], r.get("H"), r["I"]))
    (OUT / "extracts").mkdir(exist_ok=True)
    with open(OUT / "extracts" / "swedina-percentiles.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["year", "group", "adults", "mean_sek_2025", "begins_at_sek_2025", "total_sek_2025"])
        for y in YEARS:
            for low, high, label, n, mean, start, total in sorted(percentiles[y]):
                w.writerow([y, label, n, round(mean), "" if start is None else round(start), round(total)])
    bounds = {g: (int(g.split()[1]) * 10 - 10, int(g.split()[1]) * 10) for g in TENTHS[:9]}
    bounds.update({g: tuple(float(x) for x in g[1:].split("p")) for g in UPPER + TOP})
    for y in YEARS:
        for group in GROUPS:
            low, high = bounds[group]
            inside = sorted(p for p in percentiles[y] if p[0] >= low - 1e-6 and p[1] <= high + 1e-6)
            add("SWEDINA-AGG", y, group, "adults", "number", sum(p[3] for p in inside))
            add("SWEDINA-AGG", y, group, "net wealth", "total, " + price, round(sum(p[6] for p in inside) / 1e6, 3))
            if low:
                add("SWEDINA-AGG", y, group, "net wealth", "begins at, SEK, 2025 prices", round(inside[0][5]))

    # the top shares the percentiles do not reach
    for r in data(aggregate, "Distribution"):
        if isinstance(r.get("A"), int):
            add("SWEDINA-AGG", r["A"], "top 0.01%", "net wealth", "share, percent", round(100 * r["AO"], 3))
            add("SWEDINA-AGG", r["A"], "top 0.001%", "net wealth", "share, percent", round(100 * r["AP"], 3))
            add("SWEDINA-AGG", r["A"], "top 0.01%", "net wealth", "begins at, SEK, 2025 prices", round(r["X"]))

    # pensions and cars across the distribution
    for r in data(figures, "Fig_C18"):
        if isinstance(r.get("B"), int):
            add("SWEDINA-FIG", r["B"], "p0-25", "pension wealth", "share of all pension wealth, percent", round(r["L"], 3))
            add("SWEDINA-FIG", r["B"], "p25-50", "pension wealth", "share of all pension wealth, percent", round(r["M"], 3))
    for r in data(figures, "Fig_B5"):
        if isinstance(r.get("B"), int):
            add("SWEDINA-FIG", r["B"], "all", "cars", "share of gross assets with cars, percent", round(r["I"], 3))
    for name in ("Fig_C6", "Fig_07"):  # 1999 and 2020, by percentile of gross wealth
        for r in data(figures, name):
            if isinstance(r.get("B"), int):
                low = float(r["C"][1:].split("_")[0])
                if 50 <= low < 99 and r["C"].count("_") == 1 and float(r["C"].split("_p")[1]) - low == 1:
                    add("SWEDINA-FIG", r["B"], f"p{int(low)}", "pension wealth", "share of gross wealth, percent", round(r["H"], 3))
    for r in data(figures, "Fig_C13"):
        if isinstance(r.get("B"), int) and r["C"] in ("p99_p99.9", "p99.9_p99.99"):
            add("SWEDINA-FIG", r["B"], r["C"], "pension wealth", "share of gross wealth, percent", round(r["H"], 3))
    for r in data(figures, "Fig_C14"):
        if r.get("B") == 2020:
            add("SWEDINA-FIG", 2020, "all", "people with SEK 1bn or more (2025 prices)", "number", r["C"])

    # Statistics Sweden's household figures
    deciles = [r for r in sheet(wealth, "20.") if isinstance(r[0], (int, float)) and 1 <= r[0] <= 10]
    for r in deciles:
        values = [c for c in r[1:] if c not in (None, "")]
        for y, value in zip(range(1999, 2008), values):
            add("SCB-WEALTH", y, f"tenth {int(r[0])}", "net wealth", "mean per household, 1,000 SEK, 2007 prices", round(value, 3),
                "households")
    text = [[("" if c is None else " ".join(str(c).split())) for c in r] for r in sheet(wealth, "18.")]
    for name, (first, second) in TYPE_ROWS.items():
        for i, r in enumerate(text):
            label = r[0]
            if second is None and label.startswith(first) or second and label.startswith(first) and i + 1 < len(text) and text[i + 1][0].startswith(second):
                values = next(row for row in (r, text[i + 1]) if any(c.replace(".", "").replace("-", "").isdigit() for c in row[1:]))
                numbers = [float(c) for c in values[1:] if c.replace(".", "").replace("-", "").isdigit()]
                add("SCB-WEALTH", 2007, name, "net wealth", "mean per household, 1,000 SEK", numbers[-2], "households")
                break
        else:
            raise SystemExit(f"table 18 has no row for {name}")
    for name, thousands in HEK.items():
        add("SCB-HEK", 2007, name, "households", "thousands", thousands, "households")
    for y, debt in KFM.items():
        add("KFM-ROBOT", y, "all", "debts at the Enforcement Authority", "SEK million, current prices", round(debt / 1e6, 1))

    with open(OUT / "figures.csv", "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "breakdown", "group", "item", "measure", "value"], *rows])

    bad = []
    for y in YEARS:
        parts = sum(p[6] for p in percentiles[y]) / 1e6
        if abs(parts / (totals[y]["K"] * 1000) - 1) > 0.001:
            bad.append(f"{y}: the percentiles add to {parts:,.0f}, the total is {totals[y]['K'] * 1000:,.0f}")
        if len(percentiles[y]) != 109:
            bad.append(f"{y}: {len(percentiles[y])} percentile groups")
    print("\n".join(bad) or "ok: the percentiles add to the totals", f"\nwrote {len(rows)} rows")


if __name__ == "__main__":
    main(sys.argv[1])
