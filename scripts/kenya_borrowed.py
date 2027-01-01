"""Kenya's files: the two poorest tenths borrowed from countries where, as in Kenya, more than half of households have debt, and the very
top from two partial measures.

No Kenyan survey of households' net wealth was found. The 2024 FinAccess survey, which asks one person aged 16 or over in each sampled
household, finds 64% of adults using credit, so at least about that many households have a borrower. We borrow from the same five countries
as Lebanon's file. Figures are percentages of an average household's wealth, never money.

The top rests on two things that are not net wealth. Simson (2024) tabulated farm land, lived-in homes and cattle from the records of the
2015/16 household budget survey. New World Wealth counts residents whose investable wealth (shares, cash, bonds, gold) passes US$1 million
and US$100 million; between and above those two counts we fit a curve that ends at US$1 billion, since no Kenyan is counted there.

Run: python scripts/kenya_borrowed.py     rewrites inequality/kenya/estimate.csv and top.csv from figures.csv and prints them.
"""
import csv
from pathlib import Path
from statistics import median

import lebanon_borrowed
import nigeria_borrowed
import tunisia_borrowed

OUT = Path(__file__).resolve().parent.parent / "inequality" / "kenya"
PEERS, BAND, STEP = lebanon_borrowed.PEERS, lebanon_borrowed.BAND, lebanon_borrowed.STEP
YEAR = 2024
SURVEYED, COUNTED = 2016, 2026  # the 2015/16 survey; the counts are to June 2026
LINES = (129_000_000, 500_000_000, 1_000_000_000, 5_000_000_000, 10_000_000_000)  # shillings; the first is US$1 million
END = 1_000_000_000  # US dollars: nobody is counted above it, so the fitted curve stops there
ASSETS = "land, lived-in homes and cattle"
INVESTABLE = "individuals, investable wealth only"
SURVEY = "survey records, tabulated by Simson (2024): farm land, lived-in homes and cattle, no debts"
FITTED, FLOOR = "fitted to New World Wealth's two counts", "the least the two counts allow"
ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]


def values(figures):
    """{(table, year, group, item): value} from figures.csv's rows."""
    return {(r[0], int(r[1]), r[3], r[4]): float(r[6]) for r in figures}


def shape(many, few, low, high, end):
    """The exponent of a Pareto curve cut off at `end` that has `many` people above `low` and `few` above `high`."""
    a, b = 0.5, 5.0
    for _ in range(100):
        m = (a + b) / 2
        a, b = (m, b) if (low ** -m - end ** -m) / (high ** -m - end ** -m) < many / few else (a, m)
    return a


def fitted(line, many, low, exponent, end):
    """(people above `line`, what they hold in excess of it) on that curve."""
    scale = many / (low ** -exponent - end ** -exponent)
    people = scale * (line ** -exponent - end ** -exponent)
    excess = scale * ((line ** (1 - exponent) - end ** (1 - exponent)) / (exponent - 1) - end ** -exponent * (end - line))
    return people, excess


def floor(line, many, few, low, high):
    """The least the two counts allow above `line`: nobody holds more than the line they are counted above."""
    if line <= low:
        return many, (many - few) * (low - line) + few * (high - line)
    if line <= high:
        return few, few * (high - line)
    return 0, 0


def estimate_rows(figures):
    """(deepest, central, shallowest) of the two poorest tenths, as percent of an average household's wealth and of all net wealth."""
    debt = values(figures)["FinAccess-2024", YEAR, "adults", "use credit"]
    if debt < BAND[0]:
        raise SystemExit(f"Kenya: only {debt}% of adults use credit")
    for slug in PEERS:
        share = tunisia_borrowed.debt_share(slug)
        if not BAND[0] <= share <= BAND[1]:
            raise SystemExit(f"{slug}: {share}% of households have debt, outside the band")
    peers = nigeria_borrowed.shares(PEERS)
    of_average, of_all = [], []
    for i, group in enumerate(("tenth 1", "tenth 2")):
        central = [s[i][1] for s in peers.values()]
        of = [round(10 * x, 1) for x in (min(central), median(central), max(central))]
        of_average += [[YEAR, "households", group, "percent of average wealth", step, *of] for step in (STEP, "Our estimate")]
        of_all.append([YEAR, "households", group, "percent of all net wealth", "Our estimate", *[round(x / 10, 2) for x in of]])
    return of_average + of_all


def top_rows(figures):
    v = values(figures)
    households = v["Simson-2024", SURVEYED, ASSETS, "households"]
    blank = dict(excess="", share_pct="", begins_at="", records="")
    out = [dict(blank, year=SURVEYED, unit="households", kind="group", name=f"top {part}%", case="central",
                units_above=round(households * part / 100), share_pct=f"{v['Simson-2024', SURVEYED, ASSETS, f'top {part}% share']:g}",
                evidence=SURVEY) for part in (10, 1)]
    rate = round(v["Citizen-2025", 2025, "all", "shillings per US dollar"])
    many, few = (v["AWR-2026", COUNTED, "residents", name] for name in ("dollar millionaires", "centi-millionaires"))
    low, high, end = 1_000_000 * rate, 100_000_000 * rate, END * rate
    exponent = shape(many, few, low, high, end)
    for line in LINES:
        for case, (people, excess), evidence in (("central", fitted(line, many, low, exponent, end), FITTED),
                                                 ("low", floor(line, many, few, low, high), FLOOR)):
            out.append(dict(blank, year=COUNTED, unit=INVESTABLE, kind="amount", name=line, case=case, units_above=round(people),
                            excess=round(excess), evidence=evidence))
    return out


def results(figures):
    """What the country's files show, from figures.csv and the five countries' own files: (rows of estimate.csv, rows of top.csv, None)."""
    return estimate_rows(figures), top_rows(figures), None


def adjustment_rows(figures):
    """Nothing is added to a published figure: the two tenths are borrowed whole."""
    return []


def main():
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        figures = list(csv.reader(f))[1:]
    estimate, top, _ = results(figures)
    with open(OUT / "estimate.csv", "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(ESTIMATE_FIELDS)
        out.writerows(estimate)
    with open(OUT / "top.csv", "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, TOP_FIELDS, lineterminator="\n")
        out.writeheader()
        out.writerows(top)
    for row in estimate:
        if row[4] == "Our estimate":
            print(*row[2:4], *row[5:], sep="  ")
    for row in top:
        print(row["year"], row["unit"], row["name"], row["case"], row["units_above"], row["excess"] or row["share_pct"])


if __name__ == "__main__":
    main()
