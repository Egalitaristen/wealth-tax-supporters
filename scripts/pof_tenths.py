"""Model Brazil's wealth tenths from IBGE's household budget survey (POF 2024-2025) and the central bank's loan tables (SCR.data).

No Brazilian survey records what households own and owe. This builds a balance sheet for each household in the budget survey from what the
survey does record, then ranks the households by it. It is a model, not a measurement, and every assumption below moves the result.

The inputs are not in this repository. Download "Dados_20261127.zip" from IBGE's POF 2024-2025 microdata folder and "scrdata_2025.zip" from
the central bank (bcb.gov.br/pda/desig/scrdata_2025.zip), unpack both, and point this at the folder of survey .txt files and at May 2025's
loan file. Only totals and averages of tenths, each resting on thousands of household records, are written to inequality/brazil/figures.csv.
Source: IBGE, POF 2024-2025; Banco Central do Brasil, SCR.data (Open Database Licence). The model built on them is ours. Needs pandas.

What each household owns:
  home      not a tenant: its own estimate of the home's rent, twelve months of it divided by a rental yield. The released records do not
            say who owns and who lives in a lent home, so a share of the non-tenants (from the national survey PNAD) is drawn as owners.
  property  rent received in the year, divided by the same yield.
  vehicles  vehicle tax (IPVA) paid, divided by a tax rate; a set sum for a household that buys fuel and pays no such tax.
  savings   the national total held by individuals, private pensions out, shared among households that paid into or drew on an investment,
            in proportion to what they moved.
  Businesses of one's own, severance fund accounts (FGTS), pensions and household goods are left out.
Every tenth and top group is tabulated twice: households, and adults of 20 and over, each with an equal share of their household's net worth.
What it owes:
  bank debt being repaid   individuals' loans at banks and other regulated lenders, by the borrower's income band and kind of loan, given to
                           the households in that band that record paying (or buying on a card) in proportion to what they paid, with a
                           year's repayments counted up to half a year's income (a loan paid off at once is not a sign of a bigger loan).
                           A home loan is at most HOME_LOAN_MOST of the home's value and a vehicle loan at most the vehicle's; what does
                           not fit is moved to others who pay and have room, and what fits nowhere stays with those who pay. Farm,
                           export and working-capital loans are left out, as the farms and firms are.
  overdue debt             everything on the credit bureau Serasa's records, its average for each person in default, drawn among adults.

Run: python scripts/pof_tenths.py <folder of POF .txt files> <scrdata_202505.csv>
"""
import csv
import site
import sys
from collections import defaultdict
from pathlib import Path

sys.path.append(site.getusersitepackages())
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))  # with -I the script's own folder is not on the path
import per_adult  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "brazil" / "figures.csv"
YEAR, DRAWS, SEED = 2025, 40, 20261227
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (500_000, 1_000_000, 2_000_000, 5_000_000, 10_000_000, 50_000_000, 100_000_000, 500_000_000, 1_000_000_000)
# the Forbes Brasil list of August 2025, as the press gave it: 300 people and families above BRL 1bn, men BRL 1.68tn and women BRL 343.7bn
FORBES_ENTRIES, FORBES_WEALTH = 300, 2023.7

MINIMUM_WAGE = 1518  # reais a month, 2025
OWNERS_AMONG_NON_TENANTS = (60.2 + 6.8) / (60.2 + 6.8 + 8.9 + 0.3)  # PNAD Continua 2025: paid off + paying, over those + lent + other
SAVINGS_TOTAL = (7.9 - 1.45) * 1e12  # ANBIMA, individuals' investments in June 2025, less private pensions
IN_DEFAULT, OVERDUE_TOTAL = 77e6, 465e9  # Serasa, May 2025: people in default and what is on record against them
HOME_LOAN_MOST, PAID_MOST = 0.8, 0.5  # a home loan over the home's value; a year's repayments over a year's income

