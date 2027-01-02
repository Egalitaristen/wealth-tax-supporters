"""Japan per adult, with its top, from inequality/japan/figures.csv (filled by scripts/dossier_japan.py).

The Statistics Bureau publishes households: mean assets and debts by tenth of net worth and for the richest 5% and 1%, where each group begins,
and how many households of each size and type each group holds.
1. Households are rebuilt as points from the group averages and limits, with a Pareto tail in the richest 1%.
2. Our standard: each group's life and other insurance savings come out; cars go in; the group's part of the consumer debt the survey misses and
   of the national tax arrears come off.
3. Each group's households are split among their adults. Those living alone, and one adult with children, count one; the others share the rest
   of the group's people of 20 and over (scripts/per_adult.py does the split).
4. The richest 1% is replaced by a Pareto tail that ends in Forbes' 50 richest: the survey stops far short of them. The survey alone and the
   survey with only the 50 added are kept beside it.

Run: python scripts/japan_tenths.py     rewrites inequality/japan/estimate.csv and top.csv, the check against the national accounts in
figures.csv, and Japan's rows of inequality/adjustments.csv and inequality/standard_basis.csv
"""
import csv
import functools
from pathlib import Path

import per_adult
from mexico_tenths import tail
from per_adult import np

OUT = Path(__file__).resolve().parent.parent / "inequality" / "japan"
YEAR = 2024
TENTHS = [f"tenth {t}" for t in range(1, 11)]
GROUPS = TENTHS[:9] + ["p90-95", "p95-99", "p99-100"]  # the household groups the distribution is rebuilt from
SHARES = [0.1] * 9 + [0.05, 0.04, 0.01]
TYPES = ("head under 65, living alone", "head under 65, one adult with children", "head under 65, two or more adults only",
         "head under 65, two or more adults with children", "head 65 or over, living alone", "head 65 or over, two or more members")
MEMBERS = (1, 2, 3, 4, 5, 6.4)  # "six or more" counted as 6.4
NATIONAL_TAX_SHARE = 0.38  # the part of national tax arrears owed by individuals, as elsewhere (../arrears.md)
CARS = {"deep": 100_000, "central": 320_000, "shallow": 720_000}  # yen a household: 25%, 40% and 60% own one worth 0.4, 0.8 or 1.2 million
CHILDREN = {"fewer": 0.8, "central": 1.0, "more": 1.2}  # times the children a family household holds
CENTRAL = dict(insurance=True, cars="central", debt=0.5, tax=0.5, children="central", couples=False, accounts=False)
PUBLISHED = dict(CENTRAL, insurance=False, cars=None, debt=0.0, tax=0.0)
# step -> (its central case, its deepest and shallowest, each changing one thing), in the order the steps are taken
STEPS = (("Cars added", "cars", (dict(cars="deep"), dict(cars="shallow"))),
         ("Consumer debt the survey misses", "debt", (dict(debt=1.0), dict(debt=0.0))),
         ("Unpaid national tax", "tax", (dict(tax=1.0), dict(tax=0.0))),
         ("Children counted more or fewer (range only)", "children", (dict(children="more"), dict(children="fewer"))))
COUPLES = "adults, couples only"  # the split WID's authors use: a couple shares, anyone else at home is not given a part
UNITS = ("adults", "households", COUPLES)
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (50_000_000, 100_000_000, 200_000_000, 500_000_000, 1_000_000_000, 5_000_000_000, 10_000_000_000, 50_000_000_000, 100_000_000_000)
SURVEY_REACHES = 500_000_000  # above this the survey has next to no households, so it is not shown alone
ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]
SOURCE = {"adults": "Survey, split among adults", "households": "Survey", COUPLES: "Survey, split within couples"}
REMOVED, LIST, FITTED = ("Life and other insurance savings taken out", "Forbes' 50 richest", "Fortunes between the survey and the list, fitted")
EVIDENCE = {"survey": "survey, fitted within its richest 1%", "list": "survey plus the Forbes 50", "fitted": "fitted",
            "mixed": "survey, with the richest 1% fitted"}
