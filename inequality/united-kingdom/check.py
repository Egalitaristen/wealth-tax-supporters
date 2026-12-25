"""Checks that the UK files hang together. Run: python inequality/united-kingdom/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402
import standard_basis  # noqa: E402

read = lambda path: list(csv.DictReader(open(path, encoding="utf-8", newline="")))
figures, sources = read(HERE / "figures.csv"), read(HERE / "sources.csv")
problems = []
value = {(r["table"], r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures if r["table"] != "BoE database"}
tenth = lambda t, item, measure="million pounds": value[("ONS total wealth 2.2", str(t), item, measure)]
households = lambda t: tenth(t, "households", "households")

# each tenth's four components add up to its total
for t in range(1, 11):
    parts = sum(tenth(t, i) for i in ("property wealth, net", "financial wealth, net", "physical wealth", "private pension wealth"))
    if abs(parts - tenth(t, "total wealth")) > 3:
        problems.append(f"tenth {t}: the components add to {parts:.0f}")
physical = {r["item"]: float(r["value"]) for r in figures if r["table"] == "ONS physical wealth 4.9"}
if abs(sum(v for k, v in physical.items() if not k.startswith("Total")) - physical["Total household gross physical wealth"]) > 2:
    problems.append("the parts of physical wealth do not add up")

# the published rows and what is taken out of them
mine = [r for r in read(HERE.parent / "tenths.csv") if r["country"] == "united-kingdom"]
if [(int(r["tenth"]), float(r["total_m"]), int(r["households"])) for r in mine] != [(t, tenth(t, "total wealth"), households(t)) for t in range(1, 11)]:
    problems.append("tenths.csv does not carry table 2.2")
removed = [(r["tenth"], int(r["removed_per_household"])) for r in read(HERE.parent / "standard_basis.csv") if r["country"] == "united-kingdom"]
if removed != [(t, round(v)) for _, _, t, v, _ in standard_basis.united_kingdom()]:
    problems.append("standard_basis.csv is not what standard_basis.py gives")

# the missed debts
lenders = lambda item: sum(float(r["value"]) for r in figures if r["table"] == "BoE database" and r["item"].startswith(item)) / 24 / 1000
total = sum(households(t) for t in range(1, 11)) / 1e6
gb = total / value[("ONS households 2021", "UK", "households", "million")]
students = value[("ONS household debt 7.2", "all", "Student loans from Student Loan Company", "billion pounds")]
consumer = value[("ONS financial wealth 5.12", "all", "financial liabilities", "billion pounds")] - students
gaps = {"Consumer debt the survey misses": lenders("consumer credit excluding") * gb - consumer,
        "Student loans the survey misses": (lenders("consumer credit including") - lenders("consumer credit excluding")) * gb - students}
debts = [value[("ONS household debt 7.3", str(t), "financial debt", "billion pounds")] for t in range(1, 11)]
rows = {(r["item"], r["tenth"]): r for r in read(HERE.parent / "adjustments.csv") if r["country"] == "united-kingdom"}
for t in ("1", "2"):
    for item, gap in gaps.items():
        r = rows[(item, t)]
        if abs(float(r["total_high_bn"]) - gap) > 0.02 or abs(float(r["total_central_bn"]) - gap / 2) > 0.02:
            problems.append(f"tenth {t}, {item}: the gap is {gap:.2f}bn")
        if abs(float(r["share_central"]) - debts[int(t) - 1] / sum(debts)) > 0.001:
            problems.append(f"tenth {t}, {item}: the tenth's share of debt is wrong")

# unpaid tax and council tax, by the one rule
owed = 57.5 * 0.38 + 4.4 + 0.157
if arrears_step.per_household("united-kingdom")[0] != round(1000 * owed / total, -2):
    problems.append("arrears.csv does not give the figures here")
for t in ("1", "2"):
    if abs(float(rows[("Unpaid tax and council tax", t)]["total_high_bn"]) - owed) > 0.02:
        problems.append(f"tenth {t}: the unpaid tax total is wrong")

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read(HERE / 'wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
