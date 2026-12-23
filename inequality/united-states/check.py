"""Checks that the US files hang together. Run: python inequality/united-states/check.py"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures = read("figures.csv")
problems = []
value = {(r["basis"], r["breakdown"], r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
for basis in sorted({r["basis"] for r in figures}):
    for breakdown, n in (("tenth", 10), ("percentile", 100)):
        shares = sum(value[(basis, breakdown, str(i), "net wealth", "share_pct")] for i in range(1, n + 1))
        if abs(shares - 100) > 0.2:
            problems.append(f"{basis} {breakdown}s add to {shares:.2f}")
        means = [value[(basis, breakdown, str(i), "net wealth", "mean_usd")] for i in range(1, n + 1)]
        if means != sorted(means):
            problems.append(f"{basis} {breakdown}s are not in order")
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(read('sources.csv'))} sources")
raise SystemExit(1 if problems else 0)
