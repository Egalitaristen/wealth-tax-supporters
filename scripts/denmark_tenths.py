"""Denmark per adult, without pensions, with its top, from inequality/denmark/figures.csv (filled by scripts/dossier_denmark.py).

The registers count each adult's own wealth, so nothing is split. Our standard leaves pensions out:
1. Tenths. The pensions each tenth holds, in the government's split of 2022 by component, are taken out of it. The tenths keep the source's
   ranking, which counts pensions: no answer ranks them without. The other end of the range uses the finance ministry's with and without figures
   for the same kind of groups (unlisted shares left out), whose difference is another measure of each tenth's pensions.
2. The top. The same answers give the averages of the top percentiles, the top per-milles and the 100 richest people. Pensions are taken out of
   each group, the wealth Statistics Denmark's cap hides is put back in the top per-mille, and a curve is drawn through the group averages.

Run: python scripts/denmark_tenths.py     rewrites inequality/denmark/estimate.csv and top.csv and Denmark's rows of inequality/standard_basis.csv
"""
import csv
import functools
from pathlib import Path

import per_adult
from per_adult import np

OUT = Path(__file__).resolve().parent.parent / "inequality" / "denmark"
YEAR = 2022  # the latest year whose pensions are published tenth by tenth
TENTHS = [f"tenth {t}" for t in range(1, 11)]
SIZE = {"tenth": 477_700, "percentile": 47_770, "per-mille": 4_777}  # adults in each group; the answer rounds to hundreds
ADULTS = 10 * SIZE["tenth"]
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (1_000_000, 5_000_000, 10_000_000, 15_000_000, 25_000_000, 35_000_000, 50_000_000, 100_000_000)  # the ministry's floors among them
CASES = ("central", "low")  # central: without pensions, our standard. low: pensions counted, as the source and the tax debate have it
ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]
SOURCE, OUT_STEP = "Registers, pensions counted", "Pensions taken out"
STANDARD_WHAT = "Pension savings, net of tax"


def read_tables(rows):
    return {(table, int(year), breakdown, group, item): float(value) for table, year, breakdown, group, item, _, value in rows}


def parts(v):
    """(source means, pensions held by each tenth in the split by component, the same from the with-and-without answer), DKK per adult."""
    source = [1000 * v["OEM-229", YEAR, "current prices", t, "net wealth"] for t in TENTHS]
    held = [1000 * v["OEM-130", YEAR, "by component", t, "pensions"] for t in TENTHS]
    both = lambda b, t: 1000 * v["FIM-77", YEAR, b, t, "net wealth, unlisted shares left out"]
    other = [both("with pensions", t) - both("without pensions", t) for t in TENTHS]
    return source, held, other


def groups(v, case):
    """The published groups, poorest first, as (average per adult in DKK, adults): tenths 1-9, then the top tenth's percentiles, the top
    percentile's per-milles, and the last of those split into the 100 richest and the rest."""
    cell = lambda g, item: 1000 * v["OEM-130", YEAR, "by component", g, item]
    less = lambda g: cell(g, "net wealth") - (cell(g, "pensions") if case == "central" else 0)
    source, held, _ = parts(v)
    out = [(source[i] - (held[i] if case == "central" else 0), SIZE["tenth"]) for i in range(9)]
    out += [(less(f"percentile {p}"), SIZE["percentile"]) for p in range(91, 100)]
    out += [(less(f"per-mille {p}"), SIZE["per-mille"]) for p in range(991, 1000)]
    hidden = 1000 * (v["OEM-229", YEAR, "current prices", "top 1%", "net wealth"]
                     - v["OEM-130", YEAR, "by component", "percentile 100", "net wealth"]) * SIZE["percentile"]  # what the cap leaves out
    last = less("per-mille 1000") * SIZE["per-mille"] + hidden
    richest = 1000 * v["OEM-229", YEAR, "current prices", "top 100 people", "net wealth"]
    if case == "central":
        richest -= cell("per-mille 1000", "pensions")
    out += [((last - 100 * richest) / (SIZE["per-mille"] - 100), SIZE["per-mille"] - 100), (richest, 100)]
    return out


def middle(a, b):
    """Where one group ends and the next begins: halfway between their averages, on a ratio scale where both are positive."""
    return (a * b) ** 0.5 if a > 0 and b > 0 else (a + b) / 2


