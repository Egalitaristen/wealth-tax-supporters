"""Checks that India's files hang together, rebuilding the estimate from figures.csv. Run: python inequality/india/check.py"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import model  # noqa: E402

load = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate, shares = load("figures.csv"), load("sources.csv"), load("estimate.csv"), load("wid.csv")
f = model.read()
problems = []

# the tables as read: eight kinds of asset make the total, debt shares add to all of the debt, and the groups hold the report's households
for sector, letter in (("rural", "R"), ("urban", "U")):
    for i in range(1, 11):
        g = f"{sector} {i}"
        kinds = ("land", "building", "livestock", "farm equipment", "non-farm equipment", "transport",
                 "deposits, savings, provident fund and insurance", "shares")
        if abs(sum(f["A11" + letter, g, k] for k in kinds) - f["A11" + letter, g, "total assets"]) > 2:
            problems.append(f"{g}: the kinds of asset do not make the total")
        if abs(sum(f["A39" + letter, g, f"loan size class {k}"] for k in range(1, 11)) - 1000) > 4:
            problems.append(f"{g}: the debt shares do not add to 1,000")
groups = model.tenths_by_assets(f)
for sector, part, debt in (("rural", groups[:10], 59748), ("urban", groups[10:], 120336)):
    mean = sum(t["households"] * t["debt"] for t in part) / sum(t["households"] for t in part)
    if abs(mean - debt) > 500:  # the report's average debt per household
        problems.append(f"{sector}: average debt {mean:,.0f}, the report gives {debt:,}")

# the rebuild against the percentiles from the household records
points = model.households(f, model.CENTRAL)
for p, allowed in ((1, 3000), (50, 2000), (25, 20000)):
    got, known = model.quantile(points, p / 100), f["Dvara-T1", "all", f"net worth, p{p}"]
    if abs(got - known) > allowed:
        problems.append(f"p{p}: rebuilt {got:,.0f}, records {known:,.0f}")

# the ceiling the report gives directly: the bottom asset tenth, rural and urban together
low = [groups[0], groups[10]]
ceiling = sum(t["households"] * (t["assets"] - t["debt"]) for t in low) / sum(t["households"] for t in low)
if not 13600 < ceiling < 13700 + 50:
    problems.append(f"the bottom asset tenth nets {ceiling:,.0f}, method.md says 13,700")

# estimate.csv is what the model gives
made = model.estimate(f)
held = {(r["group"], r["step"]): [float(r[k]) for k in ("deepest", "central", "shallowest")] for r in estimate}
if set(made) != set(held):
    problems.append("estimate.csv does not hold the model's steps")
problems += [f"{g}, {s}: model {made[g, s]}, estimate.csv {held[g, s]}" for g, s in made if (g, s) in held and made[g, s] != held[g, s]]
for g in ("0-10%", "10-20%"):
    d, c, s = held[g, "Our estimate"]
    if not d <= c <= s:
        problems.append(f"{g}: the range is out of order")
if not held["0-10%", "Our estimate"][2] < ceiling:
    problems.append("the shallow case is above the ceiling")

# WID's tenth lies where the survey's own figures put it
all_ = model.totals(f)
net = all_["assets"] - all_["debt"]
wid = next(float(r["share_pct"]) for r in shares if (r["group"], r["year"]) == ("p0p10", "2018"))
ours = [10 * model.group(model.households(f, how), 0, 0.1)["net"] / (net / all_["households"]) for how in (model.DEEP, model.SHALLOW)]
if not ours[0] <= wid <= ours[1]:
    problems.append(f"WID's {wid}% is outside the survey-based {ours[0]:.2f}% to {ours[1]:.2f}%")

known = {s["id"] for s in sources}
tables = {"NSS-588" if r["table"][:3] in ("A11", "A38", "A39") else r["table"] for r in figures}
problems += [f"table {t} has figures but no source row" for t in sorted(tables - known)]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]
# the average household the poorest tenth's share of all wealth is set against (inequality/europe.json)
entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == HERE.name)
if abs(entry["average"] - (lambda a: (a["assets"] - a["debt"]) / a["households"])(model.totals(model.read()))) > 0.001 * entry["average"]:
    problems.append("europe.json's average household is not what figures.csv gives")
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(shares)} WID values")
raise SystemExit(1 if problems else 0)
