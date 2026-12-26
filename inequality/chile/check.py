"""Checks that Chile's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/chile/check.py

figures.csv itself is made from the household records by scripts/efh_tenths.py, which needs each user's own copy of them."""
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
problems = []
index = {(r["table"], r["group"], r["item"]): float(r["value"]) for r in figures}
efh = lambda item, group="all": index["EFH-2024", group, item]
households = efh("households")
groups = [f"tenth {t}" for t in range(1, 11)]

if abs(sum(efh("households", g) for g in groups) - households) > 10:
    problems.append("the tenths do not hold all households")
if abs(sum(efh("net worth, all households of the tenth", g) for g in groups) - efh("net worth")) > 5:
    problems.append("the tenths do not add up to the total")
if [efh("net worth", g) for g in groups] != sorted(efh("net worth", g) for g in groups):
    problems.append("the tenths are not in order")
if any(efh("household records", g) < 300 for g in groups):
    problems.append("a tenth rests on too few records")

# our tabulation against the bank's own table
for item, allowed in (("net worth, mean", 10), ("net worth, p50", 10), ("net worth, p75", 10)):
    if abs(efh(item) - index["EFH-report", "all", item]) > allowed:
        problems.append(f"{item}: ours {efh(item):,.0f}, the bank {index['EFH-report', 'all', item]:,.0f}")

# each tenth's parts make its net worth
assets = ("main home", "other property", "vehicles", "other real assets", "shares and funds", "fixed-income savings", "money in current accounts")
for g in groups:
    made = sum(efh(i, g) for i in assets) - efh("home loans", g) - efh("other debts", g)
    if abs(made - efh("net worth", g)) > 100:
        problems.append(f"{g}: the parts make {made:,.0f}, the net worth is {efh('net worth', g):,.0f}")

mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "chile"]
made = list(fetch_inequality.chile())
key = lambda r: (str(r["tenth"]), float(r["households"]), float(r["mean"]), float(r["total_m"]))
if [key(r) for r in mine] != [key(r) for r in made]:
    problems.append("tenths.csv is not what fetch_inequality.chile() gives")

rows = {(r["item"], r["tenth"]): r for r in read(ROOT / "adjustments.csv") if r["country"] == "chile"}
bank_home = index["BCCh-loans", "all", "bank home loans, September"]
gaps = {"Home loans the survey misses": ("home loans", (bank_home - efh("home loans")) / 1000),
        "Other debt the survey misses": ("other debts", (index["BIS-TC", "all", "credit to households and NPISHs, 30 September"] - bank_home - efh("other debts")) / 1000)}
for item, (kind, gap) in gaps.items():
    for t in ("1", "2"):
        share = efh(f"share of all {kind}", f"tenth {t}") / 100
        r = rows.get((item, t))
        if r is None:
            if share >= 0.0005:
                problems.append(f"{item}, tenth {t}: missing from adjustments.csv")
            continue
        if abs(float(r["total_high_bn"]) - gap) > 0.1 or abs(float(r["total_central_bn"]) - gap / 2) > 0.1 or abs(float(r["share_central"]) - share) > 0.0001:
            problems.append(f"{item}, tenth {t}: adjustments.csv does not follow from figures.csv")
for t in ("1", "2"):
    savings = efh("fixed-income savings", f"tenth {t}") * efh("households", f"tenth {t}") / 1e9
    r = rows.get(("Voluntary pension savings and savings insurance", t))
    if not r or abs(float(r["total_high_bn"]) - savings) > 0.1 or abs(float(r["total_central_bn"]) - savings / 2) > 0.1:
        problems.append(f"tenth {t}: the pension savings step does not follow from figures.csv")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read(HERE / 'wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
