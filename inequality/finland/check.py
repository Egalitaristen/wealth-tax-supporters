"""Checks that the files hang together. Run: python inequality/finland/check.py"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources = read("figures.csv"), read("sources.csv")
tenths = [r for r in csv.DictReader(open(ROOT / "tenths.csv", encoding="utf-8")) if r["country"] == "finland" and not r["basis"]]
problems = []
for year in sorted({r["year"] for r in tenths}):
    shares = sum(float(r["share_pct"]) for r in tenths if r["year"] == year)
    if abs(shares - 100) > 0.6:
        problems.append(f"{year}: the ten tenths add to {shares:.1f}")
known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources")
raise SystemExit(1 if problems else 0)
