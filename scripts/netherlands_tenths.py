"""The Netherlands per adult, with its top, from inequality/netherlands/figures.csv (filled by scripts/dossier_netherlands.py).

Statistics Netherlands publishes its register figures by household. Three things are done to them, each our own:
1. For each of five household types, its households by money class of wealth (count and mean) are turned into points, with a Pareto tail in the
   open class from a million euro up.
2. Each household's wealth is split among its adults: one for a person alone, two for a couple, with grown children and other adults at home
   spread over couples with children, single parents and other households, so that all adults are those of the population tables.
3. A second case raises the richest 0.1% of households to the values of the Quote 500: the registers value private companies from their tax
   books, and two economists (ESB, 2026) find the list about half as high again as the registers at the same rank.
Debts the registers miss and cars, which they leave out, are added for the two poorest tenths of adults.

Run: python scripts/netherlands_tenths.py     rewrites inequality/netherlands/estimate.csv and top.csv and the Netherlands' rows of
inequality/adjustments.csv
"""
import csv
import functools
from pathlib import Path

import per_adult
from per_adult import np

OUT = Path(__file__).resolve().parent.parent / "inequality" / "netherlands"
TENTHS = [f"tenth {t}" for t in range(1, 11)]
TYPES = ("single", "couple without children", "couple with children", "single parent", "other")
BASE = {"single": 1, "couple without children": 2, "couple with children": 2, "single parent": 1, "other": 2}
OPEN = ("couple with children", "single parent", "other")  # grown children and further adults on top
CLASSES = (("class under -5000", None, -5e3), ("class -5000 to 0", -5e3, 0), ("class 0 to 1000", 0, 1e3), ("class 1000 to 5000", 1e3, 5e3),
           ("class 5000 to 10000", 5e3, 1e4), ("class 10000 to 20000", 1e4, 2e4), ("class 20000 to 50000", 2e4, 5e4),
           ("class 50000 to 100000", 5e4, 1e5), ("class 100000 to 200000", 1e5, 2e5), ("class 200000 to 500000", 2e5, 5e5),
           ("class 500000 to 1000000", 5e5, 1e6), ("class 1000000 and over", 1e6, None))
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (500_000, 1_000_000, 2_000_000, 5_000_000, 10_000_000, 50_000_000, 100_000_000)
REVALUED = 0.001  # the richest households whose wealth the second case raises
ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]
REGISTERS = {"adults": "Registers, split among adults", "households": "Registers, per household"}
CARD, BNPL, ARREARS, CARS = ("Credit card balances not recorded", "Buy now pay later not recorded", "Arrears on bills not recorded", "Cars added")
HFCS = "https://www.ecb.europa.eu/home/pdf/research/hfcn/HFCS_Statistical_Tables_Wave_2023_October_2026.pdf"
CBS_PARTS = "https://opendata.cbs.nl/statline/#/CBS/nl/dataset/83834NED/table"
AFM = "https://www.afm.nl/~/profmedia/files/rapporten/2025/rapport-marketupdate-bnpl-2025-eng.pdf"
IBO = ("https://www.algemenebestuursdienst.nl/site/binaries/site-content/collections/documents/2024/06/27/naar-een-beter-werkende-schuldenketen/"
       "Naar+een+beter+werkende+schuldenketen+eindrapport+IBO+Problematische+schulden.pdf")
KIM = ("https://www.kimnet.nl/site/binaries/site-content/collections/documents/2025/03/21/financieel-autoloos/"
       "KiM+notitie+Financieel+Autoloos_def.pdf")
WHO = ("Who owes it: the tenth's part of households with other debts, and of their amount, at CBS; the deepest case uses its part of "
       "problem-debt households")
