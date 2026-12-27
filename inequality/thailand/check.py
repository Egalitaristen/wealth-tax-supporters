"""Checks that Thailand's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/thailand/check.py

figures.csv's model rows are made from its own published rows by scripts/thailand_tenths.py."""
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
assets, debts = ("home", "business property and land", "vehicles", "savings", "gold and money lent"), ("debt",)
model = lambda item, group="all": index["SES-model", group, item]
survey = lambda item: index["SES-2025-report", "all households", item]
households = model("households")

if households != survey("households"):
    problems.append("the households are not the survey's")
if abs(sum(model("households", g) for g in groups) - households) > 10:
    problems.append("the tenths do not hold all households")
if abs(sum(model("net worth, all households of the tenth", g) for g in groups) - model("net worth, total")) > 1:
    problems.append("the tenths do not add up to the total")
if [model("net worth", g) for g in groups] != sorted(model("net worth", g) for g in groups):
    problems.append("the tenths are not in order")
for g in groups:  # each tenth's parts make its net worth
    made = sum(model(i, g) for i in assets) - sum(model(i, g) for i in debts)
    if abs(made - model("net worth", g)) > 5:
        problems.append(f"{g}: the parts make {made:,.0f}, the net worth is {model('net worth', g):,.0f}")

# the totals the model was given come out of it again
lenders = index["BOT-2025", "households, end of 2025", "household debt, total"]
if abs(model("debt, total") - lenders) > lenders * 0.0005:
    problems.append("the debt shared out is not the lenders' total")
if abs(model("home, total") - survey("of which homes, total")) > 1:
    problems.append("the homes are not the survey's total")
if abs(model("savings, total") - 0.5 * index["DPA-2024", "all depositors, end of 2024", "deposits"]) > 1:
    problems.append("the savings are not half of all deposits")
for q in range(1, 6):  # the survey's own picture comes out close to the tabulation
    for item in ("net wealth", "debt"):
        if abs(model(f"share of {item} before the missing debt", f"fifth {q}") - model(f"share of {item} in the 2017 tabulation", f"fifth {q}")) > 1.5:
            problems.append(f"fifth {q}: the model's {item} is far from the tabulation's")

mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "thailand"]
key = lambda r: (str(r["year"]), str(r["tenth"]), float(r["households"]), float(r["mean"]), float(r["total_m"]))
if [key(r) for r in mine] != [key(r) for r in fetch_inequality.thailand()]:
    problems.append("tenths.csv is not what fetch_inequality.thailand() gives")

rows = {(r["item"], int(r["tenth"])): r for r in read(ROOT / "adjustments.csv") if r["country"] == "thailand"}
cases = {
    "Homes and property valued higher or lower": ("homes and property worth more", "homes and property worth less"),
    "Vehicles and gold counted differently": ("vehicles worth more", "vehicles worth less", "gold, jewellery and money lent counted"),
    "Debt the survey misses": ("survey debts only", "business loans left out"),
    "Who holds the missing debt": ("all missing debt follows what households own", "personal loans the same for every borrower",
                                   "personal loans vary between households", "personal loans very unevenly sized"),
    "Who borrows in the survey": ("as many borrow as in 2021", "surveyed debts more even", "surveyed debts more uneven"),
    "People's share of bank deposits": ("people hold less of deposits", "people hold more of deposits"),
    "Asset shares from an earlier year": ("asset shares of 2019",),
}
for t in range(1, 11):
    total = lambda table: index[table, f"tenth {t}", "net worth, all households of the tenth"] / 1000
    for label, names in cases.items():
        gaps = [total("SES-model") - total(f"SES-model {n}") for n in names]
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
