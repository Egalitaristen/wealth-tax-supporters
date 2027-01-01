"""Model Colombia's wealth tenths from DANE's quality-of-life survey (ECV 2025) and national totals for debt and deposits.

The survey asks owners what they would sell their home for and records cars, motorcycles and second homes; nobody is asked what is saved
or, beyond a home loan's monthly payment, what is owed. This builds a balance sheet for each household, then ranks the households by it.
Homes are reported; most of the rest is modelled, and every assumption below moves the result. Households are ranked, and so are adults, each
household's net worth split equally among its adults of 20 and over (all of them; at least one).

The inputs are not in this repository. Download from DANE's microdata catalogue (ECV 2025) the files "Servicios_hogar",
"Tenencia_financiacion_vivienda_ocupa_hogar", "Condiciones_vida_hogar_tenencia_bienes", "Datos_vivienda",
"Caracteristicas_composicion_hogar" and, to see who receives rent, "Fuerza_trabajo"; unpack each into a folder of that name. Beside those
folders put the financial supervisor's deposits by size, "cxr032025.xls", the tax agency DIAN's "Impuesto-al-Patrimonio-2025.xlsx" and, from
its wealth quantiles 2014-2023, "16_Cuantiles_Patrimonio_Bruto_Naturales_2023_F-210.dta"; and point this at that folder. Only totals and
averages are written to inequality/colombia/figures.csv; a group resting on fewer than 30 household records is not shown.
Sources: Departamento Administrativo Nacional de Estadística, www.dane.gov.co; Superintendencia Financiera; DIAN. The model built on them is
ours. Needs pandas, openpyxl and xlrd.

What each household owns:
  home          an owner's: the lowest price the household says it would sell for. Where it does not know, or says under 5 million pesos,
                the home's estimated rent times the usual ratio of price to rent nearby. A home held without title counts half; a home
                in usufruct or collective property not at all.
  second home   a recreation house, flat or farm: SECOND_HOME of the household's own home, or of the typical home nearby.
  property let  the value of the homes that others rent or live in for free, worked out from rents. A household that says it receives
                rent (which also covers farms, lots and machines) holds what that rent is worth. Receipts reported are far short of the
                rents tenants pay, so the rest is drawn among other households, richer ones more often.
  vehicles      a set value for each car and motorcycle the household has, higher for richer households.
  savings       individuals' savings accounts and term deposits, spread as deposits are by size at the banks, each adult holding at most one
                account of each kind and the largest going together; adults are lined up by their household's income per adult with a wide
                random spread, lower for households drawn as borrowers. The banks' brackets do not separate people from firms: the central
                case is the midpoint between firms holding the largest balances and firms holding the same share of every bracket.
  Land one farms oneself, businesses of one's own, pensions and household goods are left out.
What it owes:
  home loans    the national total, to households that say they pay one, in proportion to the monthly payment, at most HOME_LOAN_MOST of
                the home's value. What does not fit goes to other owners, drawn among those who call their home paid off, richer ones
                more often: about as many as the gap between the survey's payers and the lenders' count of borrowers.
  other debt    the rest of household credit. Adults are drawn as borrowers at the national share, richer and urban ones more often;
                sizes follow income and, less strongly, what the household owns, are drawn very unevenly, and a household's are limited to
                CAP_YEARS of its income.
  Debts to family, moneylenders and unpaid bills are not counted.

scripts/colombia_tenths.py then fits the richest 1% to the Forbes list.

Run: python scripts/ecv_tenths.py <folder>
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

OUT = Path(__file__).resolve().parent.parent / "inequality" / "colombia" / "figures.csv"
YEAR, DRAWS, SEED = 2025, 40, 20261229

MINIMUM_WAGE = 1_423_500  # pesos a month, 2025
RATE = 3901.29  # pesos a US dollar, 30 September 2025
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (100_000_000, 200_000_000, 500_000_000, 1_000_000_000, 2_000_000_000, 5_000_000_000, 10_000_000_000, 50_000_000_000,
         100_000_000_000, 500_000_000_000)
# Forbes' 2025 list of billionaires, valued on 7 March 2025: six Colombians with USD 38.1bn, the smallest USD 1.8bn
FORBES_YEAR, FORBES_ENTRIES, FORBES_USD, FORBES_SMALLEST_USD = 2025, 6, 38.1e9, 1.8e9
UVT = 49_799  # the tax unit of 2025, pesos; the wealth tax starts at 72,000 of them
HOUSEHOLD_CREDIT = 459.47e12  # pesos, BIS, 30 September 2025
HOME_LOANS = 148.3e12  # pesos, DANE, third quarter 2025, all housing lenders
SUPERVISED_SHARE = 0.83  # of household credit, lenders under the financial supervisor (central bank, March 2026)
WITH_CREDIT = 0.516  # adults with at least one formal credit, 2025 (financial inclusion report)
SAVINGS_ACCOUNTS, TERM_DEPOSITS = 111e12, 135e12  # pesos, individuals, September 2025
TERM_DEPOSIT_HOUSEHOLDS = 2_000_000  # about 2.2 million people hold one
LANDLORD_SHARE, LANDLORD_POWER = 0.1, 2.0  # households that hold the rented homes no reported rent accounts for, and how much richer ones are favoured

CAR, MOTORCYCLE = 45_000_000, 5_000_000  # pesos, a typical used one
CAR_BY_INCOME, MOTORCYCLE_BY_INCOME = (0.6, 1.4), (0.8, 1.2)  # factor for the poorest and the richest household
VEHICLES_MOST = 3
SECOND_HOME, NO_TITLE, LEAST_PRICE = 0.6, 0.5, 5_000_000
HOME_LOAN_MOST, CAP_YEARS = 0.8, 1.0
OTHER_HOME_BORROWERS = 400_000  # households with a home loan that do not report a payment
RICH_ODDS, RURAL_ODDS = 4.0, 0.4  # odds of credit, richest against poorest household; countryside against town
SPREAD = 1.5  # sigma of logs of debt sizes
OWNING = 0.5  # how far debt sizes also follow what a household owns: lenders lend against homes and cars
SAVING_POWER, SAVING_SPREAD, BORROWER_SAVINGS = 1.0, 1.5, 0.5  # savings accounts: power of income, spread, borrowers' share

CENTRAL = dict(price=1.0, vehicle=1.0, rich=RICH_ODDS, rural=RURAL_ODDS, spread=SPREAD, credit=1.0, owning=OWNING, savings="midpoint",
               landlords=LANDLORD_SHARE, landlord_power=LANDLORD_POWER)
# each case changes one thing from the central one; the ends of the range add up what each does to a tenth
CASES = {
    "central": CENTRAL,
    "homes worth more": dict(CENTRAL, price=1.2),
    "homes worth less": dict(CENTRAL, price=0.8),
    "vehicles worth more": dict(CENTRAL, vehicle=1.5),
    "vehicles worth less": dict(CENTRAL, vehicle=0.65),
    "credit reaches all alike": dict(CENTRAL, rich=1.0, rural=1.0),
    "debt sizes more even": dict(CENTRAL, spread=1.0),
    "debt sizes more uneven": dict(CENTRAL, spread=2.0),
    "debts follow income alone": dict(CENTRAL, owning=0.0),
    "supervised lenders only": dict(CENTRAL, credit=SUPERVISED_SHARE),
    "savings shared by income": dict(CENTRAL, savings="income"),
    "firms hold the largest deposits": dict(CENTRAL, savings="largest"),
    "firms hold deposits in every bracket": dict(CENTRAL, savings="every"),
    "rented homes all with those who report rent": dict(CENTRAL, landlords=0.0),
    "rented homes spread wider": dict(CENTRAL, landlords=0.25, landlord_power=1.0),
}
ASSETS = ("home", "second home", "property let", "vehicles", "savings")
DEBTS = ("other debt", "home loans")
KEY = ["DIRECTORIO", "SECUENCIA_ENCUESTA"]


def read(folder, name, columns):
    files = glob.glob(str(folder / name / "*.csv"))
    if len(files) != 1:
        sys.exit(f"expected one .csv in {folder / name}")
    return pd.read_csv(files[0], sep=";", usecols=columns, low_memory=False, decimal=",", encoding="latin-1")


def ranks(values, w):
    """Each household's place from 0 to 1 when lined up by `values`, weighted."""
    order = np.argsort(values, kind="stable")
    place = np.empty(len(values))
    place[order] = (np.cumsum(w[order]) - w[order] / 2) / w.sum()
    return place


