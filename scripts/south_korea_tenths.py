"""Korea per adult, with its top, from inequality/south-korea/figures.csv (filled by scripts/dossier_south_korea.py).

The Survey of Household Finances and Living Conditions publishes households: the mean of each net worth tenth and where it ends, households by
band of net worth, what each net worth fifth owns and owes, and households by number of members.
1. Households are rebuilt as points from the tenths' averages and limits. The poorest tenth is cut at zero, where the bands say the households in
   net debt end. The richest 1% gets a Pareto tail from the threshold and average NH Investment & Securities read off the 2025 survey's records,
   grown as the richest tenth's average grew to 2026.
2. Our standard: savings-type insurance and pensions and valuables come out, by fifth (both as assumed shares); the fifth's part of the household
   loans the survey misses and of the overdue tax come off.
3. How many households of each size each fifth holds is not published. It is the most even fit to the published share of households of each size
   and the average number of members of each fifth. Members beyond the second are part children, as many as the country has; the rest are the
   adults who share the household's wealth (scripts/per_adult.py does the split).
4. The richest 1% is replaced by a Pareto tail that ends in Forbes' 50 richest: the survey stops far short of them. The survey alone and the
   survey with only the 50 added are kept beside it.

Run: python scripts/south_korea_tenths.py     rewrites inequality/south-korea/estimate.csv and top.csv, the check against the national accounts
in figures.csv, and Korea's rows of inequality/adjustments.csv and inequality/standard_basis.csv
"""
import csv
import functools
import math
from pathlib import Path

import per_adult
from mexico_tenths import tail
from per_adult import np

OUT = Path(__file__).resolve().parent.parent / "inequality" / "south-korea"
YEAR = 2026
TENTHS = [f"tenth {t}" for t in range(1, 11)]
FIFTHS = [f"fifth {q}" for q in range(1, 6)]
SIZES = ("1 person", "2 persons", "3 persons", "4 persons", "5 or more persons")
MEMBERS = (1, 2, 3, 4, 5.161)
UNIT = "mean per household, 10,000 won"
INSURANCE = 0.266  # insurance and pension reserves' part of households' financial assets, taken to be the same of the survey's savings
VALUABLES = 0.1  # the part of "other physical assets" (cars, business equipment, memberships, valuables) taken to be valuables and goods
TAX_SHARE = 0.38  # the part of national and local tax arrears owed by individuals, as elsewhere (../arrears.md)
CHILDREN = {"fewer": 0.8, "central": 1.0, "more": 1.2}  # times the children the larger households hold
CENTRAL = dict(insurance=1.0, valuables=1.0, debt=0.5, tax=0.5, children="central", couples=False, accounts=False)
PUBLISHED = dict(CENTRAL, insurance=0.0, valuables=0.0, debt=0.0, tax=0.0)
REMOVED, LIST, FITTED = ("Insurance savings and valuables taken out", "Forbes' 50 richest", "Fortunes between the survey and the list, fitted")
# step -> (its central case, its deepest and shallowest, each changing one thing), in the order the steps are taken
STEPS = (("Insurance and valuables shares tried higher and lower (range only)", "insurance",
          (dict(insurance=2.0, valuables=2.5), dict(insurance=0.0, valuables=0.0))),
         ("Household loans the survey misses", "debt", (dict(debt=1.0), dict(debt=0.0))),
         ("Unpaid national and local tax", "tax", (dict(tax=1.0), dict(tax=0.0))),
         ("Children counted more or fewer (range only)", "children", (dict(children="more"), dict(children="fewer"))))
COUPLES = "adults, couples only"  # the split WID's authors use: a couple shares, anyone else at home is not given a part
UNITS = ("adults", "households", COUPLES)
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (500_000_000, 1_000_000_000, 2_000_000_000, 5_000_000_000, 10_000_000_000, 50_000_000_000, 100_000_000_000, 500_000_000_000,
         1_000_000_000_000)
SURVEY_REACHES = 5_000_000_000  # above this the survey's curve has next to no households, so it is not shown alone
ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]
SOURCE = {"adults": "Survey, split among adults", "households": "Survey", COUPLES: "Survey, split within couples"}
EVIDENCE = {"survey": "survey, its richest 1% as read off the records", "list": "survey plus the Forbes 50", "fitted": "fitted",
            "mixed": "survey, with the richest 1% fitted"}
