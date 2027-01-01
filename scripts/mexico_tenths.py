"""Mexico per adult, with its top, from inequality/mexico/figures.csv (filled by scripts/dossier_mexico.py from INEGI's records).

Added to the records, each our own step:
1. The billionaires on the Forbes list, whom no household survey reaches: each family as two adults, at the list's value.
2. The fortunes between the survey and the list, which no source counts: a Pareto tail, fitted so that it starts where the survey's richest 1%
   starts and has as many adults above a billion dollars as the list, takes the place of the survey's richest 1%. This is our figure. The survey
   alone and the survey with only the billionaires added are kept beside it.
3. Debt the survey misses, balances far above the amount lent, and unpaid tax, for the two poorest tenths.

Run: python scripts/mexico_tenths.py     rewrites inequality/mexico/estimate.csv and top.csv and Mexico's rows of inequality/adjustments.csv
"""
import csv
import functools
import math
from pathlib import Path

import per_adult
from per_adult import np

OUT = Path(__file__).resolve().parent.parent / "inequality" / "mexico"
TENTHS = [f"tenth {t}" for t in range(1, 11)]
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
UNITS = {"adults": "adult", "households": "household"}
LINES = (500_000, 1_000_000, 5_000_000, 10_000_000, 50_000_000, 100_000_000, 500_000_000, 1_000_000_000, 5_000_000_000)
LIST_ONLY = 500_000_000  # from this line up the survey has too few records, so the billionaires alone are shown, as a floor
ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]
SURVEY_STEP = {"adults": "Survey records, split among adults", "households": "Survey records"}
LIST, FITTED = "Billionaires on the Forbes list", "Fortunes between the survey and the list, fitted"
SLIPS, DEBT, TAX = "Loan balances far above the amount lent", "Debt the survey misses", "Unpaid tax"
EVIDENCE = {"low": "survey records", "list": "survey records plus the Forbes billionaires", "central": "fitted"}
PART_FITTED = "survey records, with the richest 1% fitted"


def read_tables(rows):
    return {(table, int(year), breakdown, group, item, measure): float(value) for table, year, breakdown, group, item, measure, value in rows}


def waves(v):
    return sorted({k[1] for k in v if k[0].startswith("ENFIH-")})


def survey(v, year, breakdown, group, item, measure):
    return v.get((f"ENFIH-{year}", year, breakdown, group, item, measure))


def the_list(v, year, unit):
    """(units, pesos) of the billionaires: a family counts as two adults."""
    families = v["Forbes-list", year, "list", "all", "families", "number"]
    pesos = v["Forbes-list", year, "list", "all", "net worth", "USD"] * v["FRED", year, "all", "all", "pesos per US dollar, over the fieldwork", "peso"]
    return families * (2 if unit == "adults" else 1), pesos


def tail(start, everyone, billionaires, wealth, billion):
    """The richest `everyone` units with the tail fitted: points (value per unit, units) from poorest up, the billionaires last.

    start: the least wealth among them; billionaires and wealth: the list's units and what they hold; billion: the wealth per unit from which a
    unit counts as one of them. The Pareto tail starts at `start` and has `billionaires` units above `billion`.
    """
    alpha = math.log(everyone / billionaires) / math.log(billion / start)
    left = np.logspace(0, math.log10((start / billion) ** alpha), 4001)  # the share of the tail above each step
    mass = left[:-1] - left[1:]
    value = start * alpha / (alpha - 1) * (left[:-1] ** (1 - 1 / alpha) - left[1:] ** (1 - 1 / alpha)) / mass
    count = mass / mass.sum() * (everyone - billionaires)
    return np.append(value, wealth / billionaires), np.append(count, billionaires), alpha


def fitted(v, year, unit):
    """The richest 1% of one year and unit with the tail fitted (tail())."""
    one = UNITS[unit]
    billionaires, wealth = the_list(v, year, unit)
    billion = 1e9 * v["FRED", year, "all", "all", "pesos per US dollar, over the fieldwork", "peso"] / (2 if unit == "adults" else 1)
    return tail(survey(v, year, f"{one} top", "top 1%", "begins at", "peso"), 0.01 * survey(v, year, "all", "all", f"{unit}", "number"),
                billionaires, wealth, billion)


