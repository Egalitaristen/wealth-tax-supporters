"""Model Peru's wealth tenths from INEI's national household survey (ENAHO 2025) and the banking supervisor's deposit and loan figures.

The survey records each household's home and the rent it would fetch, its vehicles with what was paid for them, its animals, and which
adults have a savings account, a term deposit, a credit card or a loan. It asks nobody what anything is worth today, how much is saved or how
much is owed. This builds a balance sheet for each household from what it does record, then ranks the households by it. It is a model, not a
measurement, and every assumption below moves the result.

The inputs are not in this repository. Download from INEI's microdata site (ENAHO 2025, annual, survey 1031) the CSV archives of modules 01,
02, 05, 18, 26 and 34, and unpack each into a folder "Modulo01" and so on; point this at the folder that holds them. Only totals and
averages of tenths, each resting on thousands of household records, are written to inequality/peru/figures.csv.
Source: Instituto Nacional de Estadística e Informática, Encuesta Nacional de Hogares 2025. The model built on it is ours. Needs pandas.

What each household owns:
  home          an owner's: the yearly rent it says the home would fetch times PRICE_TO_RENT (the central bank's figure for Lima); half for
                a home held by invasion.
  property let  the value of the homes others rent or live in for free. A household that receives house or farm rent holds what that rent
                is worth; where reports fall short of what tenants pay, the rest is drawn among other households, richer ones more often.
  vehicles      each car, motorcycle, tricycle, mototaxi and truck: what was paid for the newest, losing a share a year, a further one of
                the same kind at half. Where no price is recorded, the typical one for its kind and age.
  animals       the number kept times the typical price a household got on selling one.
  savings       individuals' deposits, without severance accounts (CTS): to adults who report the kind of account, in unequal shares whose
                spread matches the supervisor's table of balances by size. Term deposits also go to further account holders, richer ones far
                more often, up to the number of people the banks count.
  Land a household farms, businesses of one's own, pensions and household goods are left out.
What it owes:
  home loans    the national total, to households paying instalments by the size of the payment, and to further owners, richer ones more
                often, up to about as many as lenders count. A home with a loan is worth at least the loan divided by HOME_LOAN_MOST, since
                lenders do not lend more than that against it.
  other debt    consumer credit. Borrowers are the adults who report a loan or a card, and further account holders up to the number the
                banks count; debts follow income and, less strongly, what the household owns, are very unevenly drawn, and a household's are
                limited to CAP_YEARS of its income.
  Debts to family and moneylenders, unpaid bills, business loans and taxes are not counted.

Run: python scripts/peru_tenths.py <folder of unpacked INEI files>
"""
import csv
import glob
import site
import sys
from collections import defaultdict
from pathlib import Path

sys.path.append(site.getusersitepackages())
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "peru" / "figures.csv"
YEAR, DRAWS, SEED = 2025, 40, 20261230

MINIMUM_WAGE = 1130  # soles a month, 2025
PRICE_TO_RENT = 16.7  # years of rent in the price of a flat, Lima, third quarter 2025 (central bank)
# household credit, soles, September 2025 (central bank, financial stability report)
CONSUMER, MORTGAGE = 91.070e9, 72.109e9
CONSUMER_BORROWERS = 4_979_029  # people with consumer credit at commercial banks, September 2025 (supervisor)
HOME_LOAN_HOUSEHOLDS = 300_000  # commercial banks count 270,000 home-loan borrowers
# individuals' deposits, soles, September 2025: at commercial banks by kind (supervisor), and all deposits at municipal savings banks
BANK_DEPOSITS = dict(savings=115.357e9, term=52.182e9, current=5.882e9)
SAVINGS_BANKS = 33.328e9
TERM_HOLDERS = 947_175  # people with a term deposit at commercial banks
HOME_LOAN_MOST, CAP_YEARS, INVASION = 0.8, 1.0, 0.5
VEHICLE_KINDS = {17: "car", 18: "motorcycle", 19: "tricycle", 20: "mototaxi", 21: "truck"}
KEPT_A_YEAR, EXTRA = 0.9, 0.5  # a vehicle's value kept each year; a further one of a kind against the newest
SPREAD, OWNING = 1.5, 0.5  # sigma of logs of debt sizes; how far they follow what a household owns
SAVING_SPREAD = 2.0  # sigma of logs of balances, set so large balances hold about the share the supervisor's table shows
CARD_ONLY = 0.4  # a card without a loan owes this much of what a loan holder owes
LANDLORD_SHARE, LANDLORD_POWER = 0.1, 2.0

