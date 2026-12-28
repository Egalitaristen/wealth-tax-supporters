"""Checks that Taiwan's files hang together, rebuilding the estimate from figures.csv. Run: python inequality/taiwan/check.py
With --write it rewrites estimate.csv from figures.csv."""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures = read("figures.csv")
index = {(r["table"], int(r["year"]), r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
office = lambda item, group="all", year=2021, measure="TWD": index["DGBAS-release", year, group, item, measure]
person = lambda item: office(item + ", per person")
split = lambda item: index["DGBAS-budget", 2022, "all", item, "TWD"]
GROUPS = ("0-20%", "20-40%", "40-60%", "60-80%", "80-100%")
CASES = ("deepest", "central", "shallowest")

# the office gives life insurance and pension reserves only inside "other financial assets"; the household sector shows the line's two parts
insured = person("life insurance and pension reserves") / (person("life insurance and pension reserves") + person("other domestic financial assets"))
# cars and motorcycles are inside "household equipment" with the other goods; the household sector shows the two
goods_share = split("household durables without cars and motorcycles") / (split("household durables without cars and motorcycles")
                                                                         + split("household cars and motorcycles"))
other = office("other financial assets", "0-20%")
everyone_elsewise = sum(office("other financial assets", g) for g in GROUPS) / 5 * (1 - insured)  # an average household's part that is not insurance
equipment = office("household equipment", "0-20%")

net = office("net worth, mean", "0-20%")
p10, p25 = office("net worth, p10"), office("net worth, p25")
p20 = p10 + (p25 - p10) * 10 / 15                              # not published; read off the straight line from the 10th to the 25th
second = (p25, (p10 + p20) / 2, p10)                           # the second tenth: at least p10, at most p25
first = tuple(2 * net - s for s in second)                     # and the two tenths average to the fifth

insurance = (-other, -other * insured, -(other - everyone_elsewise))
goods = (-equipment, -equipment * goods_share, 0.0)
made = []
for group, label, start, taken in (
        ("0-20%", "Published by the statistics office", (net, net, net), insurance),
        ("0-10%", "Modelled from the office's limits", first, (insurance[0], insurance[1] / 2, 0.0))):
    rows = [(label, start), ("Life insurance and pensions removed", taken), ("Household goods removed", goods)]
    rounded = [(step, [round(v / 1000) * 1000 + 0.0 for v in values]) for step, values in rows]
    for step, values in rounded:
        made.append([2021, group, step, *values])
    made.append([2021, group, "Our estimate", *[sum(v[i] for _, v in rounded) for i in range(3)]])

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
for g in ("0-20%", "0-10%"):
    d, c, s = have[g, "Our estimate"]
    if not d <= c <= s:
        problems.append(f"{g}: the range is out of order")
mean = office("net worth, mean")
if abs(sum(office("net worth, mean", g) for g in GROUPS) / 5 - mean) > 10_000:
    problems.append("the fifths do not average to all households")
for g in GROUPS:  # the table is printed rounded to 10,000
    built = office("real estate", g) + office("household equipment", g) + office("cash, deposits, shares and funds", g) \
        + office("other financial assets", g) - office("financial liabilities", g)
    if abs(built - office("net worth, mean", g)) > 25_000:
        problems.append(f"{g}: the assets less the debts give {built:,.0f}, not the published net worth")
households = office("households", measure="number")
total = office("household net worth, foreign assets excluded")
if abs(households * mean / total - 1) > 0.005:
    problems.append("households times the mean is not the household sector's net worth")
# the fifths' lines, averaged, are the household sector's lines times the same number of persons per household
line = lambda item: sum(office(item, g) for g in GROUPS) / 5
persons = [line("real estate") / person("real estate"), line("household equipment") / person("household equipment"),
           line("financial liabilities") / person("domestic financial liabilities"),
           line("other financial assets") / (person("life insurance and pension reserves") + person("other domestic financial assets")),
           line("cash, deposits, shares and funds") / (person("cash and demand deposits") + person("time and foreign currency deposits") + person("securities"))]
if max(persons) / min(persons) > 1.03:
    problems.append(f"the lines do not match the household sector: persons per household {[round(p, 2) for p in persons]}")
both = split("household durables without cars and motorcycles") + split("household cars and motorcycles")
if abs(both / office("household equipment, household sector", year=2022) - 1) > 0.005:
    problems.append("goods and cars do not add to the release's household equipment")

sources = read("sources.csv")
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures} - {s["id"] for s in sources})]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

if "--show" in sys.argv:
    print(f"insurance and pensions {insured:.1%} of other financial assets; goods {goods_share:.1%} of equipment; "
          f"persons per household {[round(p, 2) for p in persons]}")
    for row in made:
        print(row)
    # shares of all net wealth on our standard, central case, households kept in the office's order
    ours = [office("net worth, mean", g) - office("other financial assets", g) * insured - office("household equipment", g) * goods_share for g in GROUPS]
    print(f"our mean {sum(ours) / 5:,.0f}; top fifth {ours[4] / sum(ours):.1%}; bottom two fifths {sum(ours[:2]) / sum(ours):.1%}; "
          f"poorest tenth {have['0-10%', 'Our estimate'][1] / 10 / (sum(ours) / 5):.2%}, on the office's definition {first[1] / 10 / mean:.2%}")
# the average household the poorest tenth's share of all wealth is set against (inequality/europe.json)
entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == HERE.name)
if abs(entry["average"] - sum(office("net worth, mean", g) - office("other financial assets", g) * insured - office("household equipment", g) * goods_share for g in GROUPS) / 5) > 0.001 * entry["average"]:
    problems.append("europe.json's average household is not what figures.csv gives")
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