def median(values, w):
    order = np.argsort(values)
    return float(values[order][np.searchsorted(np.cumsum(w[order]), w.sum() / 2)])


def survey(folder):
    """Households with their home, vehicles and adults."""
    homes = read(folder, "Servicios_hogar", KEY + ["FEX_C", "I_HOGAR", "CANT_PERSONAS_HOGAR"])
    tenure = read(folder, "Tenencia_financiacion_vivienda_ocupa_hogar", KEY + ["P5095", "P5100", "P5110", "P5130", "P5140"])
    where = read(folder, "Datos_vivienda", ["DIRECTORIO", "REGION", "CLASE"]).drop_duplicates("DIRECTORIO")
    homes = homes.merge(tenure, on=KEY, how="left", validate="1:1").merge(where, on="DIRECTORIO", how="left", validate="m:1")
    goods = read(folder, "Condiciones_vida_hogar_tenencia_bienes", KEY + ["P1077S15", "P1077S15A1", "P1077S16", "P1077S16A1", "P1077S18"])
    homes = homes.merge(goods, on=KEY, how="left", validate="1:1")
    for have, number in (("P1077S15", "P1077S15A1"), ("P1077S16", "P1077S16A1")):  # how many, three at most
        homes[have] = np.where(homes[have] == 1, homes[number].fillna(1).clip(1, VEHICLES_MOST), 0)
    homes["P1077S18"] = homes.P1077S18.eq(1)
    if homes.P5095.isna().any() or homes.CLASE.isna().any():
        sys.exit("some households have no tenure or no place")
    persons = read(folder, "Caracteristicas_composicion_hogar", ["DIRECTORIO", "SECUENCIA_P", "FEX_C", "P6040"])
    number = pd.Series(np.arange(len(homes)), index=pd.MultiIndex.from_frame(homes[KEY]))
    work = read(folder, "Fuerza_trabajo", ["DIRECTORIO", "SECUENCIA_P", "P8646S1"])
    work = work[work.P8646S1 > 10_000]  # 98 and 99 are no answer
    who = number.reindex(pd.MultiIndex.from_frame(work[["DIRECTORIO", "SECUENCIA_P"]]))
    if who.isna().any():
        sys.exit("some rent is received by no household")
    received = np.bincount(who.to_numpy(int), weights=work.P8646S1.to_numpy(float), minlength=len(homes))
    old = persons[persons.P6040 >= 20]
    older = number.reindex(pd.MultiIndex.from_frame(old[["DIRECTORIO", "SECUENCIA_P"]])).to_numpy(float)
    homes["adults 20"] = np.bincount(older[~np.isnan(older)].astype(int), minlength=len(homes))
    adults = persons[persons.P6040 >= 18]
    at = number.reindex(pd.MultiIndex.from_frame(adults[["DIRECTORIO", "SECUENCIA_P"]]))
    if at.isna().any():
        sys.exit("some adults belong to no household")
    return homes, at.to_numpy(int), received


