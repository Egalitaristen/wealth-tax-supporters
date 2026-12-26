"""Checks that the files hang together. Run: python inequality/switzerland/check.py"""
import csv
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
known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "figures.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(wid)} WID values")
raise SystemExit(1 if problems else 0)
