"""Checks that Norway's files hang together. Run: python inequality/norway/check.py"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, wid = read("figures.csv"), read("sources.csv"), read("wid.csv")
value = {(r["table"], r["year"], r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
problems = []

for year in sorted({r["year"] for r in figures if r["table"] == "10315"}):
    total = lambda item: value[("10315", year, "All households", item, "Total (NOK million)")]
    if abs(total("Estimated gross wealth") - total("Debt") - total("Estimated net wealth")) > 5:
        problems.append(f"{year}: assets less debt is not net wealth")
    if abs(total("Positive net wealth") + total("Negative net wealth") - total("Estimated net wealth")) > 5:
        problems.append(f"{year}: positive plus negative is not net wealth")
    tenths = [("10318", year, f"Decile {n}", "Estimated net wealth") for n in range(1, 11)]
    if all(k + ("Number of households",) in value for k in tenths):
        summed = sum(value[k + ("Average estimated net wealth (NOK)",)] * value[k + ("Number of households",)] for k in tenths) / 1e6
        if abs(summed / total("Estimated net wealth") - 1) > 0.005:
            problems.append(f"{year}: the ten tenths do not add up to the total ({summed:.0f})")

for year in sorted({r["year"] for r in wid}):
    tenths = [float(r["share_pct"]) for r in wid if r["year"] == year and r["group"] in {f"p{n}p{n + 10}" for n in range(0, 100, 10)}]
    if len(tenths) == 10 and abs(sum(tenths) - 100) > 0.2:
        problems.append(f"WID {year}: tenths add to {sum(tenths):.2f}")

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(wid)} WID values")
raise SystemExit(1 if problems else 0)
