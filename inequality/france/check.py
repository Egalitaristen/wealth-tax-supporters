"""Checks that the French files hang together. Run: python inequality/france/check.py"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
problems = []


def value(table, group, word):
    return next(float(r["value"]) for r in figures if r["table"] == table and r["group"] == group and word in r["item"])


# gross wealth less debt is INSEE's published mean net wealth, overall
net = value("hvp_mtpatbrut_composante_det", "all", "Montant moyen") - value("hvp_mtendett_composante_det", "all", "Montant moyen")
if abs(net / 325000 - 1) > 0.01:  # INSEE's mean net wealth, hvp_mtmoymed_patbrut_patnet, sheet AGE
    problems.append(f"gross less debt is {net:.0f}, not 325000")

for fifth in {r["group"] for r in estimate}:
    rows = {r["step"]: r for r in estimate if r["group"] == fifth}
    for case in ("deepest", "central", "shallowest"):
        total = sum(float(r[case]) for s, r in rows.items() if s != "Our estimate")
        if abs(total - float(rows["Our estimate"][case])) > 150:  # steps are rounded to the hundred
            problems.append(f"{fifth} {case}: the steps add to {total:.0f}")

# the two poorest tenths: the survey's limits, and the debt split as INSEE's net tenths of 2015 have it
held = {(r["group"], r["step"]): [float(r[c]) for c in ("deepest", "central", "shallowest")] for r in estimate}
with open(HERE.parent / "tenth_limits.csv", encoding="utf-8", newline="") as f:
    limit = next(r for r in csv.DictReader(f) if r["country"] == "FR")
lowest, highest = float(limit["lowest"]), float(limit["highest"])
base = held["0-20%", "Published by the survey"][1]
start = {"0-10%": (lowest, (lowest + highest) / 2, highest), "10-20%": (2 * base - highest, 2 * base - (lowest + highest) / 2, 2 * base - lowest)}
for group, values in start.items():
    if any(abs(a - b) > 60 for a, b in zip(held[group, "Modelled from the survey's limits"], values)):
        problems.append(f"{group}: the start is not what the survey's limits give")
if not lowest <= value("RPM2018 overview", "net tenth 1", "Net wealth") <= highest:
    problems.append("INSEE's 2015 poorest tenth is no longer inside the limits")
for group in ("net tenth 1", "net tenth 2"):
    parts = sum(float(r["value"]) for r in figures if r["table"] == "RPM2018 overview" and r["group"] == group and r["item"].startswith("Debt: "))
    if abs(parts - 100) > 0.5:
        problems.append(f"{group}: the debt purposes add to {parts:.1f}%")
    net, gross, debt_ = (value("RPM2018 overview", group, w) for w in ("Net wealth", "Gross wealth", "Debt"))
    if net != gross - debt_:
        problems.append(f"{group}: gross less debt is not net")
debt = "Debt the survey misses"
fifth, poorest, second = held["0-20%", debt], held["0-10%", debt], held["10-20%", debt]
if not abs(poorest[1]) > abs(second[1]) or abs(poorest[1] + second[1] - 2 * fifth[1]) > 60:
    problems.append("the tenths' missed debt does not follow from the fifth's")
if abs((held["0-10%", "Our estimate"][1] + held["10-20%", "Our estimate"][1]) / 2 - held["0-20%", "Our estimate"][1]) > 150:
    problems.append("the two tenths do not average to the fifth")

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