E_STAT = "https://www.e-stat.go.jp/stat-search?page=1&toukei=00200564"
BOJ = "https://www.stat-search.boj.or.jp/"
LIST_URL = "https://forbesjapan.com/articles/detail/71294"
NOTES = {
    "Cars added": ("assumption", "https://bsrweb.jp/article/287939",
                   "Cars are not in the survey's net worth. A quarter, 40% or 60% of households are taken to own one worth 0.4, 0.8 or 1.2 "
                   "million yen"),
    "Consumer debt the survey misses": ("sources", BOJ,
                                        "Lenders counted JPY 61tn of consumer and instalment credit, households report about half. The gap is "
                                        "shared as the survey's debt other than for homes is. The ends take all of it or none"),
    "Unpaid national tax": ("assumption", "https://www.yamada-partners.jp/tax-topics/r070901",
                            "JPY 971bn of national tax was overdue in March 2025; individuals are taken to owe 38%, spread evenly"),
    "Children counted more or fewer (range only)": ("assumption", "https://www.stat.go.jp/data/jinsui/2024np/index.html",
                                      "Households with children are taken to hold the country's people under 20. The ends give them a fifth "
                                      "more or fewer")}
LIST_NOTE = "The 50 on Forbes' 2024 list, JPY 31.1tn; no household survey reaches them"
FITTED_NOTE = ("The richest 1% of adults replaced by a Pareto curve that starts where the survey's does and has as many households above the "
               "smallest of the 50 as the list; it stands for the fortunes between the survey and the list")
REMOVED_WHAT = "life insurance and other insurance savings"


def read_tables(rows):
    return {(table, int(year), breakdown, group, item): float(value) for table, year, breakdown, group, item, _, value in rows}


def published(v, table, item):
    """One item for the twelve groups the distribution is rebuilt from, the richest two taken out of the published tenth and top groups."""
    of = lambda group: v[table, YEAR, "", group, item]
    tenth, five, one = of("tenth 10"), of("top 5%"), of("top 1%")
    return [of(t) for t in TENTHS[:9]] + [(0.1 * tenth - 0.05 * five) / 0.05, (0.05 * five - 0.01 * one) / 0.04, one]


def counted(v, item):
    """One count of households for the twelve groups."""
    of = lambda group: v["ESTAT-7-61", YEAR, "", group, item]
    return [of(t) for t in TENTHS[:9]] + [of("tenth 10") - of("top 5%"), of("top 5%") - of("top 1%"), of("top 1%")]


def households_in_all(v):
    return sum(v["ESTAT-7-61", YEAR, "", t, "households"] for t in TENTHS)


def adults_of(v, case):
    """For each of the twelve groups: the part of its households with one adult, and the adults in each of the others."""
    households = counted(v, "households")
    members = [sum(m * n for m, n in zip(MEMBERS, sizes)) for sizes in zip(*(
        counted(v, f"households of {m}{' or more' if m == 6 else ''}") for m in range(1, 7)))]
    alone = [a + b for a, b in zip(counted(v, TYPES[0]), counted(v, TYPES[4]))]
    one_with_children = counted(v, TYPES[1])
    family = [a + b for a, b in zip(one_with_children, counted(v, TYPES[3]))]
    young = (v["Population-2024", YEAR, "", "all", "under 15"] + v["Population-2024", YEAR, "", "all", "15 to 19, Japanese nationals"]) \
        / v["Population-2024", YEAR, "", "all", "population"]
    children = CHILDREN[case["children"]] * young * sum(members) / sum(family)  # in each family household
    out = []
    for h, people, single, lone, with_children in zip(households, members, alone, one_with_children, family):
        one = single + lone
        more = (people - children * with_children - one) / (h - one)
        out.append((one / h, 2.0 if case["couples"] else more))
    return out


def scales(v):
    """What the Bank of Japan counts over what the survey records: (deposits, securities and shares)."""
    boj = lambda item: v["BOJ-FF-assets", YEAR, "", "all", item] * 1e8
    households = households_in_all(v)
    surveyed = lambda item: v["ESTAT-7-82", YEAR, "", "all", item] * 1000 * households
    securities = boj("financial assets, total") - sum(boj(x) for x in ("currency and deposits", "insurance, pension and guarantees",
                                                                       "deposits money", "trade credits", "others", "derivatives and stock options"))
    return boj("currency and deposits") / surveyed("deposits"), securities / surveyed("securities")


