"""Checks that the files hang together. Run: python inequality/switzerland/check.py"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, wid = read("figures.csv"), read("sources.csv"), read("wid.csv")
problems = []
classes = {}
for r in figures:
    if r["table"] == "ESTV-VS-2023":
        cls, what = r["labels"].split(" | ")
        classes.setdefault(what, {})[cls] = int(r["value"])
if len(classes) != 4 or any(len(v) != 12 for v in classes.values()):
    problems.append("the official table is not all there")
for what, values in classes.items():
    total = values.pop("Total")
    if abs(sum(values.values()) - total) > len(values):
        problems.append(f"{what}: the classes add to {sum(values.values()):,}, not {total:,}")
    if what.startswith("net wealth") and values["0"] != 0:
        problems.append(f"{what}: the class at zero holds wealth")
    if what == "resident taxpayers" and round(100 * values["0"] / total, 1) != 21.7:
        problems.append("the share of residents at zero is not 21.7%")
if any(float(r["share_pct"]) for r in wid if r["group"] == "p0p10"):
    problems.append("WID's poorest tenth is no longer zero in every year")
value = {(r["table"], r["labels"]): float(r["value"]) for r in figures}
volume = value["BBL-2025-356", "Certificates of loss | estimated volume, CHF billion"] * 1e9
never = value["BBL-2025-356", "Certificates of loss | never repaid, % (collection firms' association)"] / 100
households = value["BFS-HH", "Private households, million (about)"] * 1e6
rule = [-round(volume / (households / 10), -2), -round(volume * never / (households / 10), -2), -round(volume / households, -2)]
estimate = read("estimate.csv")
ends = lambda r: [float(r[c]) for c in ("deepest", "central", "shallowest")]
steps = [ends(r) for r in estimate if r["step"] != "Our estimate"]
ours = next(ends(r) for r in estimate if r["step"] == "Our estimate")
if ours != [sum(x) for x in zip(*steps)]:
    problems.append("the steps do not add to the estimate")
if ours != rule:
    problems.append(f"the estimate is {ours}, the figures give {rule}")
known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "figures.csv", "wid.csv", "estimate.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]
# the average household the poorest tenth's share of all wealth is set against (inequality/europe.json)
entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == HERE.name)
if abs(entry["average"] - value["ESTV-VS-2023", "Total | net wealth of residents CHF"] / (value["BFS-HH", "Private households, million (about)"] * 1e6)) > 0.001 * entry["average"]:
    problems.append("europe.json's average household is not what figures.csv gives")
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(wid)} WID values")
raise SystemExit(1 if problems else 0)
