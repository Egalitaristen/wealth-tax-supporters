"""Model Thailand's wealth tenths from published results of the National Statistical Office's Socio-Economic Survey and lenders' totals.

The survey measures each household's homes and land, vehicles, financial assets and debts, but its records are released only on an official
letter. This rebuilds a set of households from what has been published out of it, then adds the debts and deposits it misses. It is a model,
not a measurement. Every input is a row of inequality/thailand/figures.csv with its source in sources.csv.

1. Assets: households are spread so that each tenth holds the share of gross assets a UN report gives from the survey, at the 2025 totals
   of homes, business property, vehicles and financial assets (gold, jewellery and money lent are left out). The mix of the four in each
   fifth follows a 2017 tabulation.
2. Debts as the survey records them: 42.1% of households owe, SURVEY_AVERAGE baht per household over all. No household's debt passes
   about SURVEY_MOST of its assets, and amounts are set so that the fifths of net wealth hold the shares of debt the same 2017
   tabulation shows. That reproduces its net wealth by fifth closely, which is the model's check.
3. Debts the survey misses: the Bank of Thailand counts far more household debt than households report. The difference goes to the
   households that report debt: loans for property, vehicles and business in proportion to what they own, personal and other loans in
   proportion to the square root of it, which stands in for income.
4. Deposits the survey misses: people are taken to hold INDIVIDUALS of all deposits; what the survey lacks goes in proportion to the
   financial assets it records.
Households are then ranked by net wealth.

Run: python scripts/thailand_tenths.py
"""
import csv
import site
import sys
from collections import defaultdict
from pathlib import Path

sys.path.append(site.getusersitepackages())
import numpy as np  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "thailand" / "figures.csv"
YEAR, SEEDS, N, MODEL = 2025, 10, 100_000, "SES-model"

INDIVIDUALS = 0.5  # of all deposits, the share that is people's; no published split was found
SURVEY_MOST, MOST_SPREAD = 0.3, 0.5  # a household's surveyed debt is at most about this share of its assets
SIGMA = 1.0  # sigma of logs of surveyed debts among those who owe
UNSECURED_SURVEY = 61_400  # baht per household of the survey's debt is for consumption and education, the rest for property and business

CENTRAL = dict(asset_year="2021", homes=1.0, vehicles=1.0, gold=False, indebted=None, sigma=SIGMA, missing=True, business=True,
               how="by kind of loan", noise=0.0, individuals=INDIVIDUALS)
# each case changes one thing from the central one; the ends of the range add up what each does to a tenth
CASES = {
    "central": CENTRAL,
    "homes and property worth more": dict(CENTRAL, homes=1.25),
    "homes and property worth less": dict(CENTRAL, homes=0.75),
    "vehicles worth more": dict(CENTRAL, vehicles=1.4),
    "vehicles worth less": dict(CENTRAL, vehicles=0.7),
    "gold, jewellery and money lent counted": dict(CENTRAL, gold=True),
    "survey debts only": dict(CENTRAL, missing=False),
    "business loans left out": dict(CENTRAL, business=False),
    "all missing debt follows what households own": dict(CENTRAL, how="with assets"),
    "personal loans the same for every borrower": dict(CENTRAL, how="personal equal"),
    "personal loans vary between households": dict(CENTRAL, noise=0.5),
    "personal loans very unevenly sized": dict(CENTRAL, noise=1.0),
    "as many borrow as in 2021": dict(CENTRAL, indebted="2021"),
    "surveyed debts more even": dict(CENTRAL, sigma=0.6),
    "surveyed debts more uneven": dict(CENTRAL, sigma=1.4),
    "people hold less of deposits": dict(CENTRAL, individuals=0.35),
    "people hold more of deposits": dict(CENTRAL, individuals=0.65),
    "asset shares of 2019": dict(CENTRAL, asset_year="2019"),
}
ASSETS = ("home", "business property and land", "vehicles", "savings", "gold and money lent")
DEBTS = ("debt",)


def published():
    rows = list(csv.reader(open(OUT, encoding="utf-8", newline="")))[1:]
    kept = [r for r in rows if not r[0].startswith(MODEL)]
    value = {(r[0], r[1], r[2], r[3]): float(r[5]) for r in kept}
    return kept, value


