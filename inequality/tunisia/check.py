"""Checks that the Tunisian files hang together: the estimate is what the ten countries' files give, and each is still in the band.
Run: python inequality/tunisia/check.py"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import tunisia_borrowed  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
problems = []

want = [{k: str(v) for k, v in r.items()} for r in tunisia_borrowed.estimate()]
if estimate != want:
    problems.append("estimate.csv is not what the ten countries give now: run scripts/tunisia_borrowed.py")
low, high = tunisia_borrowed.BAND
problems += [f"{slug}: {tunisia_borrowed.debt_share(slug):.1f}% of households have debt, outside the band"
             for slug in tunisia_borrowed.PEERS if not low <= tunisia_borrowed.debt_share(slug) <= high]
entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == HERE.name)
if entry["average"] != 100 or entry["currency"] != "% of average":
    problems.append("europe.json must give these figures as percentages of an average household's wealth")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
