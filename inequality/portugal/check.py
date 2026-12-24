"""Checks that the Portuguese files hang together. Run: python inequality/portugal/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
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
survey = lambda group, item, measure: fig("ISFF 2024", group, item, measure)
median = "thousand euro, median among holders"
for name, value in (("OWNERS", survey("all", "main residence", "percent holding")), ("MORTGAGED", survey("all", "home mortgage", "percent holding")),
                    ("RENTERS_WITH_CAR", survey("0-20%", "vehicles", "percent holding")),
                    ("SURVEY_NET", survey("all", "net wealth, mean", "thousand euro") * 1000),
                    ("SURVEY_DEBT", round(fig("ECB tables", "indebted", "mean debt", "thousand euro") * fig("ECB tables", "all", "households with debt", "percent"), -1) * 10),
                    ("SURVEY_FINANCIAL", round(fig("ECB tables", "all", "mean total assets", "thousand euro") * survey("all", "financial assets", "share of assets, percent") / 100, 1) * 1000),
                    ("WID_DEBT", fig("wid-data", "p0p100", "average household debt per adult", "euro", "2024")),
                    ("WID_FINANCIAL", fig("wid-data", "p0p100", "average financial assets per adult", "euro", "2024")),
                    ("WID_NET", fig("wid-data", "p0p100", "average net wealth per adult", "euro", "2024"))):
    if abs(getattr(sim, name) - value) > 0.002 * value:
        problems.append(f"the simulation's {name} is {getattr(sim, name)}, figures.csv gives {value}")
for name, group, item in (("FINANCIAL", "all", "all financial assets"), ("HOME", "all", "main residence"), ("CAR", "all", "vehicles"),
                          ("PROPERTY", "all", "other property"), ("BUSINESS", "all", "business"), ("RENTER_CAR", "0-20%", "vehicles")):
    if getattr(sim, name)[0] != round(survey(group, item, median) * 1000):
        problems.append(f"the simulation's {name} median is not the survey's")
if len(read("wid_scaling.csv")) != 3 * len(sim.VARIANTS) + 2:
    problems.append("wid_scaling.csv is not a full run")

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "wid_scaling.csv", "split_check.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
