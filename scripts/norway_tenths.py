"""Norway per adult, from Statistics Norway's published household tables (inequality/norway/figures.csv, filled by scripts/dossier_norway.py).

The office ranks households. scripts/per_adult.py turns its tenths and its counts of household types into tenths of adults, each with an equal
share of their household's wealth and debts; scripts/test_per_adult.py shows how close that comes on records where the truth can be counted.
For 2010-2015 the office has no table of household types by wealth quarter: the number of each type is that year's (table 10316), and its spread
over the quarters is 2016's.

Run: python scripts/norway_tenths.py     rewrites inequality/norway/estimate.csv and top.csv and Norway's rows of inequality/adjustments.csv
"""
import csv
import functools
from pathlib import Path

import per_adult

OUT = Path(__file__).resolve().parent.parent / "inequality" / "norway"
TENTHS = [f"tenth {t}" for t in range(1, 11)]
QUARTERS = [f"{q} wealth quartile" for q in ("Lowest", "Second", "Third", "Highest")]
MIX_FROM = 2016  # first year of table 14975's household types
ALONE, COUPLE = "Living alone, person ", "Couple without resident children, oldest person "
AGES = ("under 30 years", "30-44 years", "45-66 years", "67 years and older")
GROWN = ("Couples with children 18 years and older", "Single mother/father with children 18 year and older", "Two or more-familiy households")
BASE = {**{ALONE + a: 1 for a in AGES}, **{COUPLE + a: 2 for a in AGES},
        "Couples with children 0-5 years": 2, "Couples with children 6-17 years": 2, GROWN[0]: 2,
        "Single mother/father with children 0-5 year": 1, "Single mother/father with children 6-17 year": 1, GROWN[1]: 1, GROWN[2]: 2}
# amounts at the top: 1 and 5 in each power of ten, and the two thresholds of the 2024 wealth tax
TAX_LINES = (1_700_000, 20_000_000)
LINES = sorted((1e6, 5e6, 1e7, 5e7, 1e8, 5e8, 1e9, 5e9) + TAX_LINES)
TAXABLE_LINES = (1e6, 5e6, 1e7, 5e7, 1e8)  # where table 08532's classes begin
FEWEST = 100  # an amount with fewer adults above it is left out
OWED, INDIVIDUALS = None, 0.38  # unpaid tax: what individuals owe of the Tax Administration's claims
MODELLED = "modelled"
BEYOND = "extrapolated along the top's curve"
TAXED = "published"

ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]
SPLIT, TAX = "Registers, split per adult", "Unpaid tax of individuals"


def read_tables(rows):
    published, cells, types, adults, taxable, owed = {}, {}, {}, {}, {}, 0.0
    for table, year, breakdown, group, item, measure, value in rows:
        value = float(value)
        if table == "10318":
            published[int(year), group, measure] = value
        elif table == "14975" and breakdown.startswith("household type, "):
            cells[int(year), breakdown.split(", ", 1)[1], group, measure] = value
        elif table == "10316" and measure == "Number":
            types[int(year), group] = value
        elif table == "07459":
            adults[int(year)] = value
        elif table == "08532":
            taxable[int(year), group, measure] = value
        elif table == "E24-tax":
            owed = value * 1e9 * INDIVIDUALS
    return published, cells, types, adults, taxable, owed


def household_cells(cells, types, year):
    """{type: [(households, median) for the four quarters]} for one year."""
    count = lambda y, q, t: cells.get((y, q, t, "Total number of households"), 0)
    if year >= MIX_FROM:
        return {t: [(count(year, q, t), cells.get((year, q, t, "Median for all (NOK)"))) for q in QUARTERS] for t in BASE}
    spread = {t: [count(MIX_FROM, q, t) for q in QUARTERS] for t in BASE}
    return {t: [(types[year, t] * c / sum(spread[t]), None) for c in spread[t]] for t in BASE}


def model(published, cells, types, adults, year):
    """One year's adults, poorest first: (values, number at each), and the further adults counted in the open household types."""
    at = lambda group, measure: published[year, group, measure]
    mean = lambda group: at(group, "Average estimated net wealth (NOK)")
    low = lambda group: at(group, "Lowest value in decile (NOK)")
    number = at("Total", "Number of households")
    brackets = [((n - 1) / 10, n / 10, mean(f"Decile {n}"), None if n == 1 else low(f"Decile {n}"), low(f"Decile {n + 1}")) for n in range(1, 10)]
    steps = [("Decile 10", 0.10), ("Top 5 per cent", 0.05), ("Top 1 per cent", 0.01), ("Top 0,1 per cent", 0.001)]
    for (group, share), (inner, narrower) in zip(steps, steps[1:]):
        between = (share * mean(group) - narrower * mean(inner)) / (share - narrower)
        brackets.append((1 - share, 1 - narrower, between, low(group), low(inner)))
    brackets.append((0.999, 1.0, mean("Top 0,1 per cent"), low("Top 0,1 per cent"), None))

    homes = household_cells(cells, types, year)
    counts = {t: sum(c for c, _ in homes[t]) for t in BASE}
    per_type, extra = per_adult.adults_by_type(BASE, GROWN, counts, adults[year + 1])  # population on 1 January after the year's end
    points, weights = per_adult.households(brackets, number)
    names, placed = per_adult.place(points, weights, homes)
    return per_adult.adults(points, placed, names, per_type), extra


