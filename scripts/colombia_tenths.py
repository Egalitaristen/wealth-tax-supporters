"""Model Colombia's wealth tenths from DANE's quality-of-life survey (ECV 2025) and national totals for debt and deposits.

The survey asks owners what they would sell their home for and records cars, motorcycles and second homes; nobody is asked what is saved
or, beyond a home loan's monthly payment, what is owed. This builds a balance sheet for each household, then ranks the households by it.
Homes are reported; most of the rest is modelled, and every assumption below moves the result.

The inputs are not in this repository. Download from DANE's microdata catalogue (ECV 2025) the files "Servicios_hogar",
"Tenencia_financiacion_vivienda_ocupa_hogar", "Condiciones_vida_hogar_tenencia_bienes", "Datos_vivienda",
"Caracteristicas_composicion_hogar" and, to see who receives rent, "Fuerza_trabajo"; unpack each into a folder of that name, and point this
at the folder that holds those folders. Only
totals and averages of tenths, each resting on thousands of household records, are written to inequality/colombia/figures.csv.
Source: Departamento Administrativo Nacional de Estadística, www.dane.gov.co. The model built on it is ours. Needs pandas.

What each household owns:
  home          an owner's: the lowest price the household says it would sell for. Where it does not know, or says under 5 million pesos,
                the home's estimated rent times the usual ratio of price to rent nearby. A home held without title counts half; a home
                in usufruct or collective property not at all.
  second home   a recreation house, flat or farm: SECOND_HOME of the household's own home, or of the typical home nearby.
  property let  the value of the homes that others rent or live in for free, worked out from rents. A household that says it receives
                rent (which also covers farms, lots and machines) holds what that rent is worth. Receipts reported are far short of the
                rents tenants pay, so the rest is drawn among other households, richer ones more often.
  vehicles      a set value for each car and motorcycle the household has, higher for richer households.
  savings       individuals' savings accounts, shared by income with a wide random spread, less for households drawn as borrowers;
                their term deposits, drawn among households, richer ones far more often.
  Land one farms oneself, businesses of one's own, pensions and household goods are left out.
What it owes:
  home loans    the national total, to households that say they pay one, in proportion to the monthly payment, at most HOME_LOAN_MOST of
                the home's value. What does not fit goes to other owners, drawn among those who call their home paid off, richer ones
                more often: about as many as the gap between the survey's payers and the lenders' count of borrowers.
  other debt    the rest of household credit. Adults are drawn as borrowers at the national share, richer and urban ones more often;
                sizes follow income and, less strongly, what the household owns, are drawn very unevenly, and a household's are limited to
                CAP_YEARS of its income.
  Debts to family, moneylenders and unpaid bills are not counted.

Run: python scripts/colombia_tenths.py <folder of unpacked DANE files>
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

OUT = Path(__file__).resolve().parent.parent / "inequality" / "colombia" / "figures.csv"
YEAR, DRAWS, SEED = 2025, 40, 20261229

MINIMUM_WAGE = 1_423_500  # pesos a month, 2025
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

CENTRAL = dict(price=1.0, vehicle=1.0, rich=RICH_ODDS, rural=RURAL_ODDS, spread=SPREAD, credit=1.0, owning=OWNING, power=SAVING_POWER, wide=SAVING_SPREAD,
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
    "savings spread more evenly": dict(CENTRAL, power=0.5, wide=1.0),
    "savings more concentrated": dict(CENTRAL, power=1.5, wide=2.2),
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


def run(homes, at, value, typical, ratio, let_total, received):
    """Every case, over the same draws."""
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
        sums = defaultdict(float)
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
            sums["capped"] += (w[has] * (debt[has] > limit)).sum() / w[has].sum()
            debt[has], stuck = fit(debt[has], w[has], limit)
            part["other debt"] = debt
            weight = floor ** c["power"] * np.exp(c["wide"] * z_save) * np.where(has, BORROWER_SAVINGS, 1.0)
            savings = SAVINGS_ACCOUNTS * weight / (weight * w).sum()
            chosen = pick(draw, (floor / MINIMUM_WAGE) ** 2, w, TERM_DEPOSIT_HOUSEHOLDS)
            weight = np.where(chosen, np.sqrt(floor) * np.exp(1.2 * z_term), 0.0)
            part["savings"] = savings + TERM_DEPOSITS * weight / (weight * w).sum()
            net = sum(part[a] for a in ASSETS) - sum(part[d] for d in DEBTS)

            order = np.argsort(net, kind="stable")
            below = np.cumsum(w[order]) - w[order] / 2
            tenth = np.empty(n, dtype=int)
            tenth[order] = np.minimum((10 * below / w.sum()).astype(int), 9)
            count = lambda x: np.bincount(tenth, weights=x, minlength=10)
            for key, amount in {**part, "yearly income": 12 * income}.items():
                sums[key] += count(w * amount)
            sums["owners"] += count(w * owner)
            sums["rural"] += count(w * rural)
            richest = order[below >= 0.99 * w.sum()]
            sums["top 1%"] += (w[richest] * net[richest]).sum()
            sums["net worth"] += count(w * net)
            sums["households"] += count(w)
            sums["records"] += count(np.ones(n))
            sums["below zero"] += count(w * (net < 0))
            sums["median"] += net[order][np.searchsorted(below, w.sum() / 2)]
            sums["borrowers"] += (aw * borrower).sum()
            owed_by = (owed * raw / (raw * aw).sum())[borrower]
            weight_ = aw[borrower]
            b = np.argsort(owed_by, kind="stable")
            line = np.cumsum(weight_[b]) - weight_[b] / 2
            sums["median debt"] += owed_by[b][np.searchsorted(line, weight_.sum() / 2)]
            sums["left over the cap"] += stuck
            sums["home loans over the cap"] += elsewhere
        sums = {k: v / DRAWS for k, v in sums.items()}
        out[name] = sums
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    homes, at, received = survey(Path(sys.argv[1]))
    value, typical, ratio, let_total, worked_out = values(homes)
    cases = run(homes, at, value, typical, ratio, let_total, received)
    w = homes.FEX_C.to_numpy(float)
    total_w = w.sum()
    owner = homes.P5095.isin([1, 2]).to_numpy()

    rows = []
    add = lambda t, group, item, measure, amount: rows.append([t, YEAR, group, item, measure, amount])
    real = lambda x: round(float(x))
    percent = lambda x: round(100 * float(x), 1)
    central = cases["central"]
    ecv = f"ECV-{YEAR}"
    add(ecv, "all", "households", "number", real(total_w))
    add(ecv, "all", "household records", "number", len(homes))
    add(ecv, "all", "adults", "number", real(w[at].sum()))
    add(ecv, "all", "households that own their home", "percent", percent(w[owner].sum() / total_w))
    add(ecv, "all", "households that rent", "percent", percent(w[homes.P5095 == 3].sum() / total_w))
    add(ecv, "all", "households paying a home loan", "percent", percent(w[homes.P5095 == 2].sum() / total_w))
    add(ecv, "all", "owners whose price is worked out from rent", "percent", percent(worked_out))
    add(ecv, "all", "median price owners would sell for", "pesos", real(median(value[owner], w[owner])))
    add(ecv, "all", "value of homes rented or lent", "pesos bn", round(let_total / 1e9, 1))
    add(ecv, "all", "households that received rent", "percent", percent(w[received > 0].sum() / total_w))
    add(ecv, "all", "rent received a year", "pesos bn", round(float((12 * received * w).sum()) / 1e9, 1))
    add(ecv, "all", "households with a car", "percent", percent(w[homes.P1077S15.to_numpy() > 0].sum() / total_w))
    add(ecv, "all", "households with a motorcycle", "percent", percent(w[homes.P1077S16.to_numpy() > 0].sum() / total_w))
    add(ecv, "all", "households with a second home", "percent", percent(w[homes.P1077S18.to_numpy()].sum() / total_w))
    add(ecv, "all", "household income, mean a month", "pesos", real((homes.I_HOGAR.fillna(0) * w).sum() / total_w))
    add(ecv, "all", "adults drawn as borrowers", "number", real(central["borrowers"]))
    add(ecv, "all", "borrowers' median debt other than home loans", "pesos", real(central["median debt"]))

    for name, c in cases.items():
        t = ecv if name == "central" else f"{ecv} {name}"
        for k in range(10):
            g, hh = f"tenth {k + 1}", c["households"][k]
            add(t, g, "households", "number", real(hh))
            add(t, g, "net worth, all households of the tenth", "pesos mn", round(float(c["net worth"][k]) / 1e6, 1))
            add(t, g, "net worth", "pesos", real(c["net worth"][k] / hh))
            if name == "central":
                add(t, g, "household records", "number", real(c["records"][k]))
                add(t, g, "households below zero", "percent", round(100 * float(c["below zero"][k] / hh), 2))
                add(t, g, "households that own their home", "percent", percent(c["owners"][k] / hh))
                add(t, g, "households in the countryside", "percent", percent(c["rural"][k] / hh))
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
        add(ecv, "all", f"{item}, total", "pesos bn", round(float(central[item].sum()) / 1e9, 1))

    for name, c in cases.items():
        means = c["net worth"] / c["households"]
        print(f"{name:30s} t1-5: " + " ".join(f"{m / 1e6:>7,.2f}" for m in means[:5]) + f" | t10 {means[9] / 1e6:,.0f}m  below zero {100 * c['below zero'].sum() / total_w:.1f}%"
              f"  t1 {100 * c['net worth'][0] / c['net worth'].sum():.2f}  top10 {100 * c['net worth'][9] / c['net worth'].sum():.1f}  top1 {100 * c['top 1%'] / c['net worth'].sum():.1f}"
              f"  capped {100 * c['capped']:.1f}%  home loans to other owners {c['home loans over the cap'] / 1e12:.1f}tn")
    OUT.parent.mkdir(exist_ok=True)
    # rows other than the model's (published figures we read elsewhere) are kept
    kept = []
    if OUT.exists():
        kept = [r for r in csv.reader(open(OUT, encoding="utf-8", newline="")) if r and r[0] != "table" and not r[0].startswith(ecv)]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "group", "item", "measure", "value"], *rows, *kept])
    print(f"wrote {len(rows)} model rows to {OUT}")


if __name__ == "__main__":
    main()