def adjustments(v, year, unit="adults"):
    """What the estimate takes off the two poorest tenths, as rows of adjustments.csv in MXN billion."""
    one = UNITS[unit]
    each = survey(v, year, "all", "all", f"{unit}", "number") / 10
    quarter = "30 September" if year == 2019 else "31 March"
    lenders = v["BIS-TC", year, "all", "all", f"credit to households and NPISHs, {quarter}", "million peso"]
    gap = (lenders - survey(v, year, "all", "all", f"{unit}, debts to lenders", "million peso")) / 1000
    records = f"https://www.inegi.org.mx/programas/enfih/{year}/"
    bis = "https://data.bis.org/topics/TOTAL_CREDIT/BIS,WS_TC,2.0/Q.MX.H.A.M.XDC.A"
    out = []
    for t in (1, 2):
        group = f"tenth {t}"
        share = round(survey(v, year, f"{one} tenth", group, "share of debts to lenders", "percent") / 100, 4)
        slip = round((survey(v, year, f"{one} tenth", group, "net worth", "peso")
                      - survey(v, year, f"{one} tenth, loans as reported", group, "net worth", "peso")) * each / 1e9, 2)
        if slip >= 0.1:
            out.append(["mexico", year, SLIPS, t, 0, 0, slip, 1, 1, 1, "assumption", records,
                        "Where a balance is more than ten times what was lent we take it for a slip and use the amount lent; the deepest case "
                        "keeps the balances as reported"])
        out.append(["mexico", year, DEBT, t, 0, round(gap / 2, 2), round(gap, 2), share, share, share, "sources", f"{records}|{bis}",
                    f"Lenders had MXN {lenders / 1e6:.1f}tn of household credit out (BIS, {quarter} {year}); the survey's households report "
                    f"{(lenders / 1000 - gap) / 1000:.1f}tn owed to lenders. The {'poorest' if t == 1 else 'second'} tenth of {unit} holds "
                    f"{share:.1%} of that, and we give it the same part of the gap: none, half or all of it"])
        if year == 2023:
            part = v["SAT-debtors", year, "all", "all", "of which owed by individuals, end 2023", "million peso"] / v[
                "SAT-debtors", year, "all", "all", "unpaid tax on record, end 2023", "million peso"]
            owed = v["SAT-portfolio", year, "all", "all", "unpaid tax classed collectible, March 2023", "million peso"] * part / 1000
            out.append(["mexico", year, TAX, t, 0, round(owed / 2, 2), round(owed, 2), 0.1, 0.1, 0.1, "sources",
                        "https://vanguardia.com.mx/dinero/deudas-al-sat-alcanzan-un-record-casi-dos-billones-de-pesos-YF7766526|"
                        "https://expansion.mx/economia/2024/03/23/contribuyentes-deben-2-3-bdp-al-sat",
                        "Unpaid tax the tax office classes as collectible (March 2023), of which individuals' part (end 2023); every "
                        f"{one} gets the average"])
    return out