def moved(v, case):
    """How much each group's average household moves from the published one, yen."""
    item = lambda name: [1000 * x for x in published(v, "ESTAT-7-82", name)]
    households = households_in_all(v)
    each = [s * households for s in SHARES]
    out = [0.0] * 12
    if case["insurance"]:
        out = [o - x for o, x in zip(out, item("life and other insurance"))]
    if case["cars"]:
        out = [o + CARS[case["cars"]] for o in out]
    if case["debt"]:
        lenders = 1e8 * sum(v["BOJ-FF", YEAR, "", "all", i] for i in ("consumer credit, private lenders",
                                                                      "instalment credit outside consumer credit"))
        plain = [a + b for a, b in zip(item("other debt"), item("instalment debt"))]
        surveyed = sum(p * n for p, n in zip(plain, each))
        out = [o - case["debt"] * (lenders - surveyed) * p / surveyed for o, p in zip(out, plain)]
    if case["tax"]:
        owed = v["NTA-arrears", 2025, "", "all", "national tax arrears at 31 March"] * 1e9 * NATIONAL_TAX_SHARE
        out = [o - case["tax"] * owed / households for o in out]
    if case["accounts"]:
        deposits, securities = scales(v)
        out = [o + (deposits - 1) * a + (securities - 1) * b for o, a, b in zip(out, item("deposits"), item("securities"))]
    return out


def brackets(v, case):
    """The household groups as (from share, to share, average, lower limit, upper limit), in yen."""
    shift = moved(v, case)
    mean = [1000 * m + s for m, s in zip(published(v, "ESTAT-7-82", "net worth"), shift)]
    at = lambda group, item: 10_000 * v["ESTAT-7-64", YEAR, "", group, item]
    limit = [at(t, "ends at") for t in TENTHS[:9]] + [at("top 5%", "begins at"), at("top 1%", "begins at")]
    limit = [x + (shift[i] + shift[i + 1]) / 2 for i, x in enumerate(limit)]
    out, start = [], 0.0
    for i, (m, share) in enumerate(zip(mean, SHARES)):
        low = limit[i - 1] if i else None
        high = limit[i] if i < len(limit) else None
        if low is not None and high is not None:
            m = min(max(m, low + 0.01 * (high - low)), high - 0.01 * (high - low))
        out.append((start, min(start + share, 1.0), m, low, high))
        start += share
    return out


@functools.lru_cache(maxsize=64)
def _model(key, case):
    v, case = dict(key), dict(case)
    wealth, weight = per_adult.households(brackets(v, case), households_in_all(v))
    edges = np.cumsum(SHARES)
    group = np.minimum(np.searchsorted(edges, (np.cumsum(weight) - weight / 2) / weight.sum()), 11)
    adults = adults_of(v, case)
    one = np.array([adults[g][0] for g in group])
    placed = np.stack([weight * one, weight * (1 - one)], axis=1)
    per_type = np.stack([np.ones(len(group)), np.array([adults[g][1] for g in group])], axis=1)
    split = per_adult.adults(wealth, placed, ["one adult", "more"], per_type)
    couples = per_adult.adults(wealth, placed, ["one adult", "more"], np.stack([np.ones(len(group)), np.full(len(group), 2.0)], axis=1))
    return {"households": (wealth, weight), "adults": split, COUPLES: couples}


def model(v, case):
    """{unit: (values poorest first, units at each)} for one case."""
    keep = ("ESTAT-7-82", "ESTAT-7-64", "ESTAT-7-61", "BOJ-FF", "BOJ-FF-assets", "NTA-arrears", "Population-2024")
    return _model(tuple(sorted((k, x) for k, x in v.items() if k[0] in keep)), tuple(sorted(case.items())))


def listed(v, unit):
    """(units, yen, yen a unit from which one is on the list): each entry as one household of two adults."""
    dollars = v["Forbes-2024", 2024, "", "all", "net worth in dollars"] * 1e9
    wealth = v["Forbes-2024", 2024, "", "all", "net worth"] * 1e9
    entries = v["Forbes-2024", 2024, "", "all", "entries"]
    smallest = v["Forbes-2024", 2024, "", "all", "smallest entry"] * 1e6 * wealth / dollars
    each = 1 if unit == "households" else 2
    return entries * each, wealth, smallest / each


