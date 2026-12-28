"""Checks that the Estonian files hang together, rebuilding the estimate from figures.csv. Run: python inequality/estonia/check.py"""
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
fig = lambda table, group, item, measure, year=2024: next(float(r["value"]) for r in figures
                                                          if (r["table"], r["group"], r["item"], r["measure"], int(r["year"])) == (table, group, item, measure, year))
ecb = lambda item, measure, group="all": fig("ECB tables", group, item, measure)
of_total = lambda item, group="0-20%": fig("EP database", group, item, "share of the total, percent") / 100

households = fig("ECB DWA", "_Z", "NWA", "million euro") * 1e6 / (fig("ECB DWA", "_Z", "NWA", "euro thousand per household") * 1000)
fifth = households / 5

# each fifth's shares add to the whole, and the poorest fifth's assets less debts come to the published average
for item in ("net wealth", "total assets", "financial assets", "deposits", "total debt", "non-mortgage debt"):
    total = sum(of_total(item, g) for g in ("0-20%", "20-40%", "40-60%", "60-80%", "80-100%"))
    if abs(total - 1) > 0.003:
        problems.append(f"{item}: the fifths hold {total:.3f} of the total")
assets = ecb("total assets, mean", "thousand euro") * 1000 * households * of_total("total assets") / fifth
debt_per_holder = fig("ECB tables", "indebted", "total debt, mean", "thousand euro") * 1000
debt_all = debt_per_holder * ecb("households with debt", "percent") / 100 * households
net = ecb("net wealth, mean", "thousand euro", "0-20%") * 1000
if abs(assets - debt_all * of_total("total debt") / fifth - net) > 500:
    problems.append("the poorest fifth's assets less debts are not its published average")

# pensions and valuables: the poorest fifth's financial assets less its deposits, all or the all-household mix
financial = ecb("total assets, mean", "thousand euro") * 1000 * ecb("financial assets", "share of assets, percent") / 100
deposit_share = ecb("deposits", "share of financial assets, percent") / 100
other = 5 * financial * (of_total("financial assets") - of_total("deposits") * deposit_share)
mix = ecb("voluntary pensions and life insurance", "share of financial assets, percent") / 100 / (1 - deposit_share)
pension = (other + 50, (other + other * mix) / 2 + 50, other * mix + 50)  # 50: valuables

# debt the survey misses: the accounts' non-mortgage loans, less car leases, less the survey's
leases = (1 + 1 / (1 + fig("FI 2024", "private persons", "private leases", "growth in the year, percent") / 100)) / 2 * \
    fig("FI 2024", "private persons", "private leases", "billion euro") * 1e9
gap = fig("ECB DWA", "_Z", "F4X", "million euro") * 1e6 - leases - debt_all * ecb("non-mortgage debt", "share of debt, percent") / 100
if gap < 0:
    problems.append("the gap to the accounts is negative")
missed = (gap / fifth, (gap / fifth + gap / (households / 2)) / 2, gap / (households / 2))

lowest, highest = 2 * net - 1000 * ecb("net wealth, p20", "thousand euro"), min(2 * net - 1000 * ecb("net wealth, p10", "thousand euro"),
                                                                                1000 * ecb("net wealth, p10", "thousand euro"))
middle = (lowest + highest) / 2
start = {"0-20%": (net, net, net), "0-10%": (lowest, middle, highest), "10-20%": (2 * net - highest, 2 * net - middle, 2 * net - lowest)}

rows = {(r["group"], r["step"]): r for r in estimate}
cases = ("deepest", "central", "shallowest")
for group, values in start.items():
    mine = {s: r for (g, s), r in rows.items() if g == group}
    # the tenths take the shared rule's split of the fifth's missed debt (inequality/tenth_debt.md)
    owed = missed if group == "0-20%" else [-v for v in tenth_debt_step.wanted(estimate)[group]]
    for i, case in enumerate(cases):
        want = values[i] - pension[i] - owed[i] - arrears_step.per_household("estonia")[i]
        if abs(float(mine["Our estimate"][case]) - want) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: figures.csv gives {want:,.0f}, estimate.csv {mine['Our estimate'][case]}")
        added = sum(float(r[case]) for s, r in mine.items() if s != "Our estimate")
        if abs(added - float(mine["Our estimate"][case])) > 150:
            problems.append(f"{group} {case}: the steps add to {added:.0f}")

# the trace gives WID's share at the fitted home value, and its WID row is figures.csv's
trace = {r["variant"]: r for r in read("wid_trace.csv")}
if abs(float(trace["fitted to WID's share"]["poorest_tenth"]) - float(trace["WID 2017"]["poorest_tenth"])) > 0.002:
    problems.append("wid_trace.csv: the fitted row does not give WID's share")
for i in range(10):
    if abs(float(trace["WID 2017"][f"p{i}p{i + 1}"]) - fig("wid-data", f"p{i}p{i + 1}", "share of net wealth", "percent", 2017)) > 0.001:
        problems.append(f"wid_trace.csv: WID's percentile {i} is not the figure in figures.csv")

problems += arrears_step.check("estonia", estimate)  # unpaid tax, by the one rule for every country
problems += sole_trader_step.check("estonia", estimate)  # sole traders\' loans, shallow end only

problems += tenth_debt_step.check("estonia", estimate)  # the two tenths' missed debt

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "wid_trace.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
