"""Checks that the Spanish files hang together. Run: python inequality/spain/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
f = {(r["year"], r["group"], r["item"], r["measure"].split(" (")[0]): float(r["value"]) for r in figures if r["table"] == "EFF"}
problems = []

# the net wealth groups weighted by their size give the average of all households
sizes = {"Menor de 25": .25, "Entre 25 y 50": .25, "Entre 50 y 75": .25, "Entre 75 y 90": .15, "Entre 90 y 100": .1}
whole = f[("2024", "TODOS LOS HOGARES", "RIQUEZA NETA", "MEDIA")]
summed = sum(f[("2024", g, "RIQUEZA NETA", "MEDIA")] * s for g, s in sizes.items())
if abs(summed / whole - 1) > 0.01:
    problems.append(f"the groups average {summed:.1f}, not {whole:.1f}")
# assets less debts is net wealth
for g in sizes:
    gap = f[("2024", g, "RIQUEZA BRUTA", "MEDIA")] - f[("2024", g, "DEUDA TOTAL", "MEDIA")] - f[("2024", g, "RIQUEZA NETA", "MEDIA")]
    if abs(gap) > 0.3:
        problems.append(f"{g}: assets less debts is off by {gap:.1f}")

for group in {r["group"] for r in estimate}:
    rows = {r["step"]: r for r in estimate if r["group"] == group}
    for case in ("deepest", "central", "shallowest"):
        total = sum(float(r[case]) for s, r in rows.items() if s != "Our estimate")
        if abs(total - float(rows["Our estimate"][case])) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: the steps add to {total:.0f}")

problems += arrears_step.check("spain", estimate)  # unpaid tax, by the one rule for every country

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
