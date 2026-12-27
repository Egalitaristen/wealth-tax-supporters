"""Checks that Colombia's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/colombia/check.py

figures.csv's model rows are made from DANE's public survey records by scripts/colombia_tenths.py, which needs the user's own copy of
them."""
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
index = {(r["table"], r["group"], r["item"]): float(r["value"]) for r in figures}
problems = []
groups = [f"tenth {t}" for t in range(1, 11)]
assets, debts = ("home", "second home", "property let", "vehicles", "savings"), ("other debt", "home loans")
ecv = lambda item, group="all": index["ECV-2025", group, item]
households = ecv("households")

if abs(sum(ecv("households", g) for g in groups) - households) > 10:
    problems.append("the tenths do not hold all households")
if abs(sum(ecv("net worth, all households of the tenth", g) for g in groups) / 1000 - ecv("net worth, total")) > 1:
    problems.append("the tenths do not add up to the total")
if [ecv("net worth", g) for g in groups] != sorted(ecv("net worth", g) for g in groups):
    problems.append("the tenths are not in order")
if any(ecv("household records", g) < 3000 for g in groups):
    problems.append("a tenth rests on too few households")
for g in groups:  # each tenth's parts make its net worth
    made = sum(ecv(i, g) for i in assets) - sum(ecv(i, g) for i in debts)
    if abs(made - ecv("net worth", g)) > 10:
        problems.append(f"{g}: the parts make {made:,.0f}, the net worth is {ecv('net worth', g):,.0f}")

# the totals the model was given come out of it again
credit = index["BIS-TC", "all", "household credit, 30 September 2025"]
if abs(ecv("other debt, total") + ecv("home loans, total") - credit) > 5:
    problems.append("the debt shared out is not household credit")
if abs(ecv("home loans, total") - index["DANE-CHV", "all", "housing loans outstanding, third quarter 2025"]) > 5:
    problems.append("the home loans shared out are not DANE's total")
saved = sum(index["Deposits-2025", "all", k] for k in ("individuals' savings accounts, September 2025", "individuals' term deposits, September 2025"))
if abs(ecv("savings, total") - saved) > 1:
    problems.append("the savings shared out are not individuals' deposits")
if abs(ecv("property let, total") - ecv("value of homes rented or lent")) > 5:
    problems.append("the property let is not the value of the homes rented or lent")

mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "colombia"]
key = lambda r: (str(r["year"]), str(r["tenth"]), float(r["households"]), float(r["mean"]), float(r["total_m"]))
if [key(r) for r in mine] != [key(r) for r in fetch_inequality.colombia()]:
    problems.append("tenths.csv is not what fetch_inequality.colombia() gives")

rows = {(r["item"], int(r["tenth"])): r for r in read(ROOT / "adjustments.csv") if r["country"] == "colombia"}
cases = {"Homes valued higher or lower": ("homes worth more", "homes worth less"),
         "Cars and motorcycles valued higher or lower": ("vehicles worth more", "vehicles worth less"),
         "Debts shared out differently": ("debts follow income alone", "credit reaches all alike", "debt sizes more even", "debt sizes more uneven"),
         "Only lenders under supervision": ("supervised lenders only",),
         "Savings spread more or less evenly": ("savings spread more evenly", "savings more concentrated"),
         "Rented homes held by fewer or more": ("rented homes all with those who report rent", "rented homes spread wider")}
for t in range(1, 11):
    total = lambda table: index[table, f"tenth {t}", "net worth, all households of the tenth"] / 1000
    for label, names in cases.items():
        gaps = [total("ECV-2025") - total(f"ECV-2025 {n}") for n in names]
        r = rows.get((label, t))
        if not r or abs(float(r["total_low_bn"]) - min(0, *gaps)) > 0.01 or abs(float(r["total_high_bn"]) - max(0, *gaps)) > 0.01 \
                or float(r["total_central_bn"]):
            problems.append(f"tenth {t}: '{label}' does not follow from figures.csv")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"].split(" ")[0] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read(HERE / 'wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
