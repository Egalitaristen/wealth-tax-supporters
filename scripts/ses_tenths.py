"""Model Thailand's wealth tenths from published results of the National Statistical Office's Socio-Economic Survey, lenders' totals, the credit
bureau's borrowers and the deposit insurer's table of deposits by size.

The survey measures each household's homes and land, vehicles, financial assets and debts, but its records are released only on an official
letter. This rebuilds a set of households from what has been published out of it, adds the debts and deposits it misses, and splits each
household's net worth equally among its adults of 20 and over. It is a model, not a measurement. Every input is a row of
inequality/thailand/figures.csv with its source in sources.csv. scripts/thailand_tenths.py then fits the richest 1%.

1. Assets: households are spread so that each tenth holds the share of gross assets a UN report gives from the survey, at the 2025 totals
   of homes, business property, vehicles and financial assets (gold, jewellery and money lent are left out). The mix of the four in each
   fifth follows a 2017 tabulation.
2. Adults: each household has the people its tenth by assets had in the 2021 survey, scaled to the 2025 average of 2.5, ADULT_SHARE of them
   adults.
3. Debts as the survey records them: 42.1% of households owe. No household's debt passes about SURVEY_MOST of its assets, and amounts are set
   so that the fifths of net wealth hold the shares of debt the 2017 tabulation shows. That reproduces its net wealth by fifth closely, which
   is the model's check.
4. Debts the survey misses: the Bank of Thailand counts far more household debt than households report, and 38% of the population with a
   formal loan. The difference goes to that many borrowing adults: those of households that report debt first, others drawn from all
   households. Loans for property, vehicles and business follow a power of what a borrower's household owns per adult, personal and other
   loans half that power, each with a random spread of NOISE. The power is set so that the tenth of borrowers owing most owe TOP_DEBT of
   all, as the credit bureau's records showed.
5. Deposits: individuals hold INDIVIDUALS of all deposits, spread as the deposit insurer's depositors are by size, each adult holding at most
   one. Firms' money is placed halfway between holding the largest balances and holding the same share of every size. The survey's bonds and
   shares are added as it records them.
Households are then ranked by net wealth, and adults by their share of it; ten runs are averaged.

Run: python scripts/ses_tenths.py
"""
import csv
import site
import sys
from collections import defaultdict
from pathlib import Path

sys.path.append(site.getusersitepackages())
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))  # per_adult, also when run with -I
import per_adult  # noqa: E402
from ecv_tenths import peoples  # noqa: E402  (the three ways of placing what firms hold)

OUT = Path(__file__).resolve().parent.parent / "inequality" / "thailand" / "figures.csv"
YEAR, SEEDS, N, MODEL = 2025, 10, 100_000, "SES-model"

INDIVIDUALS = 0.5  # of all deposits, the share that is people's; no published split was found
# deposits by size, end of 2024: (size, depositors, baht) — counts from the deposit insurer's report, amounts as Thairath reports them
TIERS = (("up to 1 million", 97_461_481, 2.73e12), ("1 to 5 million", 1_441_274, 2.85e12), ("5 to 10 million", 179_448, 1.21e12),
         ("over 10 million", 168_961, 9.50e12))
DEPOSITS = 16.52e12  # all deposits, end of 2025
SAVING_SPREAD = 1.5  # sigma of logs of the random spread that places adults' deposits
BORROWERS = 0.38  # of the population, the share with a formal loan (Bank of Thailand, 2025)
TOP_DEBT = 0.62  # of all formal debt, what the tenth of borrowers owing most owe (credit bureau records, 2016)
NOISE = 0.6  # sigma of logs of the debts of borrowers whose households own the same
# people in a household by tenth of gross assets, poorest first (the 2021 survey's records, Patmasiriwat and Orsuwan 2024)
SIZE = (2.40, 3.12, 3.40, 3.21, 3.04, 2.94, 2.78, 2.72, 2.54, 2.19)
HOUSEHOLD = 2.5  # people a household, 2025 survey
ADULT_SHARE = 1 - (9485 + 3895) / 65697  # of the population, 20 and over: under 15 in 2025, and 15 to 19 as projected
SURVEY_MOST, MOST_SPREAD = 0.3, 0.5  # a household's surveyed debt is at most about this share of its assets
SIGMA = 1.0  # sigma of logs of surveyed debts among those who owe
UNSECURED_SURVEY = 61_400  # baht per household of the survey's debt is for consumption and education, the rest for property and business
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (1_000_000, 2_000_000, 5_000_000, 10_000_000, 20_000_000, 50_000_000, 100_000_000, 500_000_000, 1_000_000_000, 5_000_000_000)
# Forbes' 2025 list of Thailand's 50 richest: USD 170.5bn, the smallest USD 420m; the baht at the rate The Nation converts it at
LIST_ENTRIES, LIST_USD, LIST_SMALLEST_USD, RATE = 50, 170.5e9, 420e6, 32.4

