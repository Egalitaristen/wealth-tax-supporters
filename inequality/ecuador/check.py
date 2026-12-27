"""Checks that Ecuador's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/ecuador/check.py

figures.csv's model rows are made from INEC's open survey records by scripts/ecuador_tenths.py, which needs a downloaded copy of them."""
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
assets, debts = ("home", "other property", "land", "vehicles", "savings"), ("other debt", "home loans")
model = lambda item, group="all": index["ENIGHUR-2025", group, item]
households = model("households")

if abs(sum(model("households", g) for g in groups) - households) > 10:
    problems.append("the tenths do not hold all households")
if abs(sum(model("net worth, all households of the tenth", g) for g in groups) - model("net worth, total")) > 1:
    problems.append("the tenths do not add up to the total")
if [model("net worth", g) for g in groups] != sorted(model("net worth", g) for g in groups):
    problems.append("the tenths are not in order")
if any(model("household records", g) < 1000 for g in groups):
    problems.append("a tenth rests on too few households")
for g in groups:  # each tenth's parts make its net worth
    made = sum(model(i, g) for i in assets) - sum(model(i, g) for i in debts)
    if abs(made - model("net worth", g)) > 5:
        problems.append(f"{g}: the parts make {made:,.0f}, the net worth is {model('net worth', g):,.0f}")

# the totals the model was given come out of it again
bce = lambda item: index["BCE-monitor", "private banks and cooperatives, November 2025", item]
social = lambda item: index["EXPRESO-BIESS", "social security bank, December 2025", item]
if abs(model("other debt, total") - bce("consumer credit") - social("personal loans outstanding") - social("pawn loans outstanding")) > 1:
    problems.append("the consumer and social security debt shared out is not the sources' total")
if abs(model("home loans, total") - bce("home loans") - social("home loans outstanding")) > 1:
    problems.append("the home loans shared out are not the sources' total")
if abs(social("home loans outstanding") + social("personal loans outstanding") + social("pawn loans outstanding")
       - index["BIESS-2025", "social security bank, December 2025", "loans outstanding"]) > 1:
    problems.append("the social security bank's loans by kind do not make its own total")
cooperative = index["SEPS-cifras", "cooperatives, December 2025", "deposits"]
people = cooperative + 0.5 * (bce("deposits on demand") + bce("term deposits") - cooperative)
if abs(model("savings, total") - people) > 1:
    problems.append("the savings shared out are not cooperatives' deposits and half of banks'")

mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "ecuador"]
key = lambda r: (str(r["year"]), str(r["tenth"]), float(r["households"]), float(r["mean"]), float(r["total_m"]))
if [key(r) for r in mine] != [key(r) for r in fetch_inequality.ecuador()]:
    problems.append("tenths.csv is not what fetch_inequality.ecuador() gives")

rows = {(r["item"], int(r["tenth"])): r for r in read(ROOT / "adjustments.csv") if r["country"] == "ecuador"}
cases = {
    "Homes valued higher or lower": ("homes worth more", "homes worth less"),
    "Land priced higher or lower, or farm land left out": ("land dearer", "land cheaper", "farm land left out"),
    "Vehicles valued higher or lower": ("vehicles worth more", "vehicles worth less"),
    "Debts shared out differently": ("debts follow income alone", "debt sizes follow repayments closely", "debt sizes more uneven", "more people borrow",
                                     "debts limited to one year of income", "debts limited to four years of income",
                                     "home loans only where the household says so"),
    "Which loans count": ("microcredit counted", "social security personal loans left out"),
    "Savings spread more or less evenly": ("savings spread more evenly", "savings more concentrated"),
    "People's share of bank deposits": ("people hold less of bank deposits", "people hold more of bank deposits"),
    "Rented homes held by fewer or more": ("rented homes only as reported", "rented homes all with those who report property", "rented homes spread wider"),
}
for t in range(1, 11):
    total = lambda table: index[table, f"tenth {t}", "net worth, all households of the tenth"] / 1000
    for label, names in cases.items():
        gaps = [total("ENIGHUR-2025") - total(f"ENIGHUR-2025 {n}") for n in names]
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