def inputs():
    kept, v = published()
    survey = lambda item: v["SES-2025-report", "2025", "all households", item]
    fifth = lambda q, item: v.get(("SEACEN-2020", "2017", f"fifth {q} by net wealth", item), 0.0)
    bank = lambda item: v["BOT-2025", "2025", "households, end of 2025", f"household debt, {item}"] * 1e6
    out = {
        "households": survey("households"),
        "totals": {"home": survey("of which homes, total") * 1e6, "business property and land": survey("of which business and other property, total") * 1e6,
                   "vehicles": survey("vehicles, total") * 1e6,
                   "savings": (survey("financial assets held as savings, total") - survey("of which gold, jewellery and money lent, total")) * 1e6,
                   "gold and money lent": survey("of which gold, jewellery and money lent, total") * 1e6},
        "debt": survey("average debt per household"),
        "indebted": {None: survey("households with debt") / 100, "2021": v["WB-2023", "2021", "all households", "households with debt"] / 100},
        "shares": {y: np.array([v["UNDP-THDR", y, f"tenth {t}", "share of gross assets"] for t in range(1, 11)]) for y in ("2019", "2021")},
        "owed": np.array([fifth(q, "debt") for q in range(1, 6)]),
        "net": np.array([fifth(q, "net wealth") for q in range(1, 6)]),
        "lenders": bank("total"), "business loans": bank("for business"), "property and vehicle loans": bank("for property") + bank("for cars and motorcycles"),
        "deposits": v["DPA-2024", "2024", "all depositors, end of 2024", "deposits"] * 1e6,
    }
    # the mix of assets by fifth; the poorest fifth's parts are too small to tell apart on the chart
    mix = np.array([[fifth(q, "dwelling"), fifth(q, "business land and buildings"), fifth(q, "vehicles"), fifth(q, "financial assets")]
                    for q in range(2, 6)])
    out["mix"] = np.vstack([[0.25, 0.0, 0.25, 0.5], mix / mix.sum(axis=1, keepdims=True)])
    return kept, out


def assets_by_rank(shares, mean):
    """Spread households inside each tenth of gross assets so that the tenth's mean is its published share."""
    m = shares / shares.sum() * 10 * mean
    edges = np.concatenate([[0.0], np.sqrt(m[:-1] * m[1:])])
    out = np.empty(N)
    n = N // 10
    u = (np.arange(n) + 0.5) / n
    for k in range(10):
        x = edges[k] + (edges[k + 1] - edges[k]) * u if k < 9 else edges[9] * (1 - u) ** -0.5  # a long top tail
        out[k * n:(k + 1) * n] = x * m[k] / x.mean()
    return out


def households(d, seed, c):
    """Assets by kind and surveyed debt for each made household."""
    rng = np.random.default_rng(seed)
    counted = ("home", "business property and land", "vehicles", "savings")
    mean = sum(d["totals"][k] for k in counted) / d["households"]
    a = assets_by_rank(d["shares"][c["asset_year"]], mean)
    fifth = (np.arange(N) * 5) // N
    parts = a[:, None] * d["mix"][fifth]
    for _ in range(25):  # to each kind's published total, keeping each household's total
        parts *= np.array([d["totals"][k] for k in counted]) / d["households"] * N / parts.sum(axis=0)
        parts *= (a / parts.sum(axis=1))[:, None]
    has = rng.random(N) < d["indebted"][c["indebted"]]
    noise = np.exp(c["sigma"] * rng.standard_normal(N))
    limit = SURVEY_MOST * np.exp(MOST_SPREAD * rng.standard_normal(N)) * a
    target = d["owed"] / d["owed"].sum()
    scale = target.copy()
    total = d["debt"] * N
    for _ in range(60):
        debt = np.where(has, scale[fifth] * noise, 0.0)
        for _k in range(30):
            debt = np.minimum(debt * (total / debt.sum()), limit)
        order = np.argsort(a - debt, kind="stable")
        got = np.array([debt[i].sum() for i in np.array_split(order, 5)]) / debt.sum()
        scale *= (target / np.maximum(got, 1e-9)) ** 0.3
        scale /= scale.sum()
    return a, parts, has, debt, rng.standard_normal(N)


def spread(c, d, a, has, debt, z):
    """Add the lenders' debt the survey misses."""
    if not c["missing"]:
        return debt
    lenders = d["lenders"] - (0 if c["business"] else d["business loans"])
    missing = (lenders - d["debt"] * d["households"]) / d["households"] * N
    owns = np.where(has, a, 0.0)
    if c["how"] == "with assets":
        return debt + missing * owns / owns.sum()
    # personal and other loans are what is left beside property, vehicle and business loans
    personal = (d["lenders"] - d["property and vehicle loans"] - d["business loans"] - UNSECURED_SURVEY * d["households"]) / d["households"] * N
    weight = has * 1.0 if c["how"] == "personal equal" else np.sqrt(owns) * np.exp(c["noise"] * z)
    return debt + (missing - personal) * owns / owns.sum() + personal * weight / weight.sum()


