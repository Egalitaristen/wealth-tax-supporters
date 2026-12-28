"""Checks that the Turkish files hang together: the estimate is what figures.csv gives. Run: python inequality/turkiye/check.py"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import turkiye_model  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
value = turkiye_model.figures()
problems = []

want = [{k: str(v) for k, v in r.items()} for r in turkiye_model.estimate()]
if estimate != want:
    problems.append("estimate.csv is not what figures.csv gives now: run scripts/turkiye_model.py")

# the article's own figures agree with each other where they can be checked
p20 = value["net wealth P20 over the median"] / 100 * value["net wealth P50"]
if not 0 <= p20 <= value["net wealth P20, printed as below"]:
    problems.append("P20 as a share of the median does not fit the printed P20")
if value["households with debt"] < max(value["households with other debt"], value["households with a mortgage"]):
    problems.append("fewer households have debt than have one kind of it")

entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == HERE.name)
if entry["average"] != 1000 * value["net wealth mean"]:
    problems.append("europe.json's average household is not the survey's mean")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
