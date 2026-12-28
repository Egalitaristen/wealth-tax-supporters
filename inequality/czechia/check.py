"""Checks that the Czech files hang together, rebuilding the estimate from figures.csv. Run: python inequality/czechia/check.py"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import arrears_step  # noqa: E402
import tenth_debt_step  # noqa: E402

read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8", newline="")))
figures, sources, estimate, shares = read("figures.csv"), read("sources.csv"), read("estimate.csv"), read("wid.csv")
problems = []
index = {(r["table"], int(r["year"]), r["group"], r["item"], r["measure"]): float(r["value"]) for r in figures}
fig = lambda table, group, item, measure, year=2023: index[(table, year, group, item, measure)]
ecb = lambda item, measure, group="all": fig("ECB tables", group, item, measure)
households = fig("Eurostat", "all", "households", "thousand")
rate = fig("CZSO", "all", "koruna per euro, as the two publications convert", "rate")

net = 1000 * ecb("net wealth, mean", "thousand euro", "0-20%")
fifths = [ecb("net wealth, mean", "thousand euro", g) for g in ("0-20%", "20-40%", "40-60%", "60-80%")]
top = [ecb("net wealth, mean", "thousand euro", g) for g in ("80-90%", "90-100%")]
if abs(0.2 * sum(fifths) + 0.1 * sum(top) - ecb("net wealth, mean", "thousand euro")) > 1.0:  # the published groups are rounded
    problems.append("the fifths do not average to all households")
if abs(1000 * fig("CZSO", "0-20%", "net wealth, mean", "thousand koruna") / rate - net) > 100:
    problems.append("the Statistical Office's poorest fifth is not the ECB's")

# debt the survey misses: banks' consumer and other loans per household, the poorest half's part of them, less the survey's average
survey = 1000 * fig("ECB tables", "indebted", "total debt, mean", "thousand euro") * ecb("households with debt", "percent") / 100 \
    * ecb("non-mortgage debt", "share of debt, percent") / 100
banks = sum(fig("ECB BSI", "all", name, "million euro") for name in ("consumer credit", "other loans")) * 1000 / households  # euro a household
ratio = fig("ECB DWA", "B50", "consumer debt per household over the average, median of 13 countries", "ratio")
gap = ratio * banks - survey
if gap < 0:
    problems.append("the gap to bank lending is negative")
missed = (gap * 0.5 / 0.2, (gap + gap * 0.5 / 0.2) / 2, gap)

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
        pension = -float(mine[pension_step][case])  # an assumption: nothing finer is published
        if not 0 <= pension <= 1500:
            problems.append(f"{group} {case}: the pension step is {pension:.0f}")
        want = values[i] - pension - owed[i] - arrears_step.per_household("czechia")[i]
        if abs(float(mine["Our estimate"][case]) - want) > 150:  # steps are rounded to the hundred
            problems.append(f"{group} {case}: figures.csv gives {want:,.0f}, estimate.csv {mine['Our estimate'][case]}")
        added = sum(float(r[case]) for s, r in mine.items() if s != "Our estimate")
        if abs(added - float(mine["Our estimate"][case])) > 1:
            problems.append(f"{group} {case}: the steps add to {added:.0f}")

# the unpaid-tax rule's inputs are the Ministry of Finance's figures, in euros
mf = lambda item, group: fig("MF closing account", group, item, "million koruna")
wanted = {"social security": (mf("social insurance arrears", "self-employed"), 1.0),
          "tax": (mf("tax arrears, Financial Administration", "all debtors") + mf("tax arrears, Customs Administration", "all debtors"), arrears_step.INDIVIDUALS_SHARE),
          "health insurance contributions": (fig("MF health", "all payers", "premiums past due", "million koruna"), arrears_step.INDIVIDUALS_SHARE)}
mine = [r for r in arrears_step.rows() if r["country"] == "czechia"]
if sorted(r["what"] for r in mine) != sorted(wanted):
    problems.append("arrears.csv: not the three debts")
for r in mine:
    koruna, share = wanted.get(r["what"], (0, 0))
    if abs(float(r["billion"]) - koruna / rate / 1000) > 0.0001 or float(r["individuals_share"]) != share:
        problems.append(f"arrears.csv: {r['what']} does not follow from figures.csv")
    if abs(1000 * float(r["households_million"]) - households) > 0.5:
        problems.append("arrears.csv: the household count is not the figure in figures.csv")

# the check on WID: no data year, shares close to Bulgaria's, and a tenth owing more than the survey allows
wid = lambda item, measure, group, year=2023: fig("wid-data", group, item, measure, year)
if any(r["wid_quality"] != "0" for r in shares):
    problems.append("wid.csv: WID now marks a year as data")
if abs(wid("share of net wealth", "percent", "p0p10") - wid("share of net wealth, Bulgaria", "percent", "p0p10")) > 0.1:
    problems.append("WID's Czech tenth is no longer close to Bulgaria's")
wid_total = wid("average net wealth per adult", "koruna", "p0p10") * fig("wid-data", "all", "adults", "thousand") * 1000 / 10
ours = float(rows[("0-10%", "Our estimate")]["deepest"])
for name, value in (("the survey's limit", lowest), ("our deepest case", ours)):
    if not -wid_total > -value * households * 1000 / 10 * rate:
        problems.append(f"WID's tenth no longer owes more than {name}")

problems += arrears_step.check("czechia", estimate)  # unpaid tax, by the one rule for every country

problems += tenth_debt_step.check("czechia", estimate)  # the two tenths' missed debt

known = {s["id"] for s in sources}
problems += [f"table {t} has figures but no source row" for t in sorted({r["table"] for r in figures}) if t not in known]
problems += [f"{name}: a row has the wrong number of columns" for name in ("sources.csv", "mapping.csv", "wid.csv")
             if len({len(r) for r in csv.reader(open(HERE / name, encoding="utf-8", newline=""))}) != 1]

print("\n".join(problems) or f"ok: {len(figures)} figures, {len(sources)} sources, {len(shares)} WID values")
raise SystemExit(1 if problems else 0)
