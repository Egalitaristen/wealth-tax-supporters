"""Canada per adult, with its top, from inequality/canada/figures.csv (filled by scripts/dossier_canada.py).

Statistics Canada publishes its survey by family unit (families and people on their own). Three things are done to it, each our own:
1. The richest tenth. The Parliamentary Budget Officer (PBO) adds rich lists to the survey. Its correction raises the richest tenth's wealth,
   set against everyone else's, by the same factor, 1.42, in 2016 and in 2023, so we apply that factor to the survey's own richest tenth,
   and take the shape inside the tenth from the PBO's files. Its levels are not used: they are rescaled to the national balance sheet.
2. Pensions come out, at each survey tenth's own average; the tenths keep the survey's ranking.
3. Each family's wealth is split among its adults. scripts/per_adult.py places single people and families by age on the ranking from their
   published number, median and mean; scripts/test_per_adult.py shows how close that comes on records.

Run: python scripts/canada_tenths.py     rewrites inequality/canada/estimate.csv and top.csv and Canada's rows of inequality/adjustments.csv
"""
import csv
import functools
from pathlib import Path

import per_adult
from per_adult import np

OUT = Path(__file__).resolve().parent.parent / "inequality" / "canada"
TENTHS = [f"tenth {t}" for t in range(1, 11)]
AGES = ("under 35", "35 to 44", "45 to 54", "55 to 64", "65 and over")
TYPES = [f"{kind}, {age}" for kind in ("unattached", "families") for age in AGES]
COVERED = 0.98  # the share of residents the survey covers: not the territories, reserves or institutions
SHIFT = 0.05  # how far the types' starting curves are moved up, as a share of the mean, to take in values below zero
SHAPE = {1999: 2016, 2005: 2016, 2012: 2016, 2016: 2016, 2019: 2019, 2023: 2023}  # whose PBO file gives the shape inside the richest tenth
ANCHORS = {2016: "PBO-2020", 2023: "PBO-2025"}  # years the PBO publishes the top with and without rich lists
# amounts at the top: 1 and 5 in each power of ten, and the CAD 20 million line of the 2019 wealth tax proposal
LINES = (5e5, 1e6, 5e6, 1e7, 2e7, 5e7, 1e8, 5e8, 1e9, 5e9)
FEWEST = 100  # an amount with fewer units above it is left out
INDIVIDUALS = 0.38  # unpaid tax: individuals' part of the Revenue Agency's collectible debt
SURVEY_STEP = {"adults": "Survey without pensions, split per adult", "families": "Survey without pensions"}
CREDIT, TAX = "Consumer credit the survey misses", "Unpaid tax of individuals"
PUBLISHED = "families, pensions included"

ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]


def read_tables(rows):
    return {(table, int(year), breakdown, group, item, measure): float(value) for table, year, breakdown, group, item, measure, value in rows}


def factor(v, year):
    """How much the rich lists raise the richest tenth's wealth, set against everyone else's (the PBO's two published years, or their mean)."""
    def odds(y, group):
        share = v[ANCHORS[y], y, "share of net wealth held by the richest tenth, pensions included", group, "net worth", "per cent"] / 100
        return share / (1 - share)

    each = {y: odds(y, "with rich list") / odds(y, "survey") for y in ANCHORS}
    return each.get(year, sum(each.values()) / len(each))


def tenth(v, year, t, item, measure):
    return v["11-10-0075", year, "net worth tenth", f"tenth {t}" if t else "total", item, measure]


