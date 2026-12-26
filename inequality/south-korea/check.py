"""Checks that Korea's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/south-korea/check.py"""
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


def fig(table, group, item, measure=None):
    return next(float(r["value"]) for r in figures
                if (r["table"], r["group"], r["item"]) == (table, str(group), item) and (measure is None or r["measure"] == measure))


mean = lambda t: fig("KOSIS-tenths", t, "net worth", "mean per household, 10,000 won")
part = lambda group, item: fig("MODS-appendix", group, item)

# the tenths average to the whole, and each fifth is the average of its two tenths
if abs(sum(mean(t) for t in range(1, 11)) / 10 - fig("KOSIS-tenths", "all", "net worth")) > 20:
    problems.append("the ten tenths do not average to the published mean")
for q in range(1, 6):
    group = f"fifth {q}"
    # the survey's tenths and fifths are cut by household weights, so they differ in the last digits
    if abs((mean(2 * q - 1) + mean(2 * q)) / 2 - part(group, "net worth")) > max(2, 0.001 * abs(part(group, "net worth"))):
        problems.append(f"{group}: the two tenths do not average to the fifth")
    # what the fifth owns less what it owes is its net worth
    owned = sum(part(group, i) for i in ("savings", "rent deposits paid to landlords", "property", "other physical assets"))
    owed = part(group, "financial debt") + part(group, "rent deposits received from tenants")
    if abs(owned - part(group, "assets")) > 2 or abs(owed - part(group, "debt")) > 2 or abs(owned - owed - part(group, "net worth")) > 3:
        problems.append(f"{group}: the parts do not add up")

# the shared files hold what the loaders make of figures.csv
mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "south-korea"]
made = list(fetch_inequality.south_korea())
if [(r["tenth"], float(r["mean"]), float(r["total_m"])) for r in mine] != [(str(r["tenth"]), float(r["mean"]), float(r["total_m"])) for r in made]:
    problems.append("tenths.csv is not what fetch_inequality.south_korea() gives")
removed = [(r["tenth"], int(r["removed_per_household"])) for r in read(ROOT / "standard_basis.csv") if r["country"] == "south-korea"]
if removed != [(t, round(v)) for _, _, t, v, _ in standard_basis.south_korea()]:
    problems.append("standard_basis.csv is not what standard_basis.south_korea() gives")

# the debt and tax rows
households = fig("Households", "all", "projected households") / (1 + fig("Households", "all", "growth from 2026") / 100)
gap = fig("BOK-credit", "all", "household loans at 31 March, sales credit left out") * 1000 - part("all", "financial debt") * 1e4 * households / 1e9
tax = (fig("NTS-arrears", "all", "national tax arrears being collected") + fig("MOIS-arrears", "all", "local tax arrears")) * 0.38
rows = {(r["item"], r["tenth"]): r for r in read(ROOT / "adjustments.csv") if r["country"] == "south-korea"}
for t in ("1", "2"):
    for item, high in (("Household loans the survey misses", gap), ("Unpaid national and local tax", tax)):
        r = rows[(item, t)]
        if abs(float(r["total_high_bn"]) - high) > 1 or abs(float(r["total_central_bn"]) - high / 2) > 1:
            problems.append(f"{item}, tenth {t}: adjustments.csv does not follow from figures.csv")
    share = part("fifth 1", "financial debt") * 0.2 / part("all", "financial debt") / 2
    if abs(float(rows[("Household loans the survey misses", t)]["share_central"]) - share) > 0.001:
        problems.append(f"tenth {t}: the share of the missed loans is not half the poorest fifth's")
owed = [r for r in read(ROOT / "arrears.csv") if r["country"] == "south-korea"]
if abs(sum(float(r["billion"]) * float(r["individuals_share"]) for r in owed) - tax) > 1:
    problems.append("arrears.csv does not hold the figures.csv totals")

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read(HERE / 'wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
