"""The United States per adult, with its top, from inequality/united-states/figures.csv (filled by scripts/dossier_us.py).

Every wave of the Survey of Consumer Finances since 1989 is tabulated from its records, so the split among adults is counted, not
estimated. Three things are added, each our own:
1. The Forbes 400, whom the survey leaves out by design, go into the richest tenth and the richest groups of every wave. Each entry is
   taken as one family of two adults. The list is a magazine's estimate of market value.
2. For 2025, consumer debt that lenders record and the survey does not: none, half or all of it, spread as the survey's own consumer debt.
3. For 2025, unpaid federal tax of individuals, spread evenly.

Run: python scripts/us_tenths.py     rewrites inequality/united-states/estimate.csv and top.csv and the country's rows of
inequality/adjustments.csv. Money is in dollars of 2025.
"""
import csv
import functools
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "united-states"
COUNTRY = "united-states"
TENTHS = [f"tenth {t}" for t in range(1, 11)]
TOPS = (("top 10%", 0.1), ("top 5%", 0.05), ("top 1%", 0.01), ("top 0.1%", 0.001), ("top 0.01%", 0.0001))
LINES = (500_000, 1_000_000, 5_000_000, 10_000_000, 32_000_000, 50_000_000, 100_000_000, 500_000_000, 1_000_000_000)
ENTRIES = 400
FEWEST = 30  # a group with fewer families interviewed is not measured
INDIVIDUALS = 0.38  # unpaid tax: individuals' part of what is owed, as in Italy and Greece (inequality/arrears.md)
# our unit -> (its name in figures.csv, how many units one list entry counts as, what the survey step is called)
UNITS = {"adults": ("adult", 2, "Survey records, split among adults"),
         "families": ("family", 1, "Survey records, by family"),
         "adults, couples only": ("couples", 2, "Survey records, split between head and spouse"),
         "adults, couples only, WID's definition": ("WID definition, couples", 2, "Survey records, pensions in and cars out")}
LISTED, CONSUMER, TAX = "Forbes 400 added", "Consumer debt the survey misses", "Unpaid federal tax"
SURVEY_URL = "https://www.federalreserve.gov/econres/scfindex.htm"

ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]


def read_tables(rows):
    return {(table, int(year), breakdown, group, item, measure): float(value) for table, year, breakdown, group, item, measure, value in rows}


def waves(v):
    return sorted({k[1] for k in v if k[0] == "SCF"})


def factor(v, year):
    """Dollars of 2025 for one dollar of that year."""
    return v["SCF", year, "all", "all", "dollars of 2025 for one of the year", "ratio"]


def listed(v, year):
    """The Forbes 400's combined wealth in that wave's year, in dollars of 2025."""
    key = ("Kennickell-2001", year, "Forbes 400", "list", "average net worth", "million USD of 2001")
    if key in v:  # the Federal Reserve paper gives the average, in its own year's dollars
        return v[key] * 1e6 * ENTRIES * factor(v, 2001)
    return v["Forbes-400", year, "all", "list", "net worth", "USD"] * factor(v, year)


def beside(v, year, label, name, item="total, USD"):
    """The survey's richest group, less as many units as the list holds."""
    return v["SCF", year, f"{label} top", name, "beside the list", item]


def tenths(v, year, unit):
    """(each tenth's wealth with the list in the richest, without it, units in a tenth)."""
    label = UNITS[unit][0]
    survey = [v["SCF", year, f"{label} tenth", g, "net worth", "total, USD"] for g in TENTHS]
    whole = survey[:9] + [beside(v, year, label, "top 10%") + listed(v, year)]
    return whole, survey, v["SCF", year, f"{label} top", "all", "net worth", "units"] / 10


def debts(v, year, unit):
    """What is taken off the two poorest tenths, in dollars: {(item, tenth): (deepest, central, shallowest)}. Newest wave only."""
    if year != waves(v)[-1] or unit not in ("adults", "families"):
        return {}
    label = UNITS[unit][0]
    gap = v["G19", year, "all", "all", "consumer credit", "USD"] - v["SCF", year, "all", "all", "consumer debt", "total, USD"]
    owed = v["IRS-debt", year, "all", "all", "assessed tax, penalties and interest unpaid", "USD"] * INDIVIDUALS
    held = [v["SCF", year, f"{label} tenth", g, "consumer debt", "total, USD"] for g in TENTHS]
    out = {}
    for t in (1, 2):
        part = held[t - 1] / sum(held)
        out[CONSUMER, t] = (gap * part, gap * part / 2, 0.0)
        out[TAX, t] = (owed / 10, owed / 20, 0.0)
    return out


