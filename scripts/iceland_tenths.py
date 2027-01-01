"""Iceland per adult, with its top, from inequality/iceland/figures.csv (filled by scripts/dossier_iceland.py).

Statistics Iceland publishes families from the tax returns: a person alone or a couple, with children under 16. Anyone older files alone.
1. Families are rebuilt as points from each tenth's average, the limits between tenths and the limit of the richest 1%, with a Pareto tail.
2. Each type of family is placed along the ranking so that it has its published number and total wealth (scripts/per_adult.py, place_by_total).
3. The tax returns count shares at their face value. The households' balance sheet of the national accounts has their value; the difference is
   shared out among the tenths in proportion to the shares each holds. Inside the richest tenth, the richest 1% gets the part it holds of the top
   tenth's shares in Denmark's registers (no Icelandic table says), the rest in proportion to wealth above where the tenth begins. Beside it,
   the whole of it spread that second way.
4. A couple's wealth is split in two.
The figures with shares at face value are kept beside ours.

Run: python scripts/iceland_tenths.py     rewrites inequality/iceland/estimate.csv and top.csv
"""
import csv
import functools
from pathlib import Path

import per_adult
from per_adult import np

OUT = Path(__file__).resolve().parent.parent / "inequality" / "iceland"
TENTHS = [f"tenth {t}" for t in range(1, 11)]
TYPES = {"individual": 1, "single parent": 1, "couple without children": 2, "couple with children": 2}
UNITS = ("adults", "families")
MARKET, EVEN, VEHICLES, INCOME, WEALTH = "market", "market, spread evenly", "vehicles", "pensions like income", "pensions like wealth"
RECIPE = (("the tax returns, per family, as published", "families", ()),
          ("split between couples", "adults", ()),
          ("and vehicles left out", "adults", (VEHICLES,)),
          ("and shares at their value in the national accounts", "adults", (VEHICLES, MARKET)),
          ("and pensions spread like wealth", "adults", (VEHICLES, MARKET, WEALTH)),
          ("with pensions spread like labour income instead", "adults", (VEHICLES, MARKET, INCOME)))
RECIPE_YEARS = (2012, 2016, 2019)  # the years WID's authors had, of those WID's table here gives
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (25_000_000, 50_000_000, 75_000_000, 100_000_000, 200_000_000, 500_000_000, 1_000_000_000, 2_000_000_000)
ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]
SOURCE = {"adults": "Tax returns, split between couples", "families": "Tax returns"}
STEP = "Shares at their value in the national accounts"
CASES = (("central", (MARKET,)), ("low", ()))


def read_tables(rows):
    return {(table, int(year), breakdown, group, item): float(value) for table, year, breakdown, group, item, _, value in rows}


def years(v):
    """The years with the households' balance sheet, which the value of shares needs."""
    return sorted({k[1] for k in v if k[0] == "THJ10001" and ("THJ09007", k[1], "percentile limits", "p99", "net wealth") in v})


def tenth(v, year, group, item):
    return v["THJ09005", year, "by net wealth tenth", group, item]


def book(v, year, item):
    return v["THJ10001", year, "households' balance sheet", "households", item] * 1e6


def brackets(v, year):
    """(from share, to share, average, lower limit, upper limit) of the families, the richest tenth cut at the 99th percentile."""
    means = [tenth(v, year, t, "net wealth") * 1e6 / tenth(v, year, t, "families") for t in TENTHS]
    limit = [v["THJ09007", year, "percentile limits", f"p{p}", "net wealth"] for p in range(10, 100, 10)]
    for i in range(1, 9):  # two tenths can both stand at nothing: each limit is kept a krona above the one before
        limit[i] = max(limit[i], limit[i - 1] + 1)
    top = v["THJ09007", year, "percentile limits", "p99", "net wealth"]
    alpha = np.log(10) / np.log(top / limit[-1])  # a Pareto tail with a tenth of families above the first limit and a hundredth above the second
    richest = top * alpha / (alpha - 1)
    inside = lambda mean, low, high: min(max(mean, low + 0.01 * (high - low)), high - 0.01 * (high - low))
    out = [(i / 10, (i + 1) / 10, inside(means[i], limit[i - 1], limit[i]) if i else min(means[0], limit[0] - 1),
            limit[i - 1] if i else None, limit[i]) for i in range(9)]
    return out + [(0.9, 0.99, inside((means[9] * 0.1 - richest * 0.01) / 0.09, limit[-1], top), limit[-1], top), (0.99, 1.0, richest, top, None)]


@functools.lru_cache(maxsize=64)
def _families(key, year):
    """The families as points, poorest first, and each type's number at each: (values, families, types, families of each type)."""
    v = dict(key)
    number = tenth(v, year, "all", "families")
    x, n = per_adult.households(brackets(v, year), number)
    order = np.argsort(x, kind="stable")
    x, n = x[order], n[order]
    stats = {t: (v["THJ09000", year, "by family type", t, "families"], v["THJ09000", year, "by family type", t, "net wealth"] * 1e6)
             for t in TYPES}
    names, placed = per_adult.place_by_total(x, n, stats)
    return x, n, names, placed


def families(v, year):
    keep = ("THJ09005", "THJ09007", "THJ09000")
    return _families(tuple(sorted((k, x) for k, x in v.items() if k[0] in keep and k[1] == year)), year)


