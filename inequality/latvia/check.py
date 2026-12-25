"""Checks that the Latvian files hang together, rebuilding the estimate from figures.csv. Run: python inequality/latvia/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate, shares = read("figures.csv"), read("sources.csv"), read("estimate.csv"), read("wid.csv")
problems = []
index = {(r["table"], int(r["year"]), r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
fig = lambda table, group, item, measure, year=2023: index[(table, year, group, item, measure)]
dwa = lambda group, item, measure="euro thousand per household": fig("ECB DWA", group, item, measure)

mean = lambda group, item: 1000 * fig("LB table 15", group, item, "mean, thousand euro")
FIFTHS = ("0-20%", "20-40%", "40-60%", "60-80%", "80-100%")
holding = lambda group, item: fig("LB table 9", group, item, "percent holding") / 100
debt = lambda group: 1000 * fig("LB table 15", group, "total debt", "mean among the indebted, thousand euro") * holding(group, "total debt")
part = lambda group, item: debt(group) * fig("LB table 11", group, item, "share of debt, percent") / 100
net, assets = mean("0-20%", "net wealth"), mean("0-20%", "total assets")

# the tables agree with each other: the fifth's assets less its debts are its net wealth, and debt by type is holders times their mean
for group in FIFTHS:
    if abs(mean(group, "total assets") - debt(group) - mean(group, "net wealth")) > 250:
        problems.append(f"{group}: assets less debts are not the published net wealth")
for group in FIFTHS[:3]:
    by_holders = 1000 * fig("LB table 10A", group, "non-mortgage debt", "mean among the indebted, thousand euro") * holding(group, "non-mortgage debt")
    if abs(by_holders - part(group, "non-mortgage debt")) > 80:
        problems.append(f"{group}: non-mortgage debt differs between tables 10A and 11")

# pensions and valuables, as measured
pension_share = fig("LB table 8", "0-20%", "voluntary pensions and life insurance", "share of assets, percent") / 100
pension = pension_share * assets

# debt the survey misses: the accounts' poorest half less the survey's poorest half (fifths one, two and half of three)
half = lambda item: (part("0-20%", item) + part("20-40%", item) + part("40-60%", item) / 2) / 2.5
missed = max(0.0, 1000 * dwa("B50", "F4X") - half("non-mortgage debt"))
if missed or 1000 * dwa("B50", "F4X") > part("all", "non-mortgage debt"):
    problems.append("the accounts now hold more non-mortgage debt than the survey: the estimate adds none")

p10, p20 = (1000 * fig("ECB tables", "all", f"net wealth, p{p}", "thousand euro") for p in (10, 20))
lowest, highest = 2 * net - p20, min(2 * net - p10, p10)
middle = (lowest + highest) / 2
start = {"0-20%": (net, net, net), "0-10%": (lowest, middle, highest), "10-20%": (2 * net - highest, 2 * net - middle, 2 * net - lowest)}

rows = {(r["group"], r["step"]): r for r in estimate}
cases = ("deepest", "central", "shallowest")
for group, values in start.items():
    mine = {s: r for (g, s), r in rows.items() if g == group}
    for i, case in enumerate(cases):
        want = values[i] - pension - missed - arrears_step.per_household("latvia")[i]
        if abs(float(mine["Our estimate"][case]) - want) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: figures.csv gives {want:,.0f}, estimate.csv {mine['Our estimate'][case]}")
        added = sum(float(r[case]) for s, r in mine.items() if s != "Our estimate")
        if abs(added - float(mine["Our estimate"][case])) > 1:
            problems.append(f"{group} {case}: the steps add to {added:.0f}")

# the unpaid-tax rule's inputs are the figures here
arrears = next(r for r in arrears_step.rows() if r["country"] == "latvia")
vid = lambda item: fig("VID 2026", "all debtors", item, "million euro", 2026)
if abs(1000 * float(arrears["billion"]) - fig("tv3.lv 2026", "individuals", "tax debt", "million euro", 2026)) > 0.05:
    problems.append("arrears.csv: the amount is not the figure in figures.csv")
if abs(float(arrears["written_off_share"]) - (vid("realistically uncollectable") + vid("suspended, debtor insolvent")) / vid("total")) > 0.001:
    problems.append("arrears.csv: the share taken off is not the service's two categories over its total")
if abs(1000 * float(arrears["households_million"]) - fig("Eurostat", "all", "households", "thousand", 2025)) > 0.5:
    problems.append("arrears.csv: the household count is not the figure in figures.csv")

# the trace gives WID's share at the fitted home value, and its WID row is figures.csv's
trace = {r["variant"]: r for r in read("wid_trace.csv")}
if abs(float(trace["fitted to WID's share"]["poorest_tenth"]) - float(trace["WID 2017"]["poorest_tenth"])) > 0.002:
    problems.append("wid_trace.csv: the fitted row does not give WID's share")
for i in range(10):
    if abs(float(trace["WID 2017"][f"p{i}p{i + 1}"]) - fig("wid-data", f"p{i}p{i + 1}", "share of net wealth", "percent", 2017)) > 0.001:
        problems.append(f"wid_trace.csv: WID's percentile {i} is not the figure in figures.csv")

# 2014 to 2017 are marked as data, and later years carry 2017 forward
wid = {(r["group"], int(r["year"])): (float(r["share_pct"]), r["wid_quality"]) for r in shares}
if {y for (g, y), (_, q) in wid.items() if q != "0"} != {2014, 2015, 2016, 2017}:
    problems.append("wid.csv: the data years are not 2014 to 2017")
for group in ("p0p10", "p0p50", "p90p100"):
    if abs(wid[(group, 2025)][0] - wid[(group, 2017)][0]) > 0.5:
        problems.append(f"{group}: 2025 is not 2017 carried forward")

problems += arrears_step.check("latvia", estimate)  # unpaid tax, by the one rule for every country

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "wid_trace.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(shares)} WID values")
raise SystemExit(1 if problems else 0)
