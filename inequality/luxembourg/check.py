"""Checks that the Luxembourg files hang together, rebuilding the estimate from figures.csv. Run: python inequality/luxembourg/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402
import tenth_debt_step  # noqa: E402
import sole_trader_step  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
problems = []
index = {(r["table"], int(r["year"]), r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
fig = lambda table, group, item, measure, year=2023: index[(table, year, group, item, measure)]
ecb = lambda item, measure, group="all": fig("ECB tables", group, item, measure)

net = 1000 * ecb("net wealth, mean", "thousand euro", "0-20%")
fifths = [ecb("net wealth, mean", "thousand euro", g) for g in ("0-20%", "20-40%", "40-60%", "60-80%")]
top = [ecb("net wealth, mean", "thousand euro", g) for g in ("80-90%", "90-100%")]
if abs(0.2 * sum(fifths) + 0.1 * sum(top) - ecb("net wealth, mean", "thousand euro")) > 3.0:  # the published groups are rounded
    problems.append("the fifths do not average to all households")
if abs(fig("BCL paper", "0-20%", "net wealth", "thousand euro, mean") - ecb("net wealth, mean", "thousand euro", "0-20%")) > 0.05:
    problems.append("the central bank's poorest fifth is not the ECB's")

# debt the survey misses: the accounts' poorest half less the survey's own poorest half, non-mortgage
owed = {g: 1000 * fig("BCL paper", g, "non-mortgage debt", "percent holding") / 100
           * fig("BCL paper", g, "non-mortgage debt", "thousand euro, mean among holders") for g in ("0-20%", "20-40%", "40-60%")}
half = (owed["0-20%"] + owed["20-40%"] + 0.5 * owed["40-60%"]) / 2.5
gap = 1000 * fig("ECB DWA", "B50", "F4X", "euro thousand per household") - half
if gap < 0:
    problems.append("the gap to the accounts is negative")
missed = (gap * 0.5 / 0.2, (gap + gap * 0.5 / 0.2) / 2, gap)

p10, p20 = (1000 * ecb(f"net wealth, p{p}", "thousand euro") for p in (10, 20))
lowest, highest = 2 * net - p20, min(2 * net - p10, p10)
middle = (lowest + highest) / 2
start = {"0-20%": (net, net, net), "0-10%": (lowest, middle, highest), "10-20%": (2 * net - highest, 2 * net - middle, 2 * net - lowest)}
below = -highest * 10 / ecb("households below zero", "percent")
if not 18_000 < below < 20_000:
    problems.append(f"method.md: households below zero average at least {below:,.0f}")

# pensions and valuables: an assumption around the poorest fifth's financial assets at the average pension share
financial = 1000 * fig("BCL paper", "0-20%", "financial assets", "percent holding") / 100 * fig("BCL paper", "0-20%", "financial assets", "thousand euro, mean among holders")
pensions = financial * ecb("voluntary pensions and life insurance", "share of financial assets, percent") / 100

rows = {(r["group"], r["step"]): r for r in estimate}
cases = ("deepest", "central", "shallowest")
pension_step = "Voluntary pensions, life insurance and valuables removed"
for group, values in start.items():
    mine = {s: r for (g, s), r in rows.items() if g == group}
    if not 0 <= -float(mine[pension_step]["central"]) - pensions <= 1000:
        problems.append(f"{group}: the central pension step is not the pensions plus a little for valuables")
    # the tenths take the shared rule's split of the fifth's missed debt (inequality/tenth_debt.md)
    owed = missed if group == "0-20%" else [-v for v in tenth_debt_step.wanted(estimate)[group]]
    for i, case in enumerate(cases):
        pension = -float(mine[pension_step][case])
        want = values[i] - pension - owed[i] - arrears_step.per_household("luxembourg")[i]
        want += sole_trader_step.removed("luxembourg", estimate)[group] if case == "shallowest" else 0
        if abs(float(mine["Our estimate"][case]) - want) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: figures.csv gives {want:,.0f}, estimate.csv {mine['Our estimate'][case]}")
        added = sum(float(r[case]) for s, r in mine.items() if s != "Our estimate")
        if abs(added - float(mine["Our estimate"][case])) > 1:
            problems.append(f"{group} {case}: the steps add to {added:.0f}")

# the unpaid-tax rule's inputs are the figures here
households = 1000 * fig("Eurostat", "all", "households", "thousand")
mine = {r["what"]: r for r in arrears_step.rows() if r["country"] == "luxembourg"}
tax = sum(fig("Tax balances", "individuals", k, "million euro") for k in ("payment delay granted", "overdue, normal", "under forced collection"))
if abs(1000 * float(mine["tax"]["billion"]) - tax) > 0.1:
    problems.append("arrears.csv: the tax is not individuals' overdue balances")
paid, bankrupt = (fig("Paperjam", "debtors", k, "million euro") for k in ("contributions unpaid", "of which owed by companies in bankruptcy"))
social = mine["social security"]
if abs(1000 * float(social["billion"]) - paid) > 0.01 or abs(float(social["written_off_share"]) - bankrupt / paid) > 0.001 \
        or float(social["individuals_share"]) != arrears_step.INDIVIDUALS_SHARE:
    problems.append("arrears.csv: the contributions do not follow from figures.csv")
if any(abs(1e6 * float(r["households_million"]) - households) > 500 for r in mine.values()):
    problems.append("arrears.csv: the household count is not the figure in figures.csv")

# the check on WID: its 2017 tenth against the deepest the 2017 survey allows
old = lambda item, unit="thousand euro": fig("ECB tables 2017", "all", item, unit, 2017)
floor = 2 * old("poorest fifth, net wealth, mean") - old("net wealth, p20")
share = 100 * floor * 0.1 / old("net wealth, mean")  # the tenth is a tenth of households
if not fig("wid-data", "p0p10", "share of net wealth", "percent", 2017) < 4 * share:
    problems.append("WID's tenth is no longer four times deeper than the survey allows")

problems += arrears_step.check("luxembourg", estimate)  # unpaid tax, by the one rule for every country
problems += sole_trader_step.check("luxembourg", estimate)  # sole traders\' loans, shallow end only

problems += tenth_debt_step.check("luxembourg", estimate)  # the two tenths' missed debt

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources")
raise SystemExit(1 if problems else 0)
