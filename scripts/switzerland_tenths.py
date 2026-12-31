"""Switzerland per adult, from the classes of the wealth tax statistic (inequality/switzerland/figures.csv, filled by
scripts/dossier_switzerland.py).

The tax office counts taxpayers: a married couple once, everyone else on their own. Inside each class of net wealth the taxpayers are spread
out to keep the class's limits and mean, with a Pareto tail above the last limit. Lucerne's tables say how many in each class are married
couples, and each of those becomes two adults with half each. Cohabiting partners and grown children at home stay on their own, as they are
taxed.

Debts beyond assets are entered as zero in the tax statistic. The open certificates of loss stand in for them, in the poorest tenth.

2003-2019 are published only with taxpayers who live elsewhere counted in; each class is scaled to residents by 2020-2023's ratio. 2003-2004
use Lucerne's married shares of 2005.

Run: python scripts/switzerland_tenths.py     rewrites inequality/switzerland/estimate.csv and top.csv and Switzerland's rows of
                                              inequality/adjustments.csv
"""
import csv
import functools
from pathlib import Path

import per_adult
import numpy as np  # per_adult has added the user's packages to the path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "switzerland"
TENTHS = [f"tenth {t}" for t in range(1, 11)]
RESIDENTS_FROM = 2020  # first year the statistic gives residents on their own
COUPLES_FROM = 2005  # first year of Lucerne's table
POINTS = 2000  # points standing for each closed class
OPEN = 1e7  # the floor of the open top class, in francs per taxpayer
# amounts at the top: 1 and 5 in each power of ten, and the statistic's own limits at 2 and 3 million
LINES = (5e5, 1e6, 2e6, 3e6, 5e6, 1e7, 5e7, 1e8, 5e8, 1e9, 5e9)
FEWEST = 100  # an amount with fewer above it is left out
NEVER_PAID = "never repaid, % (collection firms' association)"

SPLIT, COUNTED, DEBT = "Tax statistic, married couples split", "Tax statistic", "Certificates of loss"
MODELLED, BEYOND = "modelled", "extrapolated along the top's curve"
READ, SCALED, BETWEEN = "published", "published, scaled to residents", "interpolated in the tax classes"
RICH = "rich list, its own estimates of market value"

ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]


def bounds(key):
    """A class's limits from its name, "low-high"; the last has no upper one, and "0" holds only zero."""
    if key == "0":
        return 0.0, 0.0
    low, high = key.split("-")
    return float(low), float(high) if high else float("inf")


def read_tables(rows):
    tax, couples, other = {}, {}, {}
    for table, year, _, group, item, measure, value in rows:
        year, value = int(year) if year.isdigit() else year, float(value)
        if table == "ESTV-VS":
            tax[year, item, group, measure] = value
        elif table == "LU-TAX":
            couples[year, group, item] = value
        else:
            other[table, year, group, measure] = value
    return tax, couples, other


def classes(tax, year):
    """{class: (resident taxpayers, their net wealth)}, lowest class first."""
    keys = sorted({k[2] for k in tax if k[0] == year}, key=bounds)
    if year >= RESIDENTS_FROM:
        return {k: (tax[year, "resident taxpayers", k, "taxpayers"], tax[year, "resident taxpayers", k, "net wealth, CHF"]) for k in keys}
    later = sorted({k[0] for k in tax if k[0] >= RESIDENTS_FROM})

    def ratio(key, measure):
        everyone = sum(tax[y, "all taxpayers", key, measure] for y in later)
        return sum(tax[y, "resident taxpayers", key, measure] for y in later) / everyone if everyone else 1

    return {k: (tax[year, "all taxpayers", k, "taxpayers"] * ratio(k, "taxpayers"),
                tax[year, "all taxpayers", k, "net wealth, CHF"] * ratio(k, "net wealth, CHF")) for k in keys}


def married(couples, year, key):
    """The share of a class's taxpayers who are a married couple, from the Lucerne classes that overlap it."""
    year = max(year, COUPLES_FROM)
    low, high = bounds(key)
    theirs = {k[1] for k in couples if k[0] == year}
    inside = [k for k in theirs if (k == "0") == (key == "0") and (k == "0" or (bounds(k)[0] < high and bounds(k)[1] > low))]
    with_, without = (sum(couples[year, k, item] for k in inside) for item in ("married", "unmarried"))
    return with_ / (with_ + without)


def taxpayers(held):
    """[(class, values, how many stand at each)] for one year's classes."""
    out = []
    for key, (number, wealth) in held.items():
        low, high = bounds(key)
        if key == "0":
            out.append((key, np.zeros(1), np.array([number])))
        elif high == float("inf"):
            out.append((key, *per_adult.households([(0.0, 1.0, wealth / number, low, None)], number)))
        else:
            u = (np.arange(POINTS) + 0.5) / POINTS
            out.append((key, per_adult.bounded(low, high, wealth / number, u), np.full(POINTS, number / POINTS)))
    return out


def ranked(parts):
    values, number = (np.concatenate(p) for p in zip(*parts))
    order = np.argsort(values, kind="stable")
    return values[order], number[order]


