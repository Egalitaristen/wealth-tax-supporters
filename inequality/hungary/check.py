"""Checks that the Hungarian files hang together, rebuilding the estimate from figures.csv. Run: python inequality/hungary/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
problems = []
index = {(r["table"], int(r["year"]), r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
fig = lambda table, group, item, measure="billion forint", year=2023: index[(table, year, group, item, measure)]
bank = lambda group, item: fig("MNB first results", group, item)

# the central bank's balance sheet adds up
for group in ("tenth 1", "tenth 2", "all"):
    if abs(bank(group, "non-financial assets") + bank(group, "financial assets") - bank(group, "liabilities") - bank(group, "net wealth")) > 2:
        problems.append(f"{group}: assets less liabilities is not net wealth")
    if abs(bank(group, "loans owed") + bank(group, "other liabilities") - bank(group, "liabilities")) > 2:
        problems.append(f"{group}: the liabilities do not add up")
if abs(sum(bank(f"tenth {i}", "net wealth") for i in range(1, 11)) - bank("all", "net wealth")) > 3:
    problems.append("the tenths do not add to all households")

households = 1000 * fig("Eurostat", "all", "households", "thousand")
rate = fig("ECB rate", "all", "forint per euro, 29 December", "rate")
valuables = fig("ECB tables", "all", "valuables", "share of real assets, percent") / 100
rows = {(r["group"], r["step"]): r for r in estimate}
cases = ("deepest", "central", "shallowest")
owed = arrears_step.per_household("hungary")
for group, tenths in (("0-20%", (1, 2)), ("0-10%", (1,)), ("10-20%", (2,))):
    per = lambda item: sum(bank(f"tenth {t}", item) for t in tenths) * 1e9 / (households / 10 * len(tenths)) / rate
    value = per("net wealth")
    pension = per("insurance and pension reserves") + valuables * per("non-financial assets")
    claims = per("other receivables")
    wants = (value - pension - claims - owed[0], value - pension - claims - owed[1], value - pension - owed[2])
    mine = {s: r for (g, s), r in rows.items() if g == group}
    for case, want in zip(cases, wants):
        if abs(float(mine["Our estimate"][case]) - want) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: figures.csv gives {want:,.0f}, estimate.csv {mine['Our estimate'][case]}")
        added = sum(float(r[case]) for s, r in mine.items() if s != "Our estimate")
        if abs(added - float(mine["Our estimate"][case])) > 1:
            problems.append(f"{group} {case}: the steps add to {added:.0f}")

# the unpaid-tax rule's input is individuals' arrears
arrears = next(r for r in arrears_step.rows() if r["country"] == "hungary")
people = fig("NAV yearbook", "debtors", "living individuals, not affected by IEV") + fig("NAV yearbook", "debtors", "individuals affected by IEV")
if abs(float(arrears["billion"]) - people / rate) > 0.001:
    problems.append("arrears.csv: the amount is not individuals' arrears")
if abs(1e6 * float(arrears["households_million"]) - households) > 500:
    problems.append("arrears.csv: the household count is not the figure in figures.csv")

# the check on WID: its 2017 tenth against the central bank's, and the figure the earlier test used
wid = fig("wid-data", "p0p10", "share of net wealth", "percent", 2017)
if not wid < 5 * fig("MNB publication", "tenth 1", "share of net wealth, matched to the financial accounts", "percent", 2017):
    problems.append("WID's tenth is no longer many times the central bank's")
with open(HERE.parent / "wid_homes.csv", encoding="utf-8", newline="") as f:
    test = next(r for r in csv.DictReader(f) if r["country"] == "HU")
if abs(10 * float(test["wid_tenth"]) - wid) > 0.01:
    problems.append("wid_homes.csv: the test used another WID figure")

problems += arrears_step.check("hungary", estimate)  # unpaid tax, by the one rule for every country

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources")
raise SystemExit(1 if problems else 0)