CENTRAL = dict(price=1.0, goods=1.0, owning=OWNING, spread=SPREAD, extra=True, wide=SAVING_SPREAD, savings_banks=1.0,
               landlords=LANDLORD_SHARE, landlord_power=LANDLORD_POWER)
# each case changes one thing from the central one; the ends of the range add up what each does to a tenth
CASES = {
    "central": CENTRAL,
    "homes worth more": dict(CENTRAL, price=1.25),
    "homes worth less": dict(CENTRAL, price=0.75),
    "vehicles and animals worth more": dict(CENTRAL, goods=1.4),
    "vehicles and animals worth less": dict(CENTRAL, goods=0.7),
    "debts follow income alone": dict(CENTRAL, owning=0.0),
    "debt sizes more even": dict(CENTRAL, spread=1.0),
    "debt sizes more uneven": dict(CENTRAL, spread=2.0),
    "only those who say they borrow": dict(CENTRAL, extra=False),
    "savings spread more evenly": dict(CENTRAL, wide=1.5),
    "savings more concentrated": dict(CENTRAL, wide=2.5),
    "commercial banks' deposits only": dict(CENTRAL, savings_banks=0.0),
    "rented homes all with those who receive rent": dict(CENTRAL, landlords=0.0),
    "rented homes spread wider": dict(CENTRAL, landlords=0.25, landlord_power=1.0),
}
ASSETS = ("home", "property let", "vehicles", "animals", "savings")
DEBTS = ("other debt", "home loans")
KEY = ["CONGLOME", "VIVIENDA", "HOGAR"]


def read(folder, module, name, columns):
    files = glob.glob(str(folder / module / name))
    if len(files) != 1:
        sys.exit(f"expected one {name} in {folder / module}")
    d = pd.read_csv(files[0], sep=";", decimal=",", encoding="latin-1", low_memory=False, usecols=lambda c: c.strip() in columns)
    d.columns = [c.strip() for c in d.columns]
    missing = set(columns) - set(d.columns)
    if missing:
        sys.exit(f"{name} lacks {sorted(missing)}")
    return d


def number(s):
    """A column as numbers. A column with blanks is read as text, its decimals still marked by commas."""
    if s.dtype == object or pd.api.types.is_string_dtype(s.dtype):
        s = s.astype(str).str.strip().str.replace(",", ".", regex=False)
    return pd.to_numeric(s, errors="coerce")


def ranks(values, w):
    order = np.argsort(values, kind="stable")
    place = np.empty(len(values))
    place[order] = (np.cumsum(w[order]) - w[order] / 2) / w.sum()
    return place


def median(values, w):
    order = np.argsort(values)
    return float(values[order][np.searchsorted(np.cumsum(w[order]), w.sum() / 2)])


