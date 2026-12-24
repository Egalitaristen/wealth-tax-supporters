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

for fifth in {r["fifth"] for r in estimate}:
    rows = {r["step"]: r for r in estimate if r["fifth"] == fifth}
    for case in ("deepest", "central", "shallowest"):
        total = sum(float(r[case]) for s, r in rows.items() if s != "Our estimate")
        if abs(total - float(rows["Our estimate"][case])) > 150:  # steps are rounded to the hundred
            problems.append(f"{fifth} {case}: the steps add to {total:.0f}")

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
