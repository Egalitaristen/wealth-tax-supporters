"""Checks that the Polish files hang together, rebuilding the estimate from figures.csv. Run: python inequality/poland/check.py"""
import csv
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "scripts"))
import tenth_debt_step  # noqa: E402

HERE = Path(__file__).resolve().parent
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate, shares = read("figures.csv"), read("sources.csv"), read("estimate.csv"), read("wid.csv")
problems = []
index = {(r["table"], r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
ecb = lambda item, measure, group="all": index["ECB tables", group, item, measure]
households = 1000 * index["Eurostat", "all", "households", "thousand"]

net = 1000 * ecb("net wealth, mean", "thousand euro", "0-20%")
fifths = [ecb("net wealth, mean", "thousand euro", g) for g in ("0-20%", "20-40%", "40-60%", "60-80%")]
top = [ecb("net wealth, mean", "thousand euro", g) for g in ("80-90%", "90-100%")]
if abs(0.2 * sum(fifths) + 0.1 * sum(top) - ecb("net wealth, mean", "thousand euro")) > 1.0:  # the published groups are rounded
    problems.append("the fifths do not average to all households")

survey = 1000 * ecb("total debt, mean", "thousand euro", "indebted") * ecb("households with debt", "percent") / 100 \
    * ecb("non-mortgage debt", "share of debt, percent") / 100
banks = sum(index["ECB BSI", "all", name, "million euro"] for name in ("consumer credit", "other loans")) * 1e6 / households
gap = index["ECB DWA", "B50", "consumer debt per household over the average, median of 13 countries", "ratio"] * banks - survey
if gap < 0:
    problems.append("the gap to bank lending is negative")
missed = (gap * 0.5 / 0.2, (gap + gap * 0.5 / 0.2) / 2, gap)

p10, p20 = (1000 * ecb(f"net wealth, p{p}", "thousand euro") for p in (10, 20))
lowest, highest = 2 * net - p20, min(2 * net - p10, p10)
middle = (lowest + highest) / 2
start = {"0-20%": (net, net, net), "0-10%": (lowest, middle, highest), "10-20%": (2 * net - highest, 2 * net - middle, 2 * net - lowest)}

rows = {(r["group"], r["step"]): r for r in estimate}
cases = ("deepest", "central", "shallowest")
pension_step = "Voluntary pensions, life insurance and valuables removed"
for group, values in start.items():
    mine = {s: r for (g, s), r in rows.items() if g == group}
    # the tenths take the shared rule's split of the fifth's missed debt (inequality/tenth_debt.md)
    owed = missed if group == "0-20%" else [-v for v in tenth_debt_step.wanted(estimate)[group]]
    for i, case in enumerate(cases):
        pension = -float(mine[pension_step][case])  # an assumption: nothing finer is published
        if not 0 <= pension <= 500:
            problems.append(f"{group} {case}: the pension step is {pension:.0f}")
        want = values[i] - pension - owed[i]
        if abs(float(mine["Our estimate"][case]) - want) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: figures.csv gives {want:,.0f}, estimate.csv {mine['Our estimate'][case]}")
        added = sum(float(r[case]) for s, r in mine.items() if s != "Our estimate")
        if abs(added - float(mine["Our estimate"][case])) > 1:
            problems.append(f"{group} {case}: the steps add to {added:.0f}")

# the finding about WID: its tenth, at the survey's total, owes more than all the debt the survey finds
wid_total = -index["wid-data", "p0p10", "share of net wealth", "percent"] / 100 * 1000 * ecb("net wealth, mean", "thousand euro") * households
debt_total = 1000 * ecb("total debt, mean", "thousand euro", "indebted") * ecb("households with debt", "percent") / 100 * households
if not wid_total > debt_total:
    problems.append("WID's tenth no longer owes more than the survey's whole debt")

problems += tenth_debt_step.check("poland", estimate)  # the two tenths' missed debt

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]
# the average household the poorest tenth's share of all wealth is set against (inequality/europe.json)
entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == HERE.name)
if abs(entry["average"] - 1000 * ecb("net wealth, mean", "thousand euro")) > 0.001 * entry["average"]:
    problems.append("europe.json's average household is not what figures.csv gives")
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(shares)} WID values")
raise SystemExit(1 if problems else 0)