RELEASE = "https://mods.go.kr/board.es?mid=a10301040100&bid=215&act=view&list_no=448199"
FUNDS = "https://en.fnnews.com/news/202604090947275794"
ARREARS = "https://www.kyongbuk.co.kr/news/articleView.html?idxno=4084959"
CREDIT = "https://www.koreatimes.co.kr/economy/20260519/household-credit-rises-for-8th-quarter-in-q1-amid-tighter-lending-regulations"
AGES = "https://kosis.kr/statHtml/statHtml.do?orgId=101&tblId=DT_1BPA001"
LIST_URL = "https://www.forbes.com.tr/ekonomi/guney-kore-nin-en-zengin-50-kisisi"
NOTES = {
    "Insurance and valuables shares tried higher and lower (range only)": (
        "assumption", FUNDS, "Neither is published apart. The central case takes out 26.6% of savings and a tenth of other physical assets; the "
                             "ends take out none, or twice the insurance share and a quarter of the other physical assets"),
    "Household loans the survey misses": ("sources", CREDIT, "Lenders had lent households KRW 1,866tn, households report 1,584tn. The gap is "
                                          "shared as the survey's loans are. The ends take all of it or none"),
    "Unpaid national and local tax": ("assumption", ARREARS, "KRW 33.6tn of national and local tax was overdue; individuals are taken to owe "
                                      "38%, spread evenly"),
    "Children counted more or fewer (range only)": ("assumption", AGES, "Households of three or more are taken to hold the country's people "
                                                    "under 20. The ends give them a fifth more or fewer")}
LIST_NOTE = "The 50 on Forbes' April 2026 list, USD 175bn (KRW 259tn); no household survey reaches them"
FITTED_NOTE = ("The richest 1% of adults replaced by a Pareto curve that starts where the survey's does and has as many households above the "
               "smallest of the 50 as the list; it stands for the fortunes between the survey and the list")
REMOVED_WHAT = "savings-type insurance and pensions (an assumed share of savings) and valuables (an assumed tenth of other physical assets)"


def read_tables(rows):
    return {(table, int(year), breakdown, group, item, measure): float(value)
            for table, year, breakdown, group, item, measure, value in rows}


def owned(v, group, item):
    """A fifth's (or all households') mean, won a household."""
    return 1e4 * v["MODS-appendix", YEAR, "", group, item, UNIT]


def households_in_all(v):
    return v["Households", 2027, "", "all", "projected households", "households"] / (
        1 + v["Households", 2027, "", "all", "growth from 2026", "percent"] / 100)


def young(v):
    """The part of the population under 20."""
    of = lambda age: v["KOSIS-population", YEAR, "", age, "population", "number"]
    return sum(of(a) for a in ("0 to 4", "5 to 9", "10 to 14", "15 to 19")) / of("all ages")


def sizes_by_fifth(v):
    """The share of each fifth's households that has one, two ... members: p(size | fifth) = a(size) * exp(b(fifth) * members), with a set so the
    sizes have their published shares and b so each fifth has its published average."""
    members = np.array(MEMBERS, dtype=float)
    share = np.array([v["MODS-appendix", YEAR, "", s, "households", "percent of households"] for s in SIZES])
    share /= share.sum()
    mean = np.array([v["MODS-appendix", YEAR, "", f, "members", "per household"] for f in FIFTHS])
    mean *= float(share @ members) / mean.mean()  # the published averages are rounded apart by a few thousandths
    a = share.copy()
    for _ in range(500):
        p = []
        for target in mean:
            low, high = -30.0, 30.0
            for _ in range(80):
                b = (low + high) / 2
                q = a * np.exp(b * (members - members.mean()))
                q /= q.sum()
                low, high = (b, high) if q @ members < target else (low, b)
            p.append(q)
        p = np.array(p)
        if np.abs(p.mean(axis=0) - share).max() < 1e-9:
            break
        a *= share / p.mean(axis=0)
        a /= a.sum()
    return p, share


def adults_by_size(v, case):
    """The adults in a household of each size: the country's people under 20 are shared among the households of three or more, one part for each
    member beyond the second."""
    members = np.array(MEMBERS, dtype=float)
    if case["couples"]:
        return np.minimum(members, 2.0)
    _, share = sizes_by_fifth(v)
    beyond = np.maximum(members - 2, 0)
    each = young(v) * float(share @ members) / float(share @ beyond)
    return members - CHILDREN[case["children"]] * each * beyond


