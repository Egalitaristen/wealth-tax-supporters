"""Model Argentina's wealth tenths from INDEC's household surveys, the central bank's debt figures and the dollar holdings in the national accounts.

No Argentine survey records what households own and owe. This builds a balance sheet for each household in the permanent household survey
(EPH, 2nd quarter 2026), then ranks the households by it. It is a model, not a measurement, and every assumption below moves the result.

The inputs are not in this repository. Download from INDEC "EPH_usu_2_Trim_2026_txt.zip", "engho2018_hogares.zip" and
"engho2018_equipamiento.zip", unpack each into a folder of its own name, and point this at the folder that holds those folders. Only
totals and averages of tenths, each resting on hundreds of household records or more, are written to inequality/argentina/figures.csv.
Sources: INDEC, EPH and ENGHo 2017-2018; Banco Central de la República Argentina. The model built on them is ours. Needs pandas.

What each household owns:
  home            an owner's: the asking price of a square metre of flat where it is, times an area by its number of rooms, lower for
                  poorer households and higher for richer ones, less a tenth for the gap between asking and selling prices; a quarter less
                  for a house outside the city of Buenos Aires, half if it does not own the land, three tenths in an informal settlement.
  other property  rent received, a year of it divided by a rental yield.
  vehicles        the cars, pickups and motorcycles of a household like it in the 2017-18 spending survey (same region, tenure, income
                  fifth and size), valued in today's prices by their age then.
  savings         individuals' balances at banks, funds and payment firms, shared out by income to the power SAVINGS_BY_INCOME, with
                  less for households that say they borrowed in the last three months.
  abroad          dollars in cash, accounts abroad and foreign securities held outside banks and government: the national total, given
                  to the richest households in the shares set in ABROAD_SHARES, within each group in proportion to what else they own.
  Businesses of one's own, pensions and household goods are left out.
What it owes:
  loans and cards banks' and other lenders' household loans. Adults are drawn as borrowers at the share the central bank reports for their
                  kind of income, more likely in households that told the survey they borrow or buy on instalments; sizes are drawn
                  very unevenly (most small, a few large) and a household's are limited to CAP_YEARS of its income.
  home loans      drawn among owners, richer ones first, at most HOME_LOAN_MOST of the home's value.
  vehicle loans   drawn among households with vehicles, at most the vehicles' value.
  Debts to family and friends, unpaid bills and taxes, and loans a lender has written off are not counted.

Run: python scripts/argentina_tenths.py <folder of unpacked INDEC files>
"""
import csv
import site
import sys
from collections import defaultdict
from pathlib import Path

sys.path.append(site.getusersitepackages())
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "argentina" / "figures.csv"
YEAR, DRAWS, SEED = 2026, 40, 20261228

RATE = 1482  # pesos a US dollar, wholesale, 30 June 2026
HOUSEHOLDS = 15_932_302  # Census 2022
MINIMUM_WAGE = 376_600  # pesos a month, mid-2026
# household loans, trillion pesos: banks at June 2026 by kind (central bank), other lenders at February 2026
BANK_LOANS = dict(personal=21.8617, mortgage=16.8248, vehicle=3.46549, cards=23.2759, other=4.82954)
OTHER_LENDERS = 13.9
# adults with and without credit (millions) and what those with it owe (trillion pesos), June 2026, by kind of income. The central bank's
# figure for the self-employed includes their business borrowing, so theirs is 2.5 million people at the 4 million pesos each that
# those without a small-business certificate average.
BORROWERS = {"employee": (8.02913, 1.53774, 54.5337), "retired": (2.25346, 4.13769, 5.13051),
             "self-employed": (2.49665, 1.32479, 10.0), "other": (7.41831, 13.3771, 15.1299)}
HOME_LOAN_HOUSEHOLDS, VEHICLE_LOAN_HOUSEHOLDS = 150_000, 400_000  # 185,000 and 418,000 people, some sharing a loan
SAVINGS = 115.58e12  # pesos, individuals, June 2026
ABROAD = dict(cash=262.645e9, securities=129.654e9)  # US dollars, other sectors, 30 September 2026
# share of holdings abroad going to the richest 0.1% of households, the next 0.9%, the next 9% and the next 40%
ABROAD_SHARES = (0.50, 0.25, 0.18, 0.07)

