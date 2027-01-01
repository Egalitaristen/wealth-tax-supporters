"""Model Argentina's wealth tenths from INDEC's household surveys, the central bank's debt figures and the dollar holdings in the national accounts.

No Argentine survey records what households own and owe. This builds a balance sheet for each household in the permanent household survey
(EPH, 2nd quarter 2026), then ranks households, and adults, by it. It is a model, not a measurement, and every assumption below moves the result.

The inputs are not in this repository. Download from INDEC "EPH_usu_2_Trim_2026_txt.zip", "engho2018_hogares.zip" and
"engho2018_equipamiento.zip", and from the tax agency ARCA "Estadisticas-Tributarias-2024.zip", unpack each into a folder of its own name, add
the central bank's "traser_val.xlsm" (deposits by size; only its cells are read), and point this at the folder that holds them. Only totals and
averages are written to inequality/argentina/figures.csv; a group resting on fewer than 30 household records is not shown.
Sources: INDEC, EPH and ENGHo 2017-2018; Banco Central de la República Argentina; ARCA. The model built on them is ours. Needs pandas, openpyxl
and xlrd.

What each household owns:
  home            an owner's: the asking price of a square metre of flat where it is, times an area by its number of rooms, lower for
                  poorer households and higher for richer ones, less a tenth for the gap between asking and selling prices; a quarter less
                  for a house outside the city of Buenos Aires, half if it does not own the land, three tenths in an informal settlement.
  other property  rent received, a year of it divided by a rental yield.
  vehicles        the cars, pickups and motorcycles of a household like it in the 2017-18 spending survey (same region, tenure, income
                  fifth and size), valued in today's prices by their age then.
  savings         individuals' balances at banks, funds and payment firms, spread as individuals' bank deposits are by size, each adult
                  holding at most one account of each kind and the largest going together; adults are lined up by their household's income
                  per adult, lower for households that say they borrowed in the last three months.
  abroad          dollars in cash, accounts abroad and foreign securities held outside banks and government: the national total, given
                  to the richest households in the shares set in ABROAD_SHARES, within each group in proportion to what else they own.
  Businesses of one's own, pensions and household goods are left out.
Each household's net worth is also split equally among its adults of 20 and over (all of them; at least one).
What it owes:
  loans and cards banks' and other lenders' household loans. Adults are drawn as borrowers at the share the central bank reports for their
                  kind of income, more likely in households that told the survey they borrow or buy on instalments; sizes are drawn
                  very unevenly (most small, a few large) and a household's are limited to CAP_YEARS of its income.
  home loans      drawn among owners, richer ones first, at most HOME_LOAN_MOST of the home's value.
  vehicle loans   drawn among households with vehicles, at most the vehicles' value.
  Debts to family and friends, unpaid bills and taxes, and loans a lender has written off are not counted.

scripts/argentina_tenths.py then fits the richest 1% to the Forbes Argentina list.

Run: python scripts/eph_tenths.py <folder of unpacked files>
"""
import csv
import site
import sys
from collections import defaultdict
from pathlib import Path

sys.path.append(site.getusersitepackages())
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))  # per_adult, also when run with -I
import per_adult  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "argentina" / "figures.csv"
YEAR, DRAWS, SEED = 2026, 40, 20261228

RATE = 1482  # pesos a US dollar, wholesale, 30 June 2026
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (100_000_000, 200_000_000, 500_000_000, 1_000_000_000, 2_000_000_000, 5_000_000_000, 10_000_000_000, 50_000_000_000,
         100_000_000_000, 500_000_000_000)
# the Forbes Argentina list of December 2024, valued in late October 2024: 50 people and families, almost USD 78bn, the smallest USD 420m
FORBES_YEAR, FORBES_ENTRIES, FORBES_USD, FORBES_SMALLEST_USD = 2024, 50, 78.0e9, 420e6
# the wealth tax for 2023, whose two regimes are filed apart: the ordinary one and the prepaid one (REIBP)
ARCA_YEAR, ARCA = 2023, {"ordinary regime": "2.5.1.2.1.1.xls", "prepaid regime": "2.5.2.2.1.1.xls"}
ARCA_LINES = (100_000_000, 300_000_000, 1_000_000_000, 5_000_000_000)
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
# a household that borrowed counts for a quarter of its income squared, so half its income, when its savings are placed
SAVINGS_BY_INCOME, BORROWER_SAVINGS = 2.0, 0.25
HOME_LOAN_MOST, CAP_YEARS = 0.8, 1.0
BORROWER_ODDS, SPREAD = 3.0, 1.5  # odds of having credit if the household says it borrows; spread (sigma of logs) of debt sizes