# the yield is FipeZAP's gross yield on letting a home, about 5.9% through 2025
CENTRAL = dict(rent_yield=0.0593, vehicle_tax=0.03, old_vehicle=10_000, sharing="payers", overdue="all records", odds=1)
# each case changes one thing from the central one; the ends of the range add up what each does to a tenth
CASES = {
    "central": CENTRAL,
    "homes and vehicles worth more": dict(CENTRAL, rent_yield=0.05, vehicle_tax=0.025, old_vehicle=20_000),
    "homes and vehicles worth less": dict(CENTRAL, rent_yield=0.08, vehicle_tax=0.04, old_vehicle=5_000),
    "bank debt shared by income": dict(CENTRAL, sharing="income"),
    "only overdue debts banks report": dict(CENTRAL, overdue="banks only"),
    "tenants twice as often in default": dict(CENTRAL, odds=2),
}
ASSETS = ("home", "other property", "vehicles", "savings")
DEBTS = ("bank debt", "overdue debt")
BANDS = ("Sem rendimento", "Até 1 salário mínimo", "Mais de 1 a 2 salários mínimos", "Mais de 2 a 3 salários mínimos",
         "Mais de 3 a 5 salários mínimos", "Mais de 5 a 10 salários mínimos", "Mais de 10 a 20 salários mínimos", "Acima de 20 salários mínimos")
PRODUCTS = ("housing", "payroll loans", "personal loans", "card purchases", "card debt carrying interest", "vehicle loans")

WIDTHS = dict(
    MORADOR="UF:2,ESTRATO_POF:4,TIPO_SITUACAO_REG:1,COD_UPA:9,NUM_DOM:2,NUM_UC:1,COD_INFORMANTE:2,V010106:2,V010301:1,V010303:3,V010304:1,PESO:14,PESO_FINAL:14,RENDA_TOTAL:10",
    ALUGUEL_ESTIMADO="UF:2,ESTRATO_POF:4,TIPO_SITUACAO_REG:1,COD_UPA:9,NUM_DOM:2,NUM_UC:1,QUADRO:2,V9001:8,V9002:2,V8000:10,V9010:2,V9011:2,DEFLATOR:12,V8000_DEFLA:10,COD_IMPUT_VALOR:1,FATOR_ANUALIZACAO:2,PESO:14,PESO_FINAL:14,RENDA_TOTAL:10",
    DESPESA_COLETIVA="UF:2,ESTRATO_POF:4,TIPO_SITUACAO_REG:1,COD_UPA:9,NUM_DOM:2,NUM_UC:1,QUADRO:2,SEQ:2,V9001:8,V9002:2,V8000:10,V9010:2,V9011:2,V020904:10,DEFLATOR:12,V8000_DEFLA:10,V020904_DEFLA:10,COD_IMPUT_VALOR:1,FATOR_ANUALIZACAO:2,PESO:14,PESO_FINAL:14,RENDA_TOTAL:10,V9012:1",
    CADERNETA_COLETIVA="UF:2,ESTRATO_POF:4,TIPO_SITUACAO_REG:1,COD_UPA:9,NUM_DOM:2,NUM_UC:1,QUADRO:2,SEQ:3,SEQ_PAI:2,V9001:8,V9002:2,V8000:10,DEFLATOR:12,V8000_DEFLA:10,COD_IMPUT_VALOR:1,FATOR_ANUALIZACAO:2,PESO:14,PESO_FINAL:14,RENDA_TOTAL:10",
    DESPESA_INDIVIDUAL="UF:2,ESTRATO_POF:4,TIPO_SITUACAO_REG:1,COD_UPA:9,NUM_DOM:2,NUM_UC:1,COD_INFORMANTE:2,QUADRO:2,SEQ:2,V9001:8,V9002:2,V8000:10,V9010:2,V9011:2,DEFLATOR:12,V8000_DEFLA:10,COD_IMPUT_VALOR:1,FATOR_ANUALIZACAO:2,PESO:14,PESO_FINAL:14,RENDA_TOTAL:10,V9012:1",
    RENDIMENTO_TRABALHO="UF:2,ESTRATO_POF:4,TIPO_SITUACAO_REG:1,COD_UPA:9,NUM_DOM:2,NUM_UC:1,COD_INFORMANTE:2,QUADRO:2,SUB_QUADRO:1,SEQ:2,V9001:8,V050203:1,V0502031:1,V8500:10,V05021212:10,V05021222:10,V05021232:10,V9010:2,V9011:2,DEFLATOR:12,V8500_DEFLA:10,V05021212_DEFLA:10,V05021222_DEFLA:10,V05021232_DEFLA:10,COD_IMPUT_VALOR:1,FATOR_ANUALIZACAO:2,PESO:14,PESO_FINAL:14,RENDA_TOTAL:10",
    OUTROS_RENDIMENTOS="UF:2,ESTRATO_POF:4,TIPO_SITUACAO_REG:1,COD_UPA:9,NUM_DOM:2,NUM_UC:1,COD_INFORMANTE:2,QUADRO:2,SEQ:2,V9001:8,V8500:10,V8501:10,V9010:2,V9011:2,DEFLATOR:12,V8500_DEFLA:10,V8501_DEFLA:10,COD_IMPUT_VALOR:1,FATOR_ANUALIZACAO:2,PESO:14,PESO_FINAL:14,RENDA_TOTAL:10",
)