def adjustments(v, year):
    """The rows of adjustments.csv, per adult, in USD billion: none, half and all."""
    gap = v["G19", year, "all", "all", "consumer credit", "USD"] - v["SCF", year, "all", "all", "consumer debt", "total, USD"]
    owed = v["IRS-debt", year, "all", "all", "assessed tax, penalties and interest unpaid", "USD"] * INDIVIDUALS
    held = [v["SCF", year, "adult tenth", g, "consumer debt", "total, USD"] for g in TENTHS]
    out = []
    for t in (1, 2):
        share = round(held[t - 1] / sum(held), 3)
        out.append([COUNTRY, year, CONSUMER, t, 0, round(gap / 2e9, 1), round(gap / 1e9, 1), share, share, share, "sources",
                    f"https://fred.stlouisfed.org/data/TOTALSL|{SURVEY_URL}",
                    f"Lenders recorded USD {(gap + v['SCF', year, 'all', 'all', 'consumer debt', 'total, USD']) / 1e12:.2f}tn of consumer credit; "
                    f"the survey's families report USD {v['SCF', year, 'all', 'all', 'consumer debt', 'total, USD'] / 1e12:.2f}tn. The "
                    f"{'poorest' if t == 1 else 'second'} tenth of adults holds {share:.1%} of what the survey records, and takes that part of "
                    "the gap: none, half or all of it. Part is card balances paid off each month, so the deepest case is an outer bound"])
        out.append([COUNTRY, year, TAX, t, 0, round(owed / 2e9, 1), round(owed / 1e9, 1), 0.1, 0.1, 0.1, "sources",
                    "https://www.irs.gov/pub/irs-pdf/p55b.pdf",
                    "The IRS had USD 212bn of assessed tax, penalties and interest unpaid in September 2025, businesses included; we take "
                    "individuals to owe 38%, their share in Italy and Greece. Every adult gets the average"])
    return out


@functools.lru_cache(maxsize=2)
def _results(rows):
    v = read_tables(rows)
    years = waves(v)
    last = years[-1]
    estimate, top, series = [], [], {}

    for year in years:
        for unit, (label, each, survey_step) in UNITS.items():
            whole, survey, number = tenths(v, year, unit)
            taken = debts(v, year, unit)
            off = lambda t, case: sum(amounts[case] for (item, tenth), amounts in taken.items() if tenth == t)
            totals = [[w - off(t, case) for t, w in enumerate(whole, 1)] for case in (0, 1, 2)]  # deepest, central, shallowest
            central = sum(totals[1])
            for i, g in enumerate(TENTHS):
                def row(step, d, c, s):
                    estimate.append((year, unit, g, "amount", step, round(d), round(c), round(s)))

                start = survey[i] / number
                row(survey_step, start, start, start)
                if i == 9:
                    added = (whole[i] - survey[i]) / number
                    row(LISTED, added, added, added)
                for item in (CONSUMER, TAX):
                    if (item, i + 1) in taken:
                        row(item, *(-x / number for x in taken[item, i + 1]))
                row("Our estimate", *(totals[case][i] / number for case in (0, 1, 2)))
                share = lambda case: round(100 * totals[case][i] / (central - totals[1][i] + totals[case][i]), 3)
                estimate.append((year, unit, g, "percent of all net wealth", "Our estimate", share(0), share(1), share(2)))
            if unit == "adults":
                series[year] = [(number, whole[i] / number, 100 * whole[i] / sum(whole)) for i in range(10)]
            if unit.startswith("adults, couples"):
                continue
            units = number * 10
            for name, fraction in TOPS:
                records = round(beside(v, year, label, name, "interviews"))
                measured = records >= FEWEST
                top.append(dict(year=year, unit=unit, kind="group", name=name, case="central", units_above=round(units * fraction),
                                excess="", share_pct=round(100 * (beside(v, year, label, name) + listed(v, year)) / sum(whole), 2) if measured else "",
                                begins_at=round(beside(v, year, label, name, "lowest, USD")) if measured else "", records=records,
                                evidence="survey records plus the Forbes 400" if measured else f"not measured: fewer than {FEWEST} records"))

    def amount(year, unit, case, line, count, excess, records, evidence):
        top.append(dict(year=year, unit=unit, kind="amount", name=f"{line:.0f}", case=case, units_above=round(count), excess=round(excess),
                        share_pct="", begins_at="", records=records, evidence=evidence))

    for unit in ("families", "adults"):
        each = UNITS[unit][1]
        for line in LINES:
            def survey(measure):
                return v["SCF", last, f"{unit} above", str(line), "net worth", measure]

            records = round(survey("interviews"))
            held, count = listed(v, last), ENTRIES * each  # every entry, split among its adults, is above every line here
            amount(last, unit, "central", line, survey("units") + count, survey("excess, USD") + held - count * line, records,
                   "survey records plus the Forbes 400")
            if unit == "families" and records >= FEWEST:
                amount(last, unit, "low", line, survey("units"), survey("excess, USD"), records, "survey records alone")

    estates = max(k[1] for k in v if k[0] == "IRS-estates")
    bands = [("20m to 50m", 20_000_000), ("50m and over", 50_000_000)]
    for i, (_, line) in enumerate(bands):
        of = lambda item, measure: sum(v["IRS-estates", estates, "size of net worth", band, item, measure] for band, _ in bands[i:])
        count = of("individuals", "number")
        amount(estates, "individuals, estate-tax estimate", "central", line, count, of("net worth", "USD") - count * line, "",
               "published by the IRS, estimated from estate tax returns")
    return estimate, top, series


def results(rows):
    """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
    adults as (adults, mean, share of all net wealth)})."""
    return _results(tuple(tuple(r) for r in rows))


def adjustment_rows(rows):
    """The United States' rows of inequality/adjustments.csv."""
    v = read_tables(rows)
    return adjustments(v, waves(v)[-1])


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
    mine = [i for i, r in enumerate(table) if r[0] == COUNTRY]
    rest = [r for r in table if r[0] != COUNTRY]
    rest[mine[0]:mine[0]] = adjustment_rows(rows)  # the rows stand where they stood
    with open(shared, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rest)


if __name__ == "__main__":
    main()
