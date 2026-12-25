"""Checks that the German files hang together. Run: python inequality/germany/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402
import sole_trader_step  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
f = {(r["table"], r["year"], r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
problems = []

# the fifths weighted by their size give the average of all households
sizes = {"0-20%": .2, "20-40%": .2, "40-60%": .2, "60-80%": .2, "80-90%": .1, "90-100%": .1}
net = lambda g: f[("PHF annex 2", "2023", g, "Net wealth", "euro, mean")]
summed = sum(net(g) * s for g, s in sizes.items())
if abs(summed / net("all") - 1) > 0.01:
    problems.append(f"the fifths average {summed:.0f}, not {net('all'):.0f}")

for fifth in {r["fifth"] for r in estimate}:
    rows = {r["step"]: r for r in estimate if r["fifth"] == fifth}
    for case in ("deepest", "central", "shallowest"):
        total = sum(float(r[case]) for s, r in rows.items() if s != "Our estimate")
        if abs(total - float(rows["Our estimate"][case])) > 150:  # steps are rounded to the hundred
            problems.append(f"{fifth} {case}: the steps add to {total:.0f}")
    if float(rows["Published by the survey"]["central"]) != round(net(fifth), -2):
        problems.append(f"{fifth}: the published figure is not the survey's")

problems += arrears_step.check("germany", estimate)  # unpaid tax, by the one rule for every country
problems += sole_trader_step.check("germany", estimate)  # sole traders\' loans, shallow end only

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures})
             if not any(t == s or (t.startswith("PHF annex") and s == "PHF annex") for s in known)]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