def values(homes):
    """Each household's home value, the typical home nearby, and how many owners' prices had to be worked out from rent."""
    w = homes.FEX_C.to_numpy(float)
    owner = homes.P5095.isin([1, 2]).to_numpy()
    asked = homes.P5110.where(homes.P5110 >= LEAST_PRICE).to_numpy(float)
    rent = homes.P5130.where(homes.P5130 > 10_000).to_numpy(float)
    ratio, typical = np.empty(len(homes)), np.empty(len(homes))
    for _, rows in homes.groupby(["REGION", "CLASE"]).indices.items():
        both = rows[owner[rows] & ~np.isnan(asked[rows]) & ~np.isnan(rent[rows])]
        have = rows[owner[rows] & ~np.isnan(asked[rows])]
        ratio[rows] = median(asked[both] / (12 * rent[both]), w[both])
        typical[rows] = median(asked[have], w[have])
    from_rent = np.where(np.isnan(rent), typical, 12 * rent * ratio)
    price = np.where(np.isnan(asked), from_rent, asked)
    value = np.where(owner, price, 0.0)
    value = np.where((homes.P5095 == 5).to_numpy(), NO_TITLE * from_rent, value)
    paid = homes.P5140.where(homes.P5140 > 10_000).to_numpy(float)
    others = np.where((homes.P5095 == 3).to_numpy(), np.where(np.isnan(paid), from_rent, 12 * paid * ratio), 0.0)
    others = np.where((homes.P5095 == 4).to_numpy(), from_rent, others)
    return value, typical, ratio, float((w * others).sum()), float(w[owner & np.isnan(asked)].sum() / w[owner].sum())