@functools.lru_cache(maxsize=2)
def _results(rows):
    tax, couples, other = read_tables(rows)
    years = sorted({k[0] for k in tax})
    last = years[-1]
    models = {}
    for year in years:
        held = classes(tax, year)
        points = taxpayers(held)
        whole = ranked([(v, n) for _, v, n in points])
        split = []
        for key, values, number in points:
            m = married(couples, year, key)
            split += [(values / 2, number * m * 2), (values, number * (1 - m))]
        models[year] = held, {"taxpayers": whole, "adults": ranked(split)}

    volume = other["BBL-2025-356", "", "Certificates of loss", "estimated volume, CHF billion"] * 1e9
    never = other["BBL-2025-356", "", "Certificates of loss", NEVER_PAID] / 100
    population = lambda year: models[year][1]["adults"][1].sum()
    owed = {year: volume * population(year) / population(last) for year in years}  # the one total, held level per adult

    estimate, top, tenths = [], [], {}
    for year in years:
        held, units = models[year]
        for unit, (values, number) in (("adults", units["adults"]), ("taxpayers", units["taxpayers"])):
            summary = per_adult.summary(values, number)
            people = number.sum()
            means = [summary[g][1] for g in TENTHS]
            if unit == "adults":
                tenths[year] = [(people / 10, summary[g][1], summary[g][0]) for g in TENTHS]
            debt = owed[year]
            # deep: all of it in the poorest tenth; central: the part never repaid; shallow: spread evenly over everyone
            off = [(debt / (people / 10), never * debt / (people / 10), debt / people)] + [(0, 0, 0)] * 9
            deep, central, shallow = ([m - off[i][c] for i, m in enumerate(means)] for c in range(3))
            total = sum(central) * people / 10
            for i, g in enumerate(TENTHS):
                amount = lambda step, d, c, s: estimate.append((year, unit, g, "amount", step, round(d), round(c), round(s)))
                amount(SPLIT if unit == "adults" else COUNTED, means[i], means[i], means[i])
                if i < 2:
                    amount(DEBT, -off[i][0], -off[i][1], -off[i][2])
                amount("Our estimate", deep[i], central[i], shallow[i])
                share = lambda value: round(100 * value * people / 10 / (total + (value - central[i]) * people / 10), 3) + 0.0
                estimate.append((year, unit, g, "percent of all net wealth", "Our estimate", share(deep[i]), share(central[i]), share(shallow[i])))

            for name, fraction in (("top 10%", 0.1), ("top 5%", 0.05), ("top 1%", 0.01), ("top 0.1%", 0.001), ("top 0.01%", 0.0001)):
                richest, lowest = per_adult.between(values, number, [1 - fraction, 1.0])
                top.append(dict(year=year, unit=unit, kind="group", name=name, case="central", units_above=round(people * fraction), excess="",
                                share_pct=round(100 * richest[0] / total, 2), begins_at=round(lowest[0]), records="",
                                evidence=BEYOND if lowest[0] > OPEN else MODELLED if unit == "adults" else BETWEEN))

        amount_row = lambda unit, line, count, excess, evidence: top.append(dict(
            year=year, unit=unit, kind="amount", name=f"{line:.0f}", case="central", units_above=round(count), excess=round(excess),
            share_pct="", begins_at="", records="", evidence=evidence))
        number, wealth = held[next(k for k in held if bounds(k)[1] == float("inf"))]
        alpha = wealth / number / (wealth / number - OPEN)  # the tail's slope, from the open class's mean
        for line in LINES:  # the tax's own unit: up to the open class these are read off the classes
            if line <= OPEN:
                over = [held[k] for k in held if bounds(k)[0] >= line]
                count = sum(n for n, _ in over)
                excess, evidence = sum(w for _, w in over) - line * count, READ if year >= RESIDENTS_FROM else SCALED
            else:
                count = number * (line / OPEN) ** -alpha
                excess, evidence = count * line / (alpha - 1), BEYOND
            if count >= FEWEST:
                amount_row("taxpayers", line, count, excess, evidence)
        for line in LINES:
            count, excess = per_adult.above(*units["adults"], line)
            if count >= FEWEST:
                amount_row("adults", line, count, excess, BEYOND if line > OPEN else MODELLED)

    for year in sorted({k[1] for k in other if k[0] == "BILANZ-300"}):
        at = lambda measure: other["BILANZ-300", year, "rich list", measure]
        count, floor = at("entries (individuals and families)"), at("entry, CHF million") * 1e6
        top.append(dict(year=year, unit="rich-list entries", kind="amount", name=f"{floor:.0f}", case="central", units_above=round(count),
                        excess=round(at("wealth, CHF billion") * 1e9 - count * floor), share_pct="", begins_at="", records="", evidence=RICH))
    return estimate, top, tenths, {y: (owed[y], never) for y in years}


def results(rows):
    """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
    adults as (adults, mean, share of all net wealth)})."""
    return _results(tuple(tuple(r) for r in rows))[:3]


def adjustment_rows(rows):
    """Switzerland's rows of inequality/adjustments.csv: the certificates of loss put on the poorest tenth. Low is an even spread (a tenth of
    them there), central the part never repaid, high all of them."""
    owed = _results(tuple(tuple(r) for r in rows))[3]
    note = ("The tax statistic enters debts beyond assets as zero. About CHF 20bn is open on certificates of loss, debts left unpaid when there "
            "was too little to seize, against 6% of private persons (Federal Council, 2025); collection firms say 60% is never repaid. No year "
            "is given, so the figure is held level per adult")
    url = "https://www.fedlex.admin.ch/eli/fga/2025/356/de"
    return [["switzerland", year, DEBT, 1, round(debt / 1e9, 2), round(never * debt / 1e9, 2), round(debt / 1e9, 2), 0.1, 1, 1, "sources", url,
             note] for year, (debt, never) in sorted(owed.items())]


def read_figures():
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return list(csv.reader(f))[1:]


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
    mine = [i for i, r in enumerate(table) if r[0] == "switzerland"]
    rest = [r for r in table if r[0] != "switzerland"]
    at = mine[0] if mine else len(rest)
    rest[at:at] = adjustment_rows(rows)
    with open(shared, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rest)


if __name__ == "__main__":
    main()
