"""Finland per adult, with its top, from inequality/finland/figures.csv (filled by scripts/dossier_finland.py).

Statistics Finland publishes households: their wealth by tenth and the top two twentieths, and each type of household's number and quarter points.
1. Households are rebuilt as points from the group averages and limits, with a Pareto tail in the richest twentieth.
2. The types are placed on them by their quarter points, and each household is split among its adults (scripts/per_adult.py).
3. Our standard leaves out voluntary pensions and savings insurance: each household tenth's is taken out before the split.
4. In 2023 the richest 1% is replaced by a Pareto tail that ends in the Finnish billionaires of the Forbes list: the survey stops far short of
   them. The survey alone and the survey with only the billionaires added are kept beside it.
5. Income tax owed and unpaid is taken off the two poorest tenths.

Run: python scripts/finland_tenths.py     rewrites inequality/finland/estimate.csv and top.csv and Finland's rows of inequality/adjustments.csv and
inequality/standard_basis.csv
"""
import csv
import functools
from pathlib import Path

import per_adult
from mexico_tenths import tail
from per_adult import np

OUT = Path(__file__).resolve().parent.parent / "inequality" / "finland"
TENTHS = [f"tenth {t}" for t in range(1, 11)]
GROUPS = TENTHS[:9] + ["p91-95", "p96-100"]  # the household groups the distribution is rebuilt from
SHARES = [0.1] * 9 + [0.05, 0.05]
TYPES = {"one person under 35": 1, "one person 35-64": 1, "one person 65 and over": 1, "couple without children under 35": 2,
         "couple without children 35-64": 2, "couple without children 65 and over": 2, "couple, all children under 7": 2,
         "couple, youngest child under 7": 2, "couple, youngest child 7-12": 2, "couple, youngest child 13-17": 2, "other households": 1}
OPEN = ("couple, youngest child 13-17", "other households")  # where further adults at home are
PENSIONS = ("7. Individual private pension wealth", "8. Savings and investment insurance policies")
VEHICLES = ("2. Vehicles",)
# the survey's assets and debts, and the parts of the households' balance sheet each is scaled to
ACCOUNTS = (("real assets", ("1. Housing wealth, total", "3. Forest, farmland and business wealth"), ("non-financial assets",), 1),
            ("deposits", ("4. Deposits",), ("cash and deposits",), 1),
            ("listed shares and funds", ("5. Listed shares and mutual funds",), ("listed shares", "mutual funds"), 1),
            ("unlisted shares", ("6. Unlisted shares",), ("unlisted shares", "other equity"), 1),
            ("pensions and insurance", PENSIONS, ("life insurance and annuities", "pension entitlements"), 1),
            ("other financial assets", ("9. Other financial assets",), ("debt securities", "other financial assets"), 1),
            ("debts", ("10. Debt, total",), ("loans",), -1))
RECIPE_YEARS = (2009, 2013, 2016)  # the survey years WID's authors had that the accounts table covers
RECIPE = ("the survey, per household, as published", "split within couples only, as WID's authors do", "and vehicles left out",
          "and each kind of asset scaled to the national accounts")
COUPLES = "adults, couples only"  # the split WID's authors use: a couple shares, anyone else at home is not given a part
UNITS = ("adults", "households", COUPLES)
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (500_000, 1_000_000, 2_000_000, 5_000_000, 10_000_000, 50_000_000, 100_000_000, 500_000_000, 1_000_000_000)
SURVEY_REACHES = 10_000_000  # above this the survey has next to no households, so it is not shown alone
ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]
SOURCE = {"adults": "Statistics Finland, split among adults", "households": "Statistics Finland",
          COUPLES: "Statistics Finland, split within couples"}
REMOVED, LIST, FITTED, TAX = ("Voluntary pensions and savings insurance taken out", "Billionaires on the Forbes list",
                              "Fortunes between the survey and the list, fitted", "Unpaid income tax")
EVIDENCE = {"survey": "survey, fitted within the richest 5%", "list": "survey plus the Forbes billionaires", "fitted": "fitted"}
TAX_URL = ("https://www.vero.fi/tietoa-verohallinnosta/uutishuone/lehdist%C3%B6tiedotteet/2024/verovelka-kasvoi-maltillisesti-vuonna-2023--"
           "maksuj%C3%A4rjestelyit%C3%A4-tehtiin-enn%C3%A4tysm%C3%A4%C3%A4r%C3%A4/")
TAX_NOTE = ("Individuals owed EUR 1.3bn of income tax at the end of 2023; other taxes they owe are not in that figure. The survey's debts are "
            "loans. Nothing says who owes it, so every household gets the average")