def run(d):
    out = {}
    made = {}
    for name, c in CASES.items():
        sums = defaultdict(float)
        for seed in range(1, SEEDS + 1):
            key = (seed, c["asset_year"], c["indebted"], c["sigma"])
            if key not in made:
                made[key] = households(d, seed, c)
            a, parts, has, surveyed, z = made[key]
            part = {"home": parts[:, 0] * c["homes"], "business property and land": parts[:, 1] * c["homes"],
                    "vehicles": parts[:, 2] * c["vehicles"], "savings": parts[:, 3].copy()}
            financial = parts[:, 3]
            part["gold and money lent"] = (d["totals"]["gold and money lent"] / d["households"] * N * financial / financial.sum()
                                           if c["gold"] else np.zeros(N))
            short = max(c["individuals"] * d["deposits"] - d["totals"]["savings"], 0.0)
            part["savings"] = part["savings"] + short / d["households"] * N * financial / financial.sum()
            part["debt"] = spread(c, d, a, has, surveyed, z)
            net = sum(part[x] for x in ASSETS) - part["debt"]
            weight = d["households"] / N
            order = np.argsort(net, kind="stable")
            tenth = np.empty(N, dtype=int)
            tenth[order] = (np.arange(N) * 10) // N
            count = lambda x: np.bincount(tenth, weights=x, minlength=10) * weight
            for item, value in part.items():
                sums[item] += count(value)
            sums["net worth"] += count(net)
            sums["households"] += count(np.ones(N))
            sums["below zero"] += count((net < 0).astype(float))
            sums["top 1%"] += net[order[-N // 100:]].sum() * weight
            sums["median"] += net[order[N // 2]]
            # the model's check: the survey's own picture, to set beside the 2017 tabulation
            seen = a - surveyed
            fifths = np.array_split(np.argsort(seen, kind="stable"), 5)
            sums["seen net"] += np.array([seen[i].sum() for i in fifths]) / seen.sum()
            sums["seen debt"] += np.array([surveyed[i].sum() for i in fifths]) / surveyed.sum()
        out[name] = {k: v / SEEDS for k, v in sums.items()}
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
    add(MODEL, "all", "debt the survey misses", "baht mn", real((d["lenders"] - d["debt"] * total_w) / 1e6))
    add(MODEL, "all", "deposits the survey misses", "baht mn", real((INDIVIDUALS * d["deposits"] - d["totals"]["savings"]) / 1e6))
    for q in range(5):
        add(MODEL, f"fifth {q + 1}", "share of net wealth before the missing debt", "percent", percent(central["seen net"][q]))
        add(MODEL, f"fifth {q + 1}", "share of net wealth in the 2017 tabulation", "percent", percent(d["net"][q] / d["net"].sum()))
        add(MODEL, f"fifth {q + 1}", "share of debt before the missing debt", "percent", percent(central["seen debt"][q]))
        add(MODEL, f"fifth {q + 1}", "share of debt in the 2017 tabulation", "percent", percent(d["owed"][q] / d["owed"].sum()))
    for name, c in cases.items():
        t = MODEL if name == "central" else f"{MODEL} {name}"
        for k in range(10):
            g, hh = f"tenth {k + 1}", c["households"][k]
            add(t, g, "households", "number", real(hh))
            add(t, g, "net worth, all households of the tenth", "baht mn", round(float(c["net worth"][k]) / 1e6, 1))
            add(t, g, "net worth", "baht", real(c["net worth"][k] / hh))
            if name == "central":
                add(t, g, "households below zero", "percent", percent(c["below zero"][k] / hh, 2))
                for item in ASSETS + DEBTS:
                    add(t, g, item, "baht", real(c[item][k] / hh))
        add(t, "all", "households below zero", "percent", percent(c["below zero"].sum() / total_w, 2))
        add(t, "all", "net worth, mean", "baht", real(c["net worth"].sum() / total_w))
        add(t, "all", "net worth, median", "baht", real(c["median"]))
        worth = c["net worth"].sum()
        for group, ks in (("tenth 1", slice(0, 1)), ("tenth 2", slice(1, 2)), ("bottom half", slice(0, 5)), ("top tenth", slice(9, 10))):
            add(t, group, "share of net worth", "percent", percent(c["net worth"][ks].sum() / worth, 2))
        add(t, "top 1%", "share of net worth", "percent", percent(c["top 1%"] / worth, 2))
    for item in ASSETS + DEBTS + ("net worth",):
        add(MODEL, "all", f"{item}, total", "baht mn", real(central[item].sum() / 1e6))

    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "group", "item", "measure", "value"], *rows, *kept])
    print(f"wrote {len(rows)} model rows to {OUT}")
    print("check, net wealth by fifth before missing debt:", " ".join(f"{100 * x:.1f}" for x in central["seen net"]),
          "| 2017:", " ".join(f"{100 * x:.1f}" for x in d["net"] / d["net"].sum()))
    print("check, debt by fifth:", " ".join(f"{100 * x:.1f}" for x in central["seen debt"]), "| 2017:", " ".join(f"{100 * x:.1f}" for x in d["owed"] / d["owed"].sum()))
    for name, c in cases.items():
        means = c["net worth"] / c["households"]
        print(f"{name:46s} t1-5: " + " ".join(f"{m:>10,.0f}" for m in means[:5]) + f" | t10 {means[9]:>11,.0f}  below {100 * c['below zero'].sum() / total_w:4.1f}%"
              f"  t1 {100 * c['net worth'][0] / c['net worth'].sum():6.2f}  top10 {100 * c['net worth'][9] / c['net worth'].sum():.1f}  top1 {100 * c['top 1%'] / c['net worth'].sum():.1f}")
    print("poorest tenth:", {item: real(central[item][0] / central["households"][0]) for item in ASSETS + DEBTS},
          f"below zero {100 * central['below zero'][0] / central['households'][0]:.0f}%")


if __name__ == "__main__":
    main()
