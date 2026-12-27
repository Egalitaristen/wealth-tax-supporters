"""Checks that Peru's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/peru/check.py

figures.csv's model rows are made from INEI's public survey records by scripts/peru_tenths.py, which needs the user's own copy of them."""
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
assets, debts = ("home", "property let", "vehicles", "animals", "savings"), ("other debt", "home loans")
enaho = lambda item, group="all": index["ENAHO-2025", group, item]
households = enaho("households")

if abs(sum(enaho("households", g) for g in groups) - households) > 10:
    problems.append("the tenths do not hold all households")
if abs(sum(enaho("net worth, all households of the tenth", g) for g in groups) - enaho("net worth, total")) > 1:
    problems.append("the tenths do not add up to the total")
if [enaho("net worth", g) for g in groups] != sorted(enaho("net worth", g) for g in groups):
    problems.append("the tenths are not in order")
if any(enaho("household records", g) < 1000 for g in groups):
    problems.append("a tenth rests on too few households")
for g in groups:  # each tenth's parts make its net worth
    made = sum(enaho(i, g) for i in assets) - sum(enaho(i, g) for i in debts)
    if abs(made - enaho("net worth", g)) > 5:
        problems.append(f"{g}: the parts make {made:,.0f}, the net worth is {enaho('net worth', g):,.0f}")

# the totals the model was given come out of it again
if abs(enaho("other debt, total") - index["BCRP-REF", "all", "consumer credit to households, September 2025"]) > 1:
    problems.append("the consumer debt shared out is not the central bank's total")
if abs(enaho("home loans, total") - index["BCRP-REF", "all", "home loans to households, September 2025"]) > 1:
    problems.append("the home loans shared out are not the central bank's total")
bank = lambda kind: index["SBS-deposits", "individuals at commercial banks", f"{kind} deposits, September 2025"]
saved = bank("savings") + bank("term") + bank("current") + index["FEPCMAC", "all", "deposits at municipal savings banks, September 2025"]
if abs(enaho("savings, total") - saved) > 1:
    problems.append("the savings shared out are not individuals' deposits")
if abs(enaho("property let, total") - enaho("value of homes rented or lent")) > 1:
    problems.append("the property let is not the value of the homes rented or lent")

mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "peru"]
key = lambda r: (str(r["year"]), str(r["tenth"]), float(r["households"]), float(r["mean"]), float(r["total_m"]))
if [key(r) for r in mine] != [key(r) for r in fetch_inequality.peru()]:
    problems.append("tenths.csv is not what fetch_inequality.peru() gives")

rows = {(r["item"], int(r["tenth"])): r for r in read(ROOT / "adjustments.csv") if r["country"] == "peru"}
cases = {"Homes valued higher or lower": ("homes worth more", "homes worth less"),
         "Vehicles and animals valued higher or lower": ("vehicles and animals worth more", "vehicles and animals worth less"),
         "Debts shared out differently": ("debts follow income alone", "debt sizes more even", "debt sizes more uneven", "only those who say they borrow"),
         "Savings spread more or less evenly": ("savings spread more evenly", "savings more concentrated"),
         "Commercial banks' deposits only": ("commercial banks' deposits only",),
         "Rented homes held by fewer or more": ("rented homes all with those who receive rent", "rented homes spread wider")}
for t in range(1, 11):
    total = lambda table: index[table, f"tenth {t}", "net worth, all households of the tenth"] / 1000
    for label, names in cases.items():
        gaps = [total("ENAHO-2025") - total(f"ENAHO-2025 {n}") for n in names]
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
