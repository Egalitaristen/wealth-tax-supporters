"""Model Ecuador's wealth tenths from INEC's household income and expenditure survey (ENIGHUR 2024-2025) and national banking totals.

The survey records each household's home and the rent it pays or would pay, the other homes, premises and plots of land it owns, its vehicles,
which members hold an account or a card, and a year of loans taken, loan repayments and savings. It asks nobody what anything they own is
worth today, how much they have saved or how much they owe. This builds a balance sheet for each household from what it does record, then
ranks the households by it. It is a model, not a measurement, and every assumption below moves the result.

The inputs are not in this repository. Download DATOS_ABIERTOS_ENIGHUR_v1.zip (the CSV open data of ENIGHUR 2024-2025) from INEC's survey
page, unpack it, and point this at the folder. Only totals and averages of tenths, each resting on thousands of household records, are
written to inequality/ecuador/figures.csv.
Source: Instituto Nacional de Estadística y Censos (CC BY 4.0), Encuesta Nacional de Ingresos y Gastos de los Hogares Urbanos y Rurales
2024-2025. The model built on it is ours. Needs pandas.

What each household owns:
  home            an owner's: a year of the rent it says it would pay, times the price-to-rent ratio of the survey's own buyers (the middle
                  price paid for a house or flat over a year of the buyer's rent).
  other property  further homes and premises it reports owning, at the typical home value nearby, or what the rent it receives implies if
                  that is more. Where the reports fall short of the homes others rent or live in for free, the rest is drawn among other
                  households, richer ones more often.
  land            each plot, farmed or not, at the middle price paid for a plot in the survey.
  vehicles        each car, motorcycle and business vehicle: the middle price paid for its kind, losing a share a year, a further one of the
                  same kind at half.
  savings         people's deposits (cooperatives in full, INDIVIDUALS of what banks hold) among adults with an account, in unequal shares
                  set so that large balances hold about the share the cooperative supervisor's table shows.
  Businesses of one's own, shares, pensions, severance funds and household goods are left out.
What it owes:
  home loans      the national total of banks, cooperatives and the social security bank, to households paying off their home and to further
                  owners with large repayments, HOME_LOAN_HOUSEHOLDS in all. A home with a loan is worth at least the loan divided by
                  HOME_LOAN_MOST.
  other debt      consumer credit and the social security bank's personal and pawn loans, to households that repaid or took a loan in the
                  year or hold a card, in proportion to what they repaid and took, a household's limited to CAP_YEARS of its income.
  Business loans and microcredit (their assets are not counted), debts to family and moneylenders, unpaid bills and taxes are not counted.

Run: python scripts/ecuador_tenths.py <folder of unpacked INEC files>
"""
import csv
import site
import sys
from collections import defaultdict
from pathlib import Path

sys.path.append(site.getusersitepackages())
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "ecuador" / "figures.csv"
YEAR, DRAWS, SEED = 2025, 40, 20261227

MINIMUM_WAGE = 470  # US dollars a month, 2025
# deposits, US dollars: all cooperatives' (supervisor, December 2025) and all private banks' and cooperatives' together (central bank,
# November 2025)
COOPERATIVE_DEPOSITS, ALL_DEPOSITS = 26.347e9, 39.261e9 + 42.983e9
INDIVIDUALS = 0.5  # of what banks hold, the share that is people's; no published split was found
# loans outstanding: banks and cooperatives (central bank, November 2025) and the social security bank (December 2025)
CONSUMER, HOUSING, MICRO = 30.470e9, 4.465e9, 10.645e9 + 1.081e9
SOCIAL_HOME, SOCIAL_PERSONAL, SOCIAL_PAWN = 6.683e9, 5.842e9, 0.072e9
HOME_LOAN_HOUSEHOLDS = 300_000
HOME_LOAN_MOST, YEARLY_PAYMENT, CAP_YEARS = 0.8, 0.12, 2.0  # a year's payment on a home loan as a share of what is owed
TAKEN = 0.5  # a loan taken in the year counts this much of its size beside the year's repayments
CARD_ONLY = 0.4  # a card without a loan owes this much of what the typical borrower owes
NOISE = 0.5  # sigma of logs of debt against what was repaid
SAVER = 1.0  # a household that saved, drew savings or got interest holds this much more, per adult with an account
SAVING_SPREAD = 1.75  # sigma of logs of balances, set so large balances hold about the share the cooperative table shows
LARGE = 50_000  # the cooperative table's largest band
KEPT_A_YEAR, EXTRA = 0.9, 0.5  # a vehicle's value kept each year; a further one of a kind against the first
LANDLORD_SHARE, LANDLORD_POWER = 0.1, 2.0

