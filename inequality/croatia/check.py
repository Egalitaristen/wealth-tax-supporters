"""Checks that the Croatian files hang together, rebuilding the estimate from figures.csv. Run: python inequality/croatia/check.py"""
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
dwa = lambda group, item, measure="euro thousand per household": fig("ECB DWA", group, item, measure)

hnb = lambda group, item, measure: fig("HNB 2023", group, item, measure)
held = lambda group, item: hnb(group, item, "percent holding") / 100
total = lambda group, item: 1000 * hnb(group, item, "mean among holders, thousand euro") * held(group, item)  # over every household of the group
FIFTHS = ("0-20%", "20-40%", "40-60%")
net = 1000 * hnb("0-20%", "net wealth", "mean, thousand euro")

# the tables' means are over holders: times the share holding, assets less debts give the published net wealth
for group in ("all", *FIFTHS):
    built = total(group, "real assets") + total(group, "financial assets") - total(group, "total debt")
    if abs(built - 1000 * hnb(group, "net wealth", "mean, thousand euro")) > 300:
        problems.append(f"{group}: assets less debts are not the published net wealth")


def unsecured(group):
    """Non-mortgage debt per household, checked two ways: share of all debt, and holders times their mean."""
    by_share = total(group, "total debt") * hnb(group, "non-mortgage debt", "share of debt, percent") / 100
    by_holders = 1000 * hnb(group, "non-mortgage debt", "mean among holders, thousand euro") * held(group, "non-mortgage debt")
    if abs(by_share - by_holders) > 80:
        problems.append(f"{group}: non-mortgage debt differs between tables 11, 13 and 14")
    return by_share


# pensions and valuables: the fifth's financial assets, all but deposits (deep) or the all-household pension share (shallow)
financial, real = total("0-20%", "financial assets"), total("0-20%", "real assets")
deposits = hnb("0-20%", "deposits", "share of financial assets, percent") / 100
pensions = hnb("all", "voluntary pensions and life insurance", "share of financial assets, percent") / 100
valuables = real * fig("ECB tables", "all", "valuables", "share of real assets, percent") / 100
deep, shallow = financial * (1 - deposits) + valuables, financial * pensions + valuables
pension = (deep, (deep + shallow) / 2, shallow)

# debt the survey misses: the accounts' poorest half less the survey's (fifths one, two and half of three)
half = (unsecured("0-20%") + unsecured("20-40%") + unsecured("40-60%") / 2) / 2.5
gap = 1000 * dwa("B50", "F4X") - half
if gap < 0:
    problems.append("the gap to the accounts is negative")
missed = (gap * 0.5 / 0.2, (gap + gap * 0.5 / 0.2) / 2, gap)

p10, p20 = (1000 * fig("ECB tables", "all", f"net wealth, p{p}", "thousand euro") for p in (10, 20))
lowest, highest = 2 * net - p20, min(2 * net - p10, p10)
middle = (lowest + highest) / 2
start = {"0-20%": (net, net, net), "0-10%": (lowest, middle, highest), "10-20%": (2 * net - highest, 2 * net - middle, 2 * net - lowest)}

rows = {(r["group"], r["step"]): r for r in estimate}
cases = ("deepest", "central", "shallowest")
for group, values in start.items():
    mine = {s: r for (g, s), r in rows.items() if g == group}
    # the tenths take the shared rule's split of the fifth's missed debt (inequality/tenth_debt.md)
    owed = missed if group == "0-20%" else [-v for v in tenth_debt_step.wanted(estimate)[group]]
    for i, case in enumerate(cases):
        want = values[i] - pension[i] - owed[i] - arrears_step.per_household("croatia")[i]
        want += sole_trader_step.removed("croatia", estimate)[group] if case == "shallowest" else 0
        if abs(float(mine["Our estimate"][case]) - want) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: figures.csv gives {want:,.0f}, estimate.csv {mine['Our estimate'][case]}")
        added = sum(float(r[case]) for s, r in mine.items() if s != "Our estimate")
        if abs(added - float(mine["Our estimate"][case])) > 1:
            problems.append(f"{group} {case}: the steps add to {added:.0f}")

# the unpaid-tax rule's inputs are the figures here
arrears = next(r for r in arrears_step.rows() if r["country"] == "croatia")
listed = sum(fig("PU 2026", g, "tax and contribution debt on the list", "million euro", 2026) for g in ("citizens", "sole traders"))
if abs(1000 * float(arrears["billion"]) - listed) > 0.1:
    problems.append("arrears.csv: the amount is not citizens' plus sole traders' on the list")
if abs(1000 * float(arrears["households_million"]) - fig("Eurostat", "all", "households", "thousand", 2025)) > 0.5:
    problems.append("arrears.csv: the household count is not the figure in figures.csv")

# the trace gives WID's share at the fitted home value, and its WID row is figures.csv's
trace = {r["variant"]: r for r in read("wid_trace.csv")}
if abs(float(trace["fitted to WID's share"]["poorest_tenth"]) - float(trace["WID 2017"]["poorest_tenth"])) > 0.002:
    problems.append("wid_trace.csv: the fitted row does not give WID's share")
for i in range(10):
    if abs(float(trace["WID 2017"][f"p{i}p{i + 1}"]) - fig("wid-data", f"p{i}p{i + 1}", "share of net wealth", "percent", 2017)) > 0.001:
        problems.append(f"wid_trace.csv: WID's percentile {i} is not the figure in figures.csv")

# the finding: 2017 alone is marked as data, and the other years sit with the countries that have no survey
wid = {(r["group"], int(r["year"])): (float(r["share_pct"]), r["wid_quality"]) for r in shares}
if {y for (g, y), (_, q) in wid.items() if q != "0"} != {2017}:
    problems.append("wid.csv: a year other than 2017 is marked as data")
for group in ("p0p10", "p0p50"):
    for country in ("Bulgaria", "Romania"):
        if abs(wid[(group, 2025)][0] - fig("wid-data", group, f"share of net wealth, {country}", "percent", 2025)) > 0.2:
            problems.append(f"{group}: Croatia 2025 is not within 0.2 of {country}")

problems += arrears_step.check("croatia", estimate)  # unpaid tax, by the one rule for every country
problems += sole_trader_step.check("croatia", estimate)  # sole traders\' loans, shallow end only

problems += tenth_debt_step.check("croatia", estimate)  # the two tenths' missed debt

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "wid_trace.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(shares)} WID values")
raise SystemExit(1 if problems else 0)