def family_points(v, year):
    """One year's families, as points: net worth with pensions (to place the family types), without (what we count), and families at each."""
    number = tenth(v, year, 0, "net worth", "families")
    means = [tenth(v, year, t, "net worth", "mean") for t in range(1, 11)]
    medians = [tenth(v, year, t, "net worth", "median") for t in range(1, 11)]
    pensions = [tenth(v, year, t, "private pension assets", "total") / tenth(v, year, t, "net worth", "families") for t in range(1, 11)]
    edges = [(a + b) / 2 for a, b in zip(medians, medians[1:])]  # the survey publishes no limits between tenths
    brackets = [(k / 10, (k + 1) / 10, means[k], None if k == 0 else edges[k - 1], edges[k]) for k in range(9)]
    lower, weights = per_adult.households(brackets, number)
    taken = np.repeat(pensions[:9], len(lower) // 9)

    steps = sorted((float(k[3]), k[5], value) for k, value in v.items() if k[0] == f"PBO-HFD-{SHAPE[year]}" and k[1] == SHAPE[year])
    mean = {start: value for start, measure, value in steps if measure == "mean"}
    lowest = {start: value for start, measure, value in steps if measure == "lowest"}
    starts = sorted(mean)
    top = [(s, e, mean[s], lowest[s], lowest.get(e)) for s, e in zip(starts, starts[1:] + [1.0])]
    shape, top_weights = per_adult.households(top, number)
    survey = tenth(v, year, 10, "net worth", "total")
    with_pensions = shape * factor(v, year) * survey / (shape * top_weights).sum()
    without = with_pensions * (survey - tenth(v, year, 10, "private pension assets", "total")) / survey

    placing = np.concatenate([lower, with_pensions])
    counted = np.concatenate([lower - taken, without])
    return placing, counted, np.concatenate([weights, top_weights]), number, without.min()


def family_types(v, year):
    """{type: (families, median, mean)} and the adults in each."""
    def at(name, measure):
        return v["11-10-0016", year, "family type and age of main earner", name, "net worth", measure]

    stats = {t: (at(t, "families") * 100 / at(t, "per cent holding"), at(t, "median"), at(t, "mean")) for t in TYPES}
    young = ("0 to 4 years", "5 to 9 years", "10 to 14 years", "15 to 19 years")
    adults = v["17-10-0005", year, "age", "All ages", "population", "persons"]
    adults -= sum(v["17-10-0005", year, "age", a, "population", "persons"] for a in young)
    alone = sum(stats[t][0] for t in TYPES if t.startswith("unattached"))
    rest = sum(stats[t][0] for t in TYPES) - alone
    each = (COVERED * adults - alone) / rest
    return stats, {t: 1 if t.startswith("unattached") else each for t in TYPES}


def model(v, year):
    """One year's adults and families, each poorest first as (values, number at each), with the adults in a family of two or more and the least
    wealth in the richest tenth of families."""
    placing, counted, weights, number, floor = family_points(v, year)
    stats, per_type = family_types(v, year)
    names, placed = per_adult.place_by_type(placing, weights, stats, SHIFT * (placing * weights).sum() / number)
    order = np.argsort(counted, kind="stable")
    return (per_adult.adults(counted, placed, names, per_type), (counted[order], weights[order]), per_type["families, under 35"], floor)


def adjustments(v, year):
    """What the estimate takes off the two poorest tenths, as rows of adjustments.csv in CAD billion."""
    debt = tenth(v, year, 0, "non-mortgage debt", "total")
    credit = sum(value for k, value in v.items() if k[0] == "36-10-0580" and k[4] == "consumer credit") / 2
    gap = (credit - debt) / 1e9
    owed = v["CRA-debt", year, "", "all", "collectible tax debt", "CAD"] / 1e9 * INDIVIDUALS
    tax_note = ("The Canada Revenue Agency held CAD 68.9bn of collectible tax debt in 2022-23 (a secondary report, agreeing with the Agency's "
                "own ratio of 20.8% of receipts), businesses included; we take individuals to owe 38%. Every adult gets the average")
    tax_url = ("https://www.hansardfiles.ca/p/cra-collectible-tax-debt-105-billion-2026|https://www.canada.ca/en/revenue-agency/corporate/"
               "about-canada-revenue-agency-cra/departmental-performance-reports/2022-23-departmental-results-report.html")
    out = []
    for t in (1, 2):
        share = round(tenth(v, year, t, "non-mortgage debt", "total") / debt, 3)
        out.append(["canada", year, "Unpaid tax", t, 0, round(owed / 2, 2), round(owed, 2), 0.1, 0.1, 0.1, "sources", tax_url, tax_note])
        out.append(["canada", year, CREDIT, t, 0, round(gap / 2, 2), round(gap, 2), share, share, share, "sources",
                    "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3610058001",
                    f"Households owed CAD {credit / 1e9:.0f}bn of consumer credit in mid-{year} (national balance sheet), credit lines secured by "
                    f"homes included; the survey's families report CAD {debt / 1e9:.0f}bn of debt other than mortgages. The {'poorest' if t == 1 else 'second'} "
                    f"tenth of families holds {share:.1%} of that, and we give the same tenth of adults that part of the gap: none, half or all of "
                    "it. Part is card balances paid off each month, so the deepest case is an outer bound. Households' other non-mortgage loans "
                    "(CAD 132bn) are not counted"])
    return out


@functools.lru_cache(maxsize=2)
def _results(rows):
    v = read_tables(rows)
    years = sorted({k[1] for k in v if k[0] == "11-10-0016"})
    last = years[-1]
    estimate, top, tenths = [], [], {}
    taken = adjustments(v, last)

    def rows_for(year, unit, means, number):
        """The tenths of one unit: each step, and the share of all net wealth. number: units in each tenth."""
        def off(t, item, case):
            found = [r for r in taken if r[3] == t and r[2] == item] if year == last else []
            return sum(r[4 + case] * r[7] * 1e9 / number for r in found)

        cases = [[m - off(t, "Unpaid tax", c) - off(t, CREDIT, c) for t, m in enumerate(means, 1)] for c in (2, 1, 0)]  # deep, central, shallow
        deep, central, shallow = cases
        for i, g in enumerate(TENTHS):
            def amount(step, d, c, s):
                estimate.append((year, unit, g, "amount", step, round(d), round(c), round(s)))

            amount(SURVEY_STEP[unit], means[i], means[i], means[i])
            if year == last and i < 2:
                amount(CREDIT, *(-off(i + 1, CREDIT, c) for c in (2, 1, 0)))
                amount(TAX, *(-off(i + 1, "Unpaid tax", c) for c in (2, 1, 0)))
            amount("Our estimate", deep[i], central[i], shallow[i])
            share = lambda value: round(100 * value * number / (sum(central) * number + (value - central[i]) * number), 3)
            estimate.append((year, unit, g, "percent of all net wealth", "Our estimate", share(deep[i]), share(central[i]), share(shallow[i])))

    def group(year, unit, name, share, begins, count, evidence):
        top.append(dict(year=year, unit=unit, kind="group", name=name, case="central", units_above=round(count), excess="",
                        share_pct=round(share, 2), begins_at=round(begins), records="", evidence=evidence))

    def amount(year, unit, line, count, excess, evidence):
        top.append(dict(year=year, unit=unit, kind="amount", name=f"{line:.0f}", case="central", units_above=round(count), excess=round(excess),
                        share_pct="", begins_at="", records="", evidence=evidence))

    for year in years:
        adults, families, _, floor = model(v, year)
        high = "PBO's correction" if year in ANCHORS else "PBO's correction, assumed"
        for unit, (values, number) in (("adults", adults), ("families", families)):
            summary = per_adult.summary(values, number)
            units = number.sum()
            if unit == "adults":
                tenths[year] = [(units / 10, summary[g][1], summary[g][0]) for g in TENTHS]
                rows_for(year, unit, [summary[g][1] for g in TENTHS], units / 10)
            else:  # the families' tenths are the survey's own, without pensions, with the corrected richest tenth
                count = tenth(v, year, 0, "net worth", "families")
                means = [tenth(v, year, t, "net worth", "mean") - tenth(v, year, t, "private pension assets", "total")
                         / tenth(v, year, t, "net worth", "families") for t in range(1, 10)]
                richest = tenth(v, year, 10, "net worth", "total") - tenth(v, year, 10, "private pension assets", "total")
                rows_for(year, unit, means + [factor(v, year) * richest / (count / 10)], count / 10)
            for name, fraction in (("top 10%", 0.1), ("top 5%", 0.05), ("top 1%", 0.01), ("top 0.1%", 0.001), ("top 0.01%", 0.0001)):
                held, lowest = per_adult.between(values, number, [1 - fraction, 1.0])
                group(year, unit, name, 100 * held[0] / (values * number).sum(), lowest[0], units * fraction, high)
            for line in LINES:
                count, excess = per_adult.above(values, number, line)
                if count >= FEWEST:
                    amount(year, unit, line, count, excess, high if line >= floor else "survey tenths")

    def printed(name, measure):
        return v["PBO-2025", last, "published top groups, pensions included", name, "net worth", measure]

    for name in ("top 10%", "top 5%", "top 1%", "top 0.1%", "top 0.01%"):
        group(last, PUBLISHED, name, printed(name, "per cent"), printed(name, "begins at"), printed(name, "families"), "published")
    for line in sorted({int(k[3]) for k in v if k[0] == "PBO-2025" and k[2] == "published amounts, pensions included"}):
        at = lambda measure: v["PBO-2025", last, "published amounts, pensions included", str(line), "net worth", measure]
        amount(last, PUBLISHED, line, at("families"), at("total") - line * at("families"), "published")
    return estimate, top, tenths


def results(rows):
    """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
    adults as (adults, mean, share of all net wealth)})."""
    return _results(tuple(tuple(r) for r in rows))


def adjustment_rows(rows):
    """Canada's rows of inequality/adjustments.csv."""
    v = read_tables(rows)
    return adjustments(v, max(k[1] for k in v if k[0] == "11-10-0016"))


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
    mine = [i for i, r in enumerate(table) if r[0] == "canada"]
    rest = [r for r in table if r[0] != "canada"]
    rest[mine[0]:mine[0]] = adjustment_rows(rows)  # the rows stand where they stood
    with open(shared, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rest)


if __name__ == "__main__":
    main()