CENTRAL = dict(price=1.0, land="middle", farm=True, goods=1.0, income_only=False, noise=NOISE, more=0.0, cap=CAP_YEARS, drawn=True,
               micro=False, social=True, wide=SAVING_SPREAD, individuals=INDIVIDUALS, unreported=True, landlords=LANDLORD_SHARE,
               landlord_power=LANDLORD_POWER)
# each case changes one thing from the central one; the ends of the range add up what each does to a tenth
CASES = {
    "central": CENTRAL,
    "homes worth more": dict(CENTRAL, price=1.25),
    "homes worth less": dict(CENTRAL, price=0.75),
    "land dearer": dict(CENTRAL, land="upper"),
    "land cheaper": dict(CENTRAL, land="lower"),
    "farm land left out": dict(CENTRAL, farm=False),
    "vehicles worth more": dict(CENTRAL, goods=1.4),
    "vehicles worth less": dict(CENTRAL, goods=0.7),
    "debts follow income alone": dict(CENTRAL, income_only=True),
    "debt sizes follow repayments closely": dict(CENTRAL, noise=0.0),
    "debt sizes more uneven": dict(CENTRAL, noise=1.0),
    "more people borrow": dict(CENTRAL, more=0.25),
    "debts limited to one year of income": dict(CENTRAL, cap=1.0),
    "debts limited to four years of income": dict(CENTRAL, cap=4.0),
    "home loans only where the household says so": dict(CENTRAL, drawn=False),
    "microcredit counted": dict(CENTRAL, micro=True),
    "social security personal loans left out": dict(CENTRAL, social=False),
    "savings spread more evenly": dict(CENTRAL, wide=SAVING_SPREAD - 0.4),
    "savings more concentrated": dict(CENTRAL, wide=SAVING_SPREAD + 0.4),
    "people hold less of bank deposits": dict(CENTRAL, individuals=0.35),
    "people hold more of bank deposits": dict(CENTRAL, individuals=0.65),
    "rented homes only as reported": dict(CENTRAL, unreported=False),
    "rented homes all with those who report property": dict(CENTRAL, landlords=0.0),
    "rented homes spread wider": dict(CENTRAL, landlords=0.25, landlord_power=1.0),
}
ASSETS = ("home", "other property", "land", "vehicles", "savings")
DEBTS = ("other debt", "home loans")
# the belongings table's numbering
ITEMS = {26: "motorcycle", 27: "car", 34: "business vehicle", 35: "house", 36: "flat", 37: "premises", 38: "plot", 39: "farm plot"}


def read(folder, name, columns):
    files = sorted(folder.rglob(f"{name}.csv"))
    if len(files) != 1:
        sys.exit(f"expected one {name}.csv under {folder}")
    with files[0].open("rb") as handle:
        header = handle.readline().decode("utf-8-sig")
    sep = ";" if header.count(";") > header.count(",") else ","
    d = pd.read_csv(files[0], sep=sep, dtype=str, usecols=columns, encoding="utf-8-sig", encoding_errors="replace")
    return d


def number(s):
    """A column as numbers; decimals may be marked by commas."""
    return pd.to_numeric(s.astype(str).str.strip().str.replace(",", ".", regex=False), errors="coerce")


def amount(s):
    """A sum of money: positive, and not one of the survey's codes for no answer."""
    v = number(s)
    return v.where((v > 0) & (v < 999_999))


def median(values, w, at=0.5):
    order = np.argsort(values)
    return float(values[order][np.searchsorted(np.cumsum(w[order]), at * w.sum())])