def load(folder, name, columns):
    """Read some columns of one fixed-width file, with a number for the household (`uc`) and, where there is one, for the person (`pid`)."""
    spec, pos = {}, 0
    for item in WIDTHS[name].split(","):
        column, width = item.split(":")
        spec[column] = (pos, pos + int(width))
        pos += int(width)
    lines = (folder / f"{name}.txt").read_bytes().splitlines()
    if len(lines[0]) != pos:
        sys.exit(f"{name}: rows are {len(lines[0])} wide, the layout says {pos}")
    cut = lambda c: pd.to_numeric(pd.Series([l[slice(*spec[c])] for l in lines]).str.decode("ascii").str.strip(), errors="coerce")
    d = pd.DataFrame({c: cut(c) for c in columns})
    d["uc"] = cut("COD_UPA") * 1000 + cut("NUM_DOM") * 10 + cut("NUM_UC")
    if "COD_INFORMANTE" in spec:
        d["pid"] = d.uc * 100 + cut("COD_INFORMANTE")
    return d


def survey(folder):
    """One table of households, one of persons, and who records paying what. Yearly sums are built as IBGE's own programs build them."""
    people = load(folder, "MORADOR", ["V010303", "PESO_FINAL"])
    homes = people.drop_duplicates("uc")[["uc", "PESO_FINAL"]].rename(columns={"PESO_FINAL": "w"}).set_index("uc").sort_index()

    rent = load(folder, "ALUGUEL_ESTIMADO", ["V8000_DEFLA"])
    homes["rent"] = rent.groupby("uc").V8000_DEFLA.sum().reindex(homes.index).fillna(0)  # a month; tenants have none

    def yearly(d, value, months_in):
        months = np.where(d.QUADRO.isin(months_in), d.V9011.fillna(1), 1)
        return d[value] * d.FATOR_ANUALIZACAO.fillna(1) * months

    cols = ["QUADRO", "V9001", "V9002", "V8000_DEFLA", "V9011", "FATOR_ANUALIZACAO"]
    own = load(folder, "DESPESA_INDIVIDUAL", cols)
    own["sum"] = yearly(own, "V8000_DEFLA", (23, 25, 28, 29, 30, 31, 33))
    joint = load(folder, "DESPESA_COLETIVA", cols)
    joint["sum"] = yearly(joint, "V8000_DEFLA", (7, 9))
    diary = load(folder, "CADERNETA_COLETIVA", ["V9001", "V9002", "V8000_DEFLA", "FATOR_ANUALIZACAO"])
    diary["sum"] = diary.V8000_DEFLA * diary.FATOR_ANUALIZACAO.fillna(1)
    for d in (own, joint, diary):
        d["code"] = d.V9001 // 100  # the last two digits only tell names for the same thing apart

    flows = load(folder, "OUTROS_RENDIMENTOS", ["QUADRO", "V9001", "V8500_DEFLA", "V9011", "FATOR_ANUALIZACAO"])
    flows["sum"] = yearly(flows, "V8500_DEFLA", (3, 5, 6, 7))
    flows["code"] = flows.V9001 // 100
    work = load(folder, "RENDIMENTO_TRABALHO", ["V8500_DEFLA", "V9011", "FATOR_ANUALIZACAO"])
    work["sum"] = work.V8500_DEFLA * work.V9011.fillna(1) * work.FATOR_ANUALIZACAO.fillna(1)

    total = lambda d: d.groupby("uc")["sum"].sum().reindex(homes.index).fillna(0)
    homes["rent received"] = total(flows[flows.code == 507004])
    homes["saving"] = total(flows[flows.code.between(510001, 510008) | flows.code.between(511001, 511008)])
    homes["vehicle tax"] = total(own[own.code.isin([431001, 431018])])
    homes["fuel"] = pd.concat([d[d.code.isin([401017, 401018, 401019, 401020, 401021, 401022, 401026, 421018])][["uc", "sum"]]
                               for d in (own, joint, diary)]).groupby("uc")["sum"].sum().reindex(homes.index).fillna(0)
    bought = own[own.code.between(432001, 432006) & own.V9002.isin([1, 2, 3, 4])]
    homes["vehicle bought"] = total(bought)

    # a month's income of each person, from work and from pensions, benefits and rents; asset sales, loans and withdrawals are not income
    income = pd.concat([work[["pid", "sum"]], flows[flows.QUADRO.between(3, 8)][["pid", "sum"]]]).groupby("pid")["sum"].sum() / 12
    persons = people[["pid", "uc", "V010303"]].rename(columns={"V010303": "age"}).set_index("pid")
    persons["income"] = income.reindex(persons.index).fillna(0)
    persons["band"] = band(persons.income.to_numpy())
    homes["band"] = band(persons.groupby("uc").income.max().reindex(homes.index).to_numpy())

    holders = {}
    by_person = lambda d: d.groupby("pid")["sum"].sum()
    paid = {"payroll loans": own[own.code == 433001], "personal loans": own[own.code.isin([433002, 405001])],
            "card debt carrying interest": own[own.code == 405002],
            "vehicle loans": own[(own.code.between(432001, 432006) & own.V9002.isin([3, 4])) | own.code.isin([432013, 432014])]}
    for product, d in paid.items():
        a = by_person(d)
        a = a[a > 0]
        a = np.minimum(a, PAID_MOST * 12 * np.maximum(persons.income.reindex(a.index), MINIMUM_WAGE))
        holders[product] = pd.DataFrame(dict(uc=persons.uc.reindex(a.index), band=persons.band.reindex(a.index), a=a))
    for product, d in (("housing", joint[joint.code == 207001]),
                       ("card purchases", pd.concat([x[x.V9002.isin([5, 6])][["uc", "sum"]] for x in (own, joint, diary)]))):
        a = d.groupby("uc")["sum"].sum()
        a = a[a > 0]
        a = np.minimum(a, PAID_MOST * 12 * np.maximum(persons.groupby("uc").income.sum().reindex(a.index), MINIMUM_WAGE))
        holders[product] = pd.DataFrame(dict(uc=a.index, band=homes.band.reindex(a.index), a=a.to_numpy()))
    return homes, persons, holders


