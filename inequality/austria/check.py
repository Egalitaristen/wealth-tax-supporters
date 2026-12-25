"""Checks that the Austrian files hang together. Run: python inequality/austria/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
problems = []
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402
import sole_trader_step  # noqa: E402
import wid_scaling_austria as sim  # noqa: E402


def total(item):
    """The all-household mean of an item, from the ten tenths read off the 2023 chart."""
    values = [float(r["value"]) for r in figures if r["item"] == item and r["measure"] == "euro, mean, read from chart"]
    return sum(values) / 10 if len(values) == 10 else float("nan")


held = lambda item: (lambda v: v["percent holding"] * v["euro, mean among holders"] / 100)(
    {r["measure"]: float(r["value"]) for r in figures if r["item"] == item and r["table"] == "OeNB HFCS 2023"})
# the chart readings must give back the report's own totals
for item, expected, slack in (("net wealth", 336000, 0.02), ("secured debt", held("secured debt"), 0.02), ("unsecured debt", held("unsecured debt"), 0.1)):
    if not abs(total(item) / expected - 1) <= slack:
        problems.append(f"chart {item}: the tenths average {total(item):.0f}, the report has {expected:.0f}")

printed = [float(r["value"]) for r in figures if r["table"] == "OeNB HFCS 2021" and r["measure"] == "euro, mean"]
if len(printed) != 10 or abs(sum(printed) / 10 - 293000) > 1500:
    problems.append("the 2021 tenths do not average the report's mean")

for tenth in {r["tenth"] for r in estimate}:
    rows = {r["step"]: r for r in estimate if r["tenth"] == tenth}
    for case in ("deepest", "central", "shallowest"):
        added = sum(float(r[case]) for s, r in rows.items() if s != "Our estimate")
        if abs(added - float(rows["Our estimate"][case])) > 150:  # steps are rounded to the hundred
            problems.append(f"{tenth} {case}: the steps add to {added:.0f}")

# the accounts' groups add up to their total
loans = {r["group"]: float(r["value"]) for r in figures
         if r["table"] == "ECB DWA" and r["year"] == "2023-Q4" and r["item"] == "F4X L" and r["measure"] == "EUR"}
if abs(sum(loans[g] for g in ("B50", "D6", "D7", "D8", "D9", "D10")) / loans["_Z"] - 1) > 0.001:
    problems.append("the accounts' groups do not add to their non-mortgage loans")

# the numbers typed into the simulation are the ones in figures.csv
chart = [float(r["value"]) for r in figures if r["item"] == "net wealth" and r["measure"] == "euro, mean, read from chart"]
if sim.SURVEY_TENTHS != chart[:5]:
    problems.append(f"the simulation's survey tenths {sim.SURVEY_TENTHS} are not the figures' {chart[:5]}")
wid = {(r["item"], r["group"]): float(r["value"]) for r in figures if r["table"] == "wid-data" and r["year"] == "2023"}
for name, key in (("WID_DEBT", "average household debt per adult"), ("WID_FINANCIAL", "average financial assets per adult"),
                  ("WID_NET", "average net wealth per adult")):
    if getattr(sim, name) != wid[(key, "p0p100")]:
        problems.append(f"the simulation's {name} is not the figure in figures.csv")
medians = {r["item"]: float(r["value"]) * 1000 for r in figures
           if r["table"] == "ECB tables 2017" and r["measure"] == "thousand euro, median among holders"}
for name, item in (("home", "main residence"), ("vehicles", "vehicles"), ("other property", "other property"), ("business", "business"),
                   ("financial", "financial assets"), ("unsecured", "non-mortgage debt")):
    if abs(sim.ITEMS_2017[name][1] - medians[item]) > 1:
        problems.append(f"2017: the simulation's {name} median is not the table's")
for i, value in enumerate(sim.WID_PERCENTILES_2017):
    if not any(r["table"] == "wid-data" and r["group"] == f"p{i}p{i + 1}" and float(r["value"]) == value for r in figures):
        problems.append(f"the simulation's WID percentile {i} is not in figures.csv")
runs = read("wid_scaling.csv")
if len(runs) != 3 * (len(sim.VARIANTS) + len(sim.VARIANTS_2017)) + 2:
    problems.append("wid_scaling.csv is not a full run")

# the trace gives WID's share at the fitted home value
trace = {r["variant"]: r for r in read("wid_trace.csv")}
if abs(float(trace["fitted to WID's share"]["poorest_tenth"]) - float(trace["WID 2017"]["poorest_tenth"])) > 0.002:
    problems.append("wid_trace.csv: the fitted row does not give WID's share")

problems += arrears_step.check("austria", estimate)  # unpaid tax, by the one rule for every country
problems += sole_trader_step.check("austria", estimate)  # sole traders\' loans, shallow end only

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "wid_scaling.csv", "wid_trace.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