def deposits(folder):
    """The banks' savings accounts and term deposits by size at March 2025, with what is held by people and by firms. Brackets are in
    minimum wages; balances in thousands of pesos. Returns {kind: dict(brackets=[(label, customers, pesos)], people=(customers, pesos),
    firms=pesos)}, brackets smallest first."""
    book = pd.read_excel(folder / "cxr032025.xls", sheet_name=None, header=None)
    result = {}
    for kind, sheets in (("savings accounts", ("Ahorros",)), ("term deposits", ("CDT's", "CDAT's"))):
        total = 0
        for name in sheets:
            d = book[name]
            rows = d[pd.to_numeric(d[0], errors="coerce").notna() & pd.to_numeric(d[1], errors="coerce").notna()]  # one row a lender
            total = total + rows.iloc[:, 3:45].apply(pd.to_numeric, errors="coerce").fillna(0).sum().to_numpy()
            labels = [str(x) for x in d[d.apply(lambda r: r.astype(str).str.startswith("Hasta 5").any(), axis=1)].iloc[0] if str(x) != "nan"]
        # triples of customers, accounts, balance: ten brackets, two sources of funds, then people and firms
        brackets = [(labels[k], float(total[3 * k]), float(total[3 * k + 2]) * 1000) for k in range(10)]
        people = (float(total[36]), float(total[38]) * 1000)
        firms = float(total[41]) * 1000
        if abs(sum(b[2] for b in brackets) - people[1] - firms) > 1e9:
            sys.exit(f"{kind}: the brackets do not add up to people and firms")
        result[kind] = dict(brackets=brackets, people=people, firms=firms)
    return result


def peoples(found, placement):
    """People's deposits by bracket, {kind: [(label, customers, pesos)]}, under one way of placing what firms hold: "largest" lets people
    fill the brackets from the smallest up until their total is reached; "every" gives them the smallest bracket and the same share of every
    other; "midpoint" is halfway between."""
    result = {}
    for kind, d in found.items():
        brackets, (_, value) = d["brackets"], d["people"]
        left, largest = value, []
        for label, n, v in brackets:
            part = min(1.0, left / v) if v else 0.0
            largest.append((label, n * part, v * part))
            left -= v * part
        share = (value - brackets[0][2]) / sum(v for _, _, v in brackets[1:])
        every = [brackets[0]] + [(label, n * share, v * share) for label, n, v in brackets[1:]]
        mixed = [(a, (b + c) / 2, (x + y) / 2) for (a, b, x), (_, c, y) in zip(largest, every)]
        result[kind] = {"largest": largest, "every": every, "midpoint": mixed}[placement]
    return result


def wealth_tax(folder):
    """The 2025 wealth tax by net wealth: ([(from, returns, net pesos)] for the brackets of the tax, returns in all, net pesos in all)."""
    d = pd.read_excel(folder / "Impuesto-al-Patrimonio-2025.xlsx", sheet_name="Intervalos UVT", header=None)
    start = d.index[d.apply(lambda r: r.astype(str).str.contains("Intervalos de Patrimonio Líquido").any(), axis=1)][0]
    found, n, net = [], 0.0, 0.0
    for row in d.iloc[start:].itertuples(index=False):
        cells = [x for x in row if x == x]
        label = str(cells[0]).replace(" ", "") if cells else ""
        if label.startswith(">"):
            from_uvt = float(label[1:].split("<=")[0].replace(".", ""))
            found.append((from_uvt * UVT, float(cells[1]), float(cells[5]) * 1e6))
        if label == "Totalgeneral":
            n, net = float(cells[1]), float(cells[5]) * 1e6
            break
    if abs(sum(r[1] for r in found) - n) > 0.5 or len(found) != 4:
        sys.exit("the wealth tax's brackets do not add up to its total")
    return found, n, net


