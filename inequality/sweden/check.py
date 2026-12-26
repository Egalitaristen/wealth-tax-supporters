"""Checks that the files hang together. Run: python inequality/sweden/check.py"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
read = lambda path: list(csv.DictReader(open(path, encoding="utf-8", newline="")))
figures, sources, wid = read(HERE / "figures.csv"), read(HERE / "sources.csv"), read(HERE / "wid.csv")
value = {(r["table"], r["year"], r["labels"]): r["value"] for r in figures}
net = lambda year, who: float(value["SCB-WEALTH", year, f"Households, {who} | net wealth, 1,000 SEK, 2007 prices"])
tenths = [r for r in read(ROOT / "tenths.csv") if r["country"] == "sweden"]
problems = []
if len(tenths) != 40:
    problems.append(f"{len(tenths)} rows on the page, forty expected")
for r in tenths:
    if abs(int(r["mean"]) - 1000 * net(r["year"], "tenth " + r["tenth"])) > 1:
        problems.append(f"{r['year']} tenth {r['tenth']}: not the source's figure")
    if int(r["households"]) != 100 * int(value["SCB-HEK", r["year"], "Households, thousands"]):
        problems.append(f"{r['year']} tenth {r['tenth']}: households differ from the survey's count")
for y in map(str, range(1999, 2008)):
    mean = sum(net(y, f"tenth {i}") for i in range(1, 11)) / 10
    if abs(mean - net(y, "all")) > 0.005 * net(y, "all"):
        problems.append(f"{y}: the tenths average {mean:.1f}, all households {net(y, 'all')}")
study = lambda i: float(value["SWEDINA-AGG", "2020", f"Adults, tenth {i} | mean net wealth, SEK, pensions counted"])
adults = sum(study(i) for i in range(1, 11))
share = 100 * study(1) / adults
theirs = next(float(r["share_pct"]) for r in wid if r["group"] == "p0p10" and r["year"] == "2020")
if abs(share - theirs) > 0.3:
    problems.append(f"2020: the study's poorest tenth is {share:.2f}% of all wealth, WID's {theirs}")
known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "figures.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(wid)} WID values")
raise SystemExit(1 if problems else 0)