def band(monthly):
    wages = np.nan_to_num(monthly) / MINIMUM_WAGE
    return np.where(wages <= 0, 0, np.searchsorted([1, 2, 3, 5, 10, 20], wages, side="left") + 1)


def product_of(kind, sub):
    """Which of our kinds of household debt a line of SCR.data is, or None for business borrowing."""
    if kind.startswith("Financiamentos imobiliários"):
        return None if "empreend" in sub else "housing"
    if "Home Equity" in sub:
        return "housing"
    if "com consignação" in sub:
        return "payroll loans"
    if "compra à vista e parcelado lojista" in sub:
        return "card purchases"
    if "Cartão de crédito" in sub or "cartão de crédito" in sub:
        return "card debt carrying interest"
    if "veículos automotores" in sub and "rurais" not in kind:
        return "vehicle loans"
    if kind.startswith(("Financiamentos rurais", "Financiamentos à exportação", "Outros créditos", "Direitos creditórios")):
        return None
    if "Capital de giro" in sub or "Conta Garantida" in sub or "projeto" in sub or "agroindustria" in sub or "Vendor" in sub:
        return None
    return "personal loans"


def loans(path):
    """Individuals' loans by income band and kind: what is being repaid, what banks class as in default, and what we leave out."""
    number = lambda s: float(s.replace(".", "").replace(",", ".") or 0)
    repaid, default, left_out = defaultdict(float), 0.0, 0.0
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r["cliente"] != "PF":
                continue
            product = product_of(r["modalidade"].strip(), r["submodalidade"])
            active, bad = number(r["carteira_ativa"]), number(r["carteira_inadimplencia"])
            if product is None:
                left_out += active
                continue
            repaid[r["porte"].strip(), product] += active - bad
            default += bad
    # borrowers whose income the lender did not report are spread over the bands, kind by kind
    table = np.zeros((len(BANDS), len(PRODUCTS)))
    for k, product in enumerate(PRODUCTS):
        known = np.array([repaid.get((b, product), 0.0) for b in BANDS])
        unknown = sum(v for (b, p), v in repaid.items() if p == product and b not in BANDS)
        table[:, k] = known + unknown * known / known.sum()
    return table, default, left_out