def quantiles(folder, adults):
    """The tax year 2023's income-tax filers by thousandth of gross declared wealth: for the richest as many filers as 1%, 0.1% and 0.01%
    of adults, the gross wealth at which they start and what they declare net of debts."""
    d = pd.read_stata(folder / "16_Cuantiles_Patrimonio_Bruto_Naturales_2023_F-210.dta").sort_values("Cuantil", ascending=False)
    n = d["Número_de_casos"].to_numpy(float)
    ends = np.concatenate([[0], np.cumsum(n)])
    net = np.concatenate([[0], np.cumsum(d["C_31"].to_numpy(float))]) * 1e6
    least = d["Valor_mínimo_en_el_cuantil"].to_numpy(float) * 1e6
    out = {}
    for name in ("top 1%", "top 0.1%", "top 0.01%"):
        people = TOPS[name] * adults
        at = int(np.searchsorted(ends, people)) - 1
        out[name] = (people, float(least[at]), float(np.interp(people, ends, net)))
    return out, float(n.sum()), float(net[-1]), float(d["C_29"].sum()) * 1e6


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
    order = np.argsort(np.log(rng.random(len(chance))) / np.maximum(chance, 1e-300), kind="stable")[::-1]
    order = order[chance[order] > 0]
    chosen = np.zeros(len(chance), dtype=bool)
    chosen[order[: np.searchsorted(np.cumsum(w[order]), households) + 1]] = True
    return chosen