# item, tenth, (low, central, high) in EUR billion, (share of it held by the tenth: low, central, high), source, note. Negative adds wealth.
ADJUSTMENTS = [
    (CARD, 1, (0.25, 0.5, 1.0), (0.09, 0.15, 0.36), f"{HFCS}|{CBS_PARTS}",
     "Total: card debt is under 0.1% of Dutch household debt in the euro-area survey (2023), of EUR 1,001bn. " + WHO),
    (BNPL, 1, (0.2, 0.42, 1.5), (0.09, 0.15, 0.36), f"{AFM}|{CBS_PARTS}",
     "Total: EUR 5.1bn of purchases in 2024 (AFM), owed for 14 or 30 days; the deepest case is 60 days and adds web shops' own pay-later, which "
     "AFM finds almost as large by users. Who owes it: as for card balances"),
    (ARREARS, 1, (1.08, 2.65, 5.81), (0.3, 0.36, 0.44), f"{IBO}|https://dashboards.cbs.nl/SchuldenproblematiekInBeeld/",
     "Total: 735,000 households with registered problem debts, times debt owed for bills CBS does not record: rent, energy, phone and other "
     "household bills are 22% of debt in Rotterdam debt settlements (9% counting only rent, energy and phone, the shallowest case) of a median "
     "EUR 16,500, or EUR 36,201 average in the deepest case. Who owes it: 44% of these households have negative net wealth (CBS, 2024)"),
    (CARS, 1, (-3.17, -1.65, -0.74), (1, 1, 1), f"{HFCS}|{KIM}", None),
    (CARD, 2, (0.25, 0.5, 1.0), (0.004, 0.084, 0.19), f"{HFCS}|{CBS_PARTS}",
     "Total: card debt is under 0.1% of Dutch household debt in the euro-area survey (2023), of EUR 1,001bn. " + WHO),
    (BNPL, 2, (0.2, 0.42, 1.5), (0.004, 0.084, 0.19), f"{AFM}|{CBS_PARTS}",
     "Total: EUR 5.1bn of purchases in 2024 (AFM), owed for 14 or 30 days; the deepest case is 60 days and adds web shops' own pay-later, which "
     "AFM finds almost as large by users. Who owes it: as for card balances"),
    (ARREARS, 2, (1.08, 2.65, 5.81), (0.15, 0.19, 0.22), f"{IBO}|https://dashboards.cbs.nl/SchuldenproblematiekInBeeld/",
     "Total: 735,000 households with registered problem debts, times debt owed for bills CBS does not record: rent, energy, phone and other "
     "household bills are 22% of debt in Rotterdam debt settlements (9% counting only rent, energy and phone, the shallowest case) of a median "
     "EUR 16,500, or EUR 36,201 average in the deepest case. Who owes it: 44% of these households have negative net wealth (CBS, 2024)"),
    (CARS, 2, (-3.17, -1.65, -0.74), (1, 1, 1), f"{HFCS}|{KIM}", None)]
CARS_NOTE = ("Statistics Netherlands leaves cars out. Share of the tenth owning one (30, 40 or 60%) times value per owning household (EUR "
             "3,000, 5,000 or 6,400) is our judgement: no source splits cars by wealth. 88.9% of all households have a vehicle, median EUR 6,400, "
             "and ownership is much lower at low incomes. Car loans are already counted")


def read_tables(rows):
    return {(table, int(year), breakdown, group, item, measure): float(value) for table, year, breakdown, group, item, measure, value in rows}


def waves(v):
    return sorted({k[1] for k in v if k[0] == "83835NED"})


def cell(v, year, kind, group, item):
    measure = {"households": "x 1 000", "mean wealth": "1 000 euro", "median wealth": "1 000 euro", "total wealth": "billion euro"}[item]
    return v.get(("83835NED", year, kind, group, item, measure))


def type_points(v, year, kind):
    """One household type's households as points, poorest first: (wealth, households at each)."""
    found = [(low, high, cell(v, year, kind, name, "households"), cell(v, year, kind, name, "mean wealth")) for name, low, high in CLASSES]
    found = [(low, high, n * 1000, m * 1000) for low, high, n, m in found if n and m is not None]
    number = sum(n for _, _, n, _ in found)
    brackets, start = [], 0.0
    for low, high, n, mean in found:
        end = start + n / number
        if low is not None and high is not None:  # a mean rounded to the class's limit is moved just inside it
            mean = min(max(mean, low + 0.01 * (high - low)), high - 0.01 * (high - low))
        brackets.append((start, min(end, 1.0), mean, low, high))
        start = end
    brackets[-1] = (brackets[-1][0], 1.0, *brackets[-1][2:])
    return per_adult.households(brackets, number)


def adults_in(v, year):
    """(adults aged 20 and over in a household of each type, the further adults in the open types)."""
    people = v["71488ned", year, "persons 20 and over", "all in private households", "persons", "number"]
    counts = {t: cell(v, year, t, "total", "households") * 1000 for t in TYPES}
    extra = (people - sum(counts[t] * BASE[t] for t in TYPES)) / sum(counts[t] for t in OPEN)
    return {t: BASE[t] + (extra if t in OPEN else 0) for t in TYPES}, extra


@functools.lru_cache(maxsize=64)
def _model(key, year):
    v = dict(key)
    per_type, extra = adults_in(v, year)
    wealth, weight, size = [], [], []
    for t in TYPES:
        x, n = type_points(v, year, t)
        wealth.append(x)
        weight.append(n)
        size.append(np.full(len(x), per_type[t]))
    wealth, weight, size = (np.concatenate(a) for a in (wealth, weight, size))
    order = np.argsort(wealth, kind="stable")
    wealth, weight, size = wealth[order], weight[order], size[order]
    # the richest households of the second case: a point on the boundary is split in two
    end = np.cumsum(weight)
    above = np.clip(end - (1 - REVALUED) * end[-1], 0, weight)
    ratio = v["ESB", 2026, "ratio", "all", "rich-list wealth over register wealth at the same rank", "ratio"]
    raised = (np.concatenate([wealth, wealth * ratio]), np.concatenate([weight - above, above]), np.concatenate([size, size]))
    out = {}
    for case, (x, n, s) in (("central", (wealth, weight, size)), ("list", raised)):
        keep = n > 0
        x, n, s = x[keep], n[keep], s[keep]
        order = np.argsort(x, kind="stable")
        per = x / s
        byadult = np.argsort(per, kind="stable")
        out["households", case] = (x[order], n[order])
        out["adults", case] = (per[byadult], (n * s)[byadult])
    return out, extra


