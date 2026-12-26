"""Checks that the files hang together. Run: python inequality/denmark/check.py"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
read = lambda path: list(csv.DictReader(open(path, encoding="utf-8", newline="")))
figures, sources, wid = read(HERE / "figures.csv"), read(HERE / "sources.csv"), read(HERE / "wid.csv")
value = {(r["table"], r["year"], r["labels"]): float(r["value"]) for r in figures}
tenths = [r for r in read(ROOT / "tenths.csv") if r["country"] == "denmark" and not r["basis"]]
removed = {int(r["tenth"]): int(r["removed_per_household"]) for r in read(ROOT / "standard_basis.csv") if r["country"] == "denmark" and r["year"] == "2022"}
problems = []
if len(tenths) != 10 or len(removed) != 10:
    problems.append(f"{len(tenths)} tenths and {len(removed)} removals, ten of each expected")
for r in tenths:
    i = r["tenth"]
    if int(r["mean"]) != 1000 * value["OEM-229", "2022", f"Tenth {i} | net wealth per adult, 1,000 DKK"]:
        problems.append(f"tenth {i}: the page's figure is not the ministry's")
    if removed.get(int(i)) != 1000 * value["OEM-130", "2022", f"Tenth {i} | pensions, 1,000 DKK"]:
        problems.append(f"tenth {i}: what is taken out is not the pension figure")
for y in range(2020, 2025):
    mean = sum(value["OEM-229", str(y), f"Tenth {i} | net wealth per adult, 1,000 DKK"] for i in range(1, 11)) / 10
    if abs(mean - value["OEM-229", str(y), "All adults | net wealth per adult, 1,000 DKK"]) > 1:
        problems.append(f"{y}: the tenths do not average to the figure for all adults")
for i in range(1, 11):
    parts = {l.split(" | ")[1]: v for (t, y, l), v in value.items() if t == "OEM-130" and l.startswith(f"Tenth {i} |")}
    total = parts.pop("net wealth, 1,000 DKK")
    if abs(sum(parts.values()) - total) > 3:
        problems.append(f"tenth {i}: the components add to {sum(parts.values())}, not {total}")
    if i < 10 and total != value["OEM-229", "2022", f"Tenth {i} | net wealth per adult, 1,000 DKK"]:
        problems.append(f"tenth {i}: the two answers give different totals for 2022")
known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "figures.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(wid)} WID values")
raise SystemExit(1 if problems else 0)
