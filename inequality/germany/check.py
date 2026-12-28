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

for group in {r["group"] for r in estimate}:
    rows = {r["step"]: r for r in estimate if r["group"] == group}
    for case in ("deepest", "central", "shallowest"):
        total = sum(float(r[case]) for s, r in rows.items() if s != "Our estimate")
        if abs(total - float(rows["Our estimate"][case])) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: the steps add to {total:.0f}")
    if "Published by the survey" in rows and float(rows["Published by the survey"]["central"]) != round(net(group), -2):
        problems.append(f"{group}: the published figure is not the survey's")

# the two poorest tenths: the survey's limits, and the fifth's debt placed where the household panel finds it
held = {(r["group"], r["step"]): [float(r[c]) for c in ("deepest", "central", "shallowest")] for r in estimate}
p10, p20 = (f["PHF annex 1", "2023", p, "Net wealth", "euro"] for p in ("p10", "p20"))
lowest, highest = 2 * net("0-20%") - p20, min(2 * net("0-20%") - p10, p10)
middle = (lowest + highest) / 2
start = {"0-10%": (lowest, middle, highest), "10-20%": (2 * net("0-20%") - highest, 2 * net("0-20%") - middle, 2 * net("0-20%") - lowest)}
for group, values in start.items():
    if any(abs(a - b) > 60 for a, b in zip(held[group, "Modelled from the survey's limits"], values)):
        problems.append(f"{group}: the start is not what the survey's limits give")
debt = "Debt the survey misses"
fifth, poorest, second = held["0-20%", debt], held["0-10%", debt], held["10-20%", debt]
if poorest[0] != 2 * fifth[0] or poorest[2] != fifth[2] or abs(poorest[1] - (poorest[0] + poorest[2]) / 2) > 60 or second[1] != 2 * fifth[1] - poorest[1]:
    problems.append("the tenths' missed debt does not follow from the fifth's")
if abs((held["0-10%", "Our estimate"][1] + held["10-20%", "Our estimate"][1]) / 2 - held["0-20%", "Our estimate"][1]) > 150:
    problems.append("the two tenths do not average to the fifth")
if not f["DIW-2019", "2017", "tenth 1", "consumer loans per adult", "euro"] > 5 * f["DIW-2019", "2017", "tenth 2", "consumer loans per adult, at most", "euro"]:
    problems.append("the panel no longer puts the debt in the poorest tenth")

problems += arrears_step.check("germany", estimate)  # unpaid tax, by the one rule for every country
problems += sole_trader_step.check("germany", estimate)  # sole traders\' loans, shallow end only

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures})
             if not any(t == s or (t.startswith("PHF annex") and s == "PHF annex") for s in known)]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
