"""Checks that Singapore's files hang together, rebuilding the estimate from figures.csv. Run: python inequality/singapore/check.py"""
import csv
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate = read("figures.csv"), read("sources.csv"), read("estimate.csv")
problems = []


def fig(table, group, item):
    return next(float(r["value"]) for r in figures if (r["table"], r["group"], r["item"]) == (table, group, item))


b1 = lambda group, item: 1000 * fig("MOF-B1", group, item)
hbs = lambda item: fig("SS-HBS", "all households", item)
fifths = ["0-20%", "20-40%", "40-60%", "60-80%", "80-100%"]

# table B1: the parts add up, and the five fifths average to all households (the paper rounds to the thousand)
for group in ["all", *fifths]:
    for whole, parts in (("total assets", ("property asset value", "net CPF balances", "other financial assets")),
                         ("total liabilities", ("mortgages", "other liabilities"))):
        if abs(sum(b1(group, p) for p in parts) - b1(group, whole)) > 2000:
            problems.append(f"{group}: the parts of {whole} do not add up")
    if abs(b1(group, "total assets") - b1(group, "total liabilities") - b1(group, "total wealth")) > 2000:
        problems.append(f"{group}: assets less debts are not the wealth")
if abs(statistics.mean(b1(g, "total wealth") for g in fifths) - b1("all", "total wealth")) > 2000:
    problems.append("the fifths do not average to all households")

# the household count, checked by the pension balances: the survey's total must be near the national balance sheet's
households = 1000 * next(float(r["value"]) for r in figures if r["measure"] == "thousand")
households /= 1 + next(float(r["value"]) for r in figures if r["measure"] == "growth over 2023, %") / 100
if abs(b1("all", "net CPF balances") * households / (hbs("CPF") * 1e6) - 1) > 0.03:
    problems.append("the survey's CPF total is not the national balance sheet's")

insured = (hbs("life insurance") + hbs("pension funds")) / (hbs("financial assets") - hbs("CPF"))
ratios = [float(r["value"]) for r in figures if r["table"] == "peers"]
ratio = (0.0, statistics.median(ratios), max(ratios))
removed = (min(2 * insured, 1), insured, 0.0)
tax = arrears_step.per_household("singapore")
net = [b1("0-20%", "total wealth") - b1("0-20%", "net CPF balances") - s * b1("0-20%", "other financial assets") for s in removed]
want = {"0-20%": [net[i] - tax[i] for i in range(3)],
        "0-10%": [ratio[i] * net[i] - tax[i] for i in range(3)],
        "10-20%": [(2 - ratio[2 - i]) * net[i] - tax[i] for i in range(3)]}
cases = ("deepest", "central", "shallowest")
rows = {(r["group"], r["step"]): r for r in estimate}
for group, values in want.items():
    mine = {s: r for (g, s), r in rows.items() if g == group}
    for i, case in enumerate(cases):
        if abs(float(mine["Our estimate"][case]) - values[i]) > 200:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: figures.csv gives {values[i]:,.0f}, estimate.csv {mine['Our estimate'][case]}")
        added = sum(float(r[case]) for s, r in mine.items() if s != "Our estimate")
        if abs(added - float(mine["Our estimate"][case])) > 1:
            problems.append(f"{group} {case}: the steps add to {added:.0f}")

problems += arrears_step.check("singapore", estimate)  # unpaid tax, by the one rule for every country

entry = next(c for c in json.load(open(HERE.parent / "europe.json", encoding="utf-8")) if c["folder"] == "singapore")
if abs(entry["survey_fifth"] - b1("0-20%", "total wealth")) > 0.5:
    problems.append("europe.json's published fifth is not table B1's")
average = b1("all", "total wealth") - b1("all", "net CPF balances") - insured * b1("all", "other financial assets")
if abs(entry["average"] - average) > 100:
    problems.append(f"europe.json's average household is {entry['average']}, figures.csv gives {average:,.0f}")

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv", "figures.csv", "estimate.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]
print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(read('wid.csv'))} WID values")
raise SystemExit(1 if problems else 0)