def fit(amount, base, w, limit):
    """Cut what is over each limit and move it to those with room, in proportion to what they pay. Returns the amounts and what found no room."""
    total = (w * amount).sum()
    for _ in range(100):
        amount = np.minimum(amount, limit)
        over = total - (w * amount).sum()
        room = amount < limit
        if over < 1e6 or not (w * base)[room].sum():
            break
        amount = amount + np.where(room, over * base / (w * base)[room].sum(), 0)
    return amount, max(total - (w * amount).sum(), 0)


def share_bank_debt(homes, persons, holders, table, sharing, limits):
    """Bank debt being repaid, household by household. `limits` gives, for each secured kind, the most a household can owe on it."""
    debt = pd.Series(0.0, index=homes.index)
    if sharing == "income":  # the whole of a band's debt over everyone in the band, in proportion to income
        weight = homes.w.reindex(persons.uc).to_numpy()
        for b in range(len(BANDS)):
            here = (persons.band == b).to_numpy() & (persons.age >= 18).to_numpy()
            base = np.where(here, persons.income if b else 1.0, 0.0)
            each = table[b].sum() * base / (base * weight).sum()
            debt = debt.add(pd.Series(each, index=persons.uc.to_numpy()).groupby(level=0).sum(), fill_value=0)
        return debt
    for k, product in enumerate(PRODUCTS):
        h = holders[product]
        if product in limits:  # one line a household, so that its limit applies once
            a = h.a.groupby(h.uc.to_numpy()).sum()
            h = pd.DataFrame(dict(uc=a.index, band=homes.band.reindex(a.index), a=a.to_numpy()))
        w = homes.w.reindex(h.uc).to_numpy()
        spare, amount = 0.0, np.zeros(len(h))
        for b in range(len(BANDS)):
            here = (h.band == b).to_numpy()
            base = (w * h.a.to_numpy())[here].sum()
            if base > 0:
                amount[here] = table[b, k] * h.a.to_numpy()[here] / base
            else:
                spare += table[b, k]
        amount += spare * h.a.to_numpy() / (w * h.a.to_numpy()).sum()  # a band with no one paying: over all who pay
        if product in limits:
            limit = limits[product]
            amount, unplaced = fit(amount, h.a.to_numpy(), w, limit.reindex(h.uc).to_numpy())
            # where homes or vehicles are worth too little to hold it all, the rest stays with those who pay
            amount = amount + unplaced * h.a.to_numpy() / (w * h.a.to_numpy()).sum()
            debt = debt.add(pd.Series(amount, index=h.uc.to_numpy()), fill_value=0)
            continue
        debt = debt.add(pd.Series(amount, index=h.uc.to_numpy()).groupby(level=0).sum(), fill_value=0)
    return debt


