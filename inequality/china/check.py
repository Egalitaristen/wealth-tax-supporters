"""Checks that China's files hang together, rebuilding the estimate from figures.csv. Run: python inequality/china/check.py
With --write it rewrites estimate.csv from figures.csv."""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures = read("figures.csv")
index = {(r["table"], int(r["year"]), r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
SHARE = "share of total (per cent)"
TENTHS = [f"{n}-{n + 10}%" for n in range(0, 100, 10)]
CASES = ("deepest", "central", "shallowest")
WAVES = (2016, 2020, 2018)  # the deepest, the latest and the shallowest of the recent survey waves

mean = index["Hu-Gao-2023", 2018, "all", "household net wealth, mean", "CNY"]
size = mean / index["Hu-Gao-2023", 2018, "all", "net wealth per person, mean", "CNY"]  # people per surveyed household
tenth = lambda year, group: index["Zhang-2024", year, group, "net wealth per person", SHARE] / 100 * 10 * mean

# durable goods, cars among them: the average household's line; the bottom tenths' own is not published
goods = index["Zhang-2024", 2018, "all", "Durable goods", "share of net wealth (per cent)"] / 100 * mean
goods_taken = (-goods / 2, -goods / 4, 0.0)

# debt the survey misses: lenders' total against what households report, per household
lenders = index["BIS-TC", 2018, "all", "credit to households and NPISHs, 31 December", "million CNY"] * 1e6 \
    / index["WB-population", 2018, "all", "population", "number"] * size
reported = -index["Hu-Gao-2023", 2018, "all", "Liabilities", "share of net wealth (per cent)"] / 100 * mean
gap = lenders - reported
# the part of the missed debt an average household in the tenth gets: (the tenth's share of all debt) x (how much of the gap) x 10
missed = {"0-10%": (-gap * 0.15 * 1.0 * 10, -gap * 0.10 * 0.5 * 10, 0.0), "10-20%": (-gap * 0.10 * 1.0 * 10, -gap * 0.05 * 0.5 * 10, 0.0)}

parts = {g: [[tenth(y, g) for y in WAVES], list(goods_taken), list(missed[g])] for g in ("0-10%", "10-20%")}
parts["0-20%"] = [[(a + b) / 2 for a, b in zip(x, y)] for x, y in zip(parts["0-10%"], parts["10-20%"])]
STEPS = ("Published by researchers", "Household goods removed", "Debt the survey misses")
made = []
for group, values in parts.items():
    rounded = [(step, [round(v / 100) * 100 + 0.0 for v in row]) for step, row in zip(STEPS, values)]
    made += [[2020, group, step, *row] for step, row in rounded]
    made.append([2020, group, "Our estimate", *[sum(row[i] for _, row in rounded) for i in range(3)]])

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
for g in parts:
    d, c, s = have[g, "Our estimate"]
    if not d <= c <= s:
        problems.append(f"{g}: the range is out of order")
for year in sorted({r["year"] for r in figures if r["table"] == "Zhang-2024" and r["measure"] == SHARE}):
    total = sum(index["Zhang-2024", int(year), g, "net wealth per person", SHARE] for g in TENTHS)
    if abs(total - 100) > 0.1:
        problems.append(f"{year}: the ten tenths add to {total:.2f}")
for year in (2012, 2014, 2016, 2018):
    hg = lambda g: index["Hu-Gao-2023", year, g, "household net wealth", SHARE]
    if abs(hg("0-25%") + hg("25-50%") - hg("0-50%")) > 0.15 or abs(hg("0-50%") + hg("50-90%") + hg("90-100%") - 100) > 0.2:
        problems.append(f"{year}: the household groups do not add up")
pboc = lambda item, group="all", measure="CNY": index["PBoC-2019", 2019, group, item, measure]
debt = pboc("households with debt", measure="per cent") / 100 * pboc("debt, mean", "indebted")
if abs(pboc("total assets, mean") - debt - pboc("net wealth, mean")) > 5_000:
    problems.append("central bank survey: assets less debt is not net wealth")
if not 3 < size < 4:
    problems.append(f"people per household comes out at {size:.2f}")

sources = read("sources.csv")
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures} - {s["id"] for s in sources})]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

if "--show" in sys.argv:
    print(f"people per household {size:.2f}; goods {goods:,.0f}; debt per household: lenders {lenders:,.0f}, survey {reported:,.0f}")
    for row in made:
        print(row)
# the average household the poorest tenth's share of all wealth is set against (inequality/europe.json)
entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == HERE.name)
if abs(entry["average"] - index["Hu-Gao-2023", 2018, "all", "household net wealth, mean", "CNY"]) > 0.001 * entry["average"]:
    problems.append("europe.json's average household is not what figures.csv gives")
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