LIST_URL = "https://www.taloustaito.fi/Rahat/tassa-ovat-maailman-rikkaimmat-sijoittajat--ja-nain-he-ovat-tehneet-rahansa/"
STANDARD_WHAT = "individual pensions and savings insurance"


def read_tables(rows):
    return {(table, int(year), breakdown, group, item): float(value) for table, year, breakdown, group, item, _, value in rows}


def years(v):
    return sorted({k[1] for k in v if k[0] == "152a" and k[3] == "p96-100" and k[4] == "mean"})


def part(v, year, group, items):
    return sum(v.get(("151v", year, "by net wealth tenth", group, i), 0) for i in items)


def factors(v, year):
    """For each kind of asset and debt, the households' balance sheet over the survey's total."""
    out = {}
    for name, items, accounts, _ in ACCOUNTS:
        surveyed = sum(part(v, year, t, items) * v["151v", year, "by net wealth tenth", t, "households"] for t in TENTHS)
        booked = 0
        for account in accounts:
            side = "debts" if name == "debts" else "assets"
            table = "11zx" if account == "non-financial assets" else "11qp"
            booked += v[table, year, "households' balance sheet", side, account] * 1e6
        out[name] = booked / surveyed
    return out


def change(v, year, variant):
    """How much each tenth's average moves from the published one, EUR a household."""
    if variant == "published":
        return [0.0] * 10
    if variant == "standard":
        return [-part(v, year, t, PENSIONS) for t in TENTHS]
    if variant == "no vehicles":
        return [-part(v, year, t, VEHICLES) for t in TENTHS]
    scale = factors(v, year)
    return [sum(sign * part(v, year, t, items) * scale[name] for name, items, _, sign in ACCOUNTS)
            - sum(sign * part(v, year, t, items) for _, items, _, sign in ACCOUNTS) - part(v, year, t, VEHICLES) for t in TENTHS]


def brackets(v, year, variant):
    """The household groups as (from share, to share, average, lower limit, upper limit), with a changed version's limits moved along."""
    of = lambda group, item: v["152a", year, "net wealth", group, item]
    moved = change(v, year, variant)
    mean = [of(g, "mean") for g in GROUPS]
    top = of("tenth 10", "mean")
    shift = moved[:9] + [moved[9] * mean[9] / top, moved[9] * mean[10] / top]  # the two top twentieths share the tenth's change by size
    limit = [of(g, "upper limit") + (shift[i] + shift[i + 1]) / 2 for i, g in enumerate(GROUPS[:-1])]
    new = [m + s for m, s in zip(mean, shift)]
    out, start = [], 0.0
    for i, (m, share) in enumerate(zip(new, SHARES)):
        low = limit[i - 1] if i else None
        high = limit[i] if i < len(limit) else None
        if low is not None and high is not None:
            m = min(max(m, low + 0.01 * (high - low)), high - 0.01 * (high - low))
        out.append((start, min(start + share, 1.0), m, low, high))
        start += share
    return out


def adults_in(v, year):
    """Adults aged 20 and over living in households."""
    of = lambda age: v["11rc", year, "population at 31 December", age, "persons"]
    young = sum(of(a) for a in ("0 - 4", "5 - 9", "10 - 14", "15 - 19"))
    living = v.get(("115a", year, "living in households", "all", "persons"))
    if living is None:  # the household figures start in 2005: the same part of the population as then
        living = of("all") * v["115a", 2005, "living in households", "all", "persons"] / v["11rc", 2005, "population at 31 December", "all", "persons"]
    return living - young


@functools.lru_cache(maxsize=64)
def _model(key, year, variant):
    v = dict(key)
    number = v["152a", year, "net wealth", "all", "households"]
    wealth, weight = per_adult.households(brackets(v, year, variant), number)
    stats = {}
    for t in TYPES:
        cell = lambda item: v.get(("151t", year, "by type of household", t, item))
        if cell("households"):
            stats[t] = (cell("households"), cell("lower quartile"), cell("median"), cell("upper quartile"))
    names, placed = per_adult.place_by_quartiles(wealth, weight, stats)
    counts = {t: stats[t][0] * number / sum(s[0] for s in stats.values()) for t in names}
    per_type, extra = per_adult.adults_by_type({t: TYPES[t] for t in names}, [t for t in OPEN if t in names], counts, adults_in(v, year))
    order = np.argsort(wealth, kind="stable")
    return {"households": (wealth[order], weight[order]), "adults": per_adult.adults(wealth, placed, names, per_type),
            COUPLES: per_adult.adults(wealth, placed, names, {t: TYPES[t] for t in names})}, extra