def moved(v, case):
    """How much the average household of each tenth moves from the published one, won."""
    number = households_in_all(v)
    item = lambda name: np.array([owned(v, f, name) for f in FIFTHS])
    out = np.zeros(5)
    out -= case["insurance"] * INSURANCE * item("savings")
    out -= case["valuables"] * VALUABLES * item("other physical assets")
    if case["debt"]:
        loans = item("financial debt")
        surveyed = owned(v, "all", "financial debt") * number
        gap = v["BOK-credit", 2026, "", "all", "household loans at 31 March, sales credit left out", "trillion won"] * 1e12 - surveyed
        out -= case["debt"] * gap * loans / loans.sum() / (number / 5)
    if case["tax"]:
        overdue = (v["NTS-arrears", 2025, "", "all", "national tax arrears being collected", "billion won"]
                   + v["MOIS-arrears", 2025, "", "all", "local tax arrears", "billion won"]) * 1e9
        out -= case["tax"] * TAX_SHARE * overdue / number
    if case["accounts"]:
        out += (scale(v) - 1) * (1 - INSURANCE) * item("savings")
    return np.repeat(out, 2)


def scale(v):
    """What the Bank of Korea counts as households' deposits, shares and bonds over what the survey records as savings, insurance out of both."""
    funds = lambda item: v["BOK-funds", 2025, "", "all", f"{item}, share of financial assets", "percent"] / 100
    counted = 1e12 * v["BOK-funds", 2025, "", "all", "financial assets of households and non-profit bodies", "trillion won"] * (
        funds("deposits") + funds("equity and investment funds") + funds("bonds"))
    return counted / ((1 - INSURANCE) * owned(v, "all", "savings") * households_in_all(v))


def brackets(v, case):
    """The household groups as (from share, to share, average, lower limit, upper limit), in won."""
    shift = moved(v, case)
    mean = [1e4 * v["KOSIS-tenths", YEAR, "", t, "net worth", UNIT] for t in TENTHS]
    limit = [1e4 * v["KOSIS-limits", YEAR, "", t, "net worth", "ends at, 10,000 won"] for t in TENTHS[:9]]
    band = lambda name: v["MODS-report", YEAR, "", name, "households", "percent"] / 100
    indebted, deep = band("below -100m won") + band("-100m to 0"), band("below -100m won")
    # below zero the households thin out as an exponential tail, set so the band below -100m won holds what it does
    below = -1e8 / math.log(indebted / deep)
    above = (0.1 * mean[0] - indebted * below) / (0.1 - indebted)
    out = [(0.0, indebted, below + shift[0], None, shift[0]),
           (indebted, 0.1, above + shift[0], shift[0], limit[0] + (shift[0] + shift[1]) / 2)]
    for i in range(1, 9):
        low = limit[i - 1] + (shift[i - 1] + shift[i]) / 2
        high = limit[i] + (shift[i] + shift[i + 1]) / 2
        m = min(max(mean[i] + shift[i], low + 0.01 * (high - low)), high - 0.01 * (high - low))
        out.append((0.1 * i, 0.1 * (i + 1), m, low, high))
    # the richest tenth: its richest 1% from the reading of the records, the rest what is left of the tenth's average
    start, average = richest(v)
    low = limit[8] + (shift[8] + shift[9]) / 2
    out.append((0.9, 0.99, (10 * mean[9] - average) / 9 + shift[9], low, start + shift[9]))
    out.append((0.99, 1.0, average + shift[9], start + shift[9], None))
    return out


def richest(v):
    """Where the richest 1% of households begins and what it averages in 2026, won: NH's figures for 2025, grown as the richest tenth's average."""
    share = v["MODS-report", 2025, "", "tenth 10", "net worth", "share, percent"] / 100
    before = 10 * share * v["MODS-appendix", 2025, "", "all", "net worth", UNIT]
    grown = v["KOSIS-tenths", YEAR, "", "tenth 10", "net worth", UNIT] / before
    of = lambda measure: 1e4 * grown * v["NH-2025", 2025, "", "top 1%", "net worth", f"{measure}, 10,000 won"]
    return of("begins at"), of("mean per household")


@functools.lru_cache(maxsize=64)
def _model(key, case):
    v, case = dict(key), dict(case)
    wealth, weight = per_adult.households(brackets(v, case), households_in_all(v))
    rank = (np.cumsum(weight) - weight / 2) / weight.sum()
    p, _ = sizes_by_fifth(v)
    placed = weight[:, None] * p[np.minimum((rank * 5).astype(int), 4)]
    names = list(SIZES)
    of = lambda adults: per_adult.adults(wealth, placed, names, np.tile(adults, (len(wealth), 1)))
    return {"households": (wealth, weight), "adults": of(adults_by_size(v, case)), COUPLES: of(adults_by_size(v, dict(case, couples=True)))}


def model(v, case):
    """{unit: (values poorest first, units at each)} for one case."""
    return _model(tuple(sorted(v.items())), tuple(sorted(case.items())))


