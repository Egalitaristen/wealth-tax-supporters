"""Checks that Uruguay's files hang together, rebuilding the estimate from figures.csv. Run: python inequality/uruguay/check.py
With --write it rewrites estimate.csv from figures.csv."""
import csv
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "scripts"))
import tenth_debt_step  # noqa: E402
import tenth_step  # noqa: E402

HERE = Path(__file__).resolve().parent
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures = read("figures.csv")
index = {(r["table"], int(r["year"]), r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
report = lambda item, measure="US dollars", group="all": index["EFHU2-report", 2014, group, item, measure]
imf = lambda year, item, measure: index["IMF-2016", year, "all", item, measure]
households = index["EFHU1-weights", 2012, "all", "households", "number"]
YEARS, CASES = (2013, 2014), ("deepest", "central", "shallowest")

# lenders: consumer credit (all lenders) as a share of GDP, in the dollar GDP of the two survey years
consumer = sum(imf(y, "household consumer credit", "percent of GDP") / 100 * imf(y, "GDP", "billion US dollars") for y in YEARS) / 2 * 1e9
mortgages = sum(imf(y, "credit to the private sector", "billion pesos") * imf(y, "households' part of private credit", "percent") / 100
                * imf(y, "mortgages' part of household credit", "percent") / 100 / imf(y, "GDP", "billion pesos")
                * imf(y, "GDP", "billion US dollars") for y in YEARS) / 2 * 1e9

# the survey: debt is 5% of assets and net worth the rest
debt = report("net worth, mean") * report("debt as a share of assets", "percent") / (100 - report("debt as a share of assets", "percent")) * households
part = lambda item: report(item, "percent of debt") / 100 * debt
survey_consumer = part("consumer credit") + part("card debt") + part("vehicle loans")
survey_mortgages = part("home loan, main home") + part("home loan, other property")
gap = consumer - survey_consumer


def held(group):
    """Consumer, card and vehicle debt per household of a group: holding rate times the holders' median."""
    return sum(report(i, "percent of households", group) / 100 * report(i, "median, US dollars", group) for i in ("consumer credit", "card debt", "vehicle loans"))


share = 0.2 * held("0-20%") / held("all")  # the poorest fifth's part
missed = share * gap / (households / 5)

net = report("net worth, mean", group="0-20%")
p10, p25 = report("net worth, p10"), report("net worth, p25")
second = (p10, (p10 + p25) / 2, p25)                # the second tenth lies between the 10th and (at most) the 25th percentile
first = tuple(2 * net - s for s in reversed(second))  # and the two tenths average to the fifth
start = {"0-20%": (net, net, net), "0-10%": first, "10-20%": second}
equipment = report("household equipment", "percent of households", "0-20%") / 100 * report("household equipment", "median, US dollars", "0-20%")
goods = (-2 * report("household equipment", "median, US dollars", "0-20%"), -600.0, -equipment)  # deep and central are assumptions
steps = {"0-20%": "Published by the survey", "0-10%": "Modelled from the survey's limits", "10-20%": "Modelled from the survey's limits"}

made = []
owed = [round(v / 100) * 100 + 0.0 for v in (-missed, -missed / 2, 0.0)]
# the two tenths take the shared rule's split of the fifth's missed debt (inequality/tenth_debt.md)
split = tenth_step.by_size({tenth_step.DEBT: owed}, tenth_debt_step.share())
for group, values in start.items():
    rows = [(steps[group], values), ("Household goods and art removed", goods), ("Debt the survey misses", split.get(group, owed))]
    rounded = [(label, [round(v / 100) * 100 + 0.0 for v in vs]) for label, vs in rows]
    for label, vs in rounded:
        made.append([2014, group, label, *vs])
    made.append([2014, group, "Our estimate", *[sum(vs[i] for _, vs in rounded) for i in range(3)]])

if "--write" in sys.argv:
    with open(HERE / "estimate.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["year", "group", "step", *CASES])
        w.writerows(made)

problems = []
want = {(r[1], r[2]): r[3:] for r in made}
have = {(r["group"], r["step"]): [float(r[c]) for c in CASES] for r in read("estimate.csv")}
if set(want) != set(have):
    problems.append("estimate.csv does not hold the expected steps")
problems += [f"{g}, {s}: figures.csv gives {want[g, s]}, estimate.csv {have[g, s]}" for g, s in want if (g, s) in have and have[g, s] != want[g, s]]
for g in start:
    d, c, s = have[g, "Our estimate"]
    if not d <= c <= s:
        problems.append(f"{g}: the range is out of order")
fifths = [report("net worth, mean", group=g) for g in ("0-20%", "20-40%", "40-60%", "60-80%", "80-100%")]
if abs(sum(fifths) / 5 - report("net worth, mean")) > 100:
    problems.append("the fifths do not average to all households")
if not gap > 0:
    problems.append("there is no consumer debt gap")
if not survey_mortgages > mortgages:
    problems.append("the survey no longer reports more mortgage debt than lenders, so a mortgage gap is needed")
if not 0.1 < share < 0.45:
    problems.append(f"the poorest fifth's part of consumer debt is {share:.0%}")

sources = read("sources.csv")
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures} - {s["id"] for s in sources})]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

if "--show" in sys.argv:
    print(f"lenders: consumer {consumer / 1e9:.2f}bn, mortgages {mortgages / 1e9:.2f}bn; survey: debt {debt / 1e9:.2f}bn, consumer "
          f"{survey_consumer / 1e9:.2f}bn, mortgages {survey_mortgages / 1e9:.2f}bn; gap {gap / 1e9:.2f}bn; poorest fifth {share:.1%}; "
          f"per household {missed:,.0f}; equipment {equipment:,.0f}")
    for row in made:
        print(row)
# the average household the poorest tenth's share of all wealth is set against (inequality/europe.json)
entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == HERE.name)
if abs(entry["average"] - index["EFHU2-report", 2014, "all", "net worth, mean", "US dollars"]) > 0.001 * entry["average"]:
    problems.append("europe.json's average household is not what figures.csv gives")
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
