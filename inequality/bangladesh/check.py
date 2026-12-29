"""Checks that the Bangladeshi files hang together: the estimate is what the ten countries' files give, and each still has as many debtors.
Run: python inequality/bangladesh/check.py"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import bangladesh_borrowed  # noqa: E402
import tunisia_borrowed  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
problems = []
low, high = bangladesh_borrowed.BAND

want = [{k: str(v) for k, v in r.items()} for r in bangladesh_borrowed.estimate()]
if estimate != want:
    problems.append("estimate.csv is not what the ten countries give now: run scripts/bangladesh_borrowed.py")
problems += [f"{slug}: {debt}% of households have debt, outside the band" for slug in bangladesh_borrowed.PEERS
             for debt in [tunisia_borrowed.debt_share(slug)] if not low <= debt <= high]
if not low <= bangladesh_borrowed.debt_share() <= high:
    problems.append("Bangladesh's own borrowers are no longer inside the band")
entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == HERE.name)
if entry["average"] != 100 or entry["currency"] != "% of average":
    problems.append("europe.json must give these figures as percentages of an average household's wealth")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
