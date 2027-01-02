"""Sweden per adult, 1999-2020, from inequality/sweden/figures.csv (filled by scripts/dossier_sweden.py). Money is in kronor of 2025.

The study by Hammar, Roth, Stokke and Waldenström gives the net wealth of every adult (18 and over) in percentiles, with funded pensions counted.
1. Our standard: pensions come out, group by group. The study gives what share of all pension wealth the bottom quarter and the next quarter hold,
   which settles the bottom half. The rest goes to the upper half in proportion to the share of pensions in each percentile's assets times its
   wealth; in the top 1% it is the pension share of its assets. The poorest tenth is not given apart: it is taken to hold the bottom quarter's
   average.
2. Cars go in (the study's total, not in its wealth): the bottom half is taken to hold 60% of the average per adult, the top half the rest.
3. Debts at the Enforcement Authority, which interest statements do not show, come off: half of them from the poorest tenth.
4. The top is the study's own: it rests on tax registers that include unlisted shares.

The 2007 register households are also split among their adults, as a check on what splitting wealth within households changes.

Run: python scripts/sweden_tenths.py     rewrites inequality/sweden/estimate.csv and top.csv, the check in figures.csv, and Sweden's rows of
inequality/adjustments.csv and inequality/standard_basis.csv
"""
import csv
import functools
from pathlib import Path

import per_adult
from per_adult import np

OUT = Path(__file__).resolve().parent.parent / "inequality" / "sweden"
YEARS = tuple(range(1999, 2021))
LATEST = YEARS[-1]
TENTHS = [f"tenth {t}" for t in range(1, 11)]
UPPER = [f"p{p}p{p + 1}" for p in range(90, 99)]
TOP = [f"p99.{i}p99.{i + 1}".replace("p99.0p", "p99p") for i in range(9)] + ["p99.9p100"]
GROUPS = TENTHS[:9] + UPPER + TOP
WIDTHS = np.array([0.1] * 9 + [0.01] * 9 + [0.001] * 10)
PRICES = "SEK million, 2025 prices"
TOTAL, BEGINS = "total, " + PRICES, "begins at, SEK, 2025 prices"
CENTRAL = dict(removed=True, poorest=1.0, cars=0.6, debts=0.5)
PUBLISHED = dict(removed=False, poorest=1.0, cars=None, debts=0.0)
SOURCE, REMOVED = "Study, each adult's own, pensions counted", "Funded pensions and insurance savings taken out"
# step -> (its central case, its deepest and shallowest, each changing one thing), in the order the steps are taken
STEPS = (("Pensions of the poorest tenth tried higher and lower (range only)", "poorest", (dict(poorest=1.5), dict(poorest=0.5))),
         ("Cars added", "cars", (dict(cars=0.2), dict(cars=1.0))),
         ("Debts at the Enforcement Authority", "debts", (dict(debts=1.0), dict(debts=0.0))))
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (5_000_000, 10_000_000, 20_000_000, 50_000_000, 100_000_000, 500_000_000, 1_000_000_000, 5_000_000_000)
ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]
EVIDENCE = "study, from tax registers"
REMOVED_WHAT = "funded pensions and insurance savings"
STUDY = "https://ekonomihogskolan.lnu.se/vxesta/26-10_Rising_Gaps_Falling_Inequality_Wealth_in_Sweden_1999-2020.pdf"
KFM = "https://www.kronofogden.se/om-kronofogden/analyser-statistik-och-forskning/statistik/statistikrobot?location=Sverige"
NOTES = {
    "Pensions of the poorest tenth tried higher and lower (range only)": (
        "assumption", STUDY, "The study does not give the poorest tenth's pensions. The central case takes the bottom quarter's average; the "
                             "ends half as much again, or half of it"),
    "Cars added": ("assumption", STUDY, "The study's total for cars, which its wealth leaves out. The bottom half is taken to hold 60% of the "
                   "average per adult; the ends 20% and 100%"),
    "Debts at the Enforcement Authority": ("assumption", KFM, "What private persons owed at the Enforcement Authority, tax and other claims. Half "
                                           "is put on the poorest tenth; the ends all of it or none. Before 2010, the 2010 figure")}
# households by type in the register check -> adults in each
ADULTS = {"living alone": 1.0, "single with children": 1.0, "couple without children": 2.0, "couple with children": 2.0, "other households": 3.0}


def read_tables(rows):
    return {(table, int(year), breakdown, group, item, measure): float(value)
            for table, year, breakdown, group, item, measure, value in rows}


def of(v, year, group, item, measure):
    return v["SWEDINA-AGG", year, "", group, item, measure]