CENTRAL = dict(price=1.0, odds=BORROWER_ODDS, spread=SPREAD, other_lenders=OTHER_LENDERS, abroad=1.0, shares=ABROAD_SHARES,
               savings="deposits")
# each case changes one thing from the central one; the ends of the range add up what each does to a tenth
CASES = {
    "central": CENTRAL,
    "homes and vehicles worth more": dict(CENTRAL, price=1.25),
    "homes and vehicles worth less": dict(CENTRAL, price=0.75),
    "borrowing answers ignored": dict(CENTRAL, odds=1.0),
    "debt sizes more even": dict(CENTRAL, spread=1.0),
    "debt sizes more uneven": dict(CENTRAL, spread=2.0),
    "banks' loans only": dict(CENTRAL, other_lenders=0.0),
    "savings shared by income": dict(CENTRAL, savings="income"),
    "half the holdings abroad": dict(CENTRAL, abroad=0.5),
    "holdings abroad spread wider": dict(CENTRAL, shares=(0.25, 0.25, 0.30, 0.20)),
    "holdings abroad as declared": dict(CENTRAL, shares="declared"),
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


def deposits(folder):
    """Individuals' deposit accounts by size in June 2026, from the central bank's traser_val.xlsm: {kind: [(bracket, accounts, pesos)]},
    smallest first. Brackets of foreign-currency accounts are in dollars; all balances are in pesos."""
    import openpyxl
    book = openpyxl.load_workbook(folder / "traser_val.xlsm", read_only=True, data_only=True, keep_vba=False)
    sheets = {"current accounts": "Ctacte", "savings accounts": "Aho", "term deposits": "Pla"}

    def blocks(name):
        """The columns of individuals ("personas físicas" or "humanas") in one sheet, pesos then foreign currency: [(bracket, value)]."""
        rows = list(book[name].iter_rows(values_only=True))
        head = next(i for i, r in enumerate(rows) if r and r[0] == "Año")
        june = next(r for r in rows if r and r[0] == 2026.06)
        first = next(i for i in range(head, len(rows)) if isinstance(rows[i][0], float))
        label = lambda c: [str(rows[i][c]).strip() for i in range(head, first) if c < len(rows[i]) and rows[i][c] is not None]
        out = []
        for c in range(2, len(june)):
            if any(x in ("Personas físicas", "Personas humanas") for x in label(c)):
                found, d = [], c + 1
                while d < len(june) and any(x.startswith(("Up to", "From", "Hasta", "De ")) or "999" in x for x in label(d)):
                    bracket = next(x for x in label(d) if x.startswith(("Hasta", "De ", "5.0", "7.5", "10.0", "15.0")))
                    found.append((bracket, june[d] if isinstance(june[d], (int, float)) else 0))
                    d += 1
                # the column for a million and more repeats the brackets that follow it
                out.append([x for x in found if not x[0].startswith("De 1.000.000 y m")])
        if len(out) != 2:
            sys.exit(f"{name}: expected individuals' columns in pesos and in foreign currency")
        return out

    result = {}
    for kind, short in sheets.items():
        counts, held = blocks(f"{short}.cant.$ y u$s"), blocks(f"{short}.sal.$ y u$s")
        for currency, n, value in zip(("pesos", "foreign currency"), counts, held):
            result[f"{kind}, {currency}"] = [(label, count, thousands * 1000) for (label, count), (_, thousands) in zip(n, value)]
    return result


def deposit_curve(accounts, adults):
    """What the richest share x of adults holds if each holds at most one account of each kind and the largest of each go together: (x, pesos).
    Accounts beyond one an adult, the smallest, are left out."""
    series = []
    for brackets in accounts.values():
        largest = brackets[::-1]
        series.append((np.concatenate([[0], np.cumsum([n for _, n, _ in largest])]) / adults,
                       np.concatenate([[0], np.cumsum([v for _, _, v in largest])])))
    x = np.unique(np.concatenate([[0.0, 1.0], *[a[a < 1] for a, _ in series]]))
    return x, sum(np.interp(x, a, v) for a, v in series)


def by_deposits(curve, key, w, adults):
    """Each household's savings when adults, lined up by `key`, hold what the deposit curve gives their places."""
    order = np.argsort(-key, kind="stable")
    stood = np.cumsum((w * adults)[order])
    held = np.interp(stood / stood[-1], *curve)
    each = np.empty(len(key))
    each[order] = np.diff(held, prepend=0) / w[order]
    return SAVINGS * each / (each * w).sum()


def tax_returns(folder):
    """The wealth tax's returns by bracket of taxable assets: {regime: [(from, returns, assets, abroad)]}, pesos of end-2023."""
    out = {}
    for regime, name in ARCA.items():
        sheet = pd.read_excel(folder / "Estadisticas-Tributarias-2024" / name, header=None)
        found = []
        for row in sheet.itertuples(index=False):
            v = [x for x in row if x == x]
            # lower and upper limit, returns, then returns and amounts for all assets, those at home and those abroad
            if len(v) == 9 and all(isinstance(x, (int, float)) or str(x).replace(".", "").isdigit() or x == "y mas" for x in v):
                found.append((float(v[0]), float(v[3]), float(v[4]) * 1e6, float(v[8]) * 1e6))
        total = next([x for x in row if x == x] for row in sheet.itertuples(index=False) if "TOTAL" in [str(x).strip() for x in row])
        if abs(sum(r[2] for r in found) - total[3] * 1e6) > 1e9:
            sys.exit(f"{name}: the brackets do not add up to the total")
        out[regime] = found
    return out


def declared_abroad(returns, households):
    """The shares of declared foreign assets held by as many returns as the richest 0.1%, the next 0.9%, the next 9% and the next 40% of
    households, both regimes together, the brackets taken from the top."""
    both = defaultdict(lambda: [0.0, 0.0])
    for rows in returns.values():
        for low, cases, _, abroad in rows:
            both[low][0] += cases
            both[low][1] += abroad
    lows = sorted(both, reverse=True)
    n = np.concatenate([[0], np.cumsum([both[k][0] for k in lows])])
    held = np.concatenate([[0], np.cumsum([both[k][1] for k in lows])])
    upto = [np.interp(share * households, n, held) / held[-1] for share in (0.001, 0.01, 0.1, 0.5)]
    return tuple(float(x) for x in np.diff(upto, prepend=0))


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


def run(homes, adults, cells, curve, declared):
    """Every case, over the same draws, for households and for adults."""
    w, n = homes.w.to_numpy(), len(homes)
    income = homes.ITF.clip(lower=0).to_numpy(float)
    rank = ranks(homes.IPCF.to_numpy(float), w)
    agglomerate, region = homes.AGLOMERADO.to_numpy(), homes.REGION.to_numpy()
    price = np.array([PRICE["city of Buenos Aires" if a == 32 else "Greater Buenos Aires" if r == 1 else r] for a, r in zip(agglomerate, region)], float)
    area = homes.II1.map(AREA).fillna(AREA_MOST).to_numpy(float)
    owner = homes.II7.isin([1, 2, 8]).to_numpy()
    sizes = {"households": np.ones(n), "adults": adults_20(homes, adults)}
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
        sums = {unit: defaultdict(float) for unit in sizes}
        extra = defaultdict(float)
        shares = declared if c["shares"] == "declared" else c["shares"]
        borrowed = np.where(short, BORROWER_SAVINGS, 1.0)
        if c["savings"] == "deposits":
            saved = by_deposits(curve, income / sizes["adults"] * borrowed ** (1 / SAVINGS_BY_INCOME), w, sizes["adults"])
        else:
            weight = income ** SAVINGS_BY_INCOME * borrowed
            saved = SAVINGS * weight / (weight * w).sum()
        for vehicles, u, z, seed in draws:
            draw = np.random.default_rng(int(seed))
            part = dict(home=home * c["price"], vehicles=vehicles * c["price"], savings=saved)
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
            for share, lower in zip(shares, (0.999, 0.99, 0.9, 0.5)):
                group = (place >= lower) & (place < upper if upper < 1 else True)
                base = np.where(group, np.maximum(here_net, 0), 0.0)
                part["abroad"] += held * share * base / (base * w).sum()
                upper = lower
            net = here_net + part["abroad"]

            for unit, size in sizes.items():
                per_adult.tally(sums[unit], net / size, w * size, w, net, owner, {**part, "yearly income": 12 * income}, TOPS, LINES)
            extra["borrowers"] += (aw * borrower).sum()
            # the drawn debts of adults, to set beside what the debtors' register shows
            b = np.argsort(amount[borrower], kind="stable")
            owed, weight_ = amount[borrower][b], aw[borrower][b]
            line = np.cumsum(weight_) - weight_ / 2
            extra["median debt"] += owed[np.searchsorted(line, weight_.sum() / 2)]
            most = line >= (1 - 0.145) * weight_.sum()
            extra["owed by most indebted"] += (owed[most] * weight_[most]).sum() / (owed * weight_).sum()
            extra["over the cap"] += stuck
            extra["capped"] += capped
        out[name] = ({unit: {k: v / DRAWS for k, v in s.items()} for unit, s in sums.items()}, {k: v / DRAWS for k, v in extra.items()})
    return out


def adults_20(homes, adults):
    """Each household's adults of 20 and over, at least one."""
    return np.maximum(np.bincount(adults[adults.CH06 >= 20].uc, minlength=len(homes)), 1).astype(float)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = Path(sys.argv[1])
    homes, adults = survey(folder)
    total_w = homes.w.sum()
    n20 = adults_20(homes, adults)
    accounts, returns = deposits(folder), tax_returns(folder)
    curve = deposit_curve(accounts, float((homes.w.to_numpy() * n20).sum()))
    declared = declared_abroad(returns, total_w)
    cases = run(homes, adults, donors(folder, homes), curve, declared)

    rows = []
    add = lambda t, year, breakdown, group, item, measure, value: rows.append([t, year, breakdown, group, item, measure, value])
    real = lambda x: round(float(x))
    mn = lambda x: round(float(x) / 1e6, 1)
    bn = lambda x: round(float(x) / 1e9, 1)
    central, extra = cases["central"]
    eph = "EPH-2026T2"
    fact = lambda group, item, measure, value: add(eph, YEAR, "", group, item, measure, value)
    fact("all", "households", "number", real(total_w))
    fact("all", "household records", "number", len(homes))
    fact("all", "adults", "number", real((homes.w.to_numpy() * n20).sum()))
    fact("all", "households that own their home", "percent", round(100 * float(homes.w[homes.II7.isin([1, 2, 8])].sum() / total_w), 1))
    fact("all", "households that rent", "percent", round(100 * float(homes.w[homes.II7 == 3].sum() / total_w), 1))
    fact("all", "households borrowing from banks or lenders", "percent", round(100 * float(homes.w[homes.V15 == 1].sum() / total_w), 1))
    fact("all", "households buying on instalments or credit", "percent", round(100 * float(homes.w[homes.V16 == 1].sum() / total_w), 1))
    fact("all", "household income, mean a month", "pesos", real((homes.ITF * homes.w).sum() / total_w))
    fact("all", "adults drawn as borrowers", "number", real(extra["borrowers"]))
    fact("all", "borrowers' median debt on loans and cards", "pesos", real(extra["median debt"]))
    fact("all", "share owed by the most indebted 14.5% of borrowers", "percent", round(100 * float(extra["owed by most indebted"]), 1))
    for group, share in (("top 1%", 0.01), ("top 10%", 0.1), ("bottom half", None)):
        held = np.interp(share if share else 0.5, *curve) / curve[1][-1]
        fact(group, "share of deposits by the sizes of accounts", "percent", round(100 * float(held if share else 1 - held), 2))

    for name, (units_of, _) in cases.items():
        for unit, s in units_of.items():
            breakdown = unit if name == "central" else f"{unit}, {name}"
            units = s["units"]
            row = lambda group, item, measure, value: add(eph, YEAR, breakdown, group, item, measure, value)
            for k in range(10):
                g = f"tenth {k + 1}"
                row(g, unit, "number", real(units[k]))
                row(g, "net worth, all of the tenth", "pesos mn", mn(s["net worth"][k]))
                row(g, "net worth", "pesos", real(s["net worth"][k] / units[k]))
                if name == "central":
                    row(g, "household records", "number", real(s["records"][k]))
                    row(g, f"{unit} below zero", "percent", round(100 * float(s["below zero"][k] / units[k]), 2))
                    row(g, "share owning their home", "percent", round(100 * float(s["owners"][k] / units[k]), 1))
                    for item in ASSETS + DEBTS + ("yearly income",):
                        row(g, item, "pesos", real(s[item][k] / units[k]))
            row("all", unit, "number", real(units.sum()))
            row("all", "net worth, total", "pesos mn", mn(s["net worth"].sum()))
            row("all", f"{unit} below zero", "percent", round(100 * float(s["below zero"].sum() / units.sum()), 2))
            row("all", "net worth, mean", "pesos", real(s["net worth"].sum() / units.sum()))
            row("all", "net worth, median", "pesos", real(s["median"]))
            if name != "central":
                continue
            for item in ASSETS + DEBTS:
                row("all", f"{item}, total", "pesos bn", bn(s[item].sum()))
            for top in TOPS:
                row(top, "net worth held", "pesos mn", mn(s[f"held {top}"]))
                row(top, "begins at", "pesos", real(s[f"begins {top}"]))
                row(top, "household records", "number", real(s[f"records {top}"]))
            for line in LINES:
                row(f"above {line}", unit, "number", real(s[f"above {line}"]))
                row(f"above {line}", "excess", "pesos mn", mn(s[f"excess {line}"]))
                row(f"above {line}", "household records", "number", real(s[f"records {line}"]))

    for kind, brackets in accounts.items():
        for label, count, value in brackets:
            if count:
                add("BCRA-deposits", YEAR, "", kind, label, "accounts", real(count))
                add("BCRA-deposits", YEAR, "", kind, label, "pesos mn", mn(value))
    for regime, found in returns.items():
        for line in (0, *ARCA_LINES):
            over = [r for r in found if r[0] >= line]
            group = f"above {line}" if line else "all"
            add("ARCA-2024", ARCA_YEAR, regime, group, "returns", "number", real(sum(r[1] for r in over)))
            add("ARCA-2024", ARCA_YEAR, regime, group, "declared assets", "pesos bn", bn(sum(r[2] for r in over)))
            add("ARCA-2024", ARCA_YEAR, regime, group, "declared assets abroad", "pesos bn", bn(sum(r[3] for r in over)))
    for group, share in zip(("top 0.1%", "next 0.9%", "next 9%", "next 40%"), declared):
        add("ARCA-2024", ARCA_YEAR, "", group, "share of declared foreign assets, as many returns as households", "percent", round(100 * share, 2))
    forbes = "Forbes-Argentina-2024"
    add(forbes, FORBES_YEAR, "", "all", "entries", "number", FORBES_ENTRIES)
    add(forbes, FORBES_YEAR, "", "all", "net worth", "pesos bn", round(FORBES_USD * RATE / 1e9, 1))
    add(forbes, FORBES_YEAR, "", "all", "net worth in dollars", "dollars bn", round(FORBES_USD / 1e9, 1))
    add(forbes, FORBES_YEAR, "", "all", "smallest entry", "dollars mn", round(FORBES_SMALLEST_USD / 1e6))

    OUT.parent.mkdir(exist_ok=True)
    # rows other than the model's (published figures we read elsewhere) are kept
    kept = []
    if OUT.exists():
        for r in list(csv.reader(open(OUT, encoding="utf-8", newline="")))[1:]:
            if r and not r[0].startswith((eph, "BCRA-deposits", "ARCA-2024", forbes)):
                kept.append(r if len(r) == 7 else [r[0], r[1], "", *r[2:]])
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "breakdown", "group", "item", "measure", "value"], *rows, *kept])
    print(f"wrote {len(rows)} model rows to {OUT}")
    print("declared foreign assets:", [round(100 * x, 1) for x in declared])
    for name, (units_of, extra_) in cases.items():
        for unit, s in units_of.items():
            means = s["net worth"] / s["units"]
            worth = s["net worth"].sum()
            print(f"{name[:22]:22s} {unit:10s} t1-5: " + " ".join(f"{m / 1e6:>7,.2f}" for m in means[:5]) + f" t10 {means[9] / 1e6:,.0f}m below zero "
                  f"{100 * s['below zero'].sum() / s['units'].sum():.1f}% t1 {100 * s['net worth'][0] / worth:.2f} half {100 * s['net worth'][:5].sum() / worth:.1f} "
                  f"top10 {100 * s['held top 10%'] / worth:.1f} top1 {100 * s['held top 1%'] / worth:.1f} p99 {s['begins top 1%'] / 1e6:,.0f}m")


if __name__ == "__main__":
    main()