@functools.lru_cache(maxsize=4)
def _points(key, case):
    found = groups(dict(key), case)
    edges = [middle(a[0], b[0]) for a, b in zip(found, found[1:])]
    brackets, start = [], 0
    for i, (mean, adults) in enumerate(found):
        low = edges[i - 1] if i else None
        high = edges[i] if i < len(edges) else None
        brackets.append((start / ADULTS, (start + adults) / ADULTS, mean, low, high))
        start += adults
    return per_adult.households(brackets, ADULTS)


def points(v, case):
    """Adults as points, poorest first: (values, number of adults at each)."""
    return _points(tuple(sorted(v.items())), case)


def standard_rows(rows):
    """Denmark's rows of inequality/standard_basis.csv: what comes out of each published tenth."""
    _, held, _ = parts(read_tables(rows))
    return [["denmark", YEAR, t, round(x), STANDARD_WHAT] for t, x in enumerate(held, 1)]


def adjustment_rows(rows):
    return []  # the registers count cars, and debts to the state: nothing is added


@functools.lru_cache(maxsize=2)
def _results(rows):
    v = read_tables(rows)
    source, held, other = parts(v)
    central = [s - x for s, x in zip(source, held)]
    second = [s - x for s, x in zip(source, other)]
    deep, shallow = [min(a, b) for a, b in zip(central, second)], [max(a, b) for a, b in zip(central, second)]
    estimate = []
    for i, g in enumerate(TENTHS):
        def add(measure, step, d, c, s, digits=None):
            estimate.append((YEAR, "adults", g, measure, step, round(d, digits), round(c, digits), round(s, digits)))

        add("amount", SOURCE, source[i], source[i], source[i])
        add("amount", OUT_STEP, deep[i] - source[i], central[i] - source[i], shallow[i] - source[i])
        add("amount", "Our estimate", deep[i], central[i], shallow[i])
        share = lambda value: 100 * value / (sum(central) + value - central[i])
        add("percent of all net wealth", "Our estimate", share(deep[i]), share(central[i]), share(shallow[i]), 3)

    top = []
    for case in CASES:
        x, n = points(v, case)
        total = float((x * n).sum())
        for name, fraction in TOPS.items():
            held_by, lowest = per_adult.between(x, n, [1 - fraction, 1.0])
            evidence = "fitted between published group averages" if name == "top 0.01%" else "published group averages"
            top.append(dict(year=YEAR, unit="adults", kind="group", name=name, case=case, units_above=round(ADULTS * fraction), excess="",
                            share_pct=round(100 * float(held_by[0]) / total, 2), begins_at=round(float(lowest[0])), records="", evidence=evidence))
        richest, count = groups(v, case)[-1]
        top.append(dict(year=YEAR, unit="adults", kind="group", name="top 100 people", case=case, units_above=count, excess="",
                        share_pct=round(100 * richest * count / total, 2), begins_at="", records="", evidence="published average of the 100 richest"))
        for line in LINES:
            over, excess = per_adult.above(x, n, line)
            if over >= 100:
                top.append(dict(year=YEAR, unit="adults", kind="amount", name=str(line), case=case, units_above=round(float(over)),
                                excess=round(float(excess)), share_pct="", begins_at="", records="",
                                evidence="curve through published group averages"))
    tenths = {YEAR: [(SIZE["tenth"], mean, 100 * mean / sum(source)) for mean in source]}
    return estimate, top, tenths


def results(rows):
    """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
    adults as (adults, mean with pensions, share of all net wealth), which is how the source has it})."""
    return _results(tuple(tuple(r) for r in rows))


def read_figures():
    keep = ("OEM-229", "OEM-130", "FIM-77")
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
    shared = OUT.parent / "standard_basis.csv"
    table = list(csv.reader(open(shared, encoding="utf-8", newline="")))
    mine = [i for i, r in enumerate(table) if r[0] == "denmark"]
    rest = [r for r in table if r[0] != "denmark"]
    at = mine[0] if mine else len(rest)
    rest[at:at] = standard_rows(rows)  # the rows stand where they stood
    with open(shared, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rest)


if __name__ == "__main__":
    main()