def model(v, year):
    """{(unit, case): (values poorest first, units at each)} and the further adults per household of an open type."""
    return _model(tuple(sorted((k, x) for k, x in v.items() if k[0] in ("83835NED", "71488ned", "ESB") and (k[1] == year or k[0] == "ESB"))),
                  year)


def adjustments(v, year):
    """What the estimate takes off (or adds to) the two poorest tenths, as rows of adjustments.csv in EUR billion."""
    return [["netherlands", year, item, t, *bounds, *shares, "sources", url, note or CARS_NOTE]
            for item, t, bounds, shares, url, note in ADJUSTMENTS]


@functools.lru_cache(maxsize=2)
def _results(rows):
    v = read_tables(rows)
    years = waves(v)
    last = years[-1]
    estimate, top, tenths = [], [], {}
    taken = adjustments(v, last)
    for year in years:
        values, _ = model(v, year)
        for unit in ("adults", "households"):
            central = per_adult.summary(*values[unit, "central"])
            count = values[unit, "central"][1].sum()
            each = count / 10
            means = [central[g][1] for g in TENTHS]

            def off(t, item, case):
                found = [r for r in taken if r[3] == t and r[2] == item] if year == last else []
                return sum(r[4 + case] * r[7 + case] * 1e9 / each for r in found)

            items = (CARD, BNPL, ARREARS, CARS)
            deep, middle, shallow = [[m - sum(off(t, i, c) for i in items) for t, m in enumerate(means, 1)] for c in (2, 1, 0)]
            for i, g in enumerate(TENTHS):
                def amount(step, d, c, s):
                    estimate.append((year, unit, g, "amount", step, round(d), round(c), round(s)))

                amount(REGISTERS[unit], means[i], means[i], means[i])
                if year == last and i < 2:
                    for item in items:
                        amount(item, *(-off(i + 1, item, c) for c in (2, 1, 0)))
                amount("Our estimate", deep[i], middle[i], shallow[i])
                share = lambda value: round(100 * value / (sum(middle) + value - middle[i]), 3)
                estimate.append((year, unit, g, "percent of all net wealth", "Our estimate", share(deep[i]), share(middle[i]), share(shallow[i])))
            if unit == "adults":
                tenths[year] = [(each, means[i], central[g][0]) for i, g in enumerate(TENTHS)]
            for case, evidence in (("central", "register classes by household type; fitted within the top class"),
                                   ("list", "the richest 0.1% of households raised to the Quote 500's level")):
                x, n = values[unit, case]
                for name, fraction in TOPS.items():
                    held, lowest = per_adult.between(x, n, [1 - fraction, 1.0])
                    top.append(dict(year=year, unit=unit, kind="group", name=name, case=case, units_above=round(float(n.sum() * fraction)),
                                    excess="", share_pct=round(100 * float(held[0]) / float((x * n).sum()), 2), begins_at=round(float(lowest[0])),
                                    records="", evidence=evidence))
                for line in LINES:
                    over, excess = per_adult.above(x, n, line)
                    if over >= 100:
                        top.append(dict(year=year, unit=unit, kind="amount", name=str(line), case=case, units_above=round(float(over)),
                                        excess=round(float(excess)), share_pct="", begins_at="", records="", evidence=evidence))
    return estimate, top, tenths


def results(rows):
    """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
    adults as (adults, mean, share of all net wealth)})."""
    return _results(tuple(tuple(r) for r in rows))


def adjustment_rows(rows):
    """The Netherlands' rows of inequality/adjustments.csv."""
    v = read_tables(rows)
    return adjustments(v, waves(v)[-1])


def read_figures():
    keep = ("83835NED", "71488ned", "ESB")
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return [r for r in list(csv.reader(f))[1:] if r[0] in keep]


def main():
    rows = read_figures()
    estimate, top, _ = results(rows)
    with open(OUT / "estimate.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(ESTIMATE_FIELDS)
        w.writerows(estimate)
    with open(OUT / "top.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, TOP_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(top)
    shared = OUT.parent / "adjustments.csv"
    table = list(csv.reader(open(shared, encoding="utf-8", newline="")))
    mine = [i for i, r in enumerate(table) if r[0] == "netherlands"]
    rest = [r for r in table if r[0] != "netherlands"]
    rest[mine[0]:mine[0]] = adjustment_rows(rows)  # the rows stand where they stood
    with open(shared, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rest)


if __name__ == "__main__":
    main()
