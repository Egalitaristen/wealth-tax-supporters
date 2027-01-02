"""Model Peru's wealth tenths from INEI's national household survey (ENAHO 2025) and the banking supervisor's deposit and loan figures.

The survey records each household's home and the rent it would fetch, its vehicles with what was paid for them, its animals, and which
adults have a savings account, a term deposit, a credit card or a loan. It asks nobody what anything is worth today, how much is saved or how
much is owed. This builds a balance sheet for each household from what it does record, then ranks households by it, and adults, each
household's net worth split equally among its members of 20 and over (all of them; at least one). It is a model, not a measurement, and every
assumption below moves the result.

The inputs are not in this repository. Download from INEI's microdata site (ENAHO 2025, annual, survey 1031) the CSV archives of modules 01,
02, 05, 18, 26 and 34, and unpack each into a folder "Modulo01" and so on; put beside them the banking supervisor's table of commercial banks'
deposits by size, September 2025 ("B-2321-se2025.XLS"), and point this at the folder that holds them. Only totals and averages are written to
inequality/peru/figures.csv; a group resting on fewer than 30 household records is not shown.
Source: Instituto Nacional de Estadística e Informática, Encuesta Nacional de Hogares 2025. The model built on it is ours. Needs pandas.

What each household owns:
  home          an owner's: the yearly rent it says the home would fetch times PRICE_TO_RENT (the central bank's figure for Lima); half for
                a home held by invasion.
  property let  the value of the homes others rent or live in for free. A household that receives house or farm rent holds what that rent
                is worth; where reports fall short of what tenants pay, the rest is drawn among other households, richer ones more often.
  vehicles      each car, motorcycle, tricycle, mototaxi and truck: what was paid for the newest, losing a share a year, a further one of
                the same kind at half. Where no price is recorded, the typical one for its kind and age.
  animals       the number kept times the typical price a household got on selling one.
  savings       individuals' deposits, without severance accounts (CTS), spread as commercial banks' individual deposits are by size, each
                adult holding at most one account of each kind and the largest going together. Adults who report an account come first, lined
                up by their household's income with a wide random spread.
  Land a household farms, businesses of one's own, pensions and household goods are left out.
What it owes:
  home loans    the national total, to households paying instalments by the size of the payment, and to further owners, richer ones more
                often, up to about as many as lenders count. A home with a loan is worth at least the loan divided by HOME_LOAN_MOST, since
                lenders do not lend more than that against it.
  other debt    consumer credit. Borrowers are the adults who report a loan or a card, and further account holders up to the number the
                banks count; debts follow income and, less strongly, what the household owns, are very unevenly drawn, and a household's are
                limited to CAP_YEARS of its income.
  Debts to family and moneylenders, unpaid bills, business loans and taxes are not counted.

scripts/peru_tenths.py then fits the richest 1% to the Forbes list.

Run: python scripts/enaho_tenths.py <folder>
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

sys.path.insert(0, str(Path(__file__).resolve().parent))  # per_adult, also when run with -I
import per_adult  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "peru" / "figures.csv"
YEAR, DRAWS, SEED = 2025, 40, 20261230

MINIMUM_WAGE = 1130  # soles a month, 2025
RATE = 3.47  # soles a US dollar, 30 September 2025 (banking supervisor, as reported)
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (100_000, 200_000, 500_000, 1_000_000, 2_000_000, 5_000_000, 10_000_000, 50_000_000, 100_000_000)
# Forbes' 2025 list of billionaires: one Peruvian, USD 2.4bn
FORBES_YEAR, FORBES_ENTRIES, FORBES_USD, FORBES_SMALLEST_USD = 2025, 1, 2.4e9, 2.4e9
PRICE_TO_RENT = 16.7  # years of rent in the price of a flat, Lima, third quarter 2025 (central bank)
# household credit, soles, September 2025 (central bank, financial stability report)
CONSUMER, MORTGAGE = 91.070e9, 72.109e9
CONSUMER_BORROWERS = 4_979_029  # people with consumer credit at commercial banks, September 2025 (supervisor)
HOME_LOAN_HOUSEHOLDS = 300_000  # commercial banks count 270,000 home-loan borrowers
# individuals' deposits, soles, September 2025: at commercial banks by kind (supervisor), and all deposits at municipal savings banks
BANK_DEPOSITS = dict(savings=115.357e9, term=52.182e9, current=5.882e9)
SAVINGS_BANKS = 33.328e9
HOME_LOAN_MOST, CAP_YEARS, INVASION = 0.8, 1.0, 0.5
VEHICLE_KINDS = {17: "car", 18: "motorcycle", 19: "tricycle", 20: "mototaxi", 21: "truck"}
KEPT_A_YEAR, EXTRA = 0.9, 0.5  # a vehicle's value kept each year; a further one of a kind against the newest
SPREAD, OWNING = 1.5, 0.5  # sigma of logs of debt sizes; how far they follow what a household owns
SAVING_SPREAD = 2.0  # sigma of logs of the random spread that places adults' savings (and, in one case of the range, sizes them)
CARD_ONLY = 0.4  # a card without a loan owes this much of what a loan holder owes
LANDLORD_SHARE, LANDLORD_POWER = 0.1, 2.0

CENTRAL = dict(price=1.0, goods=1.0, owning=OWNING, spread=SPREAD, extra=True, savings="sizes", savings_banks=1.0,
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
    "savings shared by account answers": dict(CENTRAL, savings="answers"),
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
    old = members[(number(members.P208A) >= 20) & (number(members.P204) == 1)]
    homes["adults 20"] = np.maximum(np.bincount(where(old), minlength=len(homes)), 1)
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


def deposits(folder):
    """Commercial banks' deposits of individuals by size of balance at September 2025 (soles), from the banking supervisor's table B-2321:
    {kind: [(bracket, accounts, soles)]}, smallest first. Severance accounts (CTS) are left out."""
    d = pd.read_excel(folder / "B-2321-se2025.XLS", header=None)
    kinds = {"Depósitos Vista": "current accounts", "Depósitos de Ahorro": "savings accounts", "Depósitos a Plazo": "term deposits"}
    found, kind, totals = {}, None, {}
    for row in d.itertuples(index=False):
        first = str(row[0]).strip()
        if first in kinds:
            kind, totals[kinds[first]] = kinds[first], (float(row[5]), float(row[7]) * 1000)
            found[kind] = []
        elif first.startswith("Depósitos"):
            kind = None
        elif kind and str(row[1]).strip() == "Hasta":
            found[kind].append((f"up to {int(row[3]):,}", float(row[5]), float(row[7]) * 1000))
        elif kind and first == "de":
            high = str(row[3]).strip()
            label = f"over {int(row[1]):,}" if high == "más" else f"{int(row[1]):,} to {int(float(high)):,}"
            value = lambda c: 0.0 if str(row[c]) == "nan" else float(row[c])
            found[kind].append((label, value(5), value(7) * 1000))
    for kind, brackets in found.items():
        number_, soles = totals[kind]
        if abs(sum(b[1] for b in brackets) - number_) > 1 or abs(sum(b[2] for b in brackets) - soles) > 1e6:
            sys.exit(f"{kind}: the brackets do not add up to the total")
    return found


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


def run(homes, adults, value, let_total, accounts_by_size):
    """Every case, over the same draws, for households and for adults."""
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
    sizes = {"households": np.ones(n), "adults": homes["adults 20"].to_numpy(float)}
    curve = per_adult.deposit_curve(accounts_by_size, float(aw.sum()))

    rng = np.random.default_rng(SEED)
    draws = [(rng.standard_normal(len(at)), rng.standard_normal(len(at)), rng.standard_normal(n), rng.integers(1 << 62)) for _ in range(DRAWS)]

    def shared(total, holders, base, z, spread):
        raw = np.where(holders, base * np.exp(spread * z), 0.0)
        return total * raw / (raw * aw).sum()

    out = {}
    for name, c in CASES.items():
        sums = {unit: defaultdict(float) for unit in sizes}
        extra_sums = defaultdict(float)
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
            if c["savings"] == "answers":
                term = has_term | pick(draw, np.where(accounts & ~has_term, rich, 0.0), aw, 947_175 - (aw * has_term).sum())
                money = (shared(BANK_DEPOSITS["savings"] * scale, saves, size_by_income, z_save, SAVING_SPREAD)
                         + shared(BANK_DEPOSITS["term"] * scale, term, size_by_income, z_save, SAVING_SPREAD)
                         + shared(BANK_DEPOSITS["current"] * scale, has_current, size_by_income, z_save, SAVING_SPREAD))
            else:  # adults who report an account first, then by income with the random spread
                key = np.where(accounts, 1e12, 0.0) + size_by_income * np.exp(SAVING_SPREAD * z_save)
                money = per_adult.by_deposits(curve, key, aw, np.ones(len(aw)), sum(BANK_DEPOSITS.values()) * scale)
            part["savings"] = np.bincount(at, weights=money, minlength=n)
            # consumer credit
            extra = (pick(draw, np.where(accounts & ~says, 1.0, 0.0), aw, CONSUMER_BORROWERS - (aw * says).sum())
                     if c["extra"] else np.zeros(len(at), dtype=bool))
            borrower = says | extra
            base = size_by_income * heavier ** c["owning"] * np.where(card & ~loan, CARD_ONLY, 1.0)
            debt = np.bincount(at, weights=shared(CONSUMER, borrower, base, z_debt, c["spread"]), minlength=n)
            has = debt > 0
            limit = CAP_YEARS * floor[has]
            extra_sums["capped"] += (w[has] * (debt[has] > limit)).sum() / w[has].sum()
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
            extra_sums["raised"] += (w * raised).sum()
            extra_sums["households with a home loan"] += w[loans > 0].sum()
            part["home loans"] = loans
            net = sum(part[a] for a in ASSETS) - sum(part[d] for d in DEBTS)

            for unit, size in sizes.items():
                per_adult.tally(sums[unit], net / size, w * size, w, net, homes.P105A.isin([2, 3, 4]).to_numpy(),
                                {**part, "yearly income": income, "rural": (homes.ESTRATO >= 6).to_numpy() * size}, TOPS, LINES)
            extra_sums["borrowers"] += (aw * borrower).sum()
        out[name] = ({unit: {k: v / DRAWS for k, v in s_.items()} for unit, s_ in sums.items()},
                     {k: v / DRAWS for k, v in extra_sums.items()})
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = Path(sys.argv[1])
    homes, adults = survey(folder)
    value, let_total = values(homes)
    by_size = deposits(folder)
    cases = run(homes, adults, value, let_total, by_size)
    w = homes.FACTOR07.to_numpy(float)
    total_w = w.sum()
    owner = homes.P105A.isin([2, 3, 4]).to_numpy()
    aw = w[adults.uc.to_numpy()]
    n20 = homes["adults 20"].to_numpy(float)

    rows = []
    add = lambda t, breakdown, group, item, measure, amount: rows.append([t, YEAR, breakdown, group, item, measure, amount])
    real = lambda x: round(float(x))
    percent = lambda x: round(100 * float(x), 1)
    mn = lambda x: round(float(x) / 1e6, 3)
    central, extra = cases["central"]
    enaho = f"ENAHO-{YEAR}"
    fact = lambda group, item, measure, amount: add(enaho, "", group, item, measure, amount)
    fact("all", "households", "number", real(total_w))
    fact("all", "household records", "number", len(homes))
    fact("all", "adults", "number", real((w * n20).sum()))
    fact("all", "households that own their home", "percent", percent(w[owner].sum() / total_w))
    fact("all", "households that rent", "percent", percent(w[homes.P105A == 1].sum() / total_w))
    fact("all", "households paying instalments on their home", "percent", percent(w[homes.P105A == 4].sum() / total_w))
    fact("all", "median home value of owners", "soles", real(median(value[owner], w[owner])))
    fact("all", "value of homes rented or lent", "soles mn", round(let_total / 1e6, 1))
    fact("all", "rent received a year", "soles mn", round(float((homes["rent received"] * w).sum()) / 1e6, 1))
    fact("all", "households that receive rent", "percent", percent(w[homes["rent received"] > 0].sum() / total_w))
    for name in VEHICLE_KINDS.values():
        fact("all", f"households with a {name}", "percent", percent(w[homes[name]].sum() / total_w))
    fact("all", "households with animals", "percent", percent(w[homes.animals > 0].sum() / total_w))
    for kind, label in (("savings", "a savings account"), ("term", "a term deposit"), ("current", "a current account"), ("card", "a credit card"),
                        ("loan", "a loan")):
        fact("all", f"adults with {label}", "percent", percent(aw[adults[kind].to_numpy()].sum() / aw.sum()))
    fact("all", "household income, mean a year", "soles", real((number(homes.INGHOG2D) * w).sum() / total_w))
    fact("all", "adults drawn as borrowers", "number", real(extra["borrowers"]))
    fact("all", "households with a home loan as modelled", "number", real(extra["households with a home loan"]))
    fact("all", "value added to mortgaged homes", "soles mn", round(float(extra["raised"]) / 1e6, 1))
    curve = per_adult.deposit_curve(by_size, float(aw.sum()))
    for group, share in (("top 1%", 0.01), ("top 10%", 0.1), ("bottom half", 0.5)):
        held = np.interp(share, *curve) / curve[1][-1]
        fact(group, "share of deposits by the sizes of accounts", "percent", percent(1 - held if group == "bottom half" else held))

    for name, (units_of, _) in cases.items():
        for unit, s in units_of.items():
            breakdown = unit if name == "central" else f"{unit}, {name}"
            units = s["units"]
            row = lambda group, item, measure, amount: add(enaho, breakdown, group, item, measure, amount)
            for k in range(10):
                g = f"tenth {k + 1}"
                row(g, unit, "number", real(units[k]))
                row(g, "net worth, all of the tenth", "soles mn", mn(s["net worth"][k]))
                row(g, "net worth", "soles", real(s["net worth"][k] / units[k]))
                if name == "central":
                    row(g, "household records", "number", real(s["records"][k]))
                    row(g, f"{unit} below zero", "percent", round(100 * float(s["below zero"][k] / units[k]), 2))
                    row(g, "share owning their home", "percent", percent(s["owners"][k] / units[k]))
                    row(g, "share in the countryside", "percent", percent(s["rural"][k] / units[k]))
                    for item in ASSETS + DEBTS + ("yearly income",):
                        row(g, item, "soles", real(s[item][k] / units[k]))
            row("all", unit, "number", real(units.sum()))
            row("all", "net worth, total", "soles mn", mn(s["net worth"].sum()))
            row("all", f"{unit} below zero", "percent", round(100 * float(s["below zero"].sum() / units.sum()), 2))
            row("all", "net worth, mean", "soles", real(s["net worth"].sum() / units.sum()))
            row("all", "net worth, median", "soles", real(s["median"]))
            if name != "central":
                continue
            for item in ASSETS + DEBTS:
                row("all", f"{item}, total", "soles mn", mn(s[item].sum()))
            for top in TOPS:
                row(top, "net worth held", "soles mn", mn(s[f"held {top}"]))
                row(top, "begins at", "soles", real(s[f"begins {top}"]))
                row(top, "household records", "number", real(s[f"records {top}"]))
            for line in LINES:
                row(f"above {line}", unit, "number", real(s[f"above {line}"]))
                row(f"above {line}", "excess", "soles mn", mn(s[f"excess {line}"]))
                row(f"above {line}", "household records", "number", real(s[f"records {line}"]))

    for kind, brackets in by_size.items():
        for label, count, soles in brackets:
            add("SBS-deposits", "", kind, label, "accounts", real(count))
            add("SBS-deposits", "", kind, label, "soles mn", mn(soles))
    forbes = "Forbes-2025"
    add(forbes, "", "all", "entries", "number", FORBES_ENTRIES)
    add(forbes, "", "all", "net worth", "soles bn", round(FORBES_USD * RATE / 1e9, 3))
    add(forbes, "", "all", "net worth in dollars", "dollars bn", round(FORBES_USD / 1e9, 1))
    add(forbes, "", "all", "smallest entry", "dollars mn", round(FORBES_SMALLEST_USD / 1e6))

    OUT.parent.mkdir(exist_ok=True)
    # rows other than the model's (published figures we read elsewhere) are kept
    kept = []
    if OUT.exists():
        for r in list(csv.reader(open(OUT, encoding="utf-8", newline="")))[1:]:
            if r and not r[0].startswith((enaho, "SBS-deposits", forbes)):
                kept.append(r if len(r) == 7 else [r[0], r[1], "", *r[2:]])
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "breakdown", "group", "item", "measure", "value"], *rows, *kept])
    print(f"wrote {len(rows)} model rows to {OUT}")
    for name, (units_of, _) in cases.items():
        for unit, s in units_of.items():
            means = s["net worth"] / s["units"]
            worth = s["net worth"].sum()
            print(f"{name[:24]:24s} {unit:10s} t1-5: " + " ".join(f"{m:>8,.0f}" for m in means[:5]) + f" t10 {means[9]:>9,.0f} below "
                  f"{100 * s['below zero'].sum() / s['units'].sum():.1f}% t1 {100 * s['net worth'][0] / worth:.2f} half {100 * s['net worth'][:5].sum() / worth:.1f} "
                  f"top10 {100 * s['held top 10%'] / worth:.1f} top1 {100 * s['held top 1%'] / worth:.1f} p99 {s['begins top 1%']:,.0f}")


if __name__ == "__main__":
    main()