# US dollars a square metre, asking prices in mid-2026: the city of Buenos Aires from TuLugar, Greater Buenos Aires from Zonaprop (its
# north, south and west averaged towards the cheaper two), the other regions rounded from TuLugar's provincial medians
PRICE = {"city of Buenos Aires": 2375, "Greater Buenos Aires": 1750, 40: 1200, 41: 1000, 42: 1100, 43: 1450, 44: 1700}
AREA = {0: 25, 1: 35, 2: 50, 3: 70, 4: 90, 5: 110}  # square metres by rooms; six rooms or more, AREA_MOST
AREA_MOST, ASKING, LOCATION = 135, 0.9, (0.65, 1.35)  # LOCATION: the factor for the poorest and the richest household
HOUSE_DISCOUNT = 0.75  # a house outside the city of Buenos Aires against a flat's price per square metre
NO_LAND, SETTLEMENT, RENT_YIELD = 0.5, 0.3, 0.05
VEHICLES = {541701: (22_000, 0.91, 2_500), 541702: (35_000, 0.92, 5_000), 541703: (2_800, 0.88, 400)}  # car, pickup, motorcycle: new price, kept a year, floor
SAVINGS_BY_INCOME, BORROWER_SAVINGS = 2.0, 0.25  # savings follow income squared; a household that borrowed has a quarter of its share
HOME_LOAN_MOST, CAP_YEARS = 0.8, 1.0
BORROWER_ODDS, SPREAD = 3.0, 1.5  # odds of having credit if the household says it borrows; spread (sigma of logs) of debt sizes

CENTRAL = dict(price=1.0, odds=BORROWER_ODDS, spread=SPREAD, other_lenders=OTHER_LENDERS, abroad=1.0, shares=ABROAD_SHARES,
               saving_power=SAVINGS_BY_INCOME, borrower_savings=BORROWER_SAVINGS)
# each case changes one thing from the central one; the ends of the range add up what each does to a tenth
CASES = {
    "central": CENTRAL,
    "homes and vehicles worth more": dict(CENTRAL, price=1.25),
    "homes and vehicles worth less": dict(CENTRAL, price=0.75),
    "borrowing answers ignored": dict(CENTRAL, odds=1.0),
    "debt sizes more even": dict(CENTRAL, spread=1.0),
    "debt sizes more uneven": dict(CENTRAL, spread=2.0),
    "banks' loans only": dict(CENTRAL, other_lenders=0.0),
    "savings spread more evenly": dict(CENTRAL, saving_power=1.5, borrower_savings=0.5),
    "savings more concentrated": dict(CENTRAL, saving_power=3.0, borrower_savings=0.1),
    "half the holdings abroad": dict(CENTRAL, abroad=0.5),
    "holdings abroad spread wider": dict(CENTRAL, shares=(0.25, 0.25, 0.30, 0.20)),
}
ASSETS = ("home", "other property", "vehicles", "savings", "abroad")
DEBTS = ("loans and cards", "home loans", "vehicle loans")


def survey(folder):
    """The households of the permanent household survey that have an income weight, and their adults."""
    base = folder / "EPH_usu_2_Trim_2026_txt"
    homes = pd.read_csv(base / "usu_hogar_T226.txt", sep=";", low_memory=False, decimal=",")
    people = pd.read_csv(base / "usu_individual_T226.txt", sep=";", low_memory=False, decimal=",")
    key = ["CODUSU", "NRO_HOGAR"]
    homes = homes[homes.PONDIH > 0].reset_index(drop=True)
    homes["w"] = homes.PONDIH * HOUSEHOLDS / homes.PONDIH.sum()
    homes["uc"] = np.arange(len(homes))
    people = people.merge(homes[key + ["uc"]], on=key)
    number = lambda s: pd.to_numeric(s, errors="coerce").clip(lower=0).fillna(0)  # -9 is no answer
    homes["rent received"] = number(people.V8_M).groupby(people.uc).sum().reindex(homes.uc).fillna(0).to_numpy()
    adults = people[people.CH06 >= 18].copy()
    working = adults.ESTADO == 1
    adults["kind"] = np.select(
        [working & (adults.CAT_OCUP == 3) & (adults.PP07H == 1), working & adults.CAT_OCUP.isin([1, 2]), adults.CH06 >= 65],
        ["employee", "self-employed", "retired"], "other")
    return homes, adults


