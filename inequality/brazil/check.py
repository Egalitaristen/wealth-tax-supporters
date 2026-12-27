"""Checks that Brazil's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/brazil/check.py

figures.csv's model rows are made from IBGE's public records and the central bank's loan file by scripts/pof_tenths.py, which needs each user's
own copy of them."""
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
assets, debts = ("home", "other property", "vehicles", "savings"), ("bank debt", "overdue debt")
kinds = ("housing", "payroll loans", "personal loans", "card purchases", "card debt carrying interest", "vehicle loans")
pof = lambda item, group="all": index["POF-2025", group, item]
households = pof("households")

if abs(sum(pof("households", g) for g in groups) - households) > 10:
    problems.append("the tenths do not hold all households")
if abs(sum(pof("net worth, all households of the tenth", g) for g in groups) / 1000 - pof("net worth, total")) > 0.5:
    problems.append("the tenths do not add up to the total")
if [pof("net worth", g) for g in groups] != sorted(pof("net worth", g) for g in groups):
    problems.append("the tenths are not in order")
if any(pof("household records", g) < 3000 for g in groups):
    problems.append("a tenth rests on too few households")
for g in groups:  # each tenth's parts make its net worth, and the kinds of loan its bank debt
    made = sum(pof(i, g) for i in assets) - sum(pof(i, g) for i in debts)
    if abs(made - pof("net worth", g)) > 5:
        problems.append(f"{g}: the parts make {made:,.0f}, the net worth is {pof('net worth', g):,.0f}")
    if abs(sum(pof(k, g) for k in kinds) - pof("bank debt", g)) > 5:
        problems.append(f"{g}: the kinds of loan do not make the bank debt")

# the totals the model was given come out of it again
scr = sum(index["SCR-2025-05", "all", k] for k in kinds)
if abs(scr - pof("bank debt, total")) > 0.5:
    problems.append("the bank debt shared out is not the central bank's total")
if abs(pof("overdue debt, total") - index["Serasa", "all", "debts on record, May 2025"]) > 0.5:
    problems.append("the overdue debt is not Serasa's total")
if abs(pof("savings, total") - index["ANBIMA", "all", "individuals' investments, June 2025"] + index["ANBIMA", "all", "private pensions among them"]) > 0.5:
    problems.append("the savings shared out are not ANBIMA's total less pensions")
if abs(pof("adults drawn as in default") / 1e6 - index["Serasa", "all", "people in default, May 2025"]) > 0.5:
    problems.append("the number drawn in default is not Serasa's")

mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "brazil"]
key = lambda r: (str(r["year"]), str(r["tenth"]), float(r["households"]), float(r["mean"]), float(r["total_m"]))
if [key(r) for r in mine] != [key(r) for r in fetch_inequality.brazil()]:
    problems.append("tenths.csv is not what fetch_inequality.brazil() gives")

rows = {(r["item"], int(r["tenth"])): r for r in read(ROOT / "adjustments.csv") if r["country"] == "brazil"}
cases = {"Homes and vehicles valued higher or lower": ("homes and vehicles worth more", "homes and vehicles worth less"),
         "Bank debt shared out by income instead": ("bank debt shared by income",),
         "Only the overdue debts banks report": ("only overdue debts banks report",),
         "Tenants twice as often in default": ("tenants twice as often in default",)}
for t in range(1, 11):
    total = lambda table: index[table, f"tenth {t}", "net worth, all households of the tenth"] / 1000
    for label, names in cases.items():
        gaps = [total("POF-2025") - total(f"POF-2025 {n}") for n in names]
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