def fitted(v, x, n, unit):
    """The distribution with its richest 1% replaced by the tail up to the list: (values, units, the wealth the tail adds, the list's)."""
    people = n.sum()
    top = 0.01 * people
    below = np.clip((people - top) - (np.cumsum(n) - n), 0, n)
    survey_top = float((x * (n - below)).sum())
    start = float(x[np.searchsorted(np.cumsum(n), people - top)])
    number, wealth, line = listed(v, unit)
    points, counts, _ = tail(start, top, number, wealth, line)
    keep = below > 0
    return (np.concatenate([x[keep], points]), np.concatenate([below[keep], counts]),
            float((points * counts).sum()) - survey_top, wealth)


def tenths(values, number):
    s = per_adult.summary(values, number)
    return [s[t][1] for t in TENTHS], number.sum() / 10


@functools.lru_cache(maxsize=2)
def _work(rows):
    v = read_tables(rows)
    estimate, top, standard, adjustments, by_year = [], [], [], [], {}
    for unit in UNITS:
        of = lambda case: tenths(*model(v, case)[unit])
        source, each = of(PUBLISHED)
        case = dict(PUBLISHED, insurance=True)
        removed = of(case)[0]
        path, before = [], removed
        for label, key, _ in STEPS:  # each step on top of the ones before it
            case = dict(case, **{key: CENTRAL[key]})
            after = of(case)[0]
            path.append((label, [a - b for a, b in zip(after, before)]))
            before = after
        central = before
        ends = {label: [[o - c for o, c in zip(of(dict(CENTRAL, **change))[0], central)] for change in changes] for label, _, changes in STEPS}
        x, n = model(v, CENTRAL)[unit]
        fx, fn, added, wealth = fitted(v, x, n, unit)
        lists, between = [0.0] * 9 + [wealth / each], [0.0] * 9 + [(added - wealth) / each]
        full = [c + a + b for c, a, b in zip(central, lists, between)]
        deep = [f + sum(min(0, *(e[i] for e in ends[label])) for label, _, _ in STEPS) for i, f in enumerate(full)]
        shallow = [f + sum(max(0, *(e[i] for e in ends[label])) for label, _, _ in STEPS) for i, f in enumerate(full)]
        if unit == "adults":
            s = per_adult.summary(*model(v, PUBLISHED)[unit])
            by_year[YEAR] = [(each, s[t][1], s[t][0]) for t in TENTHS]
            standard = [["japan", YEAR, t, round(source[t - 1] - removed[t - 1]), REMOVED_WHAT] for t in range(1, 11)]
        for i, g in enumerate(TENTHS):
            def amount(step, d, c, s):
                estimate.append((YEAR, unit, g, "amount", step, round(d), round(c), round(s)))

            amount(SOURCE[unit], source[i], source[i], source[i])
            amount(REMOVED, *[removed[i] - source[i]] * 3)
            for label, change in path:
                low, high = min(0, *(e[i] for e in ends[label])), max(0, *(e[i] for e in ends[label]))
                amount(label, change[i] + low, change[i], change[i] + high)
            if i == 9:
                amount(LIST, *[lists[i]] * 3)
                amount(FITTED, *[between[i]] * 3)
            amount("Our estimate", deep[i], full[i], shallow[i])
            share = lambda value: round(100 * value / (sum(full) + value - full[i]), 3)
            estimate.append((YEAR, unit, g, "percent of all net wealth", "Our estimate", share(deep[i]), share(full[i]), share(shallow[i])))

        if unit == "adults":  # what the steps and the top move, as the page shows them
            for t in range(1, 11):
                for label, change in path:
                    low, high = min(0, *(e[t - 1] for e in ends[label])), max(0, *(e[t - 1] for e in ends[label]))
                    bn = lambda yen: round(-yen * each / 1e9, 1)
                    basis, url, note = NOTES[label]
                    adjustments.append(["japan", YEAR, label, t, bn(change[t - 1] + high), bn(change[t - 1]), bn(change[t - 1] + low), 1, 1, 1,
                                        basis, url, note])
            for label, yen, basis, note in ((LIST, wealth, "sources", LIST_NOTE), (FITTED, added - wealth, "assumption", FITTED_NOTE)):
                bn = round(-yen / 1e9, 1)
                adjustments.append(["japan", YEAR, label, 10, bn, bn, bn, 1, 1, 1, basis, LIST_URL, note])
        if unit == COUPLES:  # shown by tenth only, for the comparison with WID
            continue

        def row(kind, name, case_, units, excess="", share="", begins="", evidence=""):
            top.append(dict(year=YEAR, unit=unit, kind=kind, name=name, case=case_, units_above=round(float(units)), excess=excess,
                            share_pct=share, begins_at=begins, records="", evidence=evidence))

        total = float((x * n).sum())
        number, worth, _ = listed(v, unit)
        cases = [("low", x, n, EVIDENCE["survey"], total), ("central", fx, fn, EVIDENCE["fitted"], float((fx * fn).sum())),
                 ("list", np.append(x, worth / number), np.append(n, number), EVIDENCE["list"], total + worth)]
        for case_, values, count, evidence, whole in cases:
            order = np.argsort(values, kind="stable")
            values, count = values[order], count[order]
            for name, fraction in TOPS.items():
                if case_ != "central" and fraction < 0.01:
                    continue
                held, lowest = per_adult.between(values, count, [1 - fraction, 1.0])
                how = "survey group published by the Statistics Bureau" if case_ == "low" and unit == "households" else evidence
                if case_ == "central" and fraction >= 0.01:
                    how = EVIDENCE["mixed"]
                row("group", name, case_, n.sum() * fraction, share=round(100 * float(held[0]) / whole, 2), begins=round(float(lowest[0])),
                    evidence=how)
            for line in LINES:
                over, excess = per_adult.above(values, count, line)
                if over >= 10 and (case_ == "central" or line <= SURVEY_REACHES):
                    inside = case_ == "central" and line < float(x[np.searchsorted(np.cumsum(n), 0.99 * n.sum())])  # below the fitted part
                    row("amount", str(line), case_, over, excess=round(float(excess)), evidence=EVIDENCE["mixed"] if inside else evidence)
    return estimate, top, by_year, standard, adjustments


