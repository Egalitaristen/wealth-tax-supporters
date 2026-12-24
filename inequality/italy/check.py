"""Checks that the Italian files hang together. Run: python inequality/italy/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
f = {(r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures if r["table"] == "SHIW 2022"}
problems = []
tenths = [f"tenth {i}" for i in range(1, 11)]

for base in ("survey", "standard", "no_cars"):
    means = [f[(g, f"net wealth ({base})", "euro, mean")] for g in tenths]
    if abs(sum(means) / 10 - f[("all", f"net wealth ({base})", "euro, mean")]) > 1:
        problems.append(f"{base}: the tenths do not average to the whole")
    if means != sorted(means):
        problems.append(f"{base}: the tenths are not in order")

# the parts of the standard add up to it, and the shares to 100
for g in tenths:
    part = lambda item: f[(g, item, "euro, mean")]
    total = part("dwellings and property") + part("business") + part("vehicles") + part("financial assets") - part("debts")
    if abs(total - part("net wealth (standard)")) > 2:
        problems.append(f"{g}: the parts give {total:.0f}")
if abs(sum(f[(g, "net wealth (standard)", "percent of all wealth")] for g in tenths) - 100) > 0.1:
    problems.append("the shares do not add to 100")

for tenth in {r["tenth"] for r in estimate}:
    rows = {r["step"]: r for r in estimate if r["tenth"] == tenth}
    for case in ("deepest", "central", "shallowest"):
        total = sum(float(r[case]) for s, r in rows.items() if s != "Our estimate")
        if abs(total - float(rows["Our estimate"][case])) > 150:  # steps are rounded to the hundred
            problems.append(f"tenth {tenth} {case}: the steps add to {total:.0f}")

problems += arrears_step.check("italy", estimate)  # unpaid tax, by the one rule for every country

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
