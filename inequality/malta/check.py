"""Checks that the Maltese files hang together, rebuilding the estimate from figures.csv. Run: python inequality/malta/check.py"""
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

net = 1000 * ecb("net wealth, mean", "thousand euro", "0-20%")
fifths = [ecb("net wealth, mean", "thousand euro", g) for g in ("0-20%", "20-40%", "40-60%", "60-80%")]
top = [ecb("net wealth, mean", "thousand euro", g) for g in ("80-90%", "90-100%")]
if abs(0.2 * sum(fifths) + 0.1 * sum(top) - ecb("net wealth, mean", "thousand euro")) > 2.0:  # the published groups are rounded
    problems.append("the fifths do not average to all households")

# debt the survey misses: the accounts' poorest half less the survey's all-household average, non-mortgage
survey = 1000 * fig("ECB tables", "indebted", "total debt, mean", "thousand euro") * ecb("households with debt", "percent") / 100 \
    * ecb("non-mortgage debt", "share of debt, percent") / 100
gap = 1000 * fig("ECB DWA", "B50", "F4X", "euro thousand per household") - survey
if gap < 0:
    problems.append("the gap to the accounts is negative")
missed = (gap * 0.5 / 0.2, (gap + gap * 0.5 / 0.2) / 2, gap)

# the poorest tenth: its upper limit from the percentiles, its lower limit zero because so few are below zero
p10, p20 = (1000 * ecb(f"net wealth, p{p}", "thousand euro") for p in (10, 20))
highest = min(2 * net - p10, p10)
if ecb("households below zero", "percent, printed as under") > 0.1 or 2 * net - p20 >= 0:
    problems.append("the lower limit of zero is no longer needed or no longer justified")
lowest, middle = 0, highest / 2
start = {"0-20%": (net, net, net), "0-10%": (lowest, middle, highest), "10-20%": (2 * net - highest, 2 * net - middle, 2 * net - lowest)}

rows = {(r["group"], r["step"]): r for r in estimate}
cases = ("deepest", "central", "shallowest")
pension_step = "Voluntary pensions, life insurance and valuables removed"
for group, values in start.items():
    mine = {s: r for (g, s), r in rows.items() if g == group}
    # the tenths take the shared rule's split of the fifth's missed debt (inequality/tenth_debt.md)
    owed = missed if group == "0-20%" else [-v for v in tenth_debt_step.wanted(estimate)[group]]
    for i, case in enumerate(cases):
        pension = -float(mine[pension_step][case])  # an assumption: nothing finer is published
        if not 0 <= pension <= 2000:
            problems.append(f"{group} {case}: the pension step is {pension:.0f}")
        want = values[i] - pension - owed[i] - arrears_step.per_household("malta")[i]
        want += sole_trader_step.removed("malta", estimate)[group] if case == "shallowest" else 0
        if abs(float(mine["Our estimate"][case]) - want) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: figures.csv gives {want:,.0f}, estimate.csv {mine['Our estimate'][case]}")
        added = sum(float(r[case]) for s, r in mine.items() if s != "Our estimate")
        if abs(added - float(mine["Our estimate"][case])) > 1:
            problems.append(f"{group} {case}: the steps add to {added:.0f}")

# the unpaid-tax rule's input is the self-employed's collectable arrears
households = 1000 * fig("Eurostat", "all", "households", "thousand")
arrears = next(r for r in arrears_step.rows() if r["country"] == "malta")
owed = fig("MaltaToday", "self-employed", "tax arrears", "million euro", 2022) - fig("MaltaToday", "self-employed", "tax arrears deemed uncollectable", "million euro", 2022)
if abs(1000 * float(arrears["billion"]) - owed) > 0.01:
    problems.append("arrears.csv: the amount is not the self-employed's collectable arrears")
if abs(1e6 * float(arrears["households_million"]) - households) > 500:
    problems.append("arrears.csv: the household count is not the figure in figures.csv")

# the check on WID: what the households below zero would have to owe for its 2017 tenth
old = lambda item, unit="thousand euro": fig("ECB tables 2017", "all", item, unit, 2017)
wid = fig("wid-data", "p0p10", "share of net wealth", "percent", 2017)
per_household = -wid / 100 * old("net wealth, mean") * 10  # thousand euro across the tenth
needed = 1000 * per_household * 10 / (old("households below zero", "percent") + 0.05)  # the printed share could be rounded down
if not 380_000 < needed < 400_000:
    problems.append(f"differences.md: those below zero would have to owe {needed:,.0f}")
if fig("wid-data", "p0p10", "share of net wealth", "percent", 2023) != wid:
    problems.append("WID's later years no longer repeat 2017")

trace = {r["variant"]: r for r in read("wid_trace.csv")}
if abs(float(trace["fitted to WID's share"]["poorest_tenth"]) - float(trace["WID 2017"]["poorest_tenth"])) > 0.002:
    problems.append("wid_trace.csv: the fitted row does not give WID's share")
for i in range(10):
    if abs(float(trace["WID 2017"][f"p{i}p{i + 1}"]) - fig("wid-data", f"p{i}p{i + 1}", "share of net wealth", "percent", 2017)) > 0.001:
        problems.append(f"wid_trace.csv: WID's percentile {i} is not the figure in figures.csv")
quality = {(r["group"], int(r["year"])): r["wid_quality"] for r in shares}
if {y for (g, y), q in quality.items() if q != "0"} != set(range(2010, 2018)):
    problems.append("wid.csv: the data years are not 2010 to 2017")

problems += arrears_step.check("malta", estimate)  # unpaid tax, by the one rule for every country
problems += sole_trader_step.check("malta", estimate)  # sole traders\' loans, shallow end only

problems += tenth_debt_step.check("malta", estimate)  # the two tenths' missed debt

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "wid_trace.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(shares)} WID values")
raise SystemExit(1 if problems else 0)