def work(rows):
    return _work(tuple(tuple(r) for r in rows))


def results(rows):
    """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
    adults as (adults, mean, share of all net wealth), as the survey counts wealth})."""
    estimate, top, by_year, _, _ = work(rows)
    return estimate, top, by_year


def adjustment_rows(rows):
    """Japan's rows of inequality/adjustments.csv."""
    return work(rows)[4]


def standard_rows(rows):
    """Japan's rows of inequality/standard_basis.csv: the insurance savings that come out of each tenth of adults."""
    return work(rows)[3]


def accounts_check(v):
    """The shares with and without scaling deposits and securities to the Bank of Japan's totals, the top fitted in both."""
    out = []
    deposits, securities = scales(v)
    add = lambda breakdown, group, item, measure, value: out.append(["Accounts-check", YEAR, breakdown, group, item, measure, value])
    add("", "all", "deposits the flow of funds counts for each yen surveyed", "times", round(deposits, 2))
    add("", "all", "securities and shares the flow of funds counts for each yen surveyed", "times", round(securities, 2))
    for name, case in (("ours", CENTRAL), ("scaled to the flow of funds", dict(CENTRAL, accounts=True))):
        x, n = model(v, case)["adults"]
        fx, fn, _, _ = fitted(v, x, n, "adults")
        s, plain = per_adult.summary(fx, fn), per_adult.summary(x, n)
        add(name, "all", "net wealth", "billion yen", round(float((fx * fn).sum()) / 1e9))
        for group, value in (("tenth 1", s["tenth 1"][0]), ("bottom half", s["bottom half"][0]), ("top 10%", s["tenth 10"][0]),
                             ("top 1%", s["top 1%"][0]), ("top 1%, before the top is fitted", plain["top 1%"][0])):
            add(name, group, "share of net wealth", "percent", round(float(value), 2))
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
    check = accounts_check(read_tables(rows))
    with open(OUT / "figures.csv", "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([header, *rows, *check])
    for name, mine in (("adjustments.csv", adjustment_rows(rows)), ("standard_basis.csv", standard_rows(rows))):
        shared = OUT.parent / name
        table = list(csv.reader(open(shared, encoding="utf-8", newline="")))
        at = next((i for i, r in enumerate(table) if r[0] == "japan"), len(table))
        rest = [r for r in table if r[0] != "japan"]
        rest[at:at] = mine  # the rows stand where they stood
        with open(shared, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rest)
    for r in check:
        print(r[2], "|", r[3], "|", r[4], "|", r[6])


if __name__ == "__main__":
    main()
