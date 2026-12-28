"""Checks that the Philippine files hang together, rebuilding the model from figures.csv. Run: python inequality/philippines/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT.parent / "scripts"))
import fetch_inequality  # noqa: E402
import philippines_tenths  # noqa: E402

read = lambda path: list(csv.DictReader(open(path, encoding="utf-8", newline="")))
figures, sources = read(HERE / "figures.csv"), read(HERE / "sources.csv")
problems = []
kept, v = philippines_tenths.inputs()
central, households, each = philippines_tenths.model(v, {})

held = {(r["group"], r["item"]): float(r["value"]) for r in figures if r["table"] == "CFS-model" and r["measure"] == "pesos"}
for t, x in enumerate(central, 1):
    if abs(held[f"tenth {t}", "net worth"] - x["net"]) > 1:
        problems.append(f"tenth {t}: figures.csv does not hold what the model gives")
    parts = sum(held[f"tenth {t}", i] for i in philippines_tenths.PARTS) - held[f"tenth {t}", "debt"]
    if abs(parts - held[f"tenth {t}", "net worth"]) > 5:
        problems.append(f"tenth {t}: the parts do not make its net worth")

mean = v["CFS-2021", "all households", "net worth", "pesos, mean"]
if abs(sum(x["published"] for x in central) / 10 / mean - 1) > 0.001:
    problems.append("the published tenths do not average to the report's mean")
lenders = sum(value for (table, group, item, measure), value in v.items() if table == "BSP-2022") * 1e6
placed = sum(x["missed"] for x in central) * each
formal = sum(x["survey debt"] for x in central) * each * 0.335
if abs(placed - (lenders - formal)) > lenders * 0.001:
    problems.append(f"the debt placed ({placed / 1e9:,.0f}bn) is not the lenders' total less what households report")

mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "philippines"]
key = lambda r: (str(r["year"]), str(r["tenth"]), float(r["households"]), float(r["mean"]), float(r["total_m"]))
if [key(r) for r in mine] != [key(r) for r in fetch_inequality.philippines()]:
    problems.append("tenths.csv is not what fetch_inequality.philippines() gives")

rows = [r for r in read(ROOT / "adjustments.csv") if r["country"] == "philippines"]
for t, x in enumerate(central, 1):
    taken = sum(float(r["total_central_bn"]) for r in rows if int(r["tenth"]) == t)
    estimate = x["published"] - taken * 1e9 / each
    if abs(estimate - x["net"]) > 5:
        problems.append(f"tenth {t}: the adjustments give {estimate:,.0f}, the model {x['net']:,.0f}")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read(HERE / 'wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