def percentiles_of(group):
    """The percentiles a group holds, for the composition of its assets."""
    if group.startswith("tenth "):
        t = int(group.split()[1])
        return range(10 * t - 10, 10 * t)
    return [int(group[1:].split("p")[0])]


def pension_share(v, year, name):
    """The share of pensions in a percentile's assets: measured for 1999 and 2020, drawn straight between."""
    at = lambda y: v["SWEDINA-FIG", y, "", name, "pension wealth", "share of gross wealth, percent"] / 100
    return at(1999) + (year - 1999) / (2020 - 1999) * (at(2020) - at(1999))


def base(v, year):
    """Each group's adults and published mean."""
    n = np.array([of(v, year, g, "adults", "number") for g in GROUPS])
    mean = np.array([of(v, year, g, "net wealth", TOTAL) * 1e6 for g in GROUPS]) / n
    return n, mean


def pensions(v, year, case):
    """Each group's pensions per adult."""
    n, mean = base(v, year)
    people = of(v, year, "all", "adults", "number")
    total = of(v, year, "all", "pension wealth", PRICES) * 1e6
    held = lambda name: v["SWEDINA-FIG", year, "", name, "pension wealth", "share of all pension wealth, percent"] / 100
    low, next_ = held("p0-25") * total / (0.25 * people), held("p25-50") * total / (0.25 * people)
    out = np.zeros(len(GROUPS))
    out[:5] = low, low, (low + next_) / 2, next_, next_
    top = np.array([pension_share(v, year, "p99.9_p99.99" if g == "p99.9p100" else "p99_p99.9") for g in TOP]) * mean[-10:]
    out[-10:] = top
    upper = [i for i, g in enumerate(GROUPS) if 5 <= i < 18]  # the sixth tenth to the 99th percentile
    weight = np.array([np.mean([pension_share(v, year, f"p{p}") for p in percentiles_of(GROUPS[i])]) for i in upper]) * mean[upper]
    left = total - 0.25 * people * (low + next_) - float((top * n[-10:]).sum())
    out[upper] = weight * left / float((weight * n[upper]).sum())
    out[0] *= case["poorest"]
    return out


def cars(v, year, case):
    """Each group's cars per adult: the bottom half holds the case's part of the average, the top half what is left."""
    if case["cars"] is None:
        return np.zeros(len(GROUPS))
    part = v["SWEDINA-FIG", year, "", "all", "cars", "share of gross assets with cars, percent"] / 100
    average = part / (1 - part) * of(v, year, "all", "gross wealth", PRICES) * 1e6 / of(v, year, "all", "adults", "number")
    return np.array([case["cars"] if i < 5 else 2 - case["cars"] for i in range(len(GROUPS))]) * average


def debts(v, year, case):
    """Each group's debts at the Enforcement Authority per adult: they are put on the poorest tenth."""
    out = np.zeros(len(GROUPS))
    owed = v["KFM-ROBOT", max(year, 2010), "", "all", "debts at the Enforcement Authority", "SEK million, current prices"] * 1e6
    out[0] = case["debts"] * owed / of(v, max(year, 2010), "all", "price level", "current kronor for each krona of 2025") \
        / of(v, year, "tenth 1", "adults", "number")
    return out


def moved(v, year, case):
    """How much each group's average adult moves from the published one."""
    out = cars(v, year, case) - debts(v, year, case)
    if case["removed"]:
        out -= pensions(v, year, case)
    return out


def tenths(v, year, case):
    """Each tenth's mean."""
    n, mean = base(v, year)
    mean = mean + moved(v, year, case)
    return list(mean[:9]) + [float((mean[9:] * n[9:]).sum() / n[9:].sum())], n.sum() / 10


def top_001(v, year, case):
    """The richest 0.01%: (their wealth in all, where they begin), from the study's own share, moved as the richest 0.1% is."""
    people = of(v, year, "all", "adults", "number")
    held = of(v, year, "top 0.01%", "net wealth", "share, percent") / 100 * of(v, year, "all", "net wealth", PRICES) * 1e6
    start = of(v, year, "top 0.01%", "net wealth", BEGINS)
    move = cars(v, year, case)[-1]
    if case["removed"]:
        part = pension_share(v, year, "p99.9_p99.99")
        return held * (1 - part) + move * 0.0001 * people, start * (1 - part) + move
    return held + move * 0.0001 * people, start + move


