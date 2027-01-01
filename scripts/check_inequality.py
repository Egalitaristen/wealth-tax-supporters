"""The one check for every converted country folder (those with country.json). Run: python scripts/check_inequality.py

It verifies that the folder has the standard files; that estimate.csv and top.csv follow from figures.csv; that the shared tables
(tenths.csv, adjustments.csv, wid.csv) agree with the folder; that sources point at datasets that exist; and that the README's tables are up
to date. Countries not yet converted still carry their own check.py."""
import csv
import importlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import country_readme  # noqa: E402
import fetch_inequality  # noqa: E402

ROOT = country_readme.ROOT
FILES = ("README.md", "country.json", "estimate.csv", "top.csv", "sources.csv", "figures.csv")
GONE = ("method.md", "differences.md", "gaps.md", "mapping.csv", "wid.csv", "check.py")
STATUS = {"used", "checked", "rejected", "unavailable"}


def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


def problems_of(folder):
    out = [f"{name} is missing" for name in FILES if not (folder / name).exists()]
    out += [f"{name} should have gone into README.md, country.json or the shared files" for name in GONE if (folder / name).exists()]
    if out:
        return out
    country = json.load(open(folder / "country.json", encoding="utf-8"))
    for path in [folder / n for n in FILES if n.endswith(".csv")] + [ROOT / "datasets.csv", ROOT / "wid.csv"]:
        if len({len(r) for r in rows(path)}) != 1:
            out.append(f"{path.name}: a row has the wrong number of columns")

    # our figures follow from the source figures
    script = importlib.import_module(country["script"])
    figures = rows(folder / "figures.csv")[1:]
    estimate, top, _ = script.results(figures)
    if rows(folder / "estimate.csv")[1:] != [[str(c) for c in r] for r in estimate]:
        out.append("estimate.csv does not follow from figures.csv")
    if rows(folder / "top.csv")[1:] != [[str(r[k]) for k in script.TOP_FIELDS] for r in top]:
        out.append("top.csv does not follow from figures.csv")
    if [r for r in rows(ROOT / "adjustments.csv") if r[0] == folder.name] != [[str(c) for c in r] for r in script.adjustment_rows(figures)]:
        out.append("adjustments.csv does not follow from figures.csv")
    if hasattr(script, "standard_rows"):  # where the source counts something our standard leaves out
        if [r for r in rows(ROOT / "standard_basis.csv") if r[0] == folder.name] != [[str(c) for c in r] for r in script.standard_rows(figures)]:
            out.append("standard_basis.csv does not follow from figures.csv")
    bottom = country.get("coverage") == "bottom"  # only its poorest groups are estimated: no rows in tenths.csv
    made = [] if bottom else [[str(r[k]) for k in fetch_inequality.FIELDS] for r in getattr(fetch_inequality, folder.name.replace("-", "_"))()]
    if [r for r in rows(ROOT / "tenths.csv") if r[0] == folder.name] != made:
        out.append("tenths.csv is not what fetch_inequality gives")

    # sources and datasets
    sources = [dict(zip(rows(folder / "sources.csv")[0], r)) for r in rows(folder / "sources.csv")[1:]]
    datasets = {r[0] for r in rows(ROOT / "datasets.csv")[1:]}
    out += [f"source {s['id']}: status {s['status']!r}" for s in sources if s["status"] not in STATUS]
    for s in sources:
        out += [f"source {s['id']}: no dataset called {i}" for i in (s["dataset_id"], *s["rests_on"].split(";")) if i and i not in datasets]
    tables = {r[0] for r in figures}
    known = {s["id"] for s in sources}
    out += [f"table {t} has figures but no source row" for t in sorted(tables) if t not in known and "-".join(t.split("-")[:2]) not in known]
    if not any(r[0] == folder.name for r in rows(ROOT / "wid.csv")[1:]):
        out.append("wid.csv has no rows for this country")

    text = (folder / "README.md").read_text(encoding="utf-8")
    if country_readme.render(folder, text) != text:
        out.append("README.md's tables are out of date: run scripts/country_readme.py")
    return out


def main():
    bad = 0
    for folder in country_readme.converted():
        found = problems_of(folder)
        bad += len(found)
        print("\n".join(f"{folder.name}: {p}" for p in found) or f"ok: {folder.name}")
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
