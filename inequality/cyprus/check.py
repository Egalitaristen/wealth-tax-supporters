"""Checks that the Cypriot files hang together, rebuilding the estimate from figures.csv. Run: python inequality/cyprus/check.py"""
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
figures, sources, estimate, shares = read("figures.csv"), read("sources.csv"), read("estimate.csv"), read("wid.csv")
problems = []
index = {(r["table"], int(r["year"]), r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
fig = lambda table, group, item, measure, year=2023: index[(table, year, group, item, measure)]
ecb = lambda item, measure, group="all": fig("ECB tables", group, item, measure)
dwa = lambda group, item, measure="euro thousand per household", year=2023: fig("ECB DWA", group, item, measure, year)

net = 1000 * ecb("net wealth, mean", "thousand euro", "0-20%")
fifths = [ecb("net wealth, mean", "thousand euro", g) for g in ("0-20%", "20-40%", "40-60%", "60-80%")]
top = [ecb("net wealth, mean", "thousand euro", g) for g in ("80-90%", "90-100%")]
if abs(0.2 * sum(fifths) + 0.1 * sum(top) - ecb("net wealth, mean", "thousand euro")) > 2.0:  # the published groups are rounded
    problems.append("the fifths do not average to all households")

# debt the survey misses: the accounts' poorest half less the survey's all-household average, non-mortgage
survey = 1000 * fig("ECB tables", "indebted", "total debt, mean", "thousand euro") * ecb("households with debt", "percent") / 100 \
    * ecb("non-mortgage debt", "share of debt, percent") / 100
gap = 1000 * dwa("B50", "F4X") - survey
if gap < 0:
    problems.append("the gap to the accounts is negative")
missed = (gap * 0.5 / 0.2, (gap + gap * 0.5 / 0.2) / 2, gap)

p10, p20 = (1000 * ecb(f"net wealth, p{p}", "thousand euro") for p in (10, 20))
lowest, highest = 2 * net - p20, min(2 * net - p10, p10)
middle = (lowest + highest) / 2
start = {"0-20%": (net, net, net), "0-10%": (lowest, middle, highest), "10-20%": (2 * net - highest, 2 * net - middle, 2 * net - lowest)}

# the households below zero: what they owe on average at least, if the poorest tenth is at its highest limit
below = -highest * 10 / ecb("households below zero", "percent")
if not 78_000 < below < 82_000:
    problems.append(f"method.md: households below zero average at least {below:,.0f}")

rows = {(r["group"], r["step"]): r for r in estimate}
cases = ("deepest", "central", "shallowest")
pension_step = "Voluntary pensions, life insurance and valuables removed"
for group, values in start.items():
    mine = {s: r for (g, s), r in rows.items() if g == group}
    # the tenths take the shared rule's split of the fifth's missed debt (inequality/tenth_debt.md)
    owed = missed if group == "0-20%" else [-v for v in tenth_debt_step.wanted(estimate)[group]]
    for i, case in enumerate(cases):
        pension = -float(mine[pension_step][case])  # an assumption: nothing finer is published
        if not 0 <= pension <= 600:
            problems.append(f"{group} {case}: the pension step is {pension:.0f}")
        want = values[i] - pension - owed[i] - arrears_step.per_household("cyprus")[i]
        want += sole_trader_step.removed("cyprus", estimate)[group] if case == "shallowest" else 0
        if abs(float(mine["Our estimate"][case]) - want) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: figures.csv gives {want:,.0f}, estimate.csv {mine['Our estimate'][case]}")
        added = sum(float(r[case]) for s, r in mine.items() if s != "Our estimate")
        if abs(added - float(mine["Our estimate"][case])) > 1:
            problems.append(f"{group} {case}: the steps add to {added:.0f}")

# the unpaid-tax rule's inputs are the figures here
arrears = next(r for r in arrears_step.rows() if r["country"] == "cyprus")
audit = lambda item: fig("Audit Office", "all debtors", item, "million euro")
if abs(1000 * float(arrears["billion"]) - audit("tax debt")) > 0.01:
    problems.append("arrears.csv: the amount is not the Audit Office's total")
if abs(float(arrears["written_off_share"]) - audit("at risk of not being collected") / audit("tax debt")) > 0.001:
    problems.append("arrears.csv: the share taken off is not the share at risk")
if float(arrears["individuals_share"]) != arrears_step.INDIVIDUALS_SHARE:
    problems.append("arrears.csv: a total for all debtors must take the individuals' share")
if abs(1000 * float(arrears["households_million"]) - fig("Eurostat", "all", "households", "thousand")) > 0.5:
    problems.append("arrears.csv: the household count is not the figure in figures.csv")

# the checks on WID: more adults than the government-controlled area has people, and a tenth owing less than the survey allows
wid = lambda item, measure, group="all", year=2023: fig("wid-data", group, item, measure, year)
if not wid("adults", "thousand") > fig("CYSTAT", "all", "population", "thousand"):
    problems.append("WID no longer counts more adults than there are people")
if abs(wid("national income", "million euro") * 1e3 / wid("adults", "thousand") - wid("national income per adult", "euro")) > 10:
    problems.append("WID's national income, adults and income per adult do not agree")
households = 1000 * fig("Eurostat", "all", "households", "thousand")
wid_total = wid("average net wealth per adult", "euro", "p0p10") * wid("adults", "thousand") * 1000 / 10
if not -wid_total < -highest * households / 10:
    problems.append("WID's tenth is no longer shallower than the survey allows")

# the trace gives WID's share at the fitted home value, and its WID row is figures.csv's
trace = {r["variant"]: r for r in read("wid_trace.csv")}
if abs(float(trace["fitted to WID's share"]["poorest_tenth"]) - float(trace["WID 2017"]["poorest_tenth"])) > 0.002:
    problems.append("wid_trace.csv: the fitted row does not give WID's share")
for i in range(10):
    if abs(float(trace["WID 2017"][f"p{i}p{i + 1}"]) - fig("wid-data", f"p{i}p{i + 1}", "share of net wealth", "percent", 2017)) > 0.001:
        problems.append(f"wid_trace.csv: WID's percentile {i} is not the figure in figures.csv")

quality = {(r["group"], int(r["year"])): (float(r["share_pct"]), r["wid_quality"]) for r in shares}
if {y for (g, y), (_, q) in quality.items() if q != "0"} != set(range(2010, 2018)):
    problems.append("wid.csv: the data years are not 2010 to 2017")

problems += arrears_step.check("cyprus", estimate)  # unpaid tax, by the one rule for every country
problems += sole_trader_step.check("cyprus", estimate)  # sole traders\' loans, shallow end only

problems += tenth_debt_step.check("cyprus", estimate)  # the two tenths' missed debt

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "wid_trace.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(shares)} WID values")
raise SystemExit(1 if problems else 0)
