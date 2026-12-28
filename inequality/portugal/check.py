"""Checks that the Portuguese files hang together. Run: python inequality/portugal/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402
import tenth_debt_step  # noqa: E402
import sole_trader_step  # noqa: E402
import wid_scaling_portugal as sim  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
problems = []
fig = lambda table, group, item, measure, year=None: next(float(r["value"]) for r in figures if (r["table"], r["group"], r["item"], r["measure"])
                                                          == (table, group, item, measure) and year in (None, r["year"]))

rows = {(r["group"], r["step"]): r for r in estimate}
for group in {r["group"] for r in estimate}:
    mine = {s: r for (g, s), r in rows.items() if g == group}
    for case in ("deepest", "central", "shallowest"):
        added = sum(float(r[case]) for s, r in mine.items() if s != "Our estimate")
        if abs(added - float(mine["Our estimate"][case])) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: the steps add to {added:.0f}")

# the two modelled tenths average the published fifth
model = "Modelled from the survey's limits"
tenths = sum(float(rows[(g, model)]["central"]) for g in ("0-10%", "10-20%")) / 2
if abs(tenths - float(rows[("0-20%", "Published by the survey")]["central"])) > 100:
    problems.append(f"the two tenths average {tenths:.0f}, not the published fifth")

# the accounts' groups add up to their total
loans = sum(fig("ECB DWA", g, "F4X L", "EUR") for g in ("B50", "D6", "D7", "D8", "D9", "D10"))
if abs(loans / fig("ECB DWA", "_Z", "F4X L", "EUR") - 1) > 0.001:
    problems.append("the accounts' groups do not add to their non-mortgage loans")

# the numbers typed into the simulation are the ones in figures.csv
new = sim.YEARS[2024]
survey = lambda group, item, measure: fig("ISFF 2024", group, item, measure)
median = "thousand euro, median among holders"
for name, value in (("owners", survey("all", "main residence", "percent holding")), ("mortgaged", survey("all", "home mortgage", "percent holding")),
                    ("renters_with_car", survey("0-20%", "vehicles", "percent holding")),
                    ("survey_net", survey("all", "net wealth, mean", "thousand euro") * 1000),
                    ("survey_debt", round(fig("ECB tables", "indebted", "mean debt", "thousand euro") * fig("ECB tables", "all", "households with debt", "percent"), -1) * 10),
                    ("survey_financial", round(fig("ECB tables", "all", "mean total assets", "thousand euro") * survey("all", "financial assets", "share of assets, percent") / 100, 1) * 1000),
                    ):
    if abs(new[name] - value) > 0.002 * value:
        problems.append(f"the simulation's {name} is {new[name]}, figures.csv gives {value}")
for name, group, item in (("financial", "all", "all financial assets"), ("home", "all", "main residence"), ("car", "all", "vehicles"),
                          ("property", "all", "other property"), ("business", "all", "business"), ("renter_car", "0-20%", "vehicles")):
    if new[name][0] != round(survey(group, item, median) * 1000):
        problems.append(f"the simulation's {name} median is not the survey's")
old = sim.YEARS[2017]
g17 = lambda item, measure: fig("ECB tables 2017", "all", item, measure)
for name, item in (("home", "main residence"), ("car", "vehicles"), ("property", "other property"), ("business", "business"),
                   ("financial", "financial assets"), ("unsecured", "non-mortgage debt")):
    if abs(old[name][0] - 1000 * g17(item, "thousand euro, median among holders")) > 1:
        problems.append(f"2017: the simulation's {name} median is not the table's")
for name, item in (("owners", "main residence"), ("mortgaged", "home mortgage"), ("owe_unsecured", "non-mortgage debt")):
    if old[name] != g17(item, "percent holding"):
        problems.append(f"2017: the simulation's {name} is not the table's")
if old["survey_debt"] != round(1000 * fig("ECB tables 2017", "indebted", "mean debt", "thousand euro") * g17("households with debt", "percent") / 100, -2):
    problems.append("2017: the simulation's mean debt is not the table's")
for name, item in (("wid_debt", "average household debt per adult"), ("wid_financial", "average financial assets per adult"),
                   ("wid_net", "average net wealth per adult")):
    if old[name] != fig("wid-data", "p0p100", item, "euro", "2017"):
        problems.append(f"2017: the simulation's {name} is not the figure in figures.csv")
for i, value in enumerate(old["wid_percentiles"]):
    if fig("wid-data", f"p{i}p{i + 1}", "average net wealth per adult", "euro", "2017") != value:
        problems.append(f"2017: the simulation's WID percentile {i} is not the figure in figures.csv")
if len(read("wid_scaling.csv")) != len(sim.YEARS) * (len(sim.VARIANTS) + 1):
    problems.append("wid_scaling.csv is not a full run")

# the trace gives WID's share at the fitted home value
trace = {r["variant"]: r for r in read("wid_trace.csv")}
if abs(float(trace["fitted to WID's share"]["poorest_tenth"]) - float(trace["WID 2017"]["poorest_tenth"])) > 0.002:
    problems.append("wid_trace.csv: the fitted row does not give WID's share")

problems += arrears_step.check("portugal", estimate)  # unpaid tax, by the one rule for every country
problems += sole_trader_step.check("portugal", estimate)  # sole traders\' loans, shallow end only

problems += tenth_debt_step.check("portugal", estimate)  # the two tenths' missed debt

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "wid_scaling.csv", "wid_trace.csv", "split_check.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