def run(homes, at, value, typical, ratio, let_total, received, found):
    """Every case, over the same draws, for households and for adults."""
    w, n = homes.FEX_C.to_numpy(float), len(homes)
    income = homes.I_HOGAR.fillna(0).clip(lower=0).to_numpy(float)
    rank = ranks(income / homes.CANT_PERSONAS_HOGAR.to_numpy(float), w)
    floor = np.maximum(income, MINIMUM_WAGE)
    rural = (homes.CLASE == 2).to_numpy()
    owner = homes.P5095.isin([1, 2]).to_numpy()
    by_rank = lambda ends: ends[0] + (ends[1] - ends[0]) * rank
    vehicles = homes.P1077S15.to_numpy() * CAR * by_rank(CAR_BY_INCOME) + homes.P1077S16.to_numpy() * MOTORCYCLE * by_rank(MOTORCYCLE_BY_INCOME)
    second = homes.P1077S18.to_numpy() * SECOND_HOME * np.where(value > 0, value, typical)

    paying = (homes.P5095 == 2).to_numpy()
    payment = homes.P5100.where(homes.P5100 > 10_000).to_numpy(float)
    payment = np.where(paying, np.where(np.isnan(payment), median(payment[paying & ~np.isnan(payment)], w[paying & ~np.isnan(payment)]), payment), 0.0)

    aw = w[at]
    owns = value + vehicles + second  # what the survey shows a household owns, before the shared-out parts
    sizes = {"households": np.ones(n), "adults": adults_20(homes)}
    curves = {k: per_adult.deposit_curve(peoples(found, k), float((w * sizes["adults"]).sum())) for k in ("midpoint", "largest", "every")}
    heavier = (1 + owns / median(owns[owns > 0], w[owns > 0]))[at]
    size_by_income = np.sqrt(floor[at] / (floor[at] * aw).sum() * aw.sum())
    rng = np.random.default_rng(SEED)
    draws = [(rng.random(len(at)), rng.standard_normal(len(at)), rng.standard_normal(n), rng.standard_normal(n), rng.integers(1 << 62))
             for _ in range(DRAWS)]

    out = {}
    for name, c in CASES.items():
        price = c["price"]
        loans = payment * HOME_LOANS / (payment * w).sum()
        loans[paying] = np.minimum(fit(loans[paying], w[paying], HOME_LOAN_MOST * value[paying])[0], HOME_LOAN_MOST * value[paying])
        elsewhere = HOME_LOANS - (w * loans).sum()  # what the payers' homes are too small to hold
        owed = (HOUSEHOLD_CREDIT - HOME_LOANS) * c["credit"]
        # an adult's chance of credit, keeping the national share
        tilt = (np.log(c["rich"]) * (rank - 0.5) + np.log(c["rural"]) * rural)[at]
        low, high = -30.0, 30.0
        for _ in range(60):
            mid = (low + high) / 2
            chance = 1 / (1 + np.exp(-(mid + tilt)))
            low, high = (mid, high) if (chance * aw).sum() < WITH_CREDIT * aw.sum() else (low, mid)
        sums = {unit: defaultdict(float) for unit in sizes}
        extra_sums = defaultdict(float)
        for u, z, z_save, z_term, seed in draws:
            draw = np.random.default_rng(int(seed))
            part = {"home": value * price, "second home": second * price, "vehicles": vehicles * c["vehicle"]}
            chosen = pick(draw, np.where(homes.P5095.to_numpy() == 1, (floor / MINIMUM_WAGE) ** 2, 0.0), w, OTHER_HOME_BORROWERS)
            extra = np.zeros(n)
            extra[chosen], _ = fit(elsewhere * value[chosen] / (w[chosen] * value[chosen]).sum(), w[chosen], HOME_LOAN_MOST * value[chosen])
            part["home loans"] = (loans + extra) * c["credit"]
            held = 12 * received * ratio  # what the rent a household reports is worth
            held = held * min(1.0, let_total / (held * w).sum())
            rest = let_total - (held * w).sum()
            if c["landlords"]:
                chosen = pick(draw, np.where(received > 0, 0.0, (floor / MINIMUM_WAGE) ** c["landlord_power"]), w, c["landlords"] * w.sum())
                more = np.where(chosen, np.sqrt(floor) * np.exp(draw.standard_normal(n)), 0.0)
                held = held + rest * more / (more * w).sum()
            else:
                held = held * let_total / (held * w).sum()
            part["property let"] = price * held
            borrower = u < chance
            raw = np.where(borrower, size_by_income * heavier ** c["owning"] * np.exp(c["spread"] * z), 0.0)
            debt = np.bincount(at, weights=owed * raw / (raw * aw).sum(), minlength=n)
            has = debt > 0
            limit = CAP_YEARS * 12 * floor[has]
            extra_sums["capped"] += (w[has] * (debt[has] > limit)).sum() / w[has].sum()
            debt[has], stuck = fit(debt[has], w[has], limit)
            part["other debt"] = debt
            weight = floor ** SAVING_POWER * np.exp(SAVING_SPREAD * z_save) * np.where(has, BORROWER_SAVINGS, 1.0)
            if c["savings"] == "income":
                savings = SAVINGS_ACCOUNTS * weight / (weight * w).sum()
                chosen = pick(draw, (floor / MINIMUM_WAGE) ** 2, w, TERM_DEPOSIT_HOUSEHOLDS)
                term = np.where(chosen, np.sqrt(floor) * np.exp(1.2 * z_term), 0.0)
                part["savings"] = savings + TERM_DEPOSITS * term / (term * w).sum()
            else:
                part["savings"] = per_adult.by_deposits(curves[c["savings"]], weight / sizes["adults"], w, sizes["adults"],
                                                        SAVINGS_ACCOUNTS + TERM_DEPOSITS)
            net = sum(part[a] for a in ASSETS) - sum(part[d] for d in DEBTS)
            for unit, size in sizes.items():
                per_adult.tally(sums[unit], net / size, w * size, w, net, owner,
                                {**part, "yearly income": 12 * income, "rural": rural * size}, TOPS, LINES)
            extra_sums["borrowers"] += (aw * borrower).sum()
            owed_by = (owed * raw / (raw * aw).sum())[borrower]
            weight_ = aw[borrower]
            b = np.argsort(owed_by, kind="stable")
            line = np.cumsum(weight_[b]) - weight_[b] / 2
            extra_sums["median debt"] += owed_by[b][np.searchsorted(line, weight_.sum() / 2)]
            extra_sums["left over the cap"] += stuck
            extra_sums["home loans over the cap"] += elsewhere
        out[name] = ({unit: {k: v / DRAWS for k, v in s.items()} for unit, s in sums.items()},
                     {k: v / DRAWS for k, v in extra_sums.items()})
    return out