def ranks(values, w):
    """Each household's place from 0 to 1 when lined up by `values`, weighted."""
    order = np.argsort(values, kind="stable")
    place = np.empty(len(values))
    place[order] = (np.cumsum(w[order]) - w[order] / 2) / w.sum()
    return place


def donors(folder, homes):
    """For each household, the vehicle values (US dollars) of the spending-survey households like it, to draw one from."""
    h = pd.read_csv(folder / "engho2018_hogares" / "engho2018_hogares.txt", sep="|", low_memory=False,
                    usecols=["id", "region", "regten", "pondera", "dinpch_t", "cantmiem"])
    e = pd.read_csv(folder / "engho2018_equipamiento" / "engho2018_equipamiento.txt", sep="|", low_memory=False,
                    usecols=["id", "articulo", "cg44", "ng40"])
    e = e[e.articulo.isin(VEHICLES) & e.cg44.isin([1, 2])]
    value = np.zeros(len(e))
    for code, (new, kept, floor) in VEHICLES.items():
        here = (e.articulo == code).to_numpy()
        year = e.ng40.where(e.ng40.between(1950, 2018))
        age = np.clip(2018 - year.fillna(year[here].median()).to_numpy()[here], 0, 40)
        value[here] = np.maximum(floor, new * kept ** age)
    h["vehicles"] = pd.Series(value, index=e.id.to_numpy()).groupby(level=0).sum().reindex(h.id).fillna(0).to_numpy()
    h["fifth"] = np.ceil(h.dinpch_t / 2).clip(1, 5).astype(int)
    h["size"] = np.digitize(h.cantmiem, [3, 5])
    h["tenure"] = h.regten

    region = homes.REGION.map({1: 1, 43: 2, 40: 3, 41: 4, 42: 5, 44: 6}).to_numpy()
    tenure = np.select([homes.II7.isin([1, 2, 8]), homes.II7 == 3], [1, 2], 3)
    fifth = np.minimum((5 * ranks(homes.IPCF.to_numpy(float), homes.w.to_numpy())).astype(int), 4) + 1
    size = np.digitize(homes.IX_TOT, [3, 5])
    levels = [["region", "tenure", "fifth", "size"], ["region", "tenure", "fifth"], ["tenure", "fifth"]]
    tables = []
    for level in levels:
        tables.append({k if isinstance(k, tuple) else (k,): (g.vehicles.to_numpy(), (g.pondera / g.pondera.sum()).to_numpy())
                       for k, g in h.groupby(level)})
    pools, cells = [], {}
    for i, row in enumerate(zip(region, tenure, fifth, size)):
        full = dict(region=row[0], tenure=row[1], fifth=row[2], size=row[3])
        for level, table in zip(levels, tables):
            k = tuple(full[c] for c in level)
            if k in table and len(table[k][0]) >= 20:
                cells.setdefault((tuple(level), k), []).append(i)
                pools.append(None)
                break
        else:
            sys.exit(f"no donor household for {full}")
    lookup = {level: table for level, table in zip(map(tuple, levels), tables)}
    return [(np.array(who), *lookup[level][k]) for (level, k), who in cells.items()]


def fit(amount, w, limit):
    """Cut what is over each limit and move it to those with room, in proportion to what they have. What finds no room stays where it was."""
    total, start = (w * amount).sum(), amount
    for _ in range(100):
        amount = np.minimum(amount, limit)
        over = total - (w * amount).sum()
        room = amount < limit
        if over < 1e8 or not (w * amount)[room].sum():
            break
        amount = amount + np.where(room, over * amount / (w * amount)[room].sum(), 0)
    left = max(total - (w * amount).sum(), 0)
    return amount + left * start / (w * start).sum(), left


