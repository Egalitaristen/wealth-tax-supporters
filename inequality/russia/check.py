"""Checks that Russia's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/russia/check.py

figures.csv itself is made from the survey's published answers by scripts/rosfin_tenths.py, which needs each user's own copy of them."""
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
assets = ("home", "other flats", "other houses", "land", "garages", "vehicles", "savings", "securities", "business", "money lent")
debts = ("home loans", "other property loans", "consumer loans", "car loans", "card debt", "small lender debt", "education loans",
         "private debts")

for year in (2022, 2024):
    cbr = lambda item, group="all": index[f"CBR-{year}", year, group, item]
    households = cbr("households")
    if abs(sum(cbr("households", g) for g in groups) - households) > 10:
        problems.append(f"{year}: the tenths do not hold all households")
    if abs(sum(cbr("net worth, all households of the tenth", g) for g in groups) - cbr("net worth")) > 5:
        problems.append(f"{year}: the tenths do not add up to the total")
    if [cbr("net worth", g) for g in groups] != sorted(cbr("net worth", g) for g in groups):
        problems.append(f"{year}: the tenths are not in order")
    if any(cbr("household records", g) < 300 for g in groups):
        problems.append(f"{year}: a tenth rests on too few households")
    for g in groups:  # each tenth's parts make its net worth
        made = sum(cbr(i, g) for i in assets) - sum(cbr(i, g) for i in debts)
        if abs(made - cbr("net worth", g)) > 20:
            problems.append(f"{year}, {g}: the parts make {made:,.0f}, the net worth is {cbr('net worth', g):,.0f}")
    owed = sum(cbr(i) for i in debts if i != "private debts")
    if abs(owed - cbr("debts to lenders")) > 5:
        problems.append(f"{year}: the debts to lenders do not add up")

mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "russia"]
key = lambda r: (str(r["year"]), str(r["tenth"]), float(r["households"]), float(r["mean"]), float(r["total_m"]))
if [key(r) for r in mine] != [key(r) for r in fetch_inequality.russia()]:
    problems.append("tenths.csv is not what fetch_inequality.russia() gives")

rows = {(int(r["year"]), r["item"], int(r["tenth"])): r for r in read(ROOT / "adjustments.csv") if r["country"] == "russia"}
for year in (2022, 2024):
    cbr = lambda item, group="all": index[f"CBR-{year}", year, group, item]
    gap = (index["BIS-TC", year, "all", "credit to households and NPISHs, 30 June"] - cbr("debts to lenders")) / 1000
    for t in (1, 2):
        g = f"tenth {t}"
        r = rows.get((year, "Debt the survey misses", t))
        if not r or abs(float(r["total_high_bn"]) - gap) > 0.1 or abs(float(r["total_central_bn"]) - gap / 2) > 0.1 \
                or abs(float(r["share_central"]) - cbr("share of all debts to lenders", g) / 100) > 0.0001:
            problems.append(f"{year}, {g}: the missed debt does not follow from figures.csv")
        r = rows.get((year, "Future interest inside reported loans", t))
        if not r or abs(float(r["total_high_bn"]) - cbr("future interest", g) * cbr("households", g) / 1e9) > 0.1:
            problems.append(f"{year}, {g}: the future interest does not follow from figures.csv")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read(HERE / 'wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
