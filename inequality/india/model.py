"""Net worth tenths for India from tables that rank households by assets, and our estimate on top of them.

The official report (NSS 588) gives, for each tenth of rural and of urban households by ASSETS: average assets, average debt, and how many
households owe how much, in ten loan size classes. It gives nothing ranked by net worth. We rebuild a net worth distribution from those
tables, take its poorest tenth, and test the rebuild against percentiles others computed from the household records (Dvara Research).

Run: python inequality/india/model.py          prints the tests and the estimate
     python inequality/india/model.py --write  also rewrites estimate.csv
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
YEAR = 2018
# upper ends of the loan size classes in rupees. The report does not print them; these fit the average loan of each class in tables A38/A39.
BOUNDS = [0, 3e3, 7e3, 1e4, 2e4, 4e4, 7e4, 1e5, 2e5, 5e5, None]
POINTS = 400
CENTRAL = ("average", "independent")
DEEP = ("spread", "poorer owe more")
SHALLOW = ("spread", "richer owe more")


def read():
    figures = list(csv.DictReader(open(HERE / "figures.csv", encoding="utf-8", newline="")))
    return {(r["table"], r["group"], r["item"]): float(r["value"]) for r in figures}


def tenths_by_assets(f):
    """The twenty published groups: rural and urban, each in ten by assets."""
    out = []
    for sector, letter in (("rural", "R"), ("urban", "U")):
        previous = None
        for i in range(1, 11):
            g = f"{sector} {i}"
            get = lambda item: f["A11" + letter, g, item]
            households, assets, debt = get("households") * 100, get("total assets"), get("cash loan outstanding")
            loans = []
            for k in range(1, 11):
                owing = f["A38" + letter, g, f"loan size class {k}"] / 1000
                part = f["A39" + letter, g, f"loan size class {k}"] / 1000
                if owing <= 0:
                    continue
                size = max(BOUNDS[k - 1], debt * part / owing)  # the shares are rounded, so a small class can stray outside its bounds
                loans.append((size if BOUNDS[k] is None else min(size, BOUNDS[k]), owing))
            out.append(dict(households=households, assets=assets, debt=debt, deposits=get("deposits, savings, provident fund and insurance"),
                            loans=[(0.0, 1 - sum(n for _, n in loans))] + loans, previous=previous, first=i == 1))
            previous = assets
    return out


def households(f, how):
    """(net worth, number of households, debt, deposits) points. how = how assets vary inside a published tenth, and who owes more."""
    spread, pairing = how
    points = []
    for t in tenths_by_assets(f):
        if spread == "average":
            assets = [t["assets"]] * POINTS
        else:  # a flat stretch from the boundary with the tenth below, keeping the published average
            low = 0.0 if t["first"] else (t["previous"] * t["assets"]) ** 0.5
            high = 2 * t["assets"] - low
            assets = [low + (high - low) * (j + 0.5) / POINTS for j in range(POINTS)]
        each = t["households"] / POINTS
        if pairing == "independent":
            points += [(a - loan, t["households"] * share / POINTS, loan, t["deposits"]) for loan, share in t["loans"] for a in assets]
            continue
        # walk up from the fewest assets, handing out debts in size order
        queue = [[loan, share * POINTS] for loan, share in sorted(t["loans"], reverse=pairing == "poorer owe more")]
        for a in assets:
            need = 1.0
            while need > 1e-9 and queue:
                take = min(need, queue[0][1])
                points.append((a - queue[0][0], each * take, queue[0][0], t["deposits"]))
                need -= take
                queue[0][1] -= take
                if queue[0][1] <= 1e-9:
                    queue.pop(0)
    return sorted(points)


def group(points, low, high):
    """Averages of the households between two shares of the ranking, and their part of all debt."""
    total = sum(p[1] for p in points)
    run = got = net = debt = deposits = owing = 0.0
    for x, w, loan, dep in points:
        take = max(0.0, min(run + w, high * total) - max(run, low * total))
        run += w
        got += take
        net += take * x
        debt += take * loan
        deposits += take * dep
        owing += take * (loan > 0)
        if run >= high * total:
            break
    return dict(households=got, net=net / got, debt=debt / got, deposits=deposits / got, owing=owing / got,
                debt_share=debt / sum(p[1] * p[2] for p in points))


def quantile(points, p):
    total = sum(x[1] for x in points)
    run = 0.0
    for x, w, *_ in points:
        run += w
        if run >= p * total:
            return x
    return points[-1][0]


def totals(f):
    parts = tenths_by_assets(f)
    count = sum(t["households"] for t in parts)
    assets = sum(t["households"] * t["assets"] for t in parts)
    debt = sum(t["households"] * t["debt"] for t in parts)
    lenders = f["BIS-TC", "all", "credit to households and NPISHs, 30 June"] * 1e9
    return dict(households=count, assets=assets, debt=debt, lenders=lenders, gap=lenders - debt)


def estimate(f):
    """{(group, step): [deepest, central, shallowest]} in rupees per household, rounded to the hundred."""
    all_ = totals(f)
    runs = {how: households(f, how) for how in (DEEP, CENTRAL, SHALLOW)}
    out = {}
    for name, low, high in (("0-10%", 0.0, 0.1), ("10-20%", 0.1, 0.2)):
        cases = [group(runs[how], low, high) for how in (DEEP, CENTRAL, SHALLOW)]
        central = cases[1]
        start = [c["net"] for c in cases]
        # insurance and provident fund sit inside deposits and are not published apart: an assumption
        pensions = [-0.5 * central["deposits"], -0.25 * central["deposits"], 0.0]
        missed = central["debt_share"] * all_["gap"] / central["households"]
        debt = [-missed, -0.5 * missed, 0.0]
        steps = [("Modelled from the survey's tables", start), ("Insurance savings and provident funds removed", pensions),
                 ("Debt the survey misses", debt)]
        rounded = [(label, [round(v / 100) * 100 + 0.0 for v in values]) for label, values in steps]
        for label, values in rounded:
            out[name, label] = values
        out[name, "Our estimate"] = [sum(v[i] for _, v in rounded) for i in range(3)]
    return out


def main():
    f = read()
    all_ = totals(f)
    published = {p: f["Dvara-T1", "all", f"net worth, p{p}"] for p in (1, 5, 10, 25, 50)}
    print("from the records:          " + " ".join(f"p{p} {v:>10,.0f}" for p, v in published.items()))
    for how in (CENTRAL, ("spread", "independent"), DEEP, SHALLOW):
        points = households(f, how)
        first, second = group(points, 0, 0.1), group(points, 0.1, 0.2)
        print(f"{how[0]:8}{how[1]:17}" + " ".join(f"p{p} {quantile(points, p / 100):>10,.0f}" for p in published))
        below = sum(x[1] for x in points if x[0] < 0) / all_["households"]
        print(f"{'':25}poorest tenth {first['net']:>9,.0f}  second {second['net']:>9,.0f}  below zero {100 * below:.1f}%  "
              f"owing {100 * first['owing']:.0f}%  share of all debt {100 * first['debt_share']:.1f}%")
    print(f"households {all_['households'] / 1e6:,.1f} m; survey debt {all_['debt'] / 1e12:,.2f} tn; lenders {all_['lenders'] / 1e12:,.2f} tn; "
          f"average net worth {(all_['assets'] - all_['debt']) / all_['households']:,.0f}")
    result = estimate(f)
    for (name, step), values in result.items():
        print(f"{name:7} {step:48} " + " ".join(f"{v:>12,.0f}" for v in values))
    if "--write" in sys.argv:
        with open(HERE / "estimate.csv", "w", encoding="utf-8", newline="") as out:
            w = csv.writer(out, lineterminator="\n")
            w.writerow(["year", "group", "step", "deepest", "central", "shallowest"])
            w.writerows([YEAR, name, step, *values] for (name, step), values in result.items())


if __name__ == "__main__":
    main()