def survey(folder):
    """One table of households and one of adults."""
    homes = read(folder, "Modulo34", "Sumaria-2025.csv", KEY + ["FACTOR07", "MIEPERHO", "INGHOG2D", "DOMINIO", "ESTRATO"])
    house = read(folder, "Modulo01", "Enaho01-2025-100.csv", KEY + ["P105A", "I105B", "I106"])
    homes = homes.merge(house, on=KEY, how="left", validate="1:1")
    for column in ("P105A", "FACTOR07", "MIEPERHO", "INGHOG2D", "DOMINIO", "ESTRATO"):
        homes[column] = number(homes[column])
    if homes.P105A.isna().any():
        sys.exit("some households have no tenure")
    homes["n"] = np.arange(len(homes))
    index = homes.set_index(KEY).n
    where = lambda d: index.reindex(pd.MultiIndex.from_frame(d[KEY])).to_numpy()

    goods = read(folder, "Modulo18", "Enaho01-2025-612.csv", KEY + ["P612N", "P612", "P612A", "P612C", "P612G", "P612H"])
    goods = goods[goods.P612N.isin(VEHICLE_KINDS) & (number(goods.P612) == 1)].copy()
    paid = number(goods.P612G).where(lambda v: (v > 0) & (v < 999_999))
    goods["price"] = paid.fillna(number(goods.P612H).where(lambda v: (v > 0) & (v < 999_999)))
    year = number(goods.P612C).where(lambda v: v.between(1960, YEAR))
    goods["year"] = year.fillna(year.groupby(goods.P612N).transform("median"))
    goods["price"] = goods.price * KEPT_A_YEAR ** (YEAR - goods.year)  # what is left of what was paid
    goods["price"] = goods.price.fillna(goods.groupby(["P612N", "year"]).price.transform("median")).fillna(goods.groupby("P612N").price.transform("median"))
    units = number(goods.P612A).where(lambda v: v.between(1, 10)).fillna(1)
    goods["worth"] = goods.price * (1 + EXTRA * (units - 1))
    homes["vehicles"] = goods.groupby(where(goods)).worth.sum().reindex(homes.n).fillna(0).to_numpy()
    for code, name in VEHICLE_KINDS.items():
        homes[name] = homes.n.isin(where(goods[goods.P612N == code]))

    herd = read(folder, "Modulo26", "Enaho02-2025-2500.csv", KEY + ["P2500B", "P25001A", "P25002G1", "P25002G2"])
    herd = herd[number(herd.P2500B).notna()].copy()
    kind, head = number(herd.P2500B), number(herd.P25001A).where(lambda v: v > 0)
    sold, got = number(herd.P25002G1), number(herd.P25002G2)
    each = (got / sold).where((sold > 0) & (got > 0) & (got < 999_999))
    price = each.groupby(kind).median()
    herd["worth"] = head.fillna(0) * kind.map(price).fillna(0)
    homes["animals"] = herd.groupby(where(herd)).worth.sum().reindex(homes.n).fillna(0).to_numpy()

    person = read(folder, "Modulo05", "Enaho01a-2025-500.csv", KEY + ["CODPERSO", "D5575C", "D5577C", "P558E1_1", "P558E1_2", "P558E1_3", "P558E1_4", "P558E1_9"])
    rent = sum(number(person[c]).where(lambda v: (v > 0) & (v < 999_999)).fillna(0) for c in ("D5575C", "D5577C"))  # a year
    homes["rent received"] = rent.groupby(where(person)).sum().reindex(homes.n).fillna(0).to_numpy()
    members = read(folder, "Modulo02", "Enaho01-2025-200.csv", KEY + ["CODPERSO", "P204", "P208A"])
    adults = members[(number(members.P208A) >= 18) & (number(members.P204) == 1)].merge(person, on=KEY + ["CODPERSO"], how="left")
    adults["uc"] = where(adults)
    if adults.uc.isna().any():
        sys.exit("some adults belong to no household")
    for column, name in (("P558E1_1", "savings"), ("P558E1_2", "term"), ("P558E1_3", "current"), ("P558E1_4", "card"), ("P558E1_9", "loan")):
        adults[name] = number(adults[column]) > 0
    adults["uc"] = adults.uc.astype(int)
    return homes, adults