def ranks(values, w):
    order = np.argsort(values, kind="stable")
    place = np.empty(len(values))
    place[order] = (np.cumsum(w[order]) - w[order] / 2) / w.sum()
    return place


def survey(folder):
    """One table of households, one of adults, and the prices the survey's own purchases give."""
    homes = read(folder, "ENIGHUR_F1_VIVIENDA", ["Identif_hog", "Identif_upm", "Fexp", "AREA", "PROVINCIA", "VI30", "VI31"])
    totals = read(folder, "ENIGHUR25_HOGARES_AGREGADOS", ["Identif_hog", "NUMPERS", "ing_cor_tot"])
    homes = homes.merge(totals, on="Identif_hog", how="left", validate="1:1")
    homes["w"], homes["tenure"] = number(homes.Fexp), number(homes.VI30)
    homes["members"], homes["income"] = number(homes.NUMPERS), 12 * number(homes.ing_cor_tot).fillna(0).clip(lower=0)
    homes["rent"] = number(homes.VI31).where(lambda v: (v > 0) & (v < 9999))
    if homes.tenure.isna().any():
        sys.exit("some households have no tenure")
    homes["n"] = np.arange(len(homes))
    index = homes.set_index("Identif_hog").n

    belongings = read(folder, "ENIGHUR_F1_EQUIPAMIENTO", ["Identif_hog", "Identif_upm", "EQ00", "EQ01", "EQ02", "EQ03"])
    belongings["item"] = number(belongings.EQ00)
    belongings = belongings[belongings.item.isin(ITEMS) & (number(belongings.EQ01) == 1)].copy()
    # this table's household number lacks the first two characters of the others'
    short = pd.Series(homes.n.to_numpy(), index=pd.MultiIndex.from_arrays([homes.Identif_upm, homes.Identif_hog.str[2:]]))
    belongings["n"] = short.reindex(pd.MultiIndex.from_frame(belongings[["Identif_upm", "Identif_hog"]])).to_numpy()
    if belongings.n.isna().any():
        sys.exit("some belongings belong to no household")
    belongings["n"] = belongings.n.astype(int)
    belongings["count"] = number(belongings.EQ02).where(lambda v: v.between(1, 50)).fillna(1)
    belongings["age"] = number(belongings.EQ03).where(lambda v: v.between(0, 60))
    for code, name in ITEMS.items():
        mine = belongings[belongings.item == code].set_index("n")
        homes[name] = mine["count"].reindex(homes.n).fillna(0).to_numpy()
        if code in (26, 27, 34):
            homes[f"{name} age"] = mine.age.reindex(homes.n).fillna(mine.age.median()).to_numpy()

    flows = read(folder, "ENIGHUR_F1_PERCEPTOR13_PARTEH", ["Identif_hog", "PER13H01", "PER13H04"])
    flows["code"], flows["value"] = number(flows.PER13H01), amount(flows.PER13H04)
    for code, name in ((1801001, "drew savings"), (1801002, "borrowed"), (1901001, "saved"), (1901003, "repaid")):
        homes[name] = flows[flows.code == code].groupby("Identif_hog").value.sum().reindex(homes.Identif_hog).fillna(0).to_numpy()
    capital = read(folder, "ENIGHUR_F1_PERCEPTOR13_PARTEF", ["Identif_hog", "PER13F01", "PER13F03"])
    capital["code"], capital["value"] = number(capital.PER13F01), amount(capital.PER13F03)
    for code, name in ((1745002, "interest"), (1745004, "rent received")):  # over the last three months
        homes[name] = 4 * capital[capital.code == code].groupby("Identif_hog").value.sum().reindex(homes.Identif_hog).fillna(0).to_numpy()

    people = read(folder, "ENIGHUR_F1_PERSONAS", ["Identif_hog", "P04", "PA50", "PA52A_1", "PA52B_1"])
    adults = people[number(people.P04) >= 18].copy()
    adults["uc"] = index.reindex(adults.Identif_hog).to_numpy()
    if adults.uc.isna().any():
        sys.exit("some adults belong to no household")
    adults["uc"] = adults.uc.astype(int)
    adults["account"] = number(adults.PA50).isin([1, 2, 3])
    adults["card"] = (number(adults.PA52A_1) == 1) | (number(adults.PA52B_1) == 1)
    homes["card"] = adults.groupby("uc").card.any().reindex(homes.n, fill_value=False).to_numpy()

    weight = homes.set_index("Identif_hog").w
    bought = read(folder, "ENIGHUR_F2_GVEHICULOS_COMPRA", ["Identif_hog", "GVCSN", "GVC01E", "GVC05"])
    bought = bought[number(bought.GVCSN) == 1].copy()
    bought["price"] = number(bought.GVC05).where(lambda v: (v > 0) & (v < 9_999_999))
    bought = bought.dropna(subset=["price"])
    bought["w"] = weight.reindex(bought.Identif_hog).to_numpy()
    kind = bought.GVC01E.fillna("")
    car = bought[kind.str.startswith(("Autom", "Camioneta", "Otros autom"))]
    moto = bought[kind.str.startswith(("Motocicleta", "Scooter"))]
    prices = {"car": median(car.price.to_numpy(), car.w.to_numpy()), "cars bought": len(car),
              "motorcycle": median(moto.price.to_numpy(), moto.w.to_numpy()), "motorcycles bought": len(moto)}

    property_bought = read(folder, "ENIGHUR_F2_GBIENESRAICES_COMPRA", ["Identif_hog", "GBRCSN", "GBRC01D", "GBRC03", "GBRC05"])
    property_bought = property_bought[number(property_bought.GBRCSN) == 1].copy()
    property_bought["price"] = number(property_bought.GBRC05).where(lambda v: (v > 0) & (v < 9_999_999))
    property_bought = property_bought.dropna(subset=["price"])
    property_bought["w"] = weight.reindex(property_bought.Identif_hog).to_numpy()
    plots = property_bought[property_bought.GBRC01D == "Terreno"]
    for label, at in (("lower", 0.25), ("middle", 0.5), ("upper", 0.75)):
        prices[f"plot {label}"] = median(plots.price.to_numpy(), plots.w.to_numpy(), at)
    prices["plots bought"] = len(plots)
    # price against rent: households that paid for a house or flat in the year and now live in a home of their own
    dwellings = property_bought[property_bought.GBRC01D.isin(["Casa", "Departamento"]) & (number(property_bought.GBRC03) == 1)
                                & (property_bought.price > 3000)]
    dwellings = dwellings.merge(homes[["Identif_hog", "tenure", "rent"]], on="Identif_hog")
    dwellings = dwellings[dwellings.tenure.isin([1, 2]) & dwellings.rent.notna()]
    prices["ratio"] = round(float((dwellings.price / (12 * dwellings.rent)).median()), 1)
    prices["ratio buyers"] = len(dwellings)
    return homes, adults, prices


