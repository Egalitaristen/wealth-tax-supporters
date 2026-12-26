"""Checks that Japan's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/japan/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT.parent / "scripts"))
import fetch_inequality  # noqa: E402
import standard_basis  # noqa: E402

read = lambda path: list(csv.DictReader(open(path, encoding="utf-8", newline="")))
figures, sources = read(HERE / "figures.csv"), read(HERE / "sources.csv")
problems = []


def fig(table, group, item):
    return next(float(r["value"]) for r in figures if (r["table"], r["group"], r["item"]) == (table, str(group), item))


s = lambda group, item: fig("ESTAT-4-21-2", group, item)

# the ten tenths average to the whole, and each column's assets less debts are its net worth (thousand yen, rounded in the source)
for item in ("net worth", "financial assets", "debt", "homes and land", "life and other insurance"):
    if abs(sum(s(t, item) for t in range(1, 11)) / 10 - s("all", item)) > 2:
        problems.append(f"{item}: the ten tenths do not average to the whole")
for group in ("all", *range(1, 11)):
    if abs(s(group, "financial assets") - s(group, "debt") - s(group, "net financial assets")) > 2:
        problems.append(f"{group}: financial assets less debt is not the net figure")
    if abs(s(group, "net financial assets") + s(group, "homes and land") - s(group, "net worth")) > 2:
        problems.append(f"{group}: the parts do not make the net worth")
    if abs(sum(s(group, i) for i in ("debt for homes and land", "other debt", "instalment debt")) - s(group, "debt")) > 2:
        problems.append(f"{group}: the debts do not add up")

# the shared files hold what the loaders make of figures.csv
mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "japan"]
made = list(fetch_inequality.japan())
if [(r["tenth"], float(r["mean"]), float(r["total_m"])) for r in mine] != [(str(r["tenth"]), float(r["mean"]), float(r["total_m"])) for r in made]:
    problems.append("tenths.csv is not what fetch_inequality.japan() gives")
removed = [(r["tenth"], int(r["removed_per_household"])) for r in read(ROOT / "standard_basis.csv") if r["country"] == "japan"]
if removed != [(t, round(v)) for _, _, t, v, _ in standard_basis.japan()]:
    problems.append("standard_basis.csv is not what standard_basis.japan() gives")

# the debt and tax rows
households = s("all", "households")
lenders = (fig("BOJ-FF", "all", "consumer credit, private lenders") + fig("BOJ-FF", "all", "instalment credit outside consumer credit")) / 10
plain = lambda group: s(group, "other debt") + s(group, "instalment debt")
gap = lenders - plain("all") * 1000 * households / 1e9
tax = fig("NTA-arrears", "all", "national tax arrears at 31 March") * 0.38
rows = {(r["item"], r["tenth"]): r for r in read(ROOT / "adjustments.csv") if r["country"] == "japan"}
for t in ("1", "2"):
    for item, high in (("Consumer debt the survey misses", gap), ("Unpaid national tax", tax)):
        r = rows[(item, t)]
        if abs(float(r["total_high_bn"]) - high) > 1 or abs(float(r["total_central_bn"]) - high / 2) > 1:
            problems.append(f"{item}, tenth {t}: adjustments.csv does not follow from figures.csv")
    if abs(float(rows[("Consumer debt the survey misses", t)]["share_central"]) - plain(t) * 0.1 / plain("all")) > 0.001:
        problems.append(f"tenth {t}: the share of the missed debt is not the survey's")
owed = [r for r in read(ROOT / "arrears.csv") if r["country"] == "japan"]
if abs(sum(float(r["billion"]) * float(r["individuals_share"]) for r in owed) - tax) > 1:
    problems.append("arrears.csv does not hold the figures.csv total")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read(HERE / 'wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