def model(v, year, changes):
    """{unit: (values poorest first, units at each)}, with the changes made to each family's wealth."""
    x, n, names, placed = families(v, year)
    rank = (np.cumsum(n) - n / 2) / n.sum()
    at = np.minimum((rank * 10).astype(int), 9)  # the tenth each point is in
    add = np.zeros(len(x))
    in_tenth = lambda i: n[at == i].sum()
    for i, t in enumerate(TENTHS):
        here = at == i
        if VEHICLES in changes:
            add[here] -= tenth(v, year, t, "vehicles") * 1e6 / in_tenth(i)
        if MARKET in changes or EVEN in changes:
            held = tenth(v, year, "all", "securities") * 1e6
            extra = max(book(v, year, "equity and investment funds") + book(v, year, "debt securities") - held, 0)
            mine = extra * tenth(v, year, t, "securities") * 1e6 / held
            if i < 9:
                add[here] += mine / in_tenth(i)
            else:
                above = np.maximum(x - v["THJ09007", year, "percentile limits", "p90", "net wealth"], 0)
                if EVEN in changes:
                    add[here] += mine * above[here] / (n[here] * above[here]).sum()
                else:
                    top = v["Denmark-shares", 2022, "shares held", "top 1%", "part of the richest tenth's listed and unlisted shares"] / 100
                    for group, part in ((here & (rank >= 0.99), top), (here & (rank < 0.99), 1 - top)):
                        add[group] += part * mine * above[group] / (n[group] * above[group]).sum()
        if INCOME in changes:
            labour = sum(tenth(v, year, g, "labour income") for g in TENTHS)
            add[here] += book(v, year, "insurance and pension rights") * tenth(v, year, t, "labour income") / labour / in_tenth(i)
    if WEALTH in changes:
        positive = np.maximum(x, 0)
        add += book(v, year, "insurance and pension rights") * positive / (n * positive).sum()
    new = x + add
    order = np.argsort(new, kind="stable")
    return {"families": (new[order], n[order]), "adults": per_adult.adults(new, placed, names, {t: TYPES[t] for t in names})}


@functools.lru_cache(maxsize=2)
def _results(rows):
    v = read_tables(rows)
    estimate, top, tenths = [], [], {}
    found = years(v)
    for year in found:
        face, market = model(v, year, ()), model(v, year, (MARKET,))
        for unit in UNITS:
            before, after = per_adult.summary(*face[unit]), per_adult.summary(*market[unit])
            means = [after[g][1] for g in TENTHS]
            if unit == "adults":
                each = face[unit][1].sum() / 10
                tenths[year] = [(each, after[g][1], after[g][0]) for g in TENTHS]
            for i, g in enumerate(TENTHS):
                def amount(step, value):
                    estimate.append((year, unit, g, "amount", step, round(value), round(value), round(value)))

                amount(SOURCE[unit], before[g][1])
                amount(STEP, after[g][1] - before[g][1])
                amount("Our estimate", means[i])
                share = round(100 * means[i] / sum(means), 3)
                estimate.append((year, unit, g, "percent of all net wealth", "Our estimate", share, share, share))
            for case, (x, n) in (("central", market[unit]), ("low", face[unit]), ("list", model(v, year, (EVEN,))[unit])):
                total = float((x * n).sum())
                for name, fraction in TOPS.items():
                    held, lowest = per_adult.between(x, n, [1 - fraction, 1.0])
                    how = "published tenth" if fraction == 0.1 and unit == "families" else "curve through the tenths and the 99th percentile"
                    top.append(dict(year=year, unit=unit, kind="group", name=name, case=case, units_above=round(float(n.sum() * fraction)),
                                    excess="", share_pct=round(100 * float(held[0]) / total, 2), begins_at=round(float(lowest[0])), records="",
                                    evidence=how))
                if year != found[-1]:
                    continue
                for line in LINES:
                    over, excess = per_adult.above(x, n, line)
                    if over >= 10:
                        top.append(dict(year=year, unit=unit, kind="amount", name=str(line), case=case, units_above=round(float(over)),
                                        excess=round(float(excess)), share_pct="", begins_at="", records="",
                                        evidence="curve through the tenths and the 99th percentile"))
    return estimate, top, tenths


def results(rows):
    """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
    adults as (adults, mean, share of all net wealth), with shares at their value in the national accounts})."""
    return _results(tuple(tuple(r) for r in rows))


def adjustment_rows(rows):
    return []  # the one correction is inside the figures; nothing is taken off afterwards


def wid_recipe(rows):
    """WID's recipe for Iceland as far as published tables allow: its authors take Statistics Iceland's tabulations, split couples and scale to the
    national accounts, which hold pension rights (Blanchet and Martinez-Toledano, table 1). How they spread the pensions is not said, so two
    ways are shown."""
    v = read_tables(rows)
    out = []
    for year in RECIPE_YEARS:
        for step, unit, changes in RECIPE:
            s = per_adult.summary(*model(v, year, changes)[unit])
            for group, value in (("poorest tenth", s["tenth 1"][0]), ("bottom half", s["bottom half"][0]), ("top 10%", s["tenth 10"][0]),
                                 ("top 1%", s["top 1%"][0])):
                out.append(["WID-recipe", year, step, group, "share of all net wealth", "per cent", round(float(value), 2)])
    return out


def read_figures():
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return [r for r in list(csv.reader(f))[1:] if r[0] != "WID-recipe"]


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


if __name__ == "__main__":
    main()