def values(homes):
    """Home values, the value of homes rented or lent to households, and the typical home nearby."""
    w = homes.FACTOR07.to_numpy(float)
    rural = (homes.ESTRATO >= 6).to_numpy()
    imputed = number(homes.I106).where(lambda v: v > 0).to_numpy(float)
    typical = np.empty(len(homes))
    owner = homes.P105A.isin([2, 3, 4]).to_numpy()
    everywhere = np.flatnonzero(owner & ~np.isnan(imputed))
    for _, rows in homes.assign(rural=rural).groupby(["DOMINIO", "rural"]).indices.items():
        have = rows[owner[rows] & ~np.isnan(imputed[rows])]
        have = have if len(have) else everywhere[rural[everywhere] == rural[rows[0]]]
        typical[rows] = median(imputed[have], w[have])
    imputed = np.where(np.isnan(imputed), typical, imputed)
    value = np.where(owner, imputed * PRICE_TO_RENT, 0.0) * np.where(homes.P105A == 3, INVASION, 1.0)
    paid = number(homes.I105B).where(lambda v: v > 0).to_numpy(float)
    tenant = (homes.P105A == 1).to_numpy()
    others = np.where(tenant, np.where(np.isnan(paid), imputed, paid), np.where(homes.P105A.isin([5, 6]).to_numpy(), imputed, 0.0))
    return value, float((w * others).sum() * PRICE_TO_RENT)


def fit(amount, w, limit):
    """Cut what is over each limit and move it to those with room, in proportion to what they have. What finds no room stays where it was."""
    total, start = (w * amount).sum(), amount
    for _ in range(100):
        amount = np.minimum(amount, limit)
        over = total - (w * amount).sum()
        room = amount < limit
        if over < 1e4 or not (w * amount)[room].sum():
            break
        amount = amount + np.where(room, over * amount / (w * amount)[room].sum(), 0)
    left = max(total - (w * amount).sum(), 0)
    return amount + left * start / (w * start).sum(), left


def pick(rng, chance, w, how_many):
    """Draw about `how_many` (weighted), those with higher `chance` more often."""
    order = np.argsort(np.log(rng.random(len(chance))) / np.maximum(chance, 1e-300), kind="stable")[::-1]
    order = order[chance[order] > 0]
    chosen = np.zeros(len(chance), dtype=bool)
    if how_many > 0:
        chosen[order[: np.searchsorted(np.cumsum(w[order]), how_many) + 1]] = True
    return chosen


