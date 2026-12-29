"""Checks that the Surinamese files hang together: the estimate is what the four countries' files give, and each still has few debtors.
Run: python inequality/suriname/check.py"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import algeria_borrowed  # noqa: E402
import suriname_borrowed  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
problems = []

want = [{k: str(v) for k, v in r.items()} for r in suriname_borrowed.estimate()]
if estimate != want:
    problems.append("estimate.csv is not what the four countries give now: run scripts/suriname_borrowed.py")
problems += [f"{slug}: {debt}% of households have debt, not under {suriname_borrowed.LIMIT}%"
             for slug, debt in algeria_borrowed.peers_with_debt().items() if debt >= suriname_borrowed.LIMIT]
if suriname_borrowed.debt_share() >= suriname_borrowed.LIMIT:
    problems.append("Suriname's own borrowers are no longer under the limit")
tenure = [float(r["value"]) for r in figures for name in suriname_borrowed.TENURE if r["item"] == f"households that {name}"]
if abs(sum(tenure) - 100) > 0.3:
    problems.append("the ways of holding a home do not add up to all households")
entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == HERE.name)
if entry["average"] != 100 or entry["currency"] != "% of average":
    problems.append("europe.json must give these figures as percentages of an average household's wealth")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
