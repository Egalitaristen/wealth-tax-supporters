"""Checks that Pakistan's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/pakistan/check.py

figures.csv itself is made from the household records by scripts/pakistan_tenths.py, which needs a downloaded copy of them."""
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
assets = ("homes", "commercial buildings", "non-farm land", "farmland", "animals", "business", "vehicles", "savings", "securities")

for table in ("HIES-2025", "HIES-2019"):
    at = lambda item, group="all": index[table, group, item]
    groups = [f"tenth {t}" for t in range(1, 11)]
    if abs(sum(at("households", g) for g in groups) - at("households")) > 10:
        problems.append(f"{table}: the tenths do not hold all households")
    if abs(sum(at("net worth, all households of the group", g) for g in groups) - at("net worth")) > 5:
        problems.append(f"{table}: the tenths do not add up to the total")
    if [at("net worth", g) for g in groups] != sorted(at("net worth", g) for g in groups):
        problems.append(f"{table}: the tenths are not in order")
    if any(at("household records", g) < 300 for g in groups):
        problems.append(f"{table}: a tenth rests on too few records")
    for g in groups:
        made = sum(at(i, g) for i in assets) - at("loans", g)
        if abs(made - at("net worth", g)) > 10:
            problems.append(f"{table} {g}: the parts make {made:,.0f}, the net worth is {at('net worth', g):,.0f}")

mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "pakistan"]
made = list(fetch_inequality.pakistan())
key = lambda r: (str(r["year"]), str(r["tenth"]), float(r["households"]), float(r["mean"]), float(r["total_m"]))
if [key(r) for r in mine] != [key(r) for r in made]:
    problems.append("tenths.csv is not what fetch_inequality.pakistan() gives")

rows = {(r["item"], r["tenth"]): r for r in read(ROOT / "adjustments.csv") if r["country"] == "pakistan"}
for t in ("1", "2"):
    at = lambda item, group=f"tenth {t}": index["HIES-2025", group, item]
    home = (at("net worth") - at("net worth", f"homes as answered, tenth {t}")) * at("households") / 1e9
    r = rows.get(("Owners’ unrecorded homes left out", t))
    if not r or abs(float(r["total_high_bn"]) - home) > 0.1 or float(r["total_central_bn"]):
        problems.append(f"tenth {t}: the step for homes does not follow from figures.csv")
    lenders = index["NEWS-consumer", "all", "consumer loans, June"] + index["NEWS-farm", "all", "farm loans, February"]
    r = rows.get(("Lenders’ loans added on top", t))
    if not r or abs(float(r["total_high_bn"]) - lenders) > 0.1 or abs(float(r["share_high"]) - at("share of all loans") / 100) > 0.0001:
        problems.append(f"tenth {t}: the step for missed loans does not follow from figures.csv")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read(HERE / 'wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
