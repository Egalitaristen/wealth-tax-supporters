"""Model Indonesia's wealth tenths from published results of the Indonesian Family Life Survey (2014-15) and lenders' totals.

The survey's records need a registration with RAND, so this works from what has been published out of it. It is a model, not a
measurement. Every input is a row of inequality/indonesia/figures.csv with its source in sources.csv.

1. Net wealth: the curve Soseco and others fitted to the survey's households, farm and business assets included, survey debts
   subtracted. Its unit of money is not stated, so only its shape is used; the average household is given MEAN million rupiah.
2. Household goods and jewellery are taken out. What the survey's households hold of them comes from an article by Soseco.
3. Debts the survey misses: lenders' household credit is far more than households report. The difference is shared over tenths as the
   survey's own debts are.
Households are then ranked by net wealth.

Run: python scripts/indonesia_tenths.py
"""
import csv
import site
import sys
from collections import defaultdict
from pathlib import Path

sys.path.append(site.getusersitepackages())
import numpy as np  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "indonesia" / "figures.csv"
YEAR, SEEDS, N, MODEL = 2014, 10, 100_000, "IFLS-model"
MEAN = 170.0  # million rupiah a household, all assets. Below about 163 the fitted tenths hold less than the household assets alone
BORROWERS = 0.4  # the median household owes nothing, so fewer than half borrow
UNEVEN = 0.5  # sigma of logs of borrowers' debts in the case where their sizes vary, as in our Thailand model

CENTRAL = dict(mean=MEAN, goods="by rank", missing=True, how="as survey debts", borrowers=None, sigma=0.0, curve="fit")
# each case changes one thing from the central one; the ends of the range add up what each does to a tenth
CASES = {
    "central": CENTRAL,
    "households worth less on average": dict(CENTRAL, mean=150.0),
    "households worth more on average": dict(CENTRAL, mean=200.0),
    "household goods counted, as the survey does": dict(CENTRAL, goods="kept"),
    "household goods as large for the poorest as for others": dict(CENTRAL, goods="even"),
    "survey debts only": dict(CENTRAL, missing=False),
    "only borrowers owe the missing debt": dict(CENTRAL, borrowers=BORROWERS),
    "borrowers' debts vary between households": dict(CENTRAL, borrowers=BORROWERS, sigma=UNEVEN),
    "missing debt follows what households own": dict(CENTRAL, how="with assets"),
    "missing debt follows the square root of what they own": dict(CENTRAL, how="square root"),
    "the survey's tenths as WID reads them": dict(CENTRAL, curve="wid"),
}


def published():
    rows = list(csv.reader(open(OUT, encoding="utf-8", newline="")))[1:]
    kept = [r for r in rows if not r[0].startswith(MODEL)]
    return kept, {(r[0], r[2], r[3]): float(r[5]) for r in kept}


def inputs():
    kept, v = published()
    fit = lambda item: v["Soseco-2026", "all households", item]
    article = lambda item: v["Soseco-2018", "all households", item]
    tenths = lambda table, by, item: np.array([v[table, f"tenth {t} {by}", item] for t in range(1, 11)])
    households = v["Kemenkes-2014", "all people", "population"] / v["Susenas-2012", "all households", "people per household"]
    goods = {g: article(f"{g}, mean among owners") for g in ("appliances", "furniture", "jewellery")}
    owners = {"appliances": 1.0, "furniture": 1.0, "jewellery": 0.5}  # how many own each is not published
    held = {g: goods[g] * owners[g] for g in goods}
    shape = sum(held[g] * tenths("Soseco-2018", "of its owners", f"share of {g}") / 100 for g in held)
    debts = tenths("Soseco-2018", "by total wealth", "share of debt")
    return kept, {
        "a": fit("net wealth fit, shape a"), "b": fit("net wealth fit, scale b"), "p": fit("net wealth fit, shape p"),
        "negative": fit("households below zero") / 100, "zero": fit("households at zero") / 100,
        "negative mean": fit("net wealth of those below zero, mean"), "fit mean": fit("net wealth, mean"), "fit median": fit("net wealth, median"),
        "households": households,
        "debt": article("debt, mean"),
        "lenders": v["BIS-2014", "households, end of 2014", "credit from all lenders"] * 1e9 / households / 1e6,  # million a household
        "debts by tenth": debts / debts.sum(),
        "goods by tenth": shape * 10, "goods": sum(held.values()),
        "wid": tenths("wid-data", "by net wealth", "share of net wealth") / 100,
    }


