"""Checks that Indonesia's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/indonesia/check.py

figures.csv's model rows are made from its own published rows by scripts/indonesia_tenths.py."""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT.parent / "scripts"))
import fetch_inequality  # noqa: E402

read = lambda path: list(csv.DictReader(open(path, encoding="utf-8", newline="")))
figures, sources = read(HERE / "figures.csv"), read(HERE / "sources.csv")
index = {(r["table"], r["group"], r["item"]): float(r["value"]) for r in figures}
problems = []
groups = [f"tenth {t}" for t in range(1, 11)]
model = lambda item, group="all": index["IFLS-model", group, item]
households = model("households")

people = index["Kemenkes-2014", "all people", "population"] / index["Susenas-2012", "all households", "people per household"]
if abs(households - people) > 1:
    problems.append("the households are not the people over the household size")
if abs(sum(model("households", g) for g in groups) - households) > 10:
    problems.append("the tenths do not hold all households")
if [model("net worth", g) for g in groups] != sorted(model("net worth", g) for g in groups):
    problems.append("the tenths are not in order")

# the published curve comes out again, and the missing debt is the lenders' total less what households report
slides = lambda item: index["Soseco-2026", "all households", item]
for item in ("mean", "median"):
    if abs(model(f"the fit as rebuilt, {item}", "all") - slides(f"net wealth, {item}")) > 0.005 * slides(f"net wealth, {item}"):
        problems.append(f"the rebuilt curve's {item} is not the published one")
lenders = index["BIS-2014", "households, end of 2014", "credit from all lenders"] * 1e9 / households
survey = index["Soseco-2018", "all households", "debt, mean"] * 1e6
if abs(model("debt the survey misses per household") - (lenders - survey)) > 1:
    problems.append("the missing debt is not lenders' credit less the survey's")
if abs(sum(model("missing debt", g) * model("households", g) for g in groups) - (lenders - survey) * households) > 0.001 * lenders * households:
    problems.append("the missing debt shared out is not the gap")

mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "indonesia"]
key = lambda r: (str(r["year"]), str(r["tenth"]), float(r["households"]), float(r["mean"]), float(r["total_m"]))
if [key(r) for r in mine] != [key(r) for r in fetch_inequality.indonesia()]:
    problems.append("tenths.csv is not what fetch_inequality.indonesia() gives")

rows = {(r["item"], int(r["tenth"])): r for r in read(ROOT / "adjustments.csv") if r["country"] == "indonesia"}
cases = {
    "Average household wealth higher or lower": ("households worth less on average", "households worth more on average"),
    "Household goods counted differently": ("household goods counted, as the survey does", "household goods as large for the poorest as for others"),
    "Debt the survey misses": ("survey debts only",),
    "Who holds the missing debt": ("only borrowers owe the missing debt", "borrowers' debts vary between households",
                                   "missing debt follows what households own", "missing debt follows the square root of what they own"),
    "The bottom as WID reads the same survey": ("the survey's tenths as WID reads them",),
}
for t in range(1, 11):
    total = lambda table: index[table, f"tenth {t}", "net worth, all households of the tenth"] / 1000
    for label, names in cases.items():
        gaps = [total("IFLS-model") - total(f"IFLS-model {n}") for n in names]
        r = rows.get((label, t))
        if not r or abs(float(r["total_low_bn"]) - min(0, *gaps)) > 0.01 or abs(float(r["total_high_bn"]) - max(0, *gaps)) > 0.01 \
                or float(r["total_central_bn"]):
            problems.append(f"tenth {t}: '{label}' does not follow from figures.csv")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"].split(" ")[0] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read(HERE / 'wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
