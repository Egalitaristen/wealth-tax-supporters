"""Checks that Mexico's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/mexico/check.py

figures.csv itself is made from INEGI's public records by scripts/enfih_tenths.py, which needs each user's own copy of them."""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT.parent / "scripts"))
import fetch_inequality  # noqa: E402

read = lambda path: list(csv.DictReader(open(path, encoding="utf-8", newline="")))
figures, sources = read(HERE / "figures.csv"), read(HERE / "sources.csv")
index = {(r["table"], int(r["year"]), r["group"], r["item"]): float(r["value"]) for r in figures}
problems = []
groups = [f"tenth {t}" for t in range(1, 11)]
assets = ("main home", "other property", "businesses", "work equipment and animals", "vehicles", "savings")
debts = ("main home loans", "other property loans", "card debt", "payroll and personal loans", "vehicle loans", "other debts")
left_out = ("retirement accounts", "savings life insurance", "household goods")

for year in (2019, 2023):
    enfih = lambda item, group="all": index[f"ENFIH-{year}", year, group, item]
    households = enfih("households")
    if abs(sum(enfih("households", g) for g in groups) - households) > 10:
        problems.append(f"{year}: the tenths do not hold all households")
    if abs(sum(enfih("net worth, all households of the tenth", g) for g in groups) - enfih("net worth")) > 5:
        problems.append(f"{year}: the tenths do not add up to the total")
    if [enfih("net worth", g) for g in groups] != sorted(enfih("net worth", g) for g in groups):
        problems.append(f"{year}: the tenths are not in order")
    if any(enfih("household records", g) < 300 for g in groups):
        problems.append(f"{year}: a tenth rests on too few households")
    for g in groups:  # each tenth's parts make its net worth
        made = sum(enfih(i, g) for i in assets) - sum(enfih(i, g) for i in debts)
        if abs(made - enfih("net worth", g)) > 10:
            problems.append(f"{year}, {g}: the parts make {made:,.0f}, the net worth is {enfih('net worth', g):,.0f}")
    owed = sum(enfih(i) for i in debts)
    if abs(owed - enfih("debts")) > 5 or abs(owed - enfih("debt to people and suppliers") - enfih("debts to lenders")) > 5:
        problems.append(f"{year}: the debts do not add up")
    # INEGI's net worth is ours, plus what we leave out, less the balances we set aside
    theirs = enfih("net worth") - enfih("balances set aside") + sum(enfih(i) for i in left_out) - enfih("internet accounts")
    if abs(theirs - enfih("net worth as INEGI counts it")) > 5:
        problems.append(f"{year}: we do not get from our net worth to INEGI's")

# our reading of the records against what INEGI published
for published, ours in (("households with debt", "households with any debt, as INEGI counts it"),
                        ("households with at least one asset", "households with any asset, as INEGI counts it")):
    if abs(index["INEGI-release", 2023, "all", published] - index["ENFIH-2023", 2023, "all", ours]) > 0.1:
        problems.append(f"{published}: we do not match INEGI")

mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "mexico"]
key = lambda r: (str(r["year"]), str(r["tenth"]), float(r["households"]), float(r["mean"]), float(r["total_m"]))
if [key(r) for r in mine] != [key(r) for r in fetch_inequality.mexico()]:
    problems.append("tenths.csv is not what fetch_inequality.mexico() gives")

rows = {(int(r["year"]), r["item"], int(r["tenth"])): r for r in read(ROOT / "adjustments.csv") if r["country"] == "mexico"}
quarter = {2019: "30 September", 2023: "31 March"}
for year in (2019, 2023):
    enfih = lambda item, group="all": index[f"ENFIH-{year}", year, group, item]
    gap = (index["BIS-TC", year, "all", f"credit to households and NPISHs, {quarter[year]}"] - enfih("debts to lenders")) / 1000
    for t in (1, 2):
        g = f"tenth {t}"
        r = rows.get((year, "Debt the survey misses", t))
        if not r or abs(float(r["total_high_bn"]) - gap) > 0.1 or abs(float(r["total_central_bn"]) - gap / 2) > 0.1 \
                or abs(float(r["share_central"]) - enfih("share of all debts to lenders", g) / 100) > 0.0001:
            problems.append(f"{year}, {g}: the missed debt does not follow from figures.csv")
        slips = (enfih("net worth, all households of the tenth", g) - enfih("net worth, all households of the tenth", g + ", loans as reported")) / 1000
        r = rows.get((year, "Loan balances far above the amount lent", t))
        if slips >= 0.1 and (not r or abs(float(r["total_high_bn"]) - slips) > 0.1):
            problems.append(f"{year}, {g}: the balances set aside do not follow from figures.csv")
part = index["SAT-debtors", 2023, "all", "of which owed by individuals, end 2023"] / index["SAT-debtors", 2023, "all", "unpaid tax on record, end 2023"]
tax = index["SAT-portfolio", 2023, "all", "unpaid tax classed collectible, March 2023"] * part / 1000
for t in (1, 2):
    r = rows.get((2023, "Unpaid tax", t))
    if not r or abs(float(r["total_high_bn"]) - tax) > 0.1 or abs(float(r["total_central_bn"]) - tax / 2) > 0.1:
        problems.append(f"tenth {t}: the unpaid tax does not follow from figures.csv")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read(HERE / 'wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