def curve(d):
    """The fitted net wealth of N households ranked from the bottom, in million rupiah of the fit's unit."""
    u = (np.arange(N) + 0.5) / N
    w = np.zeros(N)
    below = u < d["negative"]
    w[below] = d["negative mean"] * -np.log(u[below] / d["negative"])  # spread as an exponential with the published mean
    above = u >= d["negative"] + d["zero"]
    f = (u[above] - d["negative"] - d["zero"]) / (1 - d["negative"] - d["zero"])
    w[above] = d["b"] * (f ** (-1 / d["p"]) - 1) ** (-1 / d["a"])
    return w


def households(d, c, seed):
    """Each made household's net wealth as the survey counts it, the household goods taken out and the missing debt added."""
    rng = np.random.default_rng(seed)
    tenth = (np.arange(N) * 10) // N
    w = curve(d)
    w *= c["mean"] / w.mean()
    survey_debt = d["debt"] * 10 * d["debts by tenth"][tenth]
    owns = np.maximum(w, 0) + survey_debt
    goods = {"by rank": np.minimum(d["goods by tenth"][tenth], owns), "even": np.minimum(d["goods"], owns), "kept": np.zeros(N)}[c["goods"]]
    if c["curve"] == "wid":  # WID's tenths already leave household goods out
        w = d["wid"][tenth] * 10 * (c["mean"] - goods.mean())
        goods = np.zeros(N)
    gap = (d["lenders"] - d["debt"]) if c["missing"] else 0.0
    if c["borrowers"]:
        weight = (rng.random(N) < c["borrowers"]) * np.exp(c["sigma"] * rng.standard_normal(N))
        if c["sigma"]:  # sizes that vary still grow with what the borrower owns, as far as the square root of it
            weight *= np.sqrt(owns)
        in_tenth = np.bincount(tenth, weights=weight, minlength=10)
        missing = gap * N * d["debts by tenth"][tenth] * weight / in_tenth[tenth]
    elif c["how"] == "as survey debts":
        missing = gap * 10 * d["debts by tenth"][tenth]
    else:
        weight = owns if c["how"] == "with assets" else np.sqrt(owns)
        missing = gap * N * weight / weight.sum()
    return w, goods, survey_debt, missing