def listed(v, unit):
    """(units, won, won a unit from which one is on the list): each entry as one household of two adults."""
    of = lambda item, measure: v["Forbes-2026", 2026, "", "all", item, measure]
    rate = of("exchange rate", "won per dollar")
    wealth = of("net worth in dollars", "billion dollars") * 1e9 * rate
    smallest = of("smallest entry", "billion dollars") * 1e9 * rate
    each = 1 if unit == "households" else 2
    return of("entries", "number") * each, wealth, smallest / each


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
        case = dict(PUBLISHED, insurance=CENTRAL["insurance"], valuables=CENTRAL["valuables"])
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
            standard = [["south-korea", YEAR, t, round(source[t - 1] - removed[t - 1]), REMOVED_WHAT] for t in range(1, 11)]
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
                    bn = lambda won: round(-won * each / 1e9, 1)
                    basis, url, note = NOTES[label]
                    adjustments.append(["south-korea", YEAR, label, t, bn(change[t - 1] + high), bn(change[t - 1]), bn(change[t - 1] + low),
                                        1, 1, 1, basis, url, note])
            for label, won, basis, note in ((LIST, wealth, "sources", LIST_NOTE), (FITTED, added - wealth, "assumption", FITTED_NOTE)):
                bn = round(-won / 1e9, 1)
                adjustments.append(["south-korea", YEAR, label, 10, bn, bn, bn, 1, 1, 1, basis, LIST_URL, note])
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
                how = EVIDENCE["mixed"] if case_ == "central" and fraction >= 0.01 else evidence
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
    """Korea's rows of inequality/adjustments.csv."""
    return work(rows)[4]


def standard_rows(rows):
    """Korea's rows of inequality/standard_basis.csv: the insurance savings and valuables that come out of each tenth of adults."""
    return work(rows)[3]


def checks(v):
    """How the rebuilt households compare with what is published, and the shares with savings scaled to the Bank of Korea's totals."""
    out = []
    add = lambda breakdown, group, item, measure, value: out.append(["Accounts-check", YEAR, breakdown, group, item, measure, value])
    x, n = model(v, PUBLISHED)["households"]
    for name, line in (("below zero", 0), ("below 100m won", 1e8), ("below 300m won", 3e8), ("1,000m won or more", 1e9)):
        part = float(n[x >= line].sum() if "more" in name else n[x < line].sum()) / n.sum()
        add("the rebuilt households", name, "households", "percent", round(100 * part, 1))
    start = float(x[np.searchsorted(np.cumsum(n), 0.999 * n.sum())])
    add("the rebuilt households", "top 0.1%", "begins at", "10,000 won", round(start / 1e4))
    s = per_adult.summary(x, n)
    add("the rebuilt households", "top 1%", "share of net wealth", "percent", round(float(s["top 1%"][0]), 1))
    for t in TENTHS:
        add("the rebuilt households", t, "share of net wealth", "percent", round(float(s[t][0]), 1))
    p, share = sizes_by_fifth(v)
    for q, fifth in enumerate(FIFTHS):
        add("fitted household sizes", fifth, "households of one member", "percent", round(100 * float(p[q][0]), 1))
    for size, adults in zip(SIZES, adults_by_size(v, CENTRAL)):
        add("fitted household sizes", size, "adults in a household", "number", round(float(adults), 2))
    add("", "all", "adults", "number", round(float(model(v, CENTRAL)["adults"][1].sum())))
    add("", "all", "savings the flow of funds counts for each won surveyed, insurance out", "times", round(float(scale(v)), 2))
    for name, case in (("ours", CENTRAL), ("scaled to the flow of funds", dict(CENTRAL, accounts=True))):
        x, n = model(v, case)["adults"]
        fx, fn, _, _ = fitted(v, x, n, "adults")
        s, plain = per_adult.summary(fx, fn), per_adult.summary(x, n)
        add(name, "all", "net wealth", "billion won", round(float((fx * fn).sum()) / 1e9))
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
    check = checks(read_tables(rows))
    with open(OUT / "figures.csv", "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([header, *rows, *check])
    for name, mine in (("adjustments.csv", adjustment_rows(rows)), ("standard_basis.csv", standard_rows(rows))):
        shared = OUT.parent / name
        table = list(csv.reader(open(shared, encoding="utf-8", newline="")))
        at = next((i for i, r in enumerate(table) if r[0] == "south-korea"), len(table))
        rest = [r for r in table if r[0] != "south-korea"]
        rest[at:at] = mine  # the rows stand where they stood
        with open(shared, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rest)
    for r in check:
        print(r[2], "|", r[3], "|", r[4], "|", r[6])


if __name__ == "__main__":
    main()
