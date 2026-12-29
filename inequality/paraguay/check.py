"""Checks that the Paraguayan files hang together, and that WID's series for Paraguay, Bolivia and Venezuela are still one and the same.
Run: python inequality/paraguay/check.py"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import paraguay_borrowed  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
problems = []

want = [{k: str(v) for k, v in r.items()} for r in paraguay_borrowed.estimate()]
if estimate != want:
    problems.append("estimate.csv is not what the eight countries give now: run scripts/paraguay_borrowed.py")
ends = lambda folder: {(r["group"], r["year"]): float(r["share_pct"]) for r in read(f"../{folder}/wid.csv")
                       if r["group"] in ("p0p10", "p90p100") and "2010" <= r["year"] <= "2024"}
for other in ("bolivia", "venezuela"):
    mine, theirs = ends("paraguay"), ends(other)
    apart = max(abs(mine[k] - theirs[k]) for k in mine)
    if set(mine) != set(theirs) or apart > 0.031:
        problems.append(f"WID's series for {other} is no longer the same as Paraguay's: differences.md says it is")
entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == HERE.name)
if entry["average"] != 100 or entry["currency"] != "% of average":
    problems.append("europe.json must give these figures as percentages of an average household's wealth")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
