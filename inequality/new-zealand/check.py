"""Checks that New Zealand's files hang together, rebuilding the estimate from figures.csv. Run: python inequality/new-zealand/check.py"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
problems = []


def fig(table, group, item, measure):
    return next(float(r["value"]) for r in figures if (r["table"], r["group"], r["item"], r["measure"]) == (table, group, item, measure))


total = lambda item: fig("SN-csv", "0-20%", item, "total, NZD thousand")
households = fig("SN-csv", "all", "all households", "thousand households") * 1000
per_household = lambda item: total(item) * 1000 / (households / 5)

# the poorest fifth's assets less debts are its net worth, and its parts add up
if abs(total("total assets") - total("total liabilities") - total("net worth")) > 2:
    problems.append("the poorest fifth's assets less debts are not its net worth")
for whole, parts in (("total assets", ("non-financial assets", "financial assets")),
                     ("total liabilities", ("owner-occupied residence loans", "other real estate loans", "education loans", "other loans and liabilities"))):
    if abs(sum(total(p) for p in parts) - total(whole)) > total(whole) * 0.005:  # consumer durable loans are too small to be listed by fifth
        problems.append(f"the parts of {whole} do not add up")

# debt the survey misses: none, because the survey records more than the records do
survey = sum(fig("SN-csv", "all", i, "total, NZD thousand") for i in ("consumer durable loans", "other loans and liabilities")) / 1e6
if fig("NZH-RBNZ", "all", "consumer debt, banks and other lenders, May", "NZD billion") > survey:
    problems.append("lenders' consumer credit is above the survey's: there is a gap to add")
split = lambda group: fig("IR-loans-split", group, "student loans", "nominal balance at 30 September, NZD billion")
resident = fig("IR-loans", "all borrowers", "student loans", "nominal balance at 30 June, NZD million") * 1000 * split("New Zealand-based borrowers") / split("all borrowers")
if resident > fig("SN-csv", "all", "education loans", "total, NZD thousand"):
    problems.append("residents owe more student debt than the survey records: there is a gap to add")

net = per_household("net worth")
pension, goods = per_household("pension funds"), per_household("consumer durables, valuables and other non-financial assets")
p20 = fig("SN-workbook", "0-20%", "upper limit of the fifth", "net worth, NZD")
below = sum(fig("SN-csv", "all", i, "thousand households") for i in ("net worth below -100,000", "net worth -100,000 to 0")) * 1000 / households
p10 = (0.1 - below) / (0.2 - below) * p20
lowest, highest = 2 * net - p20, min(2 * net - p10, p10)
middle = (lowest + highest) / 2
start = {"0-20%": (net, net, net), "0-10%": (lowest, middle, highest), "10-20%": (2 * net - highest, 2 * net - middle, 2 * net - lowest)}

rows = {(r["group"], r["step"]): r for r in estimate}
cases = ("deepest", "central", "shallowest")
for group, values in start.items():
    mine = {s: r for (g, s), r in rows.items() if g == group}
    for i, (case, vehicles) in enumerate(zip(cases, (0, 0.2, 0.4))):
        want = values[i] - pension - goods * (1 - vehicles) - arrears_step.per_household("new-zealand")[i]
        if abs(float(mine["Our estimate"][case]) - want) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: figures.csv gives {want:,.0f}, estimate.csv {mine['Our estimate'][case]}")
        added = sum(float(r[case]) for s, r in mine.items() if s != "Our estimate")
        if abs(added - float(mine["Our estimate"][case])) > 150:
            problems.append(f"{group} {case}: the steps add to {added:.0f}")

# the page's published fifth is this one
import json  # noqa: E402
entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == "new-zealand")
if abs(entry["survey_fifth"] - net) > 50:
    problems.append(f"europe.json gives {entry['survey_fifth']} for the published fifth, figures.csv {net:,.0f}")

problems += arrears_step.check("new-zealand", estimate)  # unpaid tax, by the one rule for every country

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv", "estimate.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

# the average household the poorest tenth's share of all wealth is set against (inequality/europe.json)
mean_of = lambda item: next(float(r["value"]) for r in figures if (r["group"], r["item"], r["measure"]) == ("all", item, "mean over all households, NZD thousand"))
entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == HERE.name)
if abs(entry["average"] - 1000 * (mean_of("net worth") - mean_of("pension funds") - 0.8 * (mean_of("consumer durables") + mean_of("valuables")))) > 0.001 * entry["average"]:
    problems.append("europe.json's average household is not what figures.csv gives")
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