def run(homes, adults, value, let_total):
    """Every case, over the same draws."""
    w, n = homes.FACTOR07.to_numpy(float), len(homes)
    income = number(homes.INGHOG2D).fillna(0).clip(lower=0).to_numpy(float)  # a year
    rank = ranks(income / homes.MIEPERHO.clip(lower=1).to_numpy(float), w)
    floor = np.maximum(income, 12 * MINIMUM_WAGE)
    at = adults.uc.to_numpy()
    aw = w[at]
    vehicles, animals = homes.vehicles.to_numpy(float), homes.animals.to_numpy(float)
    owns = value + vehicles + animals
    heavier = (1 + owns / median(owns[owns > 0], w[owns > 0]))[at]
    size_by_income = np.sqrt(floor[at] / (floor[at] * aw).sum() * aw.sum())
    loan, card = adults.loan.to_numpy(), adults.card.to_numpy()
    says = loan | card
    accounts = (adults.savings | adults.term | adults.current).to_numpy()
    saves, has_term, has_current = adults.savings.to_numpy(), adults.term.to_numpy(), adults.current.to_numpy()
    paying = (homes.P105A == 4).to_numpy()
    instalment = np.where(paying, number(homes.I105B).fillna(0).to_numpy(float), 0.0)
    received = homes["rent received"].to_numpy(float)
    rich = (floor[at] / (12 * MINIMUM_WAGE)) ** 2

    rng = np.random.default_rng(SEED)
    draws = [(rng.standard_normal(len(at)), rng.standard_normal(len(at)), rng.standard_normal(n), rng.integers(1 << 62)) for _ in range(DRAWS)]

    def shared(total, holders, base, z, spread):
        raw = np.where(holders, base * np.exp(spread * z), 0.0)
        return total * raw / (raw * aw).sum()

    out = {}
    for name, c in CASES.items():
        sums = defaultdict(float)
        scale = (sum(BANK_DEPOSITS.values()) + c["savings_banks"] * SAVINGS_BANKS) / sum(BANK_DEPOSITS.values())
        for z_debt, z_save, z_let, seed in draws:
            draw = np.random.default_rng(int(seed))
            part = {"home": value * c["price"], "vehicles": vehicles * c["goods"], "animals": animals * c["goods"]}
            # rented and lent homes: to those who receive rent, the rest drawn
            held = received * PRICE_TO_RENT
            held = held * min(1.0, let_total / (held * w).sum())
            rest = let_total - (held * w).sum()
            if c["landlords"]:
                chosen = pick(draw, np.where(received > 0, 0.0, (floor / (12 * MINIMUM_WAGE)) ** c["landlord_power"]), w, c["landlords"] * w.sum())
                more = np.where(chosen, np.sqrt(floor) * np.exp(z_let), 0.0)
                held = held + rest * more / (more * w).sum()
            else:
                held = held * let_total / (held * w).sum()
            part["property let"] = c["price"] * held
            # deposits
            term = has_term | pick(draw, np.where(accounts & ~has_term, rich, 0.0), aw, TERM_HOLDERS - (aw * has_term).sum())
            money = (shared(BANK_DEPOSITS["savings"] * scale, saves, size_by_income, z_save, c["wide"])
                     + shared(BANK_DEPOSITS["term"] * scale, term, size_by_income, z_save, c["wide"])
                     + shared(BANK_DEPOSITS["current"] * scale, has_current, size_by_income, z_save, c["wide"]))
            part["savings"] = np.bincount(at, weights=money, minlength=n)
            # consumer credit
            extra = (pick(draw, np.where(accounts & ~says, 1.0, 0.0), aw, CONSUMER_BORROWERS - (aw * says).sum())
                     if c["extra"] else np.zeros(len(at), dtype=bool))
            borrower = says | extra
            base = size_by_income * heavier ** c["owning"] * np.where(card & ~loan, CARD_ONLY, 1.0)
            debt = np.bincount(at, weights=shared(CONSUMER, borrower, base, z_debt, c["spread"]), minlength=n)
            has = debt > 0
            limit = CAP_YEARS * floor[has]
            sums["capped"] += (w[has] * (debt[has] > limit)).sum() / w[has].sum()
            debt[has], stuck = fit(debt[has], w[has], limit)
            part["other debt"] = debt
            # home loans: payers by their instalment, further owners by their income; a home with a loan is worth at least what the
            # lender would ask for behind it
            share_paying = w[paying].sum() / HOME_LOAN_HOUSEHOLDS
            loans = MORTGAGE * share_paying * instalment / (instalment * w).sum()
            more = pick(draw, np.where((homes.P105A == 2).to_numpy(), (floor / (12 * MINIMUM_WAGE)) ** 2, 0.0), w,
                        HOME_LOAN_HOUSEHOLDS - w[paying].sum())
            add = np.where(more, np.sqrt(floor), 0.0)
            loans = loans + MORTGAGE * (1 - share_paying) * add / (add * w).sum()
            raised = np.maximum(loans / HOME_LOAN_MOST - part["home"], 0.0)
            part["home"] = part["home"] + raised
            sums["raised"] += (w * raised).sum()
            sums["households with a home loan"] += w[loans > 0].sum()
            part["home loans"] = loans
            net = sum(part[a] for a in ASSETS) - sum(part[d] for d in DEBTS)

            order = np.argsort(net, kind="stable")
            below = np.cumsum(w[order]) - w[order] / 2
            tenth = np.empty(n, dtype=int)
            tenth[order] = np.minimum((10 * below / w.sum()).astype(int), 9)
            count = lambda x: np.bincount(tenth, weights=x, minlength=10)
            for key, amount in {**part, "yearly income": income}.items():
                sums[key] += count(w * amount)
            sums["owners"] += count(w * homes.P105A.isin([2, 3, 4]).to_numpy())
            sums["rural"] += count(w * (homes.ESTRATO >= 6).to_numpy())
            richest = order[below >= 0.99 * w.sum()]
            sums["top 1%"] += (w[richest] * net[richest]).sum()
            sums["net worth"] += count(w * net)
            sums["households"] += count(w)
            sums["records"] += count(np.ones(n))
            sums["below zero"] += count(w * (net < 0))
            sums["median"] += net[order][np.searchsorted(below, w.sum() / 2)]
            sums["borrowers"] += (aw * borrower).sum()
            sums["term holders"] += (aw * term).sum()
            # how concentrated the deposits come out, to set beside the supervisor's table
            big = money > 118_300
            sums["people over 118,300"] += (aw * big).sum()
            sums["share of deposits with them"] += (aw * money)[big].sum() / (aw * money).sum()
        out[name] = {k: v / DRAWS for k, v in sums.items()}
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    homes, adults = survey(Path(sys.argv[1]))
    value, let_total = values(homes)
    cases = run(homes, adults, value, let_total)
    w = homes.FACTOR07.to_numpy(float)
    total_w = w.sum()
    owner = homes.P105A.isin([2, 3, 4]).to_numpy()
    aw = w[adults.uc.to_numpy()]

    rows = []
    add = lambda t, group, item, measure, amount: rows.append([t, YEAR, group, item, measure, amount])
    real = lambda x: round(float(x))
    percent = lambda x: round(100 * float(x), 1)
    central = cases["central"]
    enaho = f"ENAHO-{YEAR}"
    add(enaho, "all", "households", "number", real(total_w))
    add(enaho, "all", "household records", "number", len(homes))
    add(enaho, "all", "adults", "number", real(aw.sum()))
    add(enaho, "all", "households that own their home", "percent", percent(w[owner].sum() / total_w))
    add(enaho, "all", "households that rent", "percent", percent(w[homes.P105A == 1].sum() / total_w))
    add(enaho, "all", "households paying instalments on their home", "percent", percent(w[homes.P105A == 4].sum() / total_w))
    add(enaho, "all", "median home value of owners", "soles", real(median(value[owner], w[owner])))
    add(enaho, "all", "value of homes rented or lent", "soles mn", round(let_total / 1e6, 1))
    add(enaho, "all", "rent received a year", "soles mn", round(float((homes["rent received"] * w).sum()) / 1e6, 1))
    add(enaho, "all", "households that receive rent", "percent", percent(w[homes["rent received"] > 0].sum() / total_w))
    for name in VEHICLE_KINDS.values():
        add(enaho, "all", f"households with a {name}", "percent", percent(w[homes[name]].sum() / total_w))
    add(enaho, "all", "households with animals", "percent", percent(w[homes.animals > 0].sum() / total_w))
    for kind in ("savings", "term", "current", "card", "loan"):
        label = {"savings": "a savings account", "term": "a term deposit", "current": "a current account", "card": "a credit card", "loan": "a loan"}[kind]
        add(enaho, "all", f"adults with {label}", "percent", percent(aw[adults[kind].to_numpy()].sum() / aw.sum()))
    add(enaho, "all", "household income, mean a year", "soles", real((number(homes.INGHOG2D) * w).sum() / total_w))
    add(enaho, "all", "adults drawn as borrowers", "number", real(central["borrowers"]))
    add(enaho, "all", "households with a home loan as modelled", "number", real(central["households with a home loan"]))
    add(enaho, "all", "value added to mortgaged homes", "soles mn", round(float(central["raised"]) / 1e6, 1))
    add(enaho, "all", "adults with a term deposit as modelled", "number", real(central["term holders"]))
    add(enaho, "all", "adults with over 118,300 soles in deposits as modelled", "number", real(central["people over 118,300"]))
    add(enaho, "all", "share of deposits held by them as modelled", "percent", percent(central["share of deposits with them"]))

    for name, c in cases.items():
        t = enaho if name == "central" else f"{enaho} {name}"
        for k in range(10):
            g, hh = f"tenth {k + 1}", c["households"][k]
            add(t, g, "households", "number", real(hh))
            add(t, g, "net worth, all households of the tenth", "soles mn", round(float(c["net worth"][k]) / 1e6, 3))
            add(t, g, "net worth", "soles", real(c["net worth"][k] / hh))
            if name == "central":
                add(t, g, "household records", "number", real(c["records"][k]))
                add(t, g, "households below zero", "percent", round(100 * float(c["below zero"][k] / hh), 2))
                add(t, g, "households that own their home", "percent", percent(c["owners"][k] / hh))
                add(t, g, "households in the countryside", "percent", percent(c["rural"][k] / hh))
                for item in ASSETS + DEBTS + ("yearly income",):
                    add(t, g, item, "soles", real(c[item][k] / hh))
        add(t, "all", "households below zero", "percent", round(100 * float(c["below zero"].sum() / total_w), 2))
        add(t, "all", "net worth, mean", "soles", real(c["net worth"].sum() / total_w))
        add(t, "all", "net worth, median", "soles", real(c["median"]))
        worth = c["net worth"].sum()
        for group, ks in (("tenth 1", slice(0, 1)), ("tenth 2", slice(1, 2)), ("bottom half", slice(0, 5)), ("top tenth", slice(9, 10))):
            add(t, group, "share of net worth", "percent", round(100 * float(c["net worth"][ks].sum() / worth), 2))
        add(t, "top 1%", "share of net worth", "percent", round(100 * float(c["top 1%"] / worth), 2))
    for item in ASSETS + DEBTS + ("net worth",):
        add(enaho, "all", f"{item}, total", "soles mn", round(float(central[item].sum()) / 1e6, 1))

    OUT.parent.mkdir(exist_ok=True)
    # rows other than the model's (published figures we read elsewhere) are kept
    kept = []
    if OUT.exists():
        kept = [r for r in csv.reader(open(OUT, encoding="utf-8", newline="")) if r and r[0] != "table" and not r[0].startswith(enaho)]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "group", "item", "measure", "value"], *rows, *kept])
    print(f"wrote {len(rows)} model rows to {OUT}")
    print(f"home loans on {central['households with a home loan'] / 1e3:.0f}k households; mortgaged homes raised by {central['raised'] / 1e9:.0f}bn")
    print(f"borrowers {central['borrowers'] / 1e6:.2f}m, term holders {central['term holders'] / 1e6:.2f}m, over 118,300: {central['people over 118,300'] / 1e3:.0f}k holding {100 * central['share of deposits with them']:.0f}%;"
          f" let {let_total / 1e9:.0f}bn, rent received x ratio {float((homes['rent received'] * w).sum()) * PRICE_TO_RENT / 1e9:.0f}bn")
    for name, c in cases.items():
        means = c["net worth"] / c["households"]
        print(f"{name:45s} t1-5: " + " ".join(f"{m:>8,.0f}" for m in means[:5]) + f" | t10 {means[9]:>9,.0f}  below {100 * c['below zero'].sum() / total_w:.1f}%"
              f"  t1 {100 * c['net worth'][0] / c['net worth'].sum():.2f}  top10 {100 * c['net worth'][9] / c['net worth'].sum():.1f}  top1 {100 * c['top 1%'] / c['net worth'].sum():.1f}"
              f"  capped {100 * c['capped']:.1f}%")


if __name__ == "__main__":
    main()
