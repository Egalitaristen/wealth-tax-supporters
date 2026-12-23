"""Checks that the Dutch files hang together. Run: python inequality/netherlands/check.py"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources = read("figures.csv"), read("sources.csv")
problems = []
TENTHS = [f"Vermogen: {n}e 10%-groep" for n in range(1, 11)]

classes = {(r["year"], r["group"]): float(r["value"]) for r in figures if r["table"] == "83835NED" and r["measure"].startswith("Totaal vermogen")}
for year in sorted({y for y, _ in classes}):
    total, summed = classes[(year, "Totaal")], sum(classes[(year, g)] for g in TENTHS)
    if abs(summed - total) > 1:
        problems.append(f"{year}: the ten tenths add to {summed:.1f}, not {total:.1f}")

parts = {(r["year"], r["group"], r["item"]): float(r["value"]) for r in figures if r["table"] == "83834NED" and r["measure"].startswith("Totaal vermogen")}
for year, group, item in list(parts):
    if item == "Vermogen" and abs(parts[(year, group, "1 Bezittingen")] - parts[(year, group, "2 Schulden")] - parts[(year, group, item)]) > 0.3:
        problems.append(f"{year} {group}: assets less debts is not wealth")

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources")
raise SystemExit(1 if problems else 0)
