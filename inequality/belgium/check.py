"""Checks that the Belgian files hang together. Run: python inequality/belgium/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import sole_trader_step  # noqa: E402
import tenth_debt_step  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
problems = []

# total assets less liabilities is net wealth in the accounts
a = {(r["year"], r["group"], r["item"]): float(r["value"]) for r in figures if r["table"] == "ECB DWA" and r["measure"] == "EUR"}
for year, group in {(y, g) for y, g, i in a if i == "NWA N"}:
    gap = a[(year, group, "F_NNA A")] + a[(year, group, "F_NNA L")] - a[(year, group, "NWA N")]
    if abs(gap) > 5:
        problems.append(f"{year} {group}: assets less debts is off by {gap:.1f}")

for fifth in {r["group"] for r in estimate}:
    rows = {r["step"]: r for r in estimate if r["group"] == fifth}
    for case in ("deepest", "central", "shallowest"):
        total = sum(float(r[case]) for s, r in rows.items() if s != "Our estimate")
        if abs(total - float(rows["Our estimate"][case])) > 150:  # steps are rounded to the hundred
            problems.append(f"{fifth} {case}: the steps add to {total:.0f}")

# the two poorest tenths: the survey's limits, and the fifth's figures
held = {(r["group"], r["step"]): [float(r[c]) for c in ("deepest", "central", "shallowest")] for r in estimate}
with open(HERE.parent / "tenth_limits.csv", encoding="utf-8", newline="") as f:
    limit = next(r for r in csv.DictReader(f) if r["country"] == "BE")
lowest, highest = float(limit["lowest"]), float(limit["highest"])
base = held["0-20%", "Published by the survey"][1]
start = {"0-10%": (lowest, (lowest + highest) / 2, highest), "10-20%": (2 * base - highest, 2 * base - (lowest + highest) / 2, 2 * base - lowest)}
for group, values in start.items():
    if any(abs(a - b) > 60 for a, b in zip(held[group, "Modelled from the survey's limits"], values)):
        problems.append(f"{group}: the start is not what the survey's limits give")
if not all(float(r["value"]) < 0 for r in figures if r["table"] == "CSB 2020/02" and r["item"] == "share of net wealth"):
    problems.append("the earlier surveys no longer put the poorest tenth below zero")
debt = "Debt the survey misses"
if any(abs(held["0-10%", debt][i]) < abs(held["10-20%", debt][i]) for i in range(3)):
    problems.append("the second tenth is given more missed debt than the poorest")
if abs(held["0-10%", debt][1] + held["10-20%", debt][1] - 2 * held["0-20%", debt][1]) > 60:
    problems.append("the tenths' missed debt does not average to the fifth's")
if abs((held["0-10%", "Our estimate"][1] + held["10-20%", "Our estimate"][1]) / 2 - held["0-20%", "Our estimate"][1]) > 150:
    problems.append("the two tenths do not average to the fifth")

problems += sole_trader_step.check("belgium", estimate)  # sole traders' loans, shallow end only

problems += tenth_debt_step.check("belgium", estimate)  # the two tenths' missed debt

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