def run(homes, persons, holders, table, default):
    """Every case, over the same draws of who owns and who is in default."""
    w = homes.w.to_numpy()
    n, total_w = len(homes), w.sum()
    grown = np.bincount(homes.index.get_indexer(persons.uc[persons.age >= 20]), minlength=n)
    sizes = {"households": np.ones(n), "adults": np.maximum(grown, 1)}  # a household of the under-twenties counts as one
    adults = persons[persons.age >= 18]
    home_of = homes.index.get_indexer(adults.uc)
    tenant = (homes.rent == 0).to_numpy()
    p = IN_DEFAULT / w[home_of].sum()
    savings = homes.saving.to_numpy() * SAVINGS_TOTAL / (homes.saving * homes.w).sum()
    # someone repaying a home loan and not renting owns the home; the owners among the other non-tenants are drawn to keep the share
    mortgaged = ~tenant & homes.index.isin(holders["housing"].uc)
    others = OWNERS_AMONG_NON_TENANTS * w[~tenant].sum() - w[mortgaged].sum()
    owner_share = others / w[~tenant & ~mortgaged].sum()

    rng = np.random.default_rng(SEED)
    draws = [(rng.random(n), rng.random(len(adults))) for _ in range(DRAWS)]
    out = {}
    for name, c in CASES.items():
        each = OVERDUE_TOTAL / IN_DEFAULT if c["overdue"] == "all records" else default / IN_DEFAULT
        worth_home = pd.Series(np.where(tenant, 0.0, homes.rent.to_numpy() * 12 / c["rent_yield"]), index=homes.index)
        tax = homes["vehicle tax"].to_numpy()
        untaxed = np.maximum(np.where(homes.fuel > 0, c["old_vehicle"], 0.0), homes["vehicle bought"].to_numpy())
        worth_vehicle = pd.Series(np.where(tax > 0, tax / c["vehicle_tax"], untaxed), index=homes.index)
        limits = {"housing": HOME_LOAN_MOST * worth_home, "vehicle loans": worth_vehicle}
        by_kind = {}  # one kind of loan at a time, so the tenths can be shown by kind
        for k, product in enumerate(PRODUCTS if c["sharing"] == "payers" else ()):
            only = np.zeros_like(table)
            only[:, k] = table[:, k]
            by_kind[product] = share_bank_debt(homes, persons, holders, only, "payers", limits).reindex(homes.index).fillna(0).to_numpy()
        bank = (sum(by_kind.values()) if by_kind else
                share_bank_debt(homes, persons, holders, table, c["sharing"], limits).reindex(homes.index).fillna(0).to_numpy())
        income = persons.groupby("uc").income.sum().reindex(homes.index).to_numpy() * 12
        sums = {unit: defaultdict(float) for unit in sizes}
        for u_own, u_default in draws:
            owner = mortgaged | (~tenant & (u_own < owner_share))
            part = dict()
            part["home"] = np.where(owner, worth_home.to_numpy(), 0.0)
            part["other property"] = homes["rent received"].to_numpy() / c["rent_yield"]
            part["vehicles"] = worth_vehicle.to_numpy()
            part["savings"] = savings
            part["bank debt"] = bank
            # tenants and those in lent homes are `odds` times as likely to be in default as owners; the number in default is the same
            among_owners = (w[home_of] * owner[home_of]).sum() / w[home_of].sum()
            chance = p / (among_owners + c["odds"] * (1 - among_owners))
            in_default = u_default < np.where(owner[home_of], chance, chance * c["odds"])
            part["overdue debt"] = np.bincount(home_of, weights=in_default * each, minlength=n)
            net = sum(part[a] for a in ASSETS) - sum(part[d] for d in DEBTS)
            for unit, size in sizes.items():
                tally(sums[unit], net / size, w * size, w, net, owner, {**part, **by_kind, "yearly income": income})
            sums["households"]["in default"] += (w[home_of] * in_default).sum()
        out[name] = {unit: {k: v / DRAWS for k, v in s.items()} for unit, s in sums.items()}
    return out, total_w