def pick(rng, chance, w, households):
    """Draw about `households` households, those with higher `chance` more often."""
    order = np.argsort(np.log(rng.random(len(chance))) / np.maximum(chance, 1e-12), kind="stable")[::-1]
    order = order[chance[order] > 0]
    chosen = np.zeros(len(chance), dtype=bool)
    chosen[order[: np.searchsorted(np.cumsum(w[order]), households) + 1]] = True
    return chosen


def run(homes, adults, cells):
    """Every case, over the same draws."""
    w, n = homes.w.to_numpy(), len(homes)
    income = homes.ITF.clip(lower=0).to_numpy(float)
    rank = ranks(homes.IPCF.to_numpy(float), w)
    agglomerate, region = homes.AGLOMERADO.to_numpy(), homes.REGION.to_numpy()
    price = np.array([PRICE["city of Buenos Aires" if a == 32 else "Greater Buenos Aires" if r == 1 else r] for a, r in zip(agglomerate, region)], float)
    area = homes.II1.map(AREA).fillna(AREA_MOST).to_numpy(float)
    owner = homes.II7.isin([1, 2, 8]).to_numpy()
    home = (np.where(owner, price * area * (LOCATION[0] + (LOCATION[1] - LOCATION[0]) * rank) * ASKING, 0.0)
            * np.where((homes.IV1 == 1) & (agglomerate != 32), HOUSE_DISCOUNT, 1.0)
            * np.where(homes.II7 == 2, NO_LAND, 1.0) * np.where(homes.IV12_3 == 1, SETTLEMENT, 1.0) * RATE)
    other = homes["rent received"].to_numpy(float) * 12 / RENT_YIELD
    short = ((homes.V14 == 1) | (homes.V15 == 1)).to_numpy()  # borrowed from family or a lender in the last three months
    borrows = ((homes.V15 == 1) | (homes.V16 == 1)).to_numpy()

    at = adults.uc.to_numpy()
    aw, kind = w[at], adults.kind.to_numpy()
    floor = np.maximum(income, MINIMUM_WAGE)
    size_by_income = np.sqrt(floor[at] / (floor[at] * aw).sum() * aw.sum())
    total_borrowed = sum(t for _, _, t in BORROWERS.values())

    rng = np.random.default_rng(SEED)
    draws = []
    for _ in range(DRAWS):
        vehicles = np.zeros(n)
        for who, values, p in cells:
            vehicles[who] = rng.choice(values, size=len(who), p=p)
        draws.append((vehicles * RATE, rng.random(len(adults)), rng.standard_normal(len(adults)), rng.integers(1 << 62)))

    out = {}
    for name, c in CASES.items():
        loans = (sum(BANK_LOANS.values()) + c["other_lenders"]) * 1e12
        mortgage_total, vehicle_total = BANK_LOANS["mortgage"] * 1e12, BANK_LOANS["vehicle"] * 1e12
        unsecured = loans - mortgage_total - vehicle_total
        # each kind's chance of credit, with `odds` for households that say they borrow, keeping the reported share of the kind
        chance = np.zeros(len(adults))
        for k, (with_, without, _) in BORROWERS.items():
            here = kind == k
            share, flag = with_ / (with_ + without), borrows[at][here]
            low, high = -30.0, 30.0
            for _ in range(60):
                mid = (low + high) / 2
                p = 1 / (1 + np.exp(-(mid + np.log(c["odds"]) * flag)))
                low, high = (mid, high) if (p * aw[here]).sum() < share * aw[here].sum() else (low, mid)
            chance[here] = p
        sums = defaultdict(float)
        for vehicles, u, z, seed in draws:
            draw = np.random.default_rng(int(seed))
            weight = income ** c["saving_power"] * np.where(short, c["borrower_savings"], 1.0)
            part = dict(home=home * c["price"], vehicles=vehicles * c["price"], savings=SAVINGS * weight / (weight * w).sum())
            part["other property"] = other
            borrower = u < chance
            amount = np.zeros(len(adults))
            for k, (_, _, owed) in BORROWERS.items():
                here = borrower & (kind == k)
                raw = size_by_income[here] * np.exp(c["spread"] * z[here])
                amount[here] = unsecured * owed / total_borrowed * raw / (raw * aw[here]).sum()
            debt = np.bincount(at, weights=amount, minlength=n)
            has = debt > 0
            capped = (w * (debt > CAP_YEARS * 12 * floor)).sum() / w[has].sum()
            debt[has], stuck = fit(debt[has], w[has], CAP_YEARS * 12 * floor[has])
            part["loans and cards"] = debt
            chosen = pick(draw, np.where(owner, income ** 2, 0.0), w, HOME_LOAN_HOUSEHOLDS)
            raw = np.where(chosen, part["home"], 0.0)
            loan = raw * mortgage_total / (raw * w).sum()
            loan[chosen], _ = fit(loan[chosen], w[chosen], HOME_LOAN_MOST * part["home"][chosen])
            part["home loans"] = loan
            chosen = pick(draw, np.where(vehicles > 0, income, 0.0), w, VEHICLE_LOAN_HOUSEHOLDS)
            raw = np.where(chosen, part["vehicles"], 0.0)
            loan = raw * vehicle_total / (raw * w).sum()
            loan[chosen], _ = fit(loan[chosen], w[chosen], part["vehicles"][chosen])
            part["vehicle loans"] = loan

            here_net = sum(part[a] for a in ASSETS if a != "abroad") - sum(part[d] for d in DEBTS)
            place = ranks(here_net, w)
            held = c["abroad"] * sum(ABROAD.values()) * RATE
            part["abroad"] = np.zeros(n)
            upper = 1.0
            for share, lower in zip(c["shares"], (0.999, 0.99, 0.9, 0.5)):
                group = (place >= lower) & (place < upper if upper < 1 else True)
                base = np.where(group, np.maximum(here_net, 0), 0.0)
                part["abroad"] += held * share * base / (base * w).sum()
                upper = lower
            net = here_net + part["abroad"]

            order = np.argsort(net, kind="stable")
            below = np.cumsum(w[order]) - w[order] / 2
            tenth = np.empty(n, dtype=int)
            tenth[order] = np.minimum((10 * below / w.sum()).astype(int), 9)
            count = lambda x: np.bincount(tenth, weights=x, minlength=10)
            for key, value in {**part, "yearly income": 12 * income}.items():
                sums[key] += count(w * value)
            sums["owners"] += count(w * owner)
            richest = order[below >= 0.99 * w.sum()]
            sums["top 1%"] += (w[richest] * net[richest]).sum()
            sums["net worth"] += count(w * net)
            sums["households"] += count(w)
            sums["records"] += count(np.ones(n))
            sums["below zero"] += count(w * (net < 0))
            sums["median"] += net[order][np.searchsorted(below, w.sum() / 2)]
            sums["borrowers"] += (aw * borrower).sum()
            # the drawn debts of adults, to set beside what the debtors' register shows
            b = np.argsort(amount[borrower], kind="stable")
            owed, weight_ = amount[borrower][b], aw[borrower][b]
            line = np.cumsum(weight_) - weight_ / 2
            sums["median debt"] += owed[np.searchsorted(line, weight_.sum() / 2)]
            most = line >= (1 - 0.145) * weight_.sum()
            sums["owed by most indebted"] += (owed[most] * weight_[most]).sum() / (owed * weight_).sum()
            sums["over the cap"] += stuck
            sums["capped"] += capped
        out[name] = {k: v / DRAWS for k, v in sums.items()}
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = Path(sys.argv[1])
    homes, adults = survey(folder)
    cases = run(homes, adults, donors(folder, homes))
    total_w = homes.w.sum()

    rows = []
    add = lambda t, group, item, measure, value: rows.append([t, YEAR, group, item, measure, value])
    real = lambda x: round(float(x))
    central = cases["central"]
    eph = "EPH-2026T2"
    add(eph, "all", "households", "number", real(total_w))
    add(eph, "all", "household records", "number", len(homes))
    add(eph, "all", "adults", "number", real(homes.w.to_numpy()[adults.uc].sum()))
    add(eph, "all", "households that own their home", "percent", round(100 * float(homes.w[homes.II7.isin([1, 2, 8])].sum() / total_w), 1))
    add(eph, "all", "households that rent", "percent", round(100 * float(homes.w[homes.II7 == 3].sum() / total_w), 1))
    add(eph, "all", "households borrowing from banks or lenders", "percent", round(100 * float(homes.w[homes.V15 == 1].sum() / total_w), 1))
    add(eph, "all", "households buying on instalments or credit", "percent", round(100 * float(homes.w[homes.V16 == 1].sum() / total_w), 1))
    add(eph, "all", "household income, mean a month", "pesos", real((homes.ITF * homes.w).sum() / total_w))
    add(eph, "all", "adults drawn as borrowers", "number", real(central["borrowers"]))
    add(eph, "all", "borrowers' median debt on loans and cards", "pesos", real(central["median debt"]))
    add(eph, "all", "share owed by the most indebted 14.5% of borrowers", "percent", round(100 * float(central["owed by most indebted"]), 1))

    for name, c in cases.items():
        t = eph if name == "central" else f"{eph} {name}"
        for k in range(10):
            g, hh = f"tenth {k + 1}", c["households"][k]
            add(t, g, "households", "number", real(hh))
            add(t, g, "net worth, all households of the tenth", "pesos mn", round(float(c["net worth"][k]) / 1e6, 1))
            add(t, g, "net worth", "pesos", real(c["net worth"][k] / hh))
            if name == "central":
                add(t, g, "household records", "number", real(c["records"][k]))
                add(t, g, "households below zero", "percent", round(100 * float(c["below zero"][k] / hh), 2))
                add(t, g, "households that own their home", "percent", round(100 * float(c["owners"][k] / hh), 1))
                for item in ASSETS + DEBTS + ("yearly income",):
                    add(t, g, item, "pesos", real(c[item][k] / hh))
        add(t, "all", "households below zero", "percent", round(100 * float(c["below zero"].sum() / total_w), 2))
        add(t, "all", "net worth, mean", "pesos", real(c["net worth"].sum() / total_w))
        add(t, "all", "net worth, median", "pesos", real(c["median"]))
        worth = c["net worth"].sum()
        for group, ks in (("tenth 1", slice(0, 1)), ("tenth 2", slice(1, 2)), ("bottom half", slice(0, 5)), ("top tenth", slice(9, 10))):
            add(t, group, "share of net worth", "percent", round(100 * float(c["net worth"][ks].sum() / worth), 2))
        add(t, "top 1%", "share of net worth", "percent", round(100 * float(c["top 1%"] / worth), 2))
    for item in ASSETS + DEBTS + ("net worth",):
        add(eph, "all", f"{item}, total", "pesos bn", round(float(central[item].sum()) / 1e9, 1))

    OUT.parent.mkdir(exist_ok=True)
    # rows other than the model's (published figures we read elsewhere) are kept
    kept = []
    if OUT.exists():
        kept = [r for r in csv.reader(open(OUT, encoding="utf-8", newline="")) if r and r[0] != "table" and not r[0].startswith(eph)]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "group", "item", "measure", "value"], *rows, *kept])
    print(f"wrote {len(rows)} model rows to {OUT}")
    for name, c in cases.items():
        means = c["net worth"] / c["households"]
        print(f"{name:30s} t1-5: " + " ".join(f"{m / 1e6:>8,.2f}" for m in means[:5]) + f" | t10 {means[9] / 1e6:,.0f}m  below zero {100 * c['below zero'].sum() / total_w:.1f}%"
              f"  t1 share {100 * c['net worth'][0] / c['net worth'].sum():.2f}  top10 {100 * c['net worth'][9] / c['net worth'].sum():.1f}  top1 {100 * c['top 1%'] / c['net worth'].sum():.1f}  capped {100 * c['capped']:.1f}% of borrowing homes")


if __name__ == "__main__":
    main()
