"""Checks that the Slovak files hang together, rebuilding the estimate from figures.csv. Run: python inequality/slovakia/check.py"""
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
survey = 1000 * fig("ECB tables", "indebted", "total debt, mean", "thousand euro") * fig("NBS tables", "all", "households with debt", "percent") / 100 \
    * fig("NBS tables", "all", "non-mortgage debt", "share of debt, percent") / 100
gap = 1000 * fig("ECB DWA", "B50", "F4X", "euro thousand per household") - survey
if gap < 0:
    problems.append("the gap to the accounts is negative")
missed = (gap * 0.5 / 0.2, (gap + gap * 0.5 / 0.2) / 2, gap)

# the poorest tenth: the middle of what the fifth's average and the percentiles allow
p10, p20 = (1000 * ecb(f"net wealth, p{p}", "thousand euro") for p in (10, 20))
lowest, highest = 2 * net - p20, min(2 * net - p10, p10)
middle = (lowest + highest) / 2
start = {"0-20%": (net, net, net), "0-10%": (lowest, middle, highest), "10-20%": (2 * net - highest, 2 * net - middle, 2 * net - lowest)}

rows = {(r["group"], r["step"]): r for r in estimate}
cases = ("deepest", "central", "shallowest")
pension_step = "Voluntary pensions, life insurance and valuables removed"
for group, values in start.items():
    mine = {s: r for (g, s), r in rows.items() if g == group}
    # the tenths take the shared rule's split of the fifth's missed debt (inequality/tenth_debt.md)
    owed = missed if group == "0-20%" else [-v for v in tenth_debt_step.wanted(estimate)[group]]
    for i, case in enumerate(cases):
        pension = -float(mine[pension_step][case])  # an assumption: no average is published for the fifth
        if not 0 <= pension <= 1500:
            problems.append(f"{group} {case}: the pension step is {pension:.0f}")
        want = values[i] - pension - owed[i] - arrears_step.per_household("slovakia")[i]
        want += sole_trader_step.removed("slovakia", estimate)[group] if case == "shallowest" else 0
        if abs(float(mine["Our estimate"][case]) - want) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: figures.csv gives {want:,.0f}, estimate.csv {mine['Our estimate'][case]}")
        added = sum(float(r[case]) for s, r in mine.items() if s != "Our estimate")
        if abs(added - float(mine["Our estimate"][case])) > 1:
            problems.append(f"{group} {case}: the steps add to {added:.0f}")

# the unpaid-tax rule's inputs are the figures
households = 1000 * fig("Eurostat", "all", "households", "thousand")
mine = {r["what"]: r for r in arrears_step.rows() if r["country"] == "slovakia"}
tax = sum(fig("NKU audit", f"individuals {w} the commercial register", "tax arrears", "million euro", 2020) for w in ("not in", "in"))
social = fig("Social Insurance", "all", "receivables", "million euro") - fig("Social Insurance", "healthcare facilities", "receivables not enforced", "million euro") \
    - fig("Social Insurance", "EU states", "unemployment claims", "million euro")
others = sum(fig("UDZS report", k, "receivables, gross", "million euro") * fig("UDZS report", k, "overdue", "percent of receivables") / 100 for k in ("VsZP", "Union"))
dovera = fig("Zdravotnicky dennik", "Dovera, self-payers and self-employed", "health premium debt", "million euro")
for what, want in (("tax", tax), ("social security", social), ("health insurance premiums, Dovera", dovera),
                   ("health insurance premiums, VsZP and Union", others)):
    if abs(1000 * float(mine[what]["billion"]) - want) > 0.01:
        problems.append(f"arrears.csv: {what} is not the figure in figures.csv ({want:,.3f}m)")
if len(mine) != 4 or any(abs(1e6 * float(r["households_million"]) - households) > 500 for r in mine.values()):
    problems.append("arrears.csv: the rows or their household counts do not match")

# the check on WID
old = lambda item, unit="thousand euro": fig("ECB tables 2017", "all", item, unit, 2017)
wid = fig("wid-data", "p0p10", "share of net wealth", "percent", 2017)
needed = -wid / 100 * old("net wealth, mean") * 10 / (old("households below zero", "percent") / 10)  # thousand euro, on those below zero
if not 170 < needed < 185:
    problems.append(f"differences.md: those below zero would have to owe {needed:,.0f} thousand")
allowed = (2 * old("poorest fifth, net wealth, mean") - old("net wealth, p20")) * 0.1 / old("net wealth, mean") * 100
if abs(allowed + 0.7) > 0.05:
    problems.append(f"differences.md: the survey's limit is {allowed:.2f}%")
ours = float(rows[("0-10%", "Our estimate")]["central"]) * 0.1 / (1000 * ecb("net wealth, mean", "thousand euro")) * 100
if abs(ours + 0.24) > 0.01:
    problems.append(f"differences.md: our central share is {ours:.2f}%")

trace = {r["variant"]: r for r in read("wid_trace.csv")}
if abs(float(trace["fitted to WID's share"]["poorest_tenth"]) - float(trace["WID 2017"]["poorest_tenth"])) > 0.002:
    problems.append("wid_trace.csv: the fitted row does not give WID's share")
for i in range(10):
    if abs(float(trace["WID 2017"][f"p{i}p{i + 1}"]) - fig("wid-data", f"p{i}p{i + 1}", "share of net wealth", "percent", 2017)) > 0.001:
        problems.append(f"wid_trace.csv: WID's percentile {i} is not the figure in figures.csv")
quality = {(r["group"], int(r["year"])): r["wid_quality"] for r in shares}
if {y for (g, y), q in quality.items() if q != "0"} != set(range(2010, 2018)):
    problems.append("wid.csv: the data years are not 2010 to 2017")

problems += arrears_step.check("slovakia", estimate)  # unpaid tax, by the one rule for every country
problems += sole_trader_step.check("slovakia", estimate)  # sole traders\' loans, shallow end only

problems += tenth_debt_step.check("slovakia", estimate)  # the two tenths' missed debt

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "wid_trace.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(shares)} WID values")
raise SystemExit(1 if problems else 0)
