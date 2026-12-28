"""Checks that the Greek files hang together. Run: python inequality/greece/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402
import tenth_debt_step  # noqa: E402
import sole_trader_step  # noqa: E402
import wid_scaling_greece as sim  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate, shares = read("figures.csv"), read("sources.csv"), read("estimate.csv"), read("wid.csv")
problems = []
index = {(r["table"], r["year"], r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
fig = lambda *key: index[key]
near = lambda name, got, want, within: abs(got - want) <= within or problems.append(f"{name}: {got:.0f}, the sources give {want:.0f}")

rows = {(r["group"], r["step"]): r for r in estimate}
CASES = ("deepest", "central", "shallowest")
for group in {r["group"] for r in estimate}:
    mine = {s: r for (g, s), r in rows.items() if g == group}
    for case in CASES:
        near(f"{group} {case}", sum(float(r[case]) for s, r in mine.items() if s != "Our estimate"), float(mine["Our estimate"][case]), 1)

# the two modelled tenths average the published fifth
model = "Modelled from the survey's limits"
tenths = sum(float(rows[(g, model)]["central"]) for g in ("0-10%", "10-20%")) / 2
near("the two tenths' average", tenths, float(rows[("0-20%", "Published by the survey")]["central"]), 100)

# the accounts' groups add up to their total
dwa = lambda group, item, measure="EUR": fig("ECB DWA", "2025-Q2", group, item, measure)
loans = sum(dwa(g, "F4X L") for g in ("B50", "D6", "D7", "D8", "D9", "D10"))
near("the groups' non-mortgage loans", -loans, -dwa("_Z", "F4X L"), 1)

# the bank-debt step, recomputed, and the inputs of the tax step
households = dwa("_Z", "F4X L") / dwa("_Z", "F4X L", "EUR_R_NH") * 1000
survey = lambda group, item, measure, table="ECB tables", year="2025": fig(table, year, group, item, measure)
ours = (survey("indebted", "mean debt", "thousand euro") * 1000 * survey("all", "households with debt", "percent") / 100
        * survey("all", "non-mortgage debt in all debt", "percent") / 100)
gap = -dwa("B50", "F4X L", "EUR_R_NH") * 1000 - ours
pbo = lambda group, item, measure: fig("PBO 2026", "2026-10", group, item, measure)
small = (pbo("under 10,000", "share owed by individuals", "percent") / 100
         * sum(pbo(g, "overdue tax-office debt", "million euro") for g in ("under 50", "50-500", "500-10,000")))
self_employed = sum(float(r["value"]) for r in figures if r["table"] == "KEAO 2026" and r["group"].startswith(("self-employed", "farmers")))
tax, contributions = [r for r in arrears_step.rows() if r["country"] == "greece"]
near("arrears.csv tax, million", 1000 * float(tax["billion"]), pbo("individuals", "overdue tax-office debt", "million euro"), 10)
near("arrears.csv small debts, million", 1000 * float(tax["small_billion"]), small, 10)
near("arrears.csv contributions, million", 1000 * float(contributions["billion"]), self_employed / 1e6, 10)
near("arrears.csv households, thousand", 1000 * float(tax["households_million"]), households / 1000, 10)
debt = dict(shallowest=gap, deepest=gap * 0.5 / 0.2)
debt["central"] = (debt["shallowest"] + debt["deepest"]) / 2
for case in CASES:
    near(f"bank debt, {case}", -float(rows[("0-20%", "Bank and card debt the survey misses")][case]), debt[case], 60)

# the numbers typed into the simulation are the ones in figures.csv
for year, table in ((2025, "ECB tables"), (2018, "ECB tables 2017")):
    y, g = sim.YEARS[year], lambda item, measure, group="all": fig(table, str(year), group, item, measure)
    for name, item in (("owners", "main residence"), ("mortgaged", "any mortgage"), ("owe_unsecured", "non-mortgage debt")):
        near(f"{year} simulation {name}", y[name], g(item, "percent holding"), 0)
    for name, item in (("financial", "financial assets"), ("home", "main residence"), ("car", "vehicles"), ("property", "other property"),
                       ("business", "business"), ("unsecured", "non-mortgage debt")):
        near(f"{year} simulation {name} median", y[name][0], 1000 * g(item, "thousand euro, median among holders"), 0)
    near(f"{year} simulation mean debt", y["survey_debt"],
         10 * g("mean debt", "thousand euro", "indebted") * g("households with debt", "percent"), 100)
    near(f"{year} simulation poorest fifth", y["fifth1"], 1000 * g("net wealth, mean", "thousand euro", "0-20%"), 0)
old = sim.YEARS[2018]
wid = lambda group, item, year: fig("wid-data", str(year), group, item, "euro")
for name, item in (("wid_debt", "average household debt per adult"), ("wid_financial", "average financial assets per adult"),
                   ("wid_net", "average net wealth per adult")):
    near(f"2018 simulation {name}", old[name], wid("p0p100", item, 2018), 0)
for i, value in enumerate(old["wid_percentiles"]):
    near(f"2018 simulation WID percentile {i}", value, wid(f"p{i}p{i + 1}", "average net wealth per adult", 2018), 0)
if len(read("wid_scaling.csv")) != len(sim.YEARS) * (len(sim.VARIANTS) + 1):
    problems.append("wid_scaling.csv is not a full run")

# WID's shares agree with its averages, and the arithmetic quoted in differences.md holds
for r in shares:
    size = {"p0p10": 0.1, "p10p20": 0.1, "p0p50": 0.5, "p90p100": 0.1}[r["group"]]
    implied = 100 * size * wid(r["group"], "average net wealth per adult", r["year"]) / wid("p0p100", "average net wealth per adult", r["year"])
    if abs(implied - float(r["share_pct"])) > 0.02:
        problems.append(f"WID {r['group']} {r['year']}: share {r['share_pct']} but the averages give {implied:.2f}")
for year, percent in ((2018, 53), (2025, 88)):
    need = -10 * wid("p0p10", "average net wealth per adult", year) / wid("p0p100", "average household debt per adult", year)
    near(f"share of all debt the poorest tenth needs, {year}", need, percent, 0.5)

# the trace gives WID's share at the fitted home value
trace = {r["variant"]: r for r in read("wid_trace.csv")}
if abs(float(trace["fitted to WID's share"]["poorest_tenth"]) - float(trace["WID 2018"]["poorest_tenth"])) > 0.002:
    problems.append("wid_trace.csv: the fitted row does not give WID's share")

problems += arrears_step.check("greece", estimate)  # unpaid tax, by the one rule for every country
problems += sole_trader_step.check("greece", estimate)  # sole traders\' loans, shallow end only

problems += tenth_debt_step.check("greece", estimate)  # the two tenths' missed debt

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "wid_scaling.csv", "wid_trace.csv", "split_check.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(shares)} WID values")
raise SystemExit(1 if problems else 0)