def tally(sums, value, weight, w, net, owner, parts):
    """Add one draw to the sums of one unit: `value` is each unit's net worth and `weight` the units standing at each household record."""
    order = np.argsort(value, kind="stable")
    below = np.cumsum(weight[order]) - weight[order] / 2
    total = weight.sum()
    tenth = np.empty(len(value), dtype=int)
    tenth[order] = np.minimum((10 * below / total).astype(int), 9)
    count = lambda x: np.bincount(tenth, weights=x, minlength=10)
    for key, held in parts.items():
        sums[key] += count(w * held)
    sums["owners"] += count(weight * owner)
    sums["net worth"] += count(w * net)
    sums["units"] += count(weight)
    sums["records"] += count(np.ones(len(value)))
    sums["below zero"] += count(weight * (net < 0))
    sums["median"] += value[order][np.searchsorted(below, total / 2)]
    ranked, standing = value[order], weight[order]
    for name, part in TOPS.items():
        held, lowest = per_adult.between(ranked, standing, [1 - part, 1.0])
        sums[f"held {name}"] += held[0]
        sums[f"begins {name}"] += lowest[0]
        sums[f"records {name}"] += (value >= lowest[0]).sum()
    for line in LINES:
        over = value > line
        sums[f"above {line}"] += weight[over].sum()
        sums[f"excess {line}"] += ((value - line) * weight)[over].sum()
        sums[f"records {line}"] += over.sum()


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    homes, persons, holders = survey(Path(sys.argv[1]))
    table, default, left_out = loans(sys.argv[2])
    cases, total_w = run(homes, persons, holders, table, default)

    rows = []
    add = lambda t, breakdown, group, item, measure, value: rows.append([t, YEAR, breakdown, group, item, measure, value])
    real = lambda x: round(float(x))
    mn = lambda x: round(float(x) / 1e6, 1)
    bn = lambda x: round(float(x) / 1e9, 1)
    central = cases["central"]["households"]
    pof = f"POF-{YEAR}"
    add(pof, "", "all", "households", "number", real(total_w))
    add(pof, "", "all", "household records", "number", len(homes))
    add(pof, "", "all", "adults", "number", real(homes.w.reindex(persons[persons.age >= 18].uc).sum()))
    add(pof, "", "all", "households that are not tenants", "percent", round(100 * float(homes.w[homes.rent > 0].sum() / total_w), 1))
    for product in PRODUCTS:
        who = holders[product].uc.unique()
        add(pof, "", "all", f"households recording {product}", "percent", round(100 * float(homes.w.reindex(who).sum() / total_w), 1))
    add(pof, "", "all", "households that paid into or drew on an investment", "percent", round(100 * float(homes.w[homes.saving > 0].sum() / total_w), 1))
    add(pof, "", "all", "households that paid vehicle tax", "percent", round(100 * float(homes.w[homes["vehicle tax"] > 0].sum() / total_w), 1))
    add(pof, "", "all", "adults drawn as in default", "number", real(central["in default"]))
    for k, product in enumerate(PRODUCTS):
        add("SCR-2025-05", "", "all", product, "real bn", bn(table[:, k].sum()))
    for b, name in enumerate(BANDS):
        add("SCR-2025-05", "", name, "repaid, household kinds", "real bn", bn(table[b].sum()))
    add("SCR-2025-05", "", "all", "in default, household kinds", "real bn", bn(default))
    add("SCR-2025-05", "", "all", "left out as business borrowing", "real bn", bn(left_out))
    add("Forbes-Brasil-2025", "", "all", "entries", "number", FORBES_ENTRIES)
    add("Forbes-Brasil-2025", "", "all", "net worth", "real bn", FORBES_WEALTH)

    for name, c in cases.items():
        for unit, s in c.items():
            breakdown = unit if name == "central" else f"{unit}, {name}"
            units = s["units"]
            for k in range(10):
                g = f"tenth {k + 1}"
                add(pof, breakdown, g, unit, "number", real(units[k]))
                add(pof, breakdown, g, "net worth, all of the tenth", "real mn", mn(s["net worth"][k]))
                add(pof, breakdown, g, "net worth", "real", real(s["net worth"][k] / units[k]))
                if name == "central":
                    add(pof, breakdown, g, "household records", "number", real(s["records"][k]))
                    add(pof, breakdown, g, f"{unit} below zero", "percent", round(100 * float(s["below zero"][k] / units[k]), 2))
                    add(pof, breakdown, g, "share owning their home", "percent", round(100 * float(s["owners"][k] / units[k]), 1))
                    for item in ASSETS + DEBTS + PRODUCTS + ("yearly income",):
                        add(pof, breakdown, g, item, "real", real(s[item][k] / units[k]))
            add(pof, breakdown, "all", unit, "number", real(units.sum()))
            add(pof, breakdown, "all", "net worth, total", "real mn", mn(s["net worth"].sum()))
            add(pof, breakdown, "all", f"{unit} below zero", "percent", round(100 * float(s["below zero"].sum() / units.sum()), 2))
            add(pof, breakdown, "all", "net worth, mean", "real", real(s["net worth"].sum() / units.sum()))
            add(pof, breakdown, "all", "net worth, median", "real", real(s["median"]))
            if name != "central":
                continue
            for item in ASSETS + DEBTS:
                add(pof, breakdown, "all", f"{item}, total", "real bn", bn(s[item].sum()))
            for top in TOPS:
                add(pof, breakdown, top, "net worth held", "real mn", mn(s[f"held {top}"]))
                add(pof, breakdown, top, "begins at", "real", real(s[f"begins {top}"]))
                add(pof, breakdown, top, "household records", "number", real(s[f"records {top}"]))
            for line in LINES:
                add(pof, breakdown, f"above {line}", unit, "number", real(s[f"above {line}"]))
                add(pof, breakdown, f"above {line}", "excess", "real mn", mn(s[f"excess {line}"]))
                add(pof, breakdown, f"above {line}", "household records", "number", real(s[f"records {line}"]))

    OUT.parent.mkdir(exist_ok=True)
    # rows other than the model's (published figures we read elsewhere) are kept
    kept = []
    if OUT.exists():
        for r in list(csv.reader(open(OUT, encoding="utf-8", newline="")))[1:]:
            if r and not r[0].startswith(("POF", "SCR", "Forbes")):
                kept.append(r if len(r) == 7 else [r[0], r[1], "", *r[2:]])
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "breakdown", "group", "item", "measure", "value"], *rows, *kept])
    print(f"wrote {len(rows)} model rows to {OUT}")
    for name, c in cases.items():
        for unit, s in c.items():
            means = s["net worth"] / s["units"]
            print(f"{name[:18]:18s} {unit:10s} tenths 1-5: " + " ".join(f"{m:>10,.0f}" for m in means[:5]) + f"  below zero {100 * s['below zero'].sum() / s['units'].sum():.1f}%")


if __name__ == "__main__":
    main()