CENTRAL = dict(asset_year="2021", homes=1.0, vehicles=1.0, gold=False, indebted=None, sigma=SIGMA, missing=True, business=True,
               how="borrowers", borrowers=BORROWERS, top=TOP_DEBT, noise=NOISE, individuals=INDIVIDUALS, savings="midpoint", adults="by tenth")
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
    "debts only with households that report them": dict(CENTRAL, how="reporting"),
    "all missing debt follows what households own": dict(CENTRAL, how="owned"),
    "debt less concentrated": dict(CENTRAL, top=0.52),
    "debt more concentrated": dict(CENTRAL, top=0.72),
    "alike borrowers owe more alike": dict(CENTRAL, noise=0.3),
    "alike borrowers owe more unalike": dict(CENTRAL, noise=0.9),
    "fewer borrowers": dict(CENTRAL, borrowers=0.30),
    "more borrowers": dict(CENTRAL, borrowers=0.45),
    "as many households report debt as in 2021": dict(CENTRAL, indebted="2021"),
    "people hold less of deposits": dict(CENTRAL, individuals=0.35),
    "people hold more of deposits": dict(CENTRAL, individuals=0.65),
    "firms hold the largest deposits": dict(CENTRAL, savings="largest"),
    "firms hold deposits of every size": dict(CENTRAL, savings="every"),
    "deposits topped up by the survey's figures": dict(CENTRAL, savings="survey"),
    "the same adults in every household": dict(CENTRAL, adults="same"),
    "asset shares of 2019": dict(CENTRAL, asset_year="2019"),
}
ASSETS = ("home", "business property and land", "vehicles", "savings", "gold and money lent")
DEBTS = ("debt",)


def published():
    """The published figures already in figures.csv, as rows and as {(table, year, group, item): value}."""
    rows = list(csv.reader(open(OUT, encoding="utf-8", newline="")))[1:]
    rows = [r if len(r) == 7 else [r[0], r[1], "", *r[2:]] for r in rows]
    kept = [r for r in rows if not r[0].startswith((MODEL, "Forbes-2025", "DPA-report", "Thairath-2025", "ADR-2020", "Kaohoon-2025",
                                                    "IPSR-2025", "Projection-2020"))
            and not (r[0] == "KJSS-2023" and r[4] == "people in the household")]
    return kept, {(r[0], r[1], r[3], r[4]): float(r[6]) for r in kept}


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
        "bonds and shares": survey("of which bonds and shares, total") * 1e6,
        "debt": survey("average debt per household"),
        "indebted": {None: survey("households with debt") / 100, "2021": v["WB-2023", "2021", "all households", "households with debt"] / 100},
        "shares": {y: np.array([v["UNDP-THDR", y, f"tenth {t}", "share of gross assets"] for t in range(1, 11)]) for y in ("2019", "2021")},
        "owed": np.array([fifth(q, "debt") for q in range(1, 6)]),
        "net": np.array([fifth(q, "net wealth") for q in range(1, 6)]),
        "lenders": bank("total"), "business loans": bank("for business"), "property and vehicle loans": bank("for property") + bank("for cars and motorcycles"),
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
    """Assets by kind and surveyed debt for each made household, poorest in gross assets first."""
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
    return a, parts, has, debt


