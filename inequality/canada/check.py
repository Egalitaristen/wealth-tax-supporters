"""Checks that the files hang together. Run: python inequality/canada/check.py"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources = read("figures.csv"), read("sources.csv")
tenths = [r for r in csv.DictReader(open(ROOT / "tenths.csv", encoding="utf-8")) if r["country"] == "canada" and not r["basis"]]
problems = []
for year in sorted({r["year"] for r in tenths}):
    shares = sum(float(r["share_pct"]) for r in tenths if r["year"] == year)
    if abs(shares - 100) > 0.6:
        problems.append(f"{year}: the ten tenths add to {shares:.1f}")
known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]
# our estimate's rows in adjustments.csv follow from the figures
mine = [r for r in csv.DictReader(open(HERE.parent / "adjustments.csv", encoding="utf-8")) if r["country"] == "canada"]
if len(mine) != 4:
    problems.append(f"adjustments.csv has {len(mine)} rows for us")
for r in mine:
    want = {"Unpaid tax": float(next(r["value"] for r in figures if r["table"] == "CRA-debt")) / 1e9 * 0.38,
            "Consumer credit the survey misses": sum(float(r["value"]) for r in figures if r["table"] == "36-10-0580" and "consumer" in r["item"]) / 2e9
            - float(next(r["value"] for r in figures if r["item"] == "Non-mortgage debt" and r["year"] == "2023" and r["statistic"] == "Total values"
                         and r["tenth"].startswith("Total"))) / 1e9}
    if r["item"] in want and (abs(float(r["total_high_bn"]) - want[r["item"]]) > 0.01 or abs(float(r["total_central_bn"]) - want[r["item"]] / 2) > 0.01):
        problems.append(f"adjustments.csv, {r['item']}: does not follow from figures.csv")
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources")
raise SystemExit(1 if problems else 0)