def adults_20(homes):
    """Each household's adults of 20 and over, at least one (column "adults 20" of the survey() table)."""
    return np.maximum(homes["adults 20"].to_numpy(float), 1)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = Path(sys.argv[1])
    homes, at, received = survey(folder)
    value, typical, ratio, let_total, worked_out = values(homes)
    found = deposits(folder)
    cases = run(homes, at, value, typical, ratio, let_total, received, found)
    w = homes.FEX_C.to_numpy(float)
    total_w = w.sum()
    owner = homes.P5095.isin([1, 2]).to_numpy()
    n20 = adults_20(homes)

    rows = []
    add = lambda t, year, breakdown, group, item, measure, amount: rows.append([t, year, breakdown, group, item, measure, amount])
    real = lambda x: round(float(x))
    percent = lambda x: round(100 * float(x), 1)
    mn = lambda x: round(float(x) / 1e6, 1)
    bn = lambda x: round(float(x) / 1e9, 1)
    central, extra = cases["central"]
    ecv = f"ECV-{YEAR}"
    fact = lambda group, item, measure, amount: add(ecv, YEAR, "", group, item, measure, amount)
    fact("all", "households", "number", real(total_w))
    fact("all", "household records", "number", len(homes))
    fact("all", "adults", "number", real((w * n20).sum()))
    fact("all", "households that own their home", "percent", percent(w[owner].sum() / total_w))
    fact("all", "households that rent", "percent", percent(w[homes.P5095 == 3].sum() / total_w))
    fact("all", "households paying a home loan", "percent", percent(w[homes.P5095 == 2].sum() / total_w))
    fact("all", "owners whose price is worked out from rent", "percent", percent(worked_out))
    fact("all", "median price owners would sell for", "pesos", real(median(value[owner], w[owner])))
    fact("all", "value of homes rented or lent", "pesos bn", round(let_total / 1e9, 1))
    fact("all", "households that received rent", "percent", percent(w[received > 0].sum() / total_w))
    fact("all", "rent received a year", "pesos bn", round(float((12 * received * w).sum()) / 1e9, 1))
    fact("all", "households with a car", "percent", percent(w[homes.P1077S15.to_numpy() > 0].sum() / total_w))
    fact("all", "households with a motorcycle", "percent", percent(w[homes.P1077S16.to_numpy() > 0].sum() / total_w))
    fact("all", "households with a second home", "percent", percent(w[homes.P1077S18.to_numpy()].sum() / total_w))
    fact("all", "household income, mean a month", "pesos", real((homes.I_HOGAR.fillna(0) * w).sum() / total_w))
    fact("all", "adults drawn as borrowers", "number", real(extra["borrowers"]))
    fact("all", "borrowers' median debt other than home loans", "pesos", real(extra["median debt"]))
    curve = per_adult.deposit_curve(peoples(found, "midpoint"), float((w * n20).sum()))
    for group, share in (("top 1%", 0.01), ("top 10%", 0.1), ("bottom half", 0.5)):
        held = np.interp(share, *curve) / curve[1][-1]
        fact(group, "share of deposits by the sizes of accounts", "percent", percent(1 - held if group == "bottom half" else held))

    for name, (units_of, _) in cases.items():
        for unit, s in units_of.items():
            breakdown = unit if name == "central" else f"{unit}, {name}"
            units = s["units"]
            row = lambda group, item, measure, amount: add(ecv, YEAR, breakdown, group, item, measure, amount)
            for k in range(10):
                g = f"tenth {k + 1}"
                row(g, unit, "number", real(units[k]))
                row(g, "net worth, all of the tenth", "pesos mn", mn(s["net worth"][k]))
                row(g, "net worth", "pesos", real(s["net worth"][k] / units[k]))
                if name == "central":
                    row(g, "household records", "number", real(s["records"][k]))
                    row(g, f"{unit} below zero", "percent", round(100 * float(s["below zero"][k] / units[k]), 2))
                    row(g, "share owning their home", "percent", percent(s["owners"][k] / units[k]))
                    row(g, "share in the countryside", "percent", percent(s["rural"][k] / units[k]))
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

    for kind, d in found.items():
        for label, customers, pesos in d["brackets"]:
            add("SFC-deposits", 2025, "", kind, label, "customers", real(customers))
            add("SFC-deposits", 2025, "", kind, label, "pesos mn", mn(pesos))
        add("SFC-deposits", 2025, "people", kind, "all", "customers", real(d["people"][0]))
        add("SFC-deposits", 2025, "people", kind, "all", "pesos mn", mn(d["people"][1]))
        add("SFC-deposits", 2025, "firms", kind, "all", "pesos mn", mn(d["firms"]))
    brackets, returns, net = wealth_tax(folder)
    add("DIAN-wealth-tax-2025", 2025, "", "all", "returns", "number", real(returns))
    add("DIAN-wealth-tax-2025", 2025, "", "all", "net wealth declared", "pesos bn", bn(net))
    for low, count, amount in brackets[1:]:  # the first bracket is under the tax's threshold
        add("DIAN-wealth-tax-2025", 2025, "", f"above {round(low)}", "returns", "number", real(sum(r[1] for r in brackets if r[0] >= low)))
        add("DIAN-wealth-tax-2025", 2025, "", f"above {round(low)}", "net wealth declared", "pesos bn",
            bn(sum(r[2] for r in brackets if r[0] >= low)))
    tops, filers, filed_net, filed_gross = quantiles(folder, float(w[at].sum()))
    add("DIAN-quantiles-2023", 2023, "", "all", "income-tax filers", "number", real(filers))
    add("DIAN-quantiles-2023", 2023, "", "all", "net wealth declared", "pesos bn", bn(filed_net))
    add("DIAN-quantiles-2023", 2023, "", "all", "gross wealth declared", "pesos bn", bn(filed_gross))
    for name, (people, least, held) in tops.items():
        add("DIAN-quantiles-2023", 2023, "", name, "filers, as many as that share of adults", "number", real(people))
        add("DIAN-quantiles-2023", 2023, "", name, "gross wealth at which they start", "pesos", real(least))
        add("DIAN-quantiles-2023", 2023, "", name, "net wealth declared", "pesos bn", bn(held))
    forbes = "Forbes-2025"
    add(forbes, FORBES_YEAR, "", "all", "entries", "number", FORBES_ENTRIES)
    add(forbes, FORBES_YEAR, "", "all", "net worth", "pesos bn", bn(FORBES_USD * RATE))
    add(forbes, FORBES_YEAR, "", "all", "net worth in dollars", "dollars bn", round(FORBES_USD / 1e9, 1))
    add(forbes, FORBES_YEAR, "", "all", "smallest entry", "dollars mn", round(FORBES_SMALLEST_USD / 1e6))

    for name, (units_of, _) in cases.items():
        for unit, s in units_of.items():
            means = s["net worth"] / s["units"]
            worth = s["net worth"].sum()
            print(f"{name[:22]:22s} {unit:10s} t1-5: " + " ".join(f"{m / 1e6:>7,.2f}" for m in means[:5]) + f" t10 {means[9] / 1e6:,.0f}m below zero "
                  f"{100 * s['below zero'].sum() / s['units'].sum():.1f}% t1 {100 * s['net worth'][0] / worth:.2f} half {100 * s['net worth'][:5].sum() / worth:.1f} "
                  f"top10 {100 * s['held top 10%'] / worth:.1f} top1 {100 * s['held top 1%'] / worth:.1f} p99 {s['begins top 1%'] / 1e6:,.0f}m")
    OUT.parent.mkdir(exist_ok=True)
    # rows other than the model's (published figures we read elsewhere) are kept
    ours = (ecv, "SFC-deposits", "DIAN-wealth-tax-2025", "DIAN-quantiles-2023", forbes)
    kept = []
    if OUT.exists():
        for r in list(csv.reader(open(OUT, encoding="utf-8", newline="")))[1:]:
            if r and not r[0].startswith(ours):
                kept.append(r if len(r) == 7 else [r[0], r[1], "", *r[2:]])
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "breakdown", "group", "item", "measure", "value"], *rows, *kept])
    print(f"wrote {len(rows)} model rows to {OUT}")


if __name__ == "__main__":
    main()