def values(homes, prices):
    """Home values, the typical home nearby, what is owned beside the home, and the value of the homes rented or lent to households."""
    w = homes.w.to_numpy(float)
    owner = homes.tenure.isin([1, 2, 3]).to_numpy()
    rent = homes.rent.to_numpy(float)
    typical = np.empty(len(homes))
    for _, rows in homes.groupby(["PROVINCIA", "AREA"]).indices.items():
        have = rows[owner[rows] & ~np.isnan(rent[rows])]
        have = have if len(have) else np.flatnonzero(owner & ~np.isnan(rent))
        typical[rows] = median(rent[have], w[have])
    rent = np.where(np.isnan(rent), typical, rent)
    year = 12 * prices["ratio"]
    home = np.where(owner, rent * year, 0.0)
    owned = np.minimum(homes.house + homes.flat, 6).to_numpy(float)
    further = np.where(owner, np.maximum(owned - 1, 0), owned)
    premises = np.minimum(homes.premises, 3).to_numpy(float)
    other = np.maximum((further + premises) * typical * year, homes["rent received"].to_numpy(float) * prices["ratio"])
    let_total = float((w * np.where(homes.tenure.isin([4, 5, 6]).to_numpy(), rent * year, 0.0)).sum())
    return home, typical * year, other, let_total


