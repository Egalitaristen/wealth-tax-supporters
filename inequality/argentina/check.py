"""Checks that Argentina's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/argentina/check.py

figures.csv's model rows are made from INDEC's public survey records by scripts/argentina_tenths.py, which needs the user's own copy of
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
assets, debts = ("home", "other property", "vehicles", "savings", "abroad"), ("loans and cards", "home loans", "vehicle loans")
eph = lambda item, group="all": index["EPH-2026T2", group, item]
households = eph("households")

if abs(sum(eph("households", g) for g in groups) - households) > 10:
    problems.append("the tenths do not hold all households")
if abs(sum(eph("net worth, all households of the tenth", g) for g in groups) / 1000 - eph("net worth, total")) > 1:
    problems.append("the tenths do not add up to the total")
if [eph("net worth", g) for g in groups] != sorted(eph("net worth", g) for g in groups):
    problems.append("the tenths are not in order")
if any(eph("household records", g) < 500 for g in groups):
    problems.append("a tenth rests on too few households")
for g in groups:  # each tenth's parts make its net worth
    made = sum(eph(i, g) for i in assets) - sum(eph(i, g) for i in debts)
    if abs(made - eph("net worth", g)) > 10:
        problems.append(f"{g}: the parts make {made:,.0f}, the net worth is {eph('net worth', g):,.0f}")

# the totals the model was given come out of it again
bank = sum(index["BCRA-bancos", "all", f"banks' household {k}, June 2026"] for k in ("personal loans", "home loans", "vehicle loans", "credit cards", "other loans"))
lent = bank + index["BCRA-PNFC", "all", "loans by lenders other than banks, February 2026"]
if abs(lent - sum(eph(f"{d}, total") for d in debts)) > 5:
    problems.append("the debt shared out is not the central bank's total")
if abs(eph("savings, total") - index["BCRA-IIF", "all", "individuals' savings and investments, June 2026"]) > 1:
    problems.append("the savings shared out are not the central bank's total")
abroad = (index["INDEC-PII", "all", "currency and deposits of those other than banks and government, abroad or in cash, 30 September 2026"]
          + index["INDEC-PII", "all", "foreign securities of the same holders, 30 September 2026"]) * index["Rate-2026", "all", "pesos to the US dollar, wholesale, 30 June 2026"]
if abs(eph("abroad, total") - abroad) > 5:
    problems.append("the holdings abroad shared out are not the national accounts' total")
if households != index["Censo-2022", "all", "households"]:
    problems.append("the survey is not scaled to the census's households")

mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "argentina"]
key = lambda r: (str(r["year"]), str(r["tenth"]), float(r["households"]), float(r["mean"]), float(r["total_m"]))
if [key(r) for r in mine] != [key(r) for r in fetch_inequality.argentina()]:
    problems.append("tenths.csv is not what fetch_inequality.argentina() gives")

rows = {(r["item"], int(r["tenth"])): r for r in read(ROOT / "adjustments.csv") if r["country"] == "argentina"}
cases = {"Homes and vehicles valued higher or lower": ("homes and vehicles worth more", "homes and vehicles worth less"),
         "Debts shared out differently": ("borrowing answers ignored", "debt sizes more even", "debt sizes more uneven"),
         "Only banks' loans": ("banks' loans only",),
         "Savings spread more or less evenly": ("savings spread more evenly", "savings more concentrated"),
         "Holdings abroad halved or spread wider": ("half the holdings abroad", "holdings abroad spread wider")}
for t in range(1, 11):
    total = lambda table: index[table, f"tenth {t}", "net worth, all households of the tenth"] / 1000
    for label, names in cases.items():
        gaps = [total("EPH-2026T2") - total(f"EPH-2026T2 {n}") for n in names]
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