def model(v, year, variant):
    """({unit: (values poorest first, units at each)}, the further adults per open household)."""
    keep = ("151t", "151v", "152a", "11rc", "115a", "11qp", "11zx")
    return _model(tuple(sorted((k, x) for k, x in v.items() if k[0] in keep and (k[1] == year or k[0] in ("11rc", "115a")))), year, variant)


def billionaires(v, unit):
    """(units, EUR, EUR a unit from which one counts as a billionaire): each entry on the list as one household of two adults."""
    rate = v["EXR-2023", 2023, "annual average", "all", "US dollars per euro"]
    entries = v["Forbes-2023", 2023, "April 2023 list", "all", "billionaires"]
    wealth = 1e9 * v["Forbes-2023", 2023, "April 2023 list", "all", "net worth"] / rate
    each = 1 if unit == "households" else 2
    return entries * each, wealth, 1e9 / rate / each


def fitted(v, x, n, unit):
    """The distribution with its richest 1% replaced by the tail up to the billionaires: (values, units, the wealth the tail adds, the list's)."""
    people = n.sum()
    top = 0.01 * people
    below = np.clip((people - top) - (np.cumsum(n) - n), 0, n)
    survey_top = float((x * (n - below)).sum())
    start = float(x[np.searchsorted(np.cumsum(n), people - top)])
    number, wealth, line = billionaires(v, unit)
    points, counts, _ = tail(start, top, number, wealth, line)
    keep = below > 0
    return (np.concatenate([x[keep], points]), np.concatenate([below[keep], counts]),
            float((points * counts).sum()) - survey_top, wealth)


def adjustments(v):
    """What the estimate adds to or takes off tenths of adults in 2023, as rows of adjustments.csv in EUR billion."""
    values, _ = model(v, 2023, "standard")
    _, _, added, listed = fitted(v, *values["adults"], "adults")
    owed = v["Vero-2023", 2023, "end of year", "individuals", "unpaid income tax"]
    out = [["finland", 2023, TAX, t, 0, owed / 2, owed, 0.1, 0.1, 0.1, "sources", TAX_URL, TAX_NOTE] for t in (1, 2)]
    for item, amount, basis, url, note in (
            (LIST, listed, "sources", LIST_URL,
             "Seven Finns on the April 2023 Forbes list, USD 14.0bn at 1.08 dollars a euro; no household survey reaches them"),
            (FITTED, added - listed, "assumption", LIST_URL,
             "The richest 1% of adults replaced by a Pareto curve that starts where the survey's does and has as many adults above a billion "
             "dollars as the list; it stands for the fortunes between the survey and the list")):
        bn = round(-amount / 1e9, 2)
        out.append(["finland", 2023, item, 10, bn, bn, bn, 1, 1, 1, basis, url, note])
    return out


def standard_rows(rows):
    """Finland's rows of inequality/standard_basis.csv: what comes out of each tenth of adults, every survey year."""
    v = read_tables(rows)
    out = []
    for year in years(v):
        before = per_adult.summary(*model(v, year, "published")[0]["adults"])
        after = per_adult.summary(*model(v, year, "standard")[0]["adults"])
        out += [["finland", year, t, round(before[f"tenth {t}"][1] - after[f"tenth {t}"][1]), STANDARD_WHAT] for t in range(1, 11)]
    return out