def brackets(v, year, case):
    """The distribution as (from share, to share, average, lower limit, upper limit), the richest 0.01% given apart."""
    n, mean = base(v, year)
    shift = moved(v, year, case)
    low = [None] + [of(v, year, g, "net wealth", BEGINS) for g in GROUPS[1:]]
    out, start = [], 0.0
    for i, width in enumerate(WIDTHS):
        a = None if i == 0 else low[i] + (shift[i - 1] + shift[i]) / 2
        b = low[i + 1] + (shift[i] + shift[i + 1]) / 2 if i + 1 < len(GROUPS) else None
        m = mean[i] + shift[i]
        if a is not None and b is not None:
            m = min(max(m, a + 0.01 * (b - a)), b - 0.01 * (b - a))
        out.append([start, start + width, m, a, b])
        start += width
    richest, begins = top_001(v, year, case)
    people = of(v, year, "all", "adults", "number")
    total = (mean[-1] + shift[-1]) * n[-1]
    part = 0.0001 / 0.001
    out[-1] = [out[-1][0], 1 - 0.0001, (total - richest) / (n[-1] * (1 - part)), out[-1][3], begins]
    out.append([1 - 0.0001, 1.0, richest / (0.0001 * people), begins, None])
    return [tuple(b) for b in out]


@functools.lru_cache(maxsize=2)
def _work(rows):
    v = read_tables(rows)
    estimate, top, standard, adjustments, by_year = [], [], [], [], {}
    for year in YEARS:
        of_case = lambda case: tenths(v, year, case)
        source, each = of_case(PUBLISHED)
        case = dict(PUBLISHED, removed=True)
        removed = of_case(case)[0]
        path, before = [], removed
        for label, key, _ in STEPS:  # each step on top of the ones before it
            case = dict(case, **{key: CENTRAL[key]})
            after = of_case(case)[0]
            path.append((label, [a - b for a, b in zip(after, before)]))
            before = after
        full = before
        ends = {label: [[o - c for o, c in zip(of_case(dict(CENTRAL, **change))[0], full)] for change in changes] for label, _, changes in STEPS}
        deep = [f + sum(min(0, *(e[i] for e in ends[label])) for label, _, _ in STEPS) for i, f in enumerate(full)]
        shallow = [f + sum(max(0, *(e[i] for e in ends[label])) for label, _, _ in STEPS) for i, f in enumerate(full)]
        by_year[year] = [(each, source[t], 100 * source[t] / sum(source)) for t in range(10)]
        standard += [["sweden", year, t, round(source[t - 1] - removed[t - 1]), REMOVED_WHAT] for t in range(1, 11)]
        for i, g in enumerate(TENTHS):
            def amount(step, d, c, s):
                estimate.append((year, "adults", g, "amount", step, round(d), round(c), round(s)))

            amount(SOURCE, source[i], source[i], source[i])
            amount(REMOVED, *[removed[i] - source[i]] * 3)
            for label, change in path:
                low, high = min(0, *(e[i] for e in ends[label])), max(0, *(e[i] for e in ends[label]))
                amount(label, change[i] + low, change[i], change[i] + high)
            amount("Our estimate", deep[i], full[i], shallow[i])
            share = lambda value: round(100 * value / (sum(full) + value - full[i]), 3)
            estimate.append((year, "adults", g, "percent of all net wealth", "Our estimate", share(deep[i]), share(full[i]), share(shallow[i])))
        for t in range(1, 11):  # what the steps move, as the page shows them
            for label, change in path:
                low, high = min(0, *(e[t - 1] for e in ends[label])), max(0, *(e[t - 1] for e in ends[label]))
                bn = lambda kronor: round(-kronor * each / 1e9, 1)
                basis, url, note = NOTES[label]
                adjustments.append(["sweden", year, label, t, bn(change[t - 1] + high), bn(change[t - 1]), bn(change[t - 1] + low), 1, 1, 1,
                                    basis, url, note])

        n, mean = base(v, year)
        value = (mean + moved(v, year, CENTRAL)) * n
        whole, people = float(value.sum()), float(n.sum())
        richest, begins = top_001(v, year, CENTRAL)
        spread = brackets(v, year, CENTRAL)

        def row(kind, name, units, excess="", share="", start=""):
            top.append(dict(year=year, unit="adults", kind=kind, name=name, case="central", units_above=round(float(units)), excess=excess,
                            share_pct=share, begins_at=start, records="", evidence=EVIDENCE))

        held = {"top 10%": value[9:].sum(), "top 5%": value[14:].sum(), "top 1%": value[18:].sum(), "top 0.1%": value[-1], "top 0.01%": richest}
        first = {"top 10%": 9, "top 5%": 14, "top 1%": 18, "top 0.1%": 27}
        for name, fraction in TOPS.items():
            start = begins if name == "top 0.01%" else spread[first[name]][3]
            row("group", name, people * fraction, share=round(100 * float(held[name]) / whole, 2), start=round(float(start)))
        if year == LATEST:
            points, counts = per_adult.households(spread, people)
            for line in LINES:
                over, excess = per_adult.above(points, counts, line)
                if over >= 10:
                    row("amount", str(line), over, excess=round(float(excess)))
    return estimate, top, by_year, standard, adjustments