def vehicle_values(homes, prices):
    total = np.zeros(len(homes))
    for name, price in (("car", prices["car"]), ("motorcycle", prices["motorcycle"]), ("business vehicle", prices["car"])):
        count = np.minimum(homes[name].to_numpy(float), 10)
        total += np.where(count > 0, price * KEPT_A_YEAR ** homes[f"{name} age"].to_numpy(float) * (1 + EXTRA * (count - 1)), 0.0)
    return total


def fit(amounts, w, limit):
    """Cut what is over each limit and move it to those with room, in proportion to what they have. What finds no room stays where it was."""
    total, start = (w * amounts).sum(), amounts
    for _ in range(100):
        amounts = np.minimum(amounts, limit)
        over = total - (w * amounts).sum()
        room = amounts < limit
        if over < 1e4 or not (w * amounts)[room].sum():
            break
        amounts = amounts + np.where(room, over * amounts / (w * amounts)[room].sum(), 0)
    left = max(total - (w * amounts).sum(), 0)
    return amounts + left * start / (w * start).sum(), left


def pick(rng, chance, w, how_many):
    """Draw about `how_many` (weighted), those with higher `chance` more often."""
    order = np.argsort(np.log(rng.random(len(chance))) / np.maximum(chance, 1e-300), kind="stable")[::-1]
    order = order[chance[order] > 0]
    chosen = np.zeros(len(chance), dtype=bool)
    if how_many > 0:
        chosen[order[: np.searchsorted(np.cumsum(w[order]), how_many) + 1]] = True
    return chosen


