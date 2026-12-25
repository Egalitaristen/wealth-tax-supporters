"""Checks that the Belgian files hang together. Run: python inequality/belgium/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import sole_trader_step  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
problems = []

# total assets less liabilities is net wealth in the accounts
a = {(r["year"], r["group"], r["item"]): float(r["value"]) for r in figures if r["table"] == "ECB DWA" and r["measure"] == "EUR"}
for year, group in {(y, g) for y, g, i in a if i == "NWA N"}:
    gap = a[(year, group, "F_NNA A")] + a[(year, group, "F_NNA L")] - a[(year, group, "NWA N")]
    if abs(gap) > 5:
        problems.append(f"{year} {group}: assets less debts is off by {gap:.1f}")

for fifth in {r["fifth"] for r in estimate}:
    rows = {r["step"]: r for r in estimate if r["fifth"] == fifth}
    for case in ("deepest", "central", "shallowest"):
        total = sum(float(r[case]) for s, r in rows.items() if s != "Our estimate")
        if abs(total - float(rows["Our estimate"][case])) > 150:  # steps are rounded to the hundred
            problems.append(f"{fifth} {case}: the steps add to {total:.0f}")

problems += sole_trader_step.check("belgium", estimate)  # sole traders' loans, shallow end only

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
