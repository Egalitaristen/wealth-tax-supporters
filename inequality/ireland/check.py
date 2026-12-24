"""Checks that the Irish files hang together. Run: python inequality/ireland/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402
import wid_scaling_ireland as sim  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate, shares = read("figures.csv"), read("sources.csv"), read("estimate.csv"), read("wid.csv")
problems = []
index = {(r["table"], r["year"], r["group"], r["item"], r["measure"]): r["value"] for r in figures}
fig = lambda *key: float(index[key])
near = lambda name, got, want, within: abs(got - want) <= within or problems.append(f"{name}: {got:.0f}, the sources give {want:.0f}")

rows = {(r["group"], r["step"]): r for r in estimate}
CASES = ("deepest", "central", "shallowest")
for group in {r["group"] for r in estimate}:
    mine = {s: r for (g, s), r in rows.items() if g == group}
    for case in CASES:
        near(f"{group} {case}", sum(float(r[case]) for s, r in mine.items() if s != "Our estimate"), float(mine["Our estimate"][case]), 1)

# the two tenths follow from the office's wealth curve and average net wealth
mean = fig("CSO HFC2036", "2023", "all", "Mean net wealth", "Euro")
curve = lambda point: fig("CSO HFC2057", "2023", point, "Cumulative Wealth", "%") / 100
published = "Published by the statistics office"
near("poorest tenth from the curve", float(rows[("0-10%", published)]["central"]), curve("10th percentile") * mean * 10, 100)
near("second tenth from the curve", float(rows[("10-20%", published)]["central"]), (curve("20th percentile") - curve("10th percentile")) * mean * 10, 100)

# valuables and pensions, recomputed
pensions = fig("ECB tables", "2023", "all", "voluntary pensions and life insurance in financial assets", "percent") / 100
gross = lambda tenth: fig("CSO HFC2055", "2023", tenth, "Mean Gross Wealth", "Euro")
part = lambda tenth, item: fig("CSO HFC2059", "2023", tenth, item, "Contribution to gross wealth, %") / 100
for group, tenth in (("0-10%", "1st decile"), ("10-20%", "2nd decile")):
    valuables = gross(tenth) * part(tenth, "Valuables (jewellery, electronics, works of art, antiques)")
    held = gross(tenth) * part(tenth, "Any financial asset") * pensions
    for case, share in zip(CASES, (1, 0.5, 0)):
        near(f"{group} pensions and valuables, {case}", -float(rows[(group, "Voluntary pensions, life insurance and valuables removed")][case]),
             valuables + share * held, 60)

# the deep case's missed debt: the accounts' gap over the survey, all on the poorest fifth
accounts = -sum(fig("ECB DWA", q, "B50", "F4X L", "EUR_R_NH") for q in ("2023-Q3", "2023-Q4")) / 2 * 1000
survey = (fig("ECB tables", "2023", "indebted", "mean debt", "thousand euro") * 1000 * fig("ECB tables", "2023", "all", "households with debt", "percent") / 100
          * fig("ECB tables", "2023", "all", "non-mortgage debt in all debt", "percent") / 100)
for group in ("0-10%", "10-20%"):
    near(f"{group} missed debt, deep", -float(rows[(group, "Debt the survey misses")]["deepest"]), (accounts - survey) * 0.5 / 0.2, 60)

# the numbers typed into the simulation are the ones in figures.csv
y = sim.Y
g = lambda item, measure, group="all": fig("ECB tables 2017", "2018", group, item, measure)
for name, item in (("owners", "main residence"), ("mortgaged", "home mortgage"), ("owe_unsecured", "non-mortgage debt")):
    near(f"simulation {name}", y[name], g(item, "percent holding"), 0.05)
for name, item in (("financial", "financial assets"), ("home", "main residence"), ("car", "vehicles"), ("property", "other property"),
                   ("business", "business"), ("unsecured", "non-mortgage debt")):
    near(f"simulation {name} median", y[name][0], 1000 * g(item, "thousand euro, median among holders"), 0.5)
near("simulation mean debt", y["survey_debt"], 1000 * (g("mean total assets", "thousand euro") - g("mean net wealth", "thousand euro")), 100)
near("simulation poorest fifth", y["fifth1"], 1000 * g("net wealth, mean", "thousand euro", "0-20%"), 0)
near("simulation poorest tenth", y["tenth1"], fig("CSO HFC2057", "2018", "10th percentile", "Cumulative Wealth", "%") / 100
     * fig("CSO HFC2036", "2018", "all", "Mean net wealth", "Euro") * 10, 100)
wid = lambda group, year: fig("wid-data", str(year), group, "average net wealth per adult", "euro")
near("simulation WID average", y["wid_net"], wid("p0p100", 2018), 0)
for i, value in enumerate(y["wid_percentiles"]):
    near(f"simulation WID percentile {i}", value, wid(f"p{i}p{i + 1}", 2018), 0)
accounts_2018 = lambda item: fig("ECB DWA", "2018-Q4", "_Z", item, "EUR_R_NH") * 1000
near("accounts' debt per household, 2018", y["accounts_debt"], -accounts_2018("F_NNA L"), 100)
near("accounts' financial assets per household, 2018", y["accounts_financial"],
     accounts_2018("F_NNA A") - accounts_2018("NUN A") - accounts_2018("NUB A"), 200)
if len(read("wid_scaling.csv")) != len(sim.VARIANTS) + 1:
    problems.append("wid_scaling.csv is not a full run")

# WID's shares agree with its averages
for r in shares:
    size = {"p0p10": 0.1, "p10p20": 0.1, "p0p50": 0.5, "p90p100": 0.1}[r["group"]]
    implied = 100 * size * wid(r["group"], r["year"]) / wid("p0p100", r["year"])
    if abs(implied - float(r["share_pct"])) > 0.02:
        problems.append(f"WID {r['group']} {r['year']}: share {r['share_pct']} but the averages give {implied:.2f}")

# the trace: the fitted row gives WID's share, and the published dwellings total comes close without any fitting
trace = {r["variant"]: float(r["poorest_tenth"]) for r in read("wid_trace.csv")}
if abs(trace["fitted to WID's share"] - trace["WID 2018"]) > 0.002:
    problems.append("wid_trace.csv: the fitted row does not give WID's share")
for name in ("homes scaled to dwellings without land", "published loan spread, homes without land"):
    if abs(trace[name] - trace["WID 2018"]) > 0.06:
        problems.append(f"wid_trace.csv: {name} no longer comes close to WID")
# the dwellings ratio in the trace is the two published totals
homes = -0 + fig("ECB DWA", "2018-Q4", "_Z", "NUN A", "EUR")
near("homes with land in the accounts, million", 537100, homes, 100)
near("dwellings without land, million", 257322, fig("CSO capital stock", "2018", "all", "dwellings, excluding land", "million euro"), 0)

problems += arrears_step.check("ireland", estimate)  # unpaid tax, by the one rule for every country
known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "wid_scaling.csv", "wid_trace.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(shares)} WID values")
raise SystemExit(1 if problems else 0)