def run(homes, adults, prices):
    """Every case, over the same draws."""
    w, n = homes.w.to_numpy(float), len(homes)
    home, typical_home, other, let_total = values(homes, prices)
    income = homes.income.to_numpy(float)
    floor = np.maximum(income, 12 * MINIMUM_WAGE)
    at = adults.uc.to_numpy()
    aw = w[at]
    account = adults.account.to_numpy()
    active = ((homes.saved > 0) | (homes["drew savings"] > 0) | (homes.interest > 0)).to_numpy()
    base = np.sqrt(floor[at]) * (1 + SAVER * active[at])
    plots = np.minimum(homes["plot"], 5).to_numpy(float)
    farms = np.minimum(homes["farm plot"], 5).to_numpy(float)
    vehicles = vehicle_values(homes, prices)
    tenure = homes.tenure.to_numpy()
    paying = tenure == 2
    repaid, borrowed, card = homes.repaid.to_numpy(float), homes.borrowed.to_numpy(float), homes.card.to_numpy(bool)
    repaid = np.minimum(repaid, median(repaid[repaid > 0], w[repaid > 0], 0.99))
    borrowed = np.minimum(borrowed, median(borrowed[borrowed > 0], w[borrowed > 0], 0.99))
    payment = median(repaid[repaid > 0], w[repaid > 0])
    has_account = np.bincount(at, weights=account.astype(float), minlength=n) > 0

    rng = np.random.default_rng(SEED)
    draws = [(rng.standard_normal(len(at)), rng.standard_normal(n), rng.standard_normal(n), rng.integers(1 << 62)) for _ in range(DRAWS)]

    out = {}
    for name, c in CASES.items():
        sums = defaultdict(float)
        deposits = COOPERATIVE_DEPOSITS + c["individuals"] * (ALL_DEPOSITS - COOPERATIVE_DEPOSITS)
        for z_save, z_debt, z_let, seed in draws:
            draw = np.random.default_rng(int(seed))
            part = {"home": home * c["price"], "vehicles": vehicles * c["goods"],
                    "land": (plots + (farms if c["farm"] else 0)) * prices[f"plot {c['land']}"]}
            # other property: what is reported, and the rented and lent homes no one reports, drawn
            held = other
            missing = max(let_total - (w * held).sum(), 0.0) if c["unreported"] else 0.0
            if missing and c["landlords"]:
                chosen = pick(draw, np.where(held > 0, 0.0, (floor / (12 * MINIMUM_WAGE)) ** c["landlord_power"]), w,
                              c["landlords"] * w.sum())
                more = np.where(chosen, np.sqrt(floor) * np.exp(z_let), 0.0)
                held = held + missing * more / (more * w).sum()
            elif missing:
                held = held * let_total / (held * w).sum()
            part["other property"] = c["price"] * held
            # deposits
            raw = np.where(account, base * np.exp(c["wide"] * z_save), 0.0)
            money = deposits * raw / (raw * aw).sum()
            part["savings"] = np.bincount(at, weights=money, minlength=n)
            # home loans
            mortgages = HOUSING + SOCIAL_HOME
            yearly = np.where(repaid > 0, repaid, payment)
            share_paying = w[paying].sum() / HOME_LOAN_HOUSEHOLDS if c["drawn"] else 1.0
            loans = mortgages * min(share_paying, 1.0) * np.where(paying, yearly, 0.0) / (w * np.where(paying, yearly, 0.0)).sum()
            if c["drawn"]:
                chosen = pick(draw, np.where(np.isin(tenure, [1, 3]), repaid ** 2, 0.0), w, HOME_LOAN_HOUSEHOLDS - w[paying].sum())
                add = np.where(chosen, yearly, 0.0)
                loans = loans + mortgages * (1 - share_paying) * add / (add * w).sum()
            raised = np.maximum(loans / HOME_LOAN_MOST - part["home"], 0.0)
            part["home"] = part["home"] + raised
            part["home loans"] = loans
            # other debt
            total = CONSUMER + SOCIAL_PAWN + (SOCIAL_PERSONAL if c["social"] else 0) + (MICRO if c["micro"] else 0)
            flow = np.maximum(repaid - YEARLY_PAYMENT * loans, 0.0) + TAKEN * borrowed
            typical_flow = median(flow[flow > 0], w[flow > 0])
            flow = np.where((flow == 0) & card, CARD_ONLY * typical_flow, flow)
            if c["more"]:
                extra = pick(draw, np.where(has_account & (flow == 0), 1.0, 0.0), w, c["more"] * w[flow > 0].sum())
                flow = np.where(extra, typical_flow, flow)
            borrower = flow > 0
            weight = np.where(borrower, (floor if c["income_only"] else flow) * np.exp(c["noise"] * z_debt), 0.0)
            debt = total * weight / (weight * w).sum()
            has = debt > 0
            limit = c["cap"] * floor[has]
            sums["capped"] += (w[has] * (debt[has] > limit)).sum() / w[has].sum()
            debt[has], stuck = fit(debt[has], w[has], limit)
            sums["over the limit"] += stuck
            part["other debt"] = debt
            net = sum(part[a] for a in ASSETS) - sum(part[d] for d in DEBTS)

            order = np.argsort(net, kind="stable")
            below = np.cumsum(w[order]) - w[order] / 2
            tenth = np.empty(n, dtype=int)
            tenth[order] = np.minimum((10 * below / w.sum()).astype(int), 9)
            count = lambda x: np.bincount(tenth, weights=x, minlength=10)
            for key, value in {**part, "yearly income": income}.items():
                sums[key] += count(w * value)
            sums["owners"] += count(w * np.isin(tenure, [1, 2, 3]))
            sums["rural"] += count(w * (number(homes.AREA) == 2).to_numpy())
            richest = order[below >= 0.99 * w.sum()]
            sums["top 1%"] += (w[richest] * net[richest]).sum()
            sums["net worth"] += count(w * net)
            sums["households"] += count(w)
            sums["records"] += count(np.ones(n))
            sums["below zero"] += count(w * (net < 0))
            sums["median"] += net[order][np.searchsorted(below, w.sum() / 2)]
            sums["borrowers"] += w[borrower].sum()
            sums["households with a home loan"] += w[loans > 0].sum()
            sums["raised"] += (w * raised).sum()
            sums["rented or lent, drawn"] += missing
            # how concentrated the deposits come out, to set beside the cooperative table
            big = money > LARGE
            sums["people over the largest band"] += (aw * big).sum()
            sums["share of deposits with them"] += (aw * money)[big].sum() / (aw * money).sum()
        out[name] = {k: v / DRAWS for k, v in sums.items()}
    return out, home, other, let_total


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    homes, adults, prices = survey(Path(sys.argv[1]))
    cases, home, other, let_total = run(homes, adults, prices)
    w = homes.w.to_numpy(float)
    total_w = w.sum()
    owner = homes.tenure.isin([1, 2, 3]).to_numpy()
    aw = w[adults.uc.to_numpy()]

    rows = []
    add = lambda t, group, item, measure, value: rows.append([t, YEAR, group, item, measure, value])
    real = lambda x: round(float(x))
    percent = lambda x: round(100 * float(x), 1)
    share = lambda mask: percent(w[mask].sum() / total_w)
    central = cases["central"]
    source = f"ENIGHUR-{YEAR}"
    add(source, "all", "households", "number", real(total_w))
    add(source, "all", "household records", "number", len(homes))
    add(source, "all", "adults", "number", real(aw.sum()))
    add(source, "all", "households that own their home", "percent", share(owner))
    add(source, "all", "households that rent", "percent", share((homes.tenure == 4).to_numpy()))
    add(source, "all", "households lent their home or housed for work", "percent", share(homes.tenure.isin([5, 6]).to_numpy()))
    add(source, "all", "households paying off their home", "percent", share((homes.tenure == 2).to_numpy()))
    add(source, "all", "median home value of owners", "dollars", real(median(home[owner], w[owner])))
    add(source, "all", "years of rent in a home's price, from the survey's buyers", "years", prices["ratio"])
    add(source, "all", "buyers that ratio rests on", "number", prices["ratio buyers"])
    add(source, "all", "middle price paid for a plot of land", "dollars", real(prices["plot middle"]))
    add(source, "all", "lower quarter price of a plot", "dollars", real(prices["plot lower"]))
    add(source, "all", "upper quarter price of a plot", "dollars", real(prices["plot upper"]))
    add(source, "all", "plot purchases those rest on", "number", prices["plots bought"])
    add(source, "all", "middle price paid for a car", "dollars", real(prices["car"]))
    add(source, "all", "car purchases that rests on", "number", prices["cars bought"])
    add(source, "all", "middle price paid for a motorcycle", "dollars", real(prices["motorcycle"]))
    add(source, "all", "motorcycle purchases that rests on", "number", prices["motorcycles bought"])
    for item in ("car", "motorcycle", "business vehicle", "premises", "plot", "farm plot"):
        add(source, "all", f"households with a {item}", "percent", share((homes[item] > 0).to_numpy()))
    add(source, "all", "households with a further home", "percent",
        share(((homes.house + homes.flat) > np.where(owner, 1, 0)).to_numpy()))
    add(source, "all", "households that receive rent", "percent", share((homes["rent received"] > 0).to_numpy()))
    add(source, "all", "adults with an account", "percent", percent(aw[adults.account.to_numpy()].sum() / aw.sum()))
    add(source, "all", "households with a credit card", "percent", share(homes.card.to_numpy(bool)))
    add(source, "all", "households that repaid a loan in the year", "percent", share((homes.repaid > 0).to_numpy()))
    add(source, "all", "households that took a loan in the year", "percent", share((homes.borrowed > 0).to_numpy()))
    add(source, "all", "loan repayments reported in the year", "dollars mn", round(float((w * homes.repaid).sum()) / 1e6, 1))
    add(source, "all", "households that saved in the year", "percent", share((homes.saved > 0).to_numpy()))
    add(source, "all", "household income, mean a year", "dollars", real((homes.income * w).sum() / total_w))
    add(source, "all", "value of homes rented or lent", "dollars mn", round(let_total / 1e6, 1))
    add(source, "all", "value of further homes and premises reported", "dollars mn", round(float((w * other).sum()) / 1e6, 1))
    add(source, "all", "rented or lent homes drawn", "dollars mn", round(float(central["rented or lent, drawn"]) / 1e6, 1))
    add(source, "all", "households with debt as modelled", "number", real(central["borrowers"]))
    add(source, "all", "households with a home loan as modelled", "number", real(central["households with a home loan"]))
    add(source, "all", "value added to mortgaged homes", "dollars mn", round(float(central["raised"]) / 1e6, 1))
    add(source, "all", "adults with over 50,000 dollars in deposits as modelled", "number", real(central["people over the largest band"]))
    add(source, "all", "share of deposits held by them as modelled", "percent", percent(central["share of deposits with them"]))

    for name, c in cases.items():
        t = source if name == "central" else f"{source} {name}"
        for k in range(10):
            g, hh = f"tenth {k + 1}", c["households"][k]
            add(t, g, "households", "number", real(hh))
            add(t, g, "net worth, all households of the tenth", "dollars mn", round(float(c["net worth"][k]) / 1e6, 3))
            add(t, g, "net worth", "dollars", real(c["net worth"][k] / hh))
            if name == "central":
                add(t, g, "household records", "number", real(c["records"][k]))
                add(t, g, "households below zero", "percent", round(100 * float(c["below zero"][k] / hh), 2))
                add(t, g, "households that own their home", "percent", percent(c["owners"][k] / hh))
                add(t, g, "households in the countryside", "percent", percent(c["rural"][k] / hh))
                for item in ASSETS + DEBTS + ("yearly income",):
                    add(t, g, item, "dollars", real(c[item][k] / hh))
        add(t, "all", "households below zero", "percent", round(100 * float(c["below zero"].sum() / total_w), 2))
        add(t, "all", "net worth, mean", "dollars", real(c["net worth"].sum() / total_w))
        add(t, "all", "net worth, median", "dollars", real(c["median"]))
        worth = c["net worth"].sum()
        for group, ks in (("tenth 1", slice(0, 1)), ("tenth 2", slice(1, 2)), ("bottom half", slice(0, 5)), ("top tenth", slice(9, 10))):
            add(t, group, "share of net worth", "percent", round(100 * float(c["net worth"][ks].sum() / worth), 2))
        add(t, "top 1%", "share of net worth", "percent", round(100 * float(c["top 1%"] / worth), 2))
    for item in ASSETS + DEBTS + ("net worth",):
        add(source, "all", f"{item}, total", "dollars mn", round(float(central[item].sum()) / 1e6, 1))

    OUT.parent.mkdir(exist_ok=True)
    # rows other than the model's (published figures we read elsewhere) are kept
    kept = []
    if OUT.exists():
        kept = [r for r in csv.reader(open(OUT, encoding="utf-8", newline="")) if r and r[0] != "table" and not r[0].startswith(source)]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "group", "item", "measure", "value"], *rows, *kept])
    print(f"wrote {len(rows)} model rows to {OUT}")
    print("prices:", {k: v for k, v in prices.items()})
    print(f"home loans on {central['households with a home loan'] / 1e3:.0f}k households, homes raised by {central['raised'] / 1e9:.1f}bn; "
          f"debtors {central['borrowers'] / 1e6:.2f}m; over {LARGE:,}: {central['people over the largest band'] / 1e3:.0f}k adults holding "
          f"{100 * central['share of deposits with them']:.0f}%; let {let_total / 1e9:.0f}bn, reported {float((w * other).sum()) / 1e9:.0f}bn; "
          f"over the limit left {central['over the limit'] / 1e9:.2f}bn")
    for name, c in cases.items():
        means = c["net worth"] / c["households"]
        print(f"{name:47s} t1-5: " + " ".join(f"{m:>8,.0f}" for m in means[:5]) + f" | t10 {means[9]:>9,.0f}  below {100 * c['below zero'].sum() / total_w:.1f}%"
              f"  t1 {100 * c['net worth'][0] / c['net worth'].sum():.2f}  top10 {100 * c['net worth'][9] / c['net worth'].sum():.1f}  top1 {100 * c['top 1%'] / c['net worth'].sum():.1f}"
              f"  capped {100 * c['capped']:.1f}%")
    t1 = {item: real(central[item][0] / central["households"][0]) for item in ASSETS + DEBTS + ("yearly income",)}
    print("poorest tenth:", t1, f"owners {100 * central['owners'][0] / central['households'][0]:.0f}%")


if __name__ == "__main__":
    main()