@functools.lru_cache(maxsize=2)
def _results(rows):
    v = read_tables(rows)
    estimate, top, tenths = [], [], {}
    taken = adjustments(v)
    for year in years(v):
        published, standard = model(v, year, "published")[0], model(v, year, "standard")[0]
        for unit in UNITS:
            source = per_adult.summary(*published[unit])
            ours = per_adult.summary(*standard[unit])
            x, n = standard[unit]
            each = n.sum() / 10
            means = [ours[g][1] for g in TENTHS]
            if unit == "adults":
                tenths[year] = [(each, source[g][1], source[g][0]) for g in TENTHS]
            added = listed = 0.0
            if year == 2023:
                fx, fn, added, listed = fitted(v, x, n, unit)

            def off(t, case):
                return sum(r[4 + case] * r[7 + case] * 1e9 / each for r in taken if year == 2023 and r[3] == t and r[2] == TAX)

            lists, between = [0.0] * 9 + [listed / each], [0.0] * 9 + [(added - listed) / each]
            full = [m + a + b for m, a, b in zip(means, lists, between)]
            deep, middle, shallow = [[m - off(t, c) for t, m in enumerate(full, 1)] for c in (2, 1, 0)]
            for i, g in enumerate(TENTHS):
                def amount(step, d, c, s):
                    estimate.append((year, unit, g, "amount", step, round(d), round(c), round(s)))

                amount(SOURCE[unit], source[g][1], source[g][1], source[g][1])
                amount(REMOVED, *[means[i] - source[g][1]] * 3)
                if year == 2023 and i == 9:
                    amount(LIST, *[lists[i]] * 3)
                    amount(FITTED, *[between[i]] * 3)
                if year == 2023 and i < 2:
                    amount(TAX, *(-off(i + 1, c) for c in (2, 1, 0)))
                amount("Our estimate", deep[i], middle[i], shallow[i])
                share = lambda value: round(100 * value / (sum(middle) + value - middle[i]), 3)
                estimate.append((year, unit, g, "percent of all net wealth", "Our estimate", share(deep[i]), share(middle[i]), share(shallow[i])))

            if unit == COUPLES:  # shown by tenth only, for the comparison with WID
                continue

            def row(kind, name, case, units, excess="", share="", begins="", evidence=""):
                top.append(dict(year=year, unit=unit, kind=kind, name=name, case=case, units_above=round(float(units)), excess=excess,
                                share_pct=share, begins_at=begins, records="", evidence=evidence))

            total = float((x * n).sum())
            cases = [("low", x, n, EVIDENCE["survey"], total)]
            if year == 2023:
                number, wealth, _ = billionaires(v, unit)
                cases += [("central", fx, fn, EVIDENCE["fitted"], float((fx * fn).sum())),
                          ("list", np.append(x, wealth / number), np.append(n, number), EVIDENCE["list"], total + wealth)]
            else:
                cases.append(("central", x, n, EVIDENCE["survey"], total))
            for case, values, count, evidence, whole in cases:
                order = np.argsort(values, kind="stable")
                values, count = values[order], count[order]
                for name, fraction in TOPS.items():
                    held, lowest = per_adult.between(values, count, [1 - fraction, 1.0])
                    how = "survey group published by Statistics Finland" if evidence == EVIDENCE["survey"] and fraction >= 0.05 else evidence
                    row("group", name, case, n.sum() * fraction, share=round(100 * float(held[0]) / whole, 2), begins=round(float(lowest[0])),
                        evidence=how)
                if year != 2023:
                    continue
                for line in LINES:
                    over, excess = per_adult.above(values, count, line)
                    if over >= 10 and (case != "low" or line <= SURVEY_REACHES):
                        row("amount", str(line), case, over, excess=round(float(excess)), evidence=evidence)
    return estimate, top, tenths


def results(rows):
    """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
    adults as (adults, mean, share of all net wealth), as Statistics Finland counts wealth})."""
    return _results(tuple(tuple(r) for r in rows))


def adjustment_rows(rows):
    """Finland's rows of inequality/adjustments.csv."""
    return adjustments(read_tables(rows))


def wid_recipe(rows):
    """WID's recipe for Finland, step by step: its authors split the same survey among adults and scale each kind of asset to the national
    accounts (Blanchet and Martinez-Toledano, appendix A.2), leaving durables such as vehicles out."""
    v = read_tables(rows)
    out = []
    for year in RECIPE_YEARS:
        cases = zip(RECIPE, (("households", "published"), (COUPLES, "published"), (COUPLES, "no vehicles"), (COUPLES, "accounts")))
        for step, (unit, variant) in cases:
            s = per_adult.summary(*model(v, year, variant)[0][unit])
            for group, value in (("poorest tenth", s["tenth 1"][0]), ("bottom half", s["bottom half"][0]), ("top 10%", s["tenth 10"][0]),
                                 ("top 1%", s["top 1%"][0])):
                out.append(["WID-recipe", year, step, group, "share of all net wealth", "per cent", round(float(value), 2)])
    return out


def read_figures():
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return [r for r in list(csv.reader(f))[1:] if r[0] not in ("WID-recipe", "wid-data")]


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
    for name, mine in (("adjustments.csv", adjustment_rows(rows)), ("standard_basis.csv", standard_rows(rows))):
        shared = OUT.parent / name
        table = list(csv.reader(open(shared, encoding="utf-8", newline="")))
        at = next((i for i, r in enumerate(table) if r[0] == "finland"), len(table))
        rest = [r for r in table if r[0] != "finland"]
        rest[at:at] = mine  # the rows stand where they stood
        with open(shared, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rest)


if __name__ == "__main__":
    main()
