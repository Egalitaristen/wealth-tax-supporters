"""Checks that South Africa's files hang together, rebuilding the shared rows from figures.csv. Run: python inequality/south-africa/check.py

figures.csv itself is made from the household records by scripts/nids_tenths.py, which needs each user's own copy of them."""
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
problems = []
index = {(r["table"], r["group"], r["item"]): float(r["value"]) for r in figures}
nids = lambda item, group="all": index["NIDS-W5", group, item]
households = nids("households")

for label, whole in (("survey", "net worth, as the survey counts it"), ("standard", "net worth, to our standard")):
    groups = [f"{label} {t}" for t in range(1, 11)]
    if abs(sum(nids("households", g) for g in groups) - households) > 10:
        problems.append(f"{label}: the tenths do not hold all households")
    if abs(sum(nids("net worth, all households of the tenth", g) for g in groups) - nids(whole)) > 2:
        problems.append(f"{label}: the tenths do not add up to the total")
    means = [nids("net worth", g) for g in groups]
    if means != sorted(means):
        problems.append(f"{label}: the tenths are not in order")
if not all(nids("households", f"standard {t}") > 0 and nids("household records", f"standard {t}") >= 500 for t in range(1, 11)):
    problems.append("a tenth rests on too few records")

# our percentiles against the ones published from the same records
for p, allowed in ((10, 150), (25, 150), (50, 300), (75, 4000)):
    item = f"net worth as the survey counts it, p{p}"
    if abs(nids(item) - index["DK-2019", "all", item]) > allowed:
        problems.append(f"p{p}: ours {nids(item):,.0f}, published {index['DK-2019', 'all', item]:,.0f}")

# the poorest tenth's parts come close to its net worth (households known only from one question have no parts)
part = lambda item: nids(item, "standard 1")
built = sum(part(i) for i in ("real estate", "business assets", "vehicles", "financial assets", "livestock")) - part("home loans") - part("other debts")
if abs(built - part("net worth")) > 2000:
    problems.append(f"the poorest tenth's parts make {built:,.0f}, its net worth is {part('net worth'):,.0f}")

mine = [r for r in read(ROOT / "tenths.csv") if r["country"] == "south-africa"]
made = list(fetch_inequality.south_africa())
key = lambda r: (str(r["basis"]), str(r["tenth"]), float(r["households"]), float(r["mean"]), float(r["total_m"]))
if [key(r) for r in mine] != [key(r) for r in made]:
    problems.append("tenths.csv is not what fetch_inequality.south_africa() gives")

rows = {(r["item"], r["tenth"]): r for r in read(ROOT / "adjustments.csv") if r["country"] == "south-africa"}
for item, kind in (("Home loans the survey misses", "home loans"), ("Other debt the survey misses", "other debts")):
    gap = (index["DK-2019", "all", f"{kind}, central bank"] - nids(kind)) / 1000
    for t in ("1", "2"):
        share = nids(f"share of all {kind}", f"standard {t}") / 100
        r = rows.get((item, t))
        if r is None:
            if share > 0:
                problems.append(f"{item}, tenth {t}: missing from adjustments.csv")
            continue
        if abs(float(r["total_high_bn"]) - gap) > 0.1 or abs(float(r["total_central_bn"]) - gap / 2) > 0.1 or abs(float(r["share_central"]) - share) > 0.0001:
            problems.append(f"{item}, tenth {t}: adjustments.csv does not follow from figures.csv")

known = {r["id"] for r in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read(HERE / 'wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