def adults_of(c, seed):
    """How many adults each made household has (they stand in order of gross assets)."""
    size = np.array(SIZE) / np.mean(SIZE) * HOUSEHOLD * ADULT_SHARE
    each = np.repeat(size, N // 10) if c["adults"] == "by tenth" else np.full(N, HOUSEHOLD * ADULT_SHARE)
    u = np.random.default_rng((seed, 1)).random(N)
    return np.maximum(np.floor(each) + (u < each - np.floor(each)), 1).astype(int)


def missing_debt(d, c):
    """The lenders' debt the survey misses and its personal part, as sums over the made households."""
    lenders = d["lenders"] - (0 if c["business"] else d["business loans"])
    missing = (lenders - d["debt"] * d["households"]) / d["households"] * N
    # personal and other loans are what is left beside property, vehicle and business loans
    personal = (d["lenders"] - d["property and vehicle loans"] - d["business loans"] - UNSECURED_SURVEY * d["households"]) / d["households"] * N
    return missing, personal


def borrower_debt(d, c, seed, a, has, surveyed, size):
    """Each made household's debt when the missing debt is drawn borrower by borrower."""
    missing, personal = missing_debt(d, c)
    at = np.repeat(np.arange(N), size)  # the household of each adult
    rng = np.random.default_rng((seed, 2))
    u, z = rng.random(len(at)), rng.standard_normal(len(at))
    first = np.zeros(len(at), dtype=bool)
    first[np.concatenate([[0], np.cumsum(size)[:-1]])] = True
    sure = first & has[at]  # a household that reports debt has at least one borrower
    wanted = c["borrowers"] * HOUSEHOLD * N
    borrower = sure | (u < (wanted - sure.sum()) / (len(at) - sure.sum()))
    at, z = at[borrower], z[borrower]
    owned = (a / size)[at]
    mine = (surveyed / np.maximum(np.bincount(at, minlength=N), 1))[at]
    top = len(at) // 10

    def amounts(power):
        secured = owned ** power * np.exp(c["noise"] * z)
        other = owned ** (power if c["how"] == "owned" else power / 2) * np.exp(c["noise"] * z)
        return (missing - personal) * secured / secured.sum() + personal * other / other.sum()

    low, high = 0.0, 3.0
    for _ in range(30):  # the power at which the tenth of borrowers owing most owe their share
        power = (low + high) / 2
        owes = mine + amounts(power)
        held = np.partition(owes, len(owes) - top)[-top:].sum() / owes.sum()
        low, high = (low, power) if held > c["top"] else (power, high)
    extra = amounts(power)
    seen = dict(power=power, top=held, mean=float((mine + extra).mean()), median=float(np.median(mine + extra)), borrowers=len(at))
    return surveyed + np.bincount(at, weights=extra, minlength=N), seen


def reporting_debt(d, c, a, has, surveyed):
    """The earlier rule: the missing debt only to households that report debt."""
    missing, personal = missing_debt(d, c)
    owns = np.where(has, a, 0.0)
    return surveyed + (missing - personal) * owns / owns.sum() + personal * np.sqrt(owns) / np.sqrt(owns).sum()


def run(d):
    each_weight = d["households"] / N
    curves = {}
    for share in (0.35, INDIVIDUALS, 0.65):
        found = {"deposits": dict(brackets=[list(t) for t in TIERS], people=(None, share * sum(t[2] for t in TIERS)))}
        curves[share] = {k: peoples(found, k) for k in ("midpoint", "largest", "every")}
    out, made = {}, {}
    for name, c in CASES.items():
        units_of = {unit: defaultdict(float) for unit in ("households", "adults")}
        sums = defaultdict(float)
        for seed in range(1, SEEDS + 1):
            key = (seed, c["asset_year"], c["indebted"], c["sigma"])
            if key not in made:
                made[key] = households(d, seed, c)
            a, parts, has, surveyed = made[key]
            size = adults_of(c, seed)
            part = {"home": parts[:, 0] * c["homes"], "business property and land": parts[:, 1] * c["homes"],
                    "vehicles": parts[:, 2] * c["vehicles"]}
            financial = parts[:, 3]
            part["gold and money lent"] = (d["totals"]["gold and money lent"] / d["households"] * N * financial / financial.sum()
                                           if c["gold"] else np.zeros(N))
            # deposits
            held = c["individuals"] * DEPOSITS
            if c["savings"] == "survey":
                short = max(held - d["totals"]["savings"], 0.0)
                part["savings"] = financial + short / d["households"] * N * financial / financial.sum()
            else:
                at = np.repeat(np.arange(N), size)
                adults = len(at) * each_weight
                curve = per_adult.deposit_curve(curves[c["individuals"]][c["savings"]], adults)
                z = np.random.default_rng((seed, 3)).standard_normal(len(at))
                place = (financial / size)[at] * np.exp(SAVING_SPREAD * z)
                money = per_adult.by_deposits(curve, place, np.full(len(at), each_weight), np.ones(len(at)), held)
                shares = financial * d["bonds and shares"] / d["totals"]["savings"]
                part["savings"] = np.bincount(at, weights=money, minlength=N) + shares
            # debts
            if not c["missing"]:
                part["debt"] = surveyed
            elif c["how"] == "reporting":
                part["debt"] = reporting_debt(d, c, a, has, surveyed)
            else:
                part["debt"], seen = borrower_debt(d, c, seed, a, has, surveyed, size)
                if name == "central":
                    for k, v in seen.items():
                        sums[f"borrower {k}"] += v
            net = sum(part[x] for x in ASSETS) - part["debt"]
            for unit, s in units_of.items():
                each = np.ones(N) if unit == "households" else size.astype(float)
                per_adult.tally(s, net / each, each * each_weight, np.full(N, each_weight), net, np.zeros(N), part, TOPS, LINES)
            sums["adults"] += size.sum() * each_weight
            if name == "central":  # the model's check: the survey's own picture, to set beside the 2017 tabulation
                plain = a - surveyed
                fifths = np.array_split(np.argsort(plain, kind="stable"), 5)
                sums["seen net"] += np.array([plain[i].sum() for i in fifths]) / plain.sum()
                sums["seen debt"] += np.array([surveyed[i].sum() for i in fifths]) / surveyed.sum()
        out[name] = ({unit: {k: v / SEEDS for k, v in s.items()} for unit, s in units_of.items()}, {k: v / SEEDS for k, v in sums.items()})
    return out


def main():
    kept, d = inputs()
    cases = run(d)
    rows = []
    add = lambda t, year, breakdown, group, item, measure, value: rows.append([t, year, breakdown, group, item, measure, value])
    real = lambda x: round(float(x))
    percent = lambda x, places=1: round(100 * float(x), places)
    mn = lambda x: round(float(x) / 1e6, 1)
    central, seen = cases["central"]
    total_w = d["households"]
    fact = lambda group, item, measure, value: add(MODEL, YEAR, "", group, item, measure, value)
    fact("all", "households", "number", real(total_w))
    fact("all", "adults", "number", real(seen["adults"]))
    fact("all", "debt the survey misses", "baht mn", real((d["lenders"] - d["debt"] * total_w) / 1e6))
    fact("all", "borrowers drawn", "number", real(seen["borrower borrowers"] * total_w / N))
    fact("all", "debt of the tenth of borrowers owing most", "percent", percent(seen["borrower top"]))
    fact("all", "power of what is owned that debts follow", "index", round(float(seen["borrower power"]), 2))
    fact("all", "debt per borrower, mean", "baht", real(seen["borrower mean"]))
    fact("all", "debt per borrower, median", "baht", real(seen["borrower median"]))
    for q in range(5):
        fact(f"fifth {q + 1}", "share of net wealth before the missing debt", "percent", percent(seen["seen net"][q]))
        fact(f"fifth {q + 1}", "share of net wealth in the 2017 tabulation", "percent", percent(d["net"][q] / d["net"].sum()))
        fact(f"fifth {q + 1}", "share of debt before the missing debt", "percent", percent(seen["seen debt"][q]))
        fact(f"fifth {q + 1}", "share of debt in the 2017 tabulation", "percent", percent(d["owed"][q] / d["owed"].sum()))
    found = {"deposits": dict(brackets=[list(t) for t in TIERS], people=(None, INDIVIDUALS * sum(t[2] for t in TIERS)))}
    curve = per_adult.deposit_curve(peoples(found, "midpoint"), seen["adults"])
    for group, top in (("top 1%", 0.01), ("top 10%", 0.1), ("bottom half", 0.5)):
        held = np.interp(top, *curve) / curve[1][-1]
        fact(group, "share of deposits by the sizes of accounts", "percent", percent(1 - held if group == "bottom half" else held))

    for name, (units_of, _) in cases.items():
        for unit, s in units_of.items():
            breakdown = unit if name == "central" else f"{unit}, {name}"
            units = s["units"]
            row = lambda group, item, measure, value: add(MODEL, YEAR, breakdown, group, item, measure, value)
            for k in range(10):
                g = f"tenth {k + 1}"
                row(g, unit, "number", real(units[k]))
                row(g, "net worth, all of the tenth", "baht mn", mn(s["net worth"][k]))
                row(g, "net worth", "baht", real(s["net worth"][k] / units[k]))
                if name == "central":
                    row(g, f"{unit} below zero", "percent", percent(s["below zero"][k] / units[k], 2))
                    for item in ASSETS + DEBTS:
                        row(g, item, "baht", real(s[item][k] / units[k]))
            row("all", unit, "number", real(units.sum()))
            row("all", "net worth, total", "baht mn", mn(s["net worth"].sum()))
            row("all", f"{unit} below zero", "percent", percent(s["below zero"].sum() / units.sum(), 2))
            row("all", "net worth, mean", "baht", real(s["net worth"].sum() / units.sum()))
            row("all", "net worth, median", "baht", real(s["median"]))
            if name != "central":
                continue
            for item in ASSETS + DEBTS:
                row("all", f"{item}, total", "baht mn", mn(s[item].sum()))
            for top in TOPS:
                row(top, "net worth held", "baht mn", mn(s[f"held {top}"]))
                row(top, "begins at", "baht", real(s[f"begins {top}"]))
                row(top, "household records", "number", real(s[f"records {top}"]))
            for line in LINES:
                row(f"above {line}", unit, "number", real(s[f"above {line}"]))
                row(f"above {line}", "excess", "baht mn", mn(s[f"excess {line}"]))
                row(f"above {line}", "household records", "number", real(s[f"records {line}"]))

    # published figures
    for label, count, baht in TIERS:
        add("DPA-report", 2024, "", "all depositors, end of 2024", f"depositors with {label} baht", "number", count)
        add("Thairath-2025", 2024, "", "all depositors, end of 2024", f"deposits of {label} baht", "baht mn", round(baht / 1e6))
    add("DPA-report", 2025, "", "all depositors, end of 2025", "deposits", "baht mn", round(DEPOSITS / 1e6))
    add("IPSR-2025", 2025, "", "population", "under 15", "number", 9_485_000)
    add("IPSR-2025", 2025, "", "population", "all ages", "number", 65_697_000)
    add("Projection-2020", 2020, "", "population", "aged 10 to 14, who are 15 to 19 in 2025", "number", 3_894_705)
    add("ADR-2020", 2016, "", "borrowers, July 2016", "borrowers", "number", 19_245_461)
    add("ADR-2020", 2016, "", "borrowers, July 2016", "debt held by the tenth owing most, at least", "percent", 62)
    add("ADR-2020", 2016, "", "borrowers, July 2016", "debt per borrower, mean", "baht", 510_000)
    add("ADR-2020", 2016, "", "borrowers, July 2016", "debt per borrower, median", "baht", 150_000)
    add("Kaohoon-2025", 2025, "", "population", "with formal debt", "percent", 38)
    for t, size in enumerate(SIZE, 1):
        add("KJSS-2023", 2021, "", f"tenth {t} by assets", "people in the household", "number", size)
    add("Forbes-2025", 2025, "", "all", "entries", "number", LIST_ENTRIES)
    add("Forbes-2025", 2025, "", "all", "net worth", "baht bn", round(LIST_USD * RATE / 1e9, 1))
    add("Forbes-2025", 2025, "", "all", "net worth in dollars", "dollars bn", round(LIST_USD / 1e9, 1))
    add("Forbes-2025", 2025, "", "all", "smallest entry", "dollars mn", round(LIST_SMALLEST_USD / 1e6))

    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "breakdown", "group", "item", "measure", "value"], *rows, *kept])
    print(f"wrote {len(rows)} rows to {OUT}")
    print("check, net wealth by fifth before missing debt:", " ".join(f"{100 * x:.1f}" for x in seen["seen net"]),
          "| 2017:", " ".join(f"{100 * x:.1f}" for x in d["net"] / d["net"].sum()))
    print(f"borrowers {seen['borrower borrowers'] * total_w / N / 1e6:.2f}m, power {seen['borrower power']:.2f}, top tenth {100 * seen['borrower top']:.1f}%, "
          f"mean {seen['borrower mean']:,.0f}, median {seen['borrower median']:,.0f}; adults {seen['adults'] / 1e6:.1f}m")
    for name, (units_of, _) in cases.items():
        for unit, s in units_of.items():
            means = s["net worth"] / s["units"]
            worth = s["net worth"].sum()
            print(f"{name[:26]:26s} {unit:10s} t1-5: " + " ".join(f"{m:>10,.0f}" for m in means[:5]) + f" t10 {means[9]:>11,.0f} below "
                  f"{100 * s['below zero'].sum() / s['units'].sum():4.1f}% t1 {100 * s['net worth'][0] / worth:6.2f} half {100 * s['net worth'][:5].sum() / worth:5.1f} "
                  f"top10 {100 * s['held top 10%'] / worth:.1f} top1 {100 * s['held top 1%'] / worth:.1f} p99 {s['begins top 1%']:,.0f}")


if __name__ == "__main__":
    main()