def run(d):
    out = {}
    for name, c in CASES.items():
        sums = defaultdict(float)
        for seed in range(1, (SEEDS if c["borrowers"] else 1) + 1):
            w, goods, survey_debt, missing = households(d, c, seed)
            net = w - goods - missing
            weight = d["households"] / N
            order = np.argsort(net, kind="stable")
            tenth = np.empty(N, dtype=int)
            tenth[order] = (np.arange(N) * 10) // N
            count = lambda x: np.bincount(tenth, weights=x, minlength=10) * weight
            sums["net worth"] += count(net) * 1e6
            sums["households"] += count(np.ones(N))
            sums["below zero"] += count((net < 0).astype(float))
            sums["debt"] += count(survey_debt + missing) * 1e6
            sums["household goods taken out"] += count(goods) * 1e6
            sums["missing debt"] += count(missing) * 1e6
            sums["top 1%"] += net[order[-N // 100:]].sum() * weight * 1e6
            sums["median"] += net[order[N // 2]] * 1e6
        runs = SEEDS if c["borrowers"] else 1
        out[name] = {k: v / runs for k, v in sums.items()}
    return out


def main():
    kept, d = inputs()
    cases = run(d)
    rows = []
    add = lambda t, group, item, measure, value: rows.append([t, YEAR, group, item, measure, value])
    real = lambda x: round(float(x))
    percent = lambda x, places=1: round(100 * float(x), places)
    central, total_w = cases["central"], d["households"]
    add(MODEL, "all", "households", "number", real(total_w))
    add(MODEL, "all", "lenders' household credit per household", "rupiah", real(d["lenders"] * 1e6))
    add(MODEL, "all", "debt the survey misses per household", "rupiah", real((d["lenders"] - d["debt"]) * 1e6))
    w = curve(d)
    add(MODEL, "all", "the fit as rebuilt, mean", "rupiah mn", round(float(w.mean()), 1))
    add(MODEL, "all", "the fit as rebuilt, median", "rupiah mn", round(float(np.median(w)), 1))
    for k in range(10):
        add(MODEL, f"tenth {k + 1}", "share of net wealth in the fit, before any change", "percent", percent(w[k * N // 10:(k + 1) * N // 10].sum() / w.sum(), 2))
    for name, c in cases.items():
        t = MODEL if name == "central" else f"{MODEL} {name}"
        for k in range(10):
            g, hh = f"tenth {k + 1}", c["households"][k]
            add(t, g, "households", "number", real(hh))
            add(t, g, "net worth, all households of the tenth", "rupiah mn", real(c["net worth"][k] / 1e6))
            add(t, g, "net worth", "rupiah", real(c["net worth"][k] / hh))
            if name == "central":
                add(t, g, "households below zero", "percent", percent(c["below zero"][k] / hh, 2))
                for item in ("household goods taken out", "debt", "missing debt"):
                    add(t, g, item, "rupiah", real(c[item][k] / hh))
        if name != "the survey's tenths as WID reads them":  # tenths alone, with no households inside them
            add(t, "all", "households below zero", "percent", percent(c["below zero"].sum() / total_w, 2))
            add(t, "all", "net worth, mean", "rupiah", real(c["net worth"].sum() / total_w))
            add(t, "all", "net worth, median", "rupiah", real(c["median"]))
        worth = c["net worth"].sum()
        for group, ks in (("tenth 1", slice(0, 1)), ("tenth 2", slice(1, 2)), ("bottom half", slice(0, 5)), ("top tenth", slice(9, 10))):
            add(t, group, "share of net worth", "percent", percent(c["net worth"][ks].sum() / worth, 2))
        if name != "the survey's tenths as WID reads them":
            add(t, "top 1%", "share of net worth", "percent", percent(c["top 1%"] / worth, 2))

    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "group", "item", "measure", "value"], *rows, *kept])
    print(f"wrote {len(rows)} model rows to {OUT}")
    print(f"households {total_w:,.0f}; lenders per household {d['lenders']:.2f} m, survey {d['debt']} m; goods held {d['goods']:.2f} m")
    print(f"the fit rebuilt: mean {w.mean():.1f} ({d['fit mean']}), median {np.median(w):.1f} ({d['fit median']})")
    for name, c in cases.items():
        means = c["net worth"] / c["households"] / 1e6
        worth = c["net worth"].sum()
        print(f"{name:55s} t1-3 m: " + " ".join(f"{m:8.2f}" for m in means[:3]) + f" | t10 {means[9]:7.1f} below {100 * c['below zero'].sum() / total_w:4.1f}%"
              f"  t1 {100 * c['net worth'][0] / worth:6.2f}  half {100 * c['net worth'][:5].sum() / worth:5.2f}  top10 {100 * c['net worth'][9] / worth:.1f}  top1 {100 * c['top 1%'] / worth:.1f}")


if __name__ == "__main__":
    main()