@functools.lru_cache(maxsize=2)
def _results(rows):
    published, cells, types, adults, taxable, owed = read_tables(rows)
    years = sorted({k[0] for k in published})
    last = years[-1]
    estimate, top, tenths = [], [], {}

    def rows_for(year, unit, means, number, unpaid):
        """The tenths of one unit: each step, and the share of all net wealth. Unpaid tax comes off the two poorest tenths."""
        deep = [m - (unpaid[0] if i < 2 else 0) for i, m in enumerate(means)]
        central = [m - (unpaid[1] if i < 2 else 0) for i, m in enumerate(means)]
        for i, g in enumerate(TENTHS):
            amount = lambda step, d, c, s: estimate.append((year, unit, g, "amount", step, round(d), round(c), round(s)))
            if unit == "adults":
                amount(SPLIT, means[i], means[i], means[i])
                if year == last and i < 2:
                    amount(TAX, -unpaid[0], -unpaid[1], 0)
            amount("Our estimate", deep[i], central[i], means[i])
            share = lambda value: round(100 * value * number / (sum(central) * number + (value - central[i]) * number), 3)
            estimate.append((year, unit, g, "percent of all net wealth", "Our estimate", share(deep[i]), share(central[i]), share(means[i])))

    for year in years:
        (values, number), _ = model(published, cells, types, adults, year)
        summary = per_adult.summary(values, number)
        people = number.sum()
        tenths[year] = [(people / 10, summary[g][1], summary[g][0]) for g in TENTHS]
        unpaid = lambda units: (owed / units, owed / 2 / units) if year == last else (0, 0)
        rows_for(year, "adults", [summary[g][1] for g in TENTHS], people / 10, unpaid(people))

        at = lambda group, measure: published[year, group, measure]
        households = at("Total", "Number of households")
        rows_for(year, "households", [at(f"Decile {n}", "Average estimated net wealth (NOK)") for n in range(1, 11)], households / 10,
                 unpaid(households))

        group = lambda unit, name, share, begins, count, evidence: top.append(dict(
            year=year, unit=unit, kind="group", name=name, case="central", units_above=round(count), excess="", share_pct=round(share, 2),
            begins_at=round(begins), records="", evidence=evidence))
        for name, fraction in (("top 10%", 0.1), ("top 5%", 0.05), ("top 1%", 0.01), ("top 0.1%", 0.001), ("top 0.01%", 0.0001)):
            held, lowest = per_adult.between(values, number, [1 - fraction, 1.0])
            group("adults", name, 100 * held[0] / (values * number).sum(), lowest[0], people * fraction, BEYOND if fraction < 0.001 else MODELLED)
        for name, key in (("top 10%", "Decile 10"), ("top 5%", "Top 5 per cent"), ("top 1%", "Top 1 per cent"), ("top 0.1%", "Top 0,1 per cent")):
            group("households", name, at(key, "Share of total net wealth (per cent)"), at(key, "Lowest value in decile (NOK)"),
                  households * float(name.split()[1].rstrip("%")) / 100,
                  "published")

        tail = per_adult.between(values, number, [0.999, 1.0])[1][0]  # where the richest 0.1% of adults begin
        for line in LINES:
            count, excess = per_adult.above(values, number, line)
            if count >= FEWEST:
                top.append(dict(year=year, unit="adults", kind="amount", name=f"{line:.0f}", case="central", units_above=round(count),
                                excess=round(excess), share_pct="", begins_at="", records="", evidence=BEYOND if line > tail else MODELLED))

    for year in sorted({k[0] for k in taxable}):
        classes = [(float(g.split(" - ")[0].split(" NOK")[0].replace(" ", "")), g) for g in {k[1] for k in taxable if k[0] == year} if g[0].isdigit()]
        for line in TAXABLE_LINES:
            over = [(taxable.get((year, g, "Residents 17 years and older with taxable net wealth"), 0),
                     taxable.get((year, g, "Average taxable net wealth (NOK)"), 0)) for low, g in classes if low >= line]
            count = sum(n for n, _ in over)
            top.append(dict(year=year, unit="individuals, taxable values", kind="amount", name=f"{line:.0f}", case="central", units_above=round(count),
                            excess=round(sum(n * m for n, m in over) - line * count), share_pct="", begins_at="", records="", evidence=TAXED))
    return estimate, top, tenths, owed, last


def results(rows):
    """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
    adults as (adults, mean, share of all net wealth)})."""
    return _results(tuple(tuple(r) for r in rows))[:3]


def adjustment_rows(rows):
    """Norway's rows of inequality/adjustments.csv: the unpaid tax the estimate takes off the two poorest tenths."""
    *_, owed, last = _results(tuple(tuple(r) for r in rows))
    note = ("Norwegians owed the Tax Administration NOK 40bn (a press report of August 2026, two years after the registers' year). It does not say "
            "businesses are left out, so we take individuals to owe 38%. Statistics Norway's definition of debt does not name unpaid tax. Nothing "
            "says who owes it, so every adult gets the average")
    url = "https://e24.no/boers-og-finans/i/d4rAWz/baksmellen-kan-koste-deg-bilen-og-boligen"
    return [["norway", last, "Unpaid tax", t, 0, round(owed / 2e9, 1), round(owed / 1e9, 1), 0.1, 0.1, 0.1, "sources", url, note] for t in (1, 2)]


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
    mine = [i for i, r in enumerate(table) if r[0] == "norway"]
    rest = [r for r in table if r[0] != "norway"]
    rest[mine[0]:mine[0]] = adjustment_rows(rows)  # the two rows stand where they stood
    with open(shared, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rest)


if __name__ == "__main__":
    main()