@functools.lru_cache(maxsize=2)
def _results(rows):
    v = read_tables(rows)
    estimate, top, tenths = [], [], {}
    for year in waves(v):
        for unit, one in UNITS.items():
            people = survey(v, year, "all", "all", f"{unit}", "number")
            total = survey(v, year, "all", "all", f"{unit}, net worth", "million peso") * 1e6
            each = people / 10
            billionaires, wealth = the_list(v, year, unit)
            means = [survey(v, year, f"{one} tenth", t, "net worth", "peso") for t in TENTHS]
            points, counts, _ = fitted(v, year, unit)
            held = {name: survey(v, year, f"{one} top", name, "net worth", "million peso") for name in TOPS}
            richest = held["top 1%"] * 1e6
            fitted_top = float((points * counts).sum())  # the billionaires among it
            ours = means[:9] + [means[9] + (fitted_top - richest) / each]
            taken = adjustments(v, year, unit)

            def off(t, item, case):
                return sum(r[4 + case] * r[7] * 1e9 / each for r in taken if r[3] == t and r[2] == item)

            items = (SLIPS, DEBT, TAX)
            deep, central, shallow = [[m - sum(off(t, i, c) for i in items) for t, m in enumerate(ours, 1)] for c in (2, 1, 0)]
            for i, g in enumerate(TENTHS):
                def amount(step, d, c, s):
                    estimate.append((year, unit, g, "amount", step, round(d), round(c), round(s)))

                amount(SURVEY_STEP[unit], means[i], means[i], means[i])
                if i == 9:
                    amount(LIST, wealth / each, wealth / each, wealth / each)
                    between = (fitted_top - richest - wealth) / each
                    amount(FITTED, between, between, between)
                if i < 2:
                    for item in items:
                        if any(r[2] == item and r[3] == i + 1 for r in taken):
                            amount(item, *(-off(i + 1, item, c) for c in (2, 1, 0)))
                amount("Our estimate", deep[i], central[i], shallow[i])
                share = lambda value: round(100 * value / (sum(central) + value - central[i]), 3)
                estimate.append((year, unit, g, "percent of all net wealth", "Our estimate", share(deep[i]), share(central[i]), share(shallow[i])))
            if unit == "adults":
                tenths[year] = [(each, ours[i], 100 * ours[i] / sum(ours)) for i in range(10)]

            def row(kind, name, case, units, excess="", share="", begins="", records="", evidence=""):
                top.append(dict(year=year, unit=unit, kind=kind, name=name, case=case, units_above=round(float(units)), excess=excess,
                                share_pct=share, begins_at=begins, records=records, evidence=evidence or EVIDENCE[case]))

            whole = total - richest + fitted_top
            for name, fraction in TOPS.items():
                begins = survey(v, year, f"{one} top", name, "begins at", "peso")
                if held[name] is not None:
                    records = int(survey(v, year, f"{one} top", name, "records", "number"))
                    row("group", name, "low", people * fraction, share=round(100 * held[name] * 1e6 / total, 2), begins=round(begins), records=records)
                    row("group", name, "list", people * fraction, share=round(100 * (held[name] * 1e6 + wealth) / (total + wealth), 2),
                        begins=round(begins), records=records)
                if fraction >= 0.01:
                    wide, lowest, how = held[name] * 1e6 - richest + fitted_top, begins, PART_FITTED
                else:
                    part, lows = per_adult.between(points, counts, [1 - fraction / 0.01, 1.0])
                    wide, lowest, how = float(part[0]), float(lows[0]), ""
                row("group", name, "central", people * fraction, share=round(100 * wide / whole, 2), begins=round(float(lowest)), evidence=how)
            for line in LINES:
                count = survey(v, year, f"{unit} above", str(line), f"{unit}", "number")
                if count is not None:
                    excess = survey(v, year, f"{unit} above", str(line), "excess", "million peso") * 1e6
                    records = int(survey(v, year, f"{unit} above", str(line), "records", "number"))
                    row("amount", str(line), "low", count, excess=round(excess), records=records)
                    row("amount", str(line), "list", count + billionaires, excess=round(excess + wealth - billionaires * line), records=records)
                elif line >= LIST_ONLY:
                    row("amount", str(line), "list", billionaires, excess=round(wealth - billionaires * line),
                        evidence="at least: the Forbes billionaires alone")
                if line >= survey(v, year, f"{one} top", "top 1%", "begins at", "peso"):
                    above, excess = per_adult.above(points, counts, line)
                    row("amount", str(line), "central", above, excess=round(float(excess)))
                elif count is not None:
                    excess = survey(v, year, f"{unit} above", str(line), "excess", "million peso") * 1e6
                    row("amount", str(line), "central", count, excess=round(excess - richest + fitted_top), evidence=PART_FITTED)
    return estimate, top, tenths


def results(rows):
    """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
    adults as (adults, mean, share of all net wealth)})."""
    return _results(tuple(tuple(r) for r in rows))


def adjustment_rows(rows):
    """Mexico's rows of inequality/adjustments.csv."""
    v = read_tables(rows)
    return [r for year in waves(v) for r in adjustments(v, year)]


def read_figures():
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return list(csv.reader(f))[1:]


def main():
    rows = read_figures()
    estimate, top, _ = results(rows)
    with open(OUT / "estimate.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(ESTIMATE_FIELDS)
        w.writerows(estimate)
    with open(OUT / "top.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, TOP_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(top)
    shared = OUT.parent / "adjustments.csv"
    table = list(csv.reader(open(shared, encoding="utf-8", newline="")))
    mine = [i for i, r in enumerate(table) if r[0] == "mexico"]
    rest = [r for r in table if r[0] != "mexico"]
    rest[mine[0]:mine[0]] = adjustment_rows(rows)  # the rows stand where they stood
    with open(shared, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rest)


if __name__ == "__main__":
    main()