def work(rows):
    return _work(tuple(tuple(r) for r in rows))


def results(rows):
    """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
    adults as (adults, mean, share of all net wealth), as the study counts wealth})."""
    estimate, top, by_year, _, _ = work(rows)
    return estimate, top, by_year


def adjustment_rows(rows):
    """Sweden's rows of inequality/adjustments.csv."""
    return work(rows)[4]


def standard_rows(rows):
    """Sweden's rows of inequality/standard_basis.csv: the pensions that come out of each tenth of adults."""
    return work(rows)[3]


def registers_2007(v):
    """The 2007 register households split among their adults: {tenth: (mean, share)} in kronor of 2025."""
    rate = of(v, 2007, "all", "price level", "current kronor for each krona of 2025")
    means = [1000 / rate * v["SCB-WEALTH", 2007, "households", t, "net wealth", "mean per household, 1,000 SEK, 2007 prices"] for t in TENTHS]
    limits = [(a + b) / 2 for a, b in zip(means, means[1:])]  # no limits are published: halfway between the averages
    groups = [(i / 10, (i + 1) / 10, means[i], limits[i - 1] if i else None, limits[i] if i < 9 else None) for i in range(10)]
    number = 1000 * v["SCB-HEK", 2007, "households", "all households", "households", "thousands"]
    wealth, weight = per_adult.households(groups, number)
    stats = {name: (1000 * v["SCB-HEK", 2007, "households", name, "households", "thousands"],
                    1000 * v["SCB-HEK", 2007, "households", name, "households", "thousands"]
                    * 1000 / rate * v["SCB-WEALTH", 2007, "households", name, "net wealth", "mean per household, 1,000 SEK"])
             for name in ADULTS}
    names, placed = per_adult.place_by_total(wealth, weight, stats)
    values, units = per_adult.adults(wealth, placed, names, np.tile([ADULTS[x] for x in names], (len(wealth), 1)))
    s = per_adult.summary(values, units)
    return {t: (float(s[t][1]), float(s[t][0])) for t in TENTHS}, float(units.sum())


def checks(v):
    """The register households split among adults against the study's adults in 2007, both without pensions, and how the pensions were placed."""
    out = []
    add = lambda breakdown, year, group, item, measure, value: out.append(["Accounts-check", year, breakdown, group, item, measure, value])
    register, adults = registers_2007(v)
    study, _ = tenths(v, 2007, dict(PUBLISHED, removed=True))
    for name, means in (("registers 2007, split among adults", [register[t][0] for t in TENTHS]), ("study 2007, each adult's own", study)):
        add(name, 2007, "bottom half", "share of net wealth", "percent", round(100 * sum(means[:5]) / sum(means), 2))
        for group, value in (("tenth 1", means[0]), ("tenth 10", means[9])):
            add(name, 2007, group, "share of net wealth", "percent", round(100 * value / sum(means), 2))
        add(name, 2007, "tenth 1", "net wealth", "mean per adult, SEK of 2025", round(means[0]))
    add("registers 2007, split among adults", 2007, "all", "adults", "number", round(adults))
    for year in (1999, 2007, 2020):
        n, mean = base(v, year)
        paid = pensions(v, year, CENTRAL)
        weight = np.mean([pension_share(v, year, f"p{p}") for p in percentiles_of("tenth 7")]) * mean[6]
        add("pensions placed", year, "tenth 7", "pensions against the share of assets times net wealth", "times", round(float(paid[6] / weight), 2))
        for g in (1, 5, 10):
            value = float((paid[9:] * n[9:]).sum() / n[9:].sum()) if g == 10 else float(paid[g - 1])
            add("pensions placed", year, f"tenth {g}", "pension wealth", "per adult, SEK of 2025", round(value))
    return out


def read_figures():
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return [r for r in list(csv.reader(f))[1:] if r[0] not in ("Accounts-check",)]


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
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        header = next(csv.reader(f))
    check = checks(read_tables(rows))
    with open(OUT / "figures.csv", "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([header, *rows, *check])
    for name, mine in (("adjustments.csv", adjustment_rows(rows)), ("standard_basis.csv", standard_rows(rows))):
        shared = OUT.parent / name
        table = list(csv.reader(open(shared, encoding="utf-8", newline="")))
        at = next((i for i, r in enumerate(table) if r[0] == "sweden"), len(table))
        rest = [r for r in table if r[0] != "sweden"]
        rest[at:at] = mine  # the rows stand where they stood
        with open(shared, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rest)
    for r in check:
        print(r[1], "|", r[2], "|", r[3], "|", r[4], "|", r[6])


if __name__ == "__main__":
    main()
