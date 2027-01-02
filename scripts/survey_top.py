"""Shared by the country scripts of household surveys that stop short of a rich list and have several years (mexico_tenths.py, chile_tenths.py).

The survey's own tenths are the start. Each country's steps for debt or savings the survey misses or counts otherwise are applied to the two
poorest tenths. The billionaires on the Forbes list are added to the richest, and a Pareto tail, fitted so that it starts where the survey's
richest 1% starts and has as many units above a billion dollars as the list, takes the place of the survey's richest 1%.

figures.csv holds, for each year, table "<prefix>-<year>": for each unit (adults, households) and its singular,
  ("all", "all", "<unit>", "number") and ("all", "all", "<unit>, net worth", "million peso")
  ("<one> tenth", "tenth n", "net worth", "peso")
  ("<one> top", "top 1%" and the rest, "net worth" in million peso, "begins at" in peso, "records" as a number)
  ("<unit> above", "<line>", "<unit>" as a number, "excess" in million peso, "records" as a number)
A group or line resting on too few records is left out.
"""
import csv
import functools
import math
from dataclasses import dataclass
from pathlib import Path

import per_adult
from per_adult import np

ROOT = Path(__file__).resolve().parent.parent / "inequality"
TENTHS = [f"tenth {t}" for t in range(1, 11)]
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
UNITS = {"adults": "adult", "households": "household"}
ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]
SURVEY_STEP = {"adults": "Survey records, split among adults", "households": "Survey records"}
LIST, FITTED = "Billionaires on the Forbes list", "Fortunes between the survey and the list, fitted"
EVIDENCE = {"low": "survey records", "list": "survey records plus the Forbes billionaires", "central": "fitted"}
PART_FITTED = "survey records, with the richest 1% fitted"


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


def read_tables(rows):
    return {(table, int(year), breakdown, group, item, measure): float(value) for table, year, breakdown, group, item, measure, value in rows}


@dataclass(frozen=True)
class SurveyTop:
    country: str
    prefix: str          # figures.csv's tables of the survey's records are "<prefix>-<year>"
    lines: tuple         # the round amounts counted above
    list_only: float     # from this line up the survey may have too few records, and the billionaires alone are shown, as a floor
    items: tuple         # the names of the steps on the two poorest tenths, in order
    the_list: object     # (values, year, unit) -> (listed units, their wealth)
    billion: object      # (values, year, unit) -> the wealth from which a unit counts as listed
    adjustments: object  # (values, year, unit) -> the steps of the two poorest tenths, as rows of adjustments.csv

    def waves(self, v):
        return sorted({k[1] for k in v if k[0].startswith(f"{self.prefix}-")})

    def survey(self, v, year, breakdown, group, item, measure):
        return v.get((f"{self.prefix}-{year}", year, breakdown, group, item, measure))

    def fitted(self, v, year, unit):
        """The richest 1% of one year and unit with the tail fitted (tail())."""
        one = UNITS[unit]
        billionaires, wealth = self.the_list(v, year, unit)
        return tail(self.survey(v, year, f"{one} top", "top 1%", "begins at", "peso"),
                    0.01 * self.survey(v, year, "all", "all", f"{unit}", "number"), billionaires, wealth, self.billion(v, year, unit))

    def work(self, v):
        estimate, top, tenths = [], [], {}
        for year in self.waves(v):
            for unit, one in UNITS.items():
                people = self.survey(v, year, "all", "all", f"{unit}", "number")
                total = self.survey(v, year, "all", "all", f"{unit}, net worth", "million peso") * 1e6
                each = people / 10
                billionaires, wealth = self.the_list(v, year, unit)
                means = [self.survey(v, year, f"{one} tenth", t, "net worth", "peso") for t in TENTHS]
                points, counts, _ = self.fitted(v, year, unit)
                held = {name: self.survey(v, year, f"{one} top", name, "net worth", "million peso") for name in TOPS}
                richest = held["top 1%"] * 1e6
                fitted_top = float((points * counts).sum())  # the billionaires among it
                ours = means[:9] + [means[9] + (fitted_top - richest) / each]
                taken = self.adjustments(v, year, unit)

                def off(t, item, case):
                    return sum(r[4 + case] * r[7] * 1e9 / each for r in taken if r[3] == t and r[2] == item)

                deep, central, shallow = [[m - sum(off(t, i, c) for i in self.items) for t, m in enumerate(ours, 1)] for c in (2, 1, 0)]
                for i, g in enumerate(TENTHS):
                    def amount(step, d, c, s):
                        estimate.append((year, unit, g, "amount", step, round(d), round(c), round(s)))

                    amount(SURVEY_STEP[unit], means[i], means[i], means[i])
                    if i == 9:
                        amount(LIST, wealth / each, wealth / each, wealth / each)
                        between = (fitted_top - richest - wealth) / each
                        amount(FITTED, between, between, between)
                    if i < 2:
                        for item in self.items:
                            if any(r[2] == item and r[3] == i + 1 for r in taken):
                                amount(item, *(-off(i + 1, item, c) for c in (2, 1, 0)))
                    amount("Our estimate", deep[i], central[i], shallow[i])
                    share = lambda value: round(100 * value / (sum(central) + value - central[i]), 3)
                    estimate.append((year, unit, g, "percent of all net wealth", "Our estimate", share(deep[i]), share(central[i]),
                                     share(shallow[i])))
                if unit == "adults":
                    tenths[year] = [(each, ours[i], 100 * ours[i] / sum(ours)) for i in range(10)]
                self.top_rows(v, year, unit, people, total, richest, fitted_top, billionaires, wealth, points, counts, held, top)
        return estimate, top, tenths

    def top_rows(self, v, year, unit, people, total, richest, fitted_top, billionaires, wealth, points, counts, held, top):
        """One year's and unit's rows of top.csv: the richest groups and the counts above round amounts."""
        one = UNITS[unit]

        def row(kind, name, case, units, excess="", share="", begins="", records="", evidence=""):
            top.append(dict(year=year, unit=unit, kind=kind, name=name, case=case, units_above=round(float(units)), excess=excess,
                            share_pct=share, begins_at=begins, records=records, evidence=evidence or EVIDENCE[case]))

        whole = total - richest + fitted_top
        for name, fraction in TOPS.items():
            begins = self.survey(v, year, f"{one} top", name, "begins at", "peso")
            if held[name] is not None:
                records = int(self.survey(v, year, f"{one} top", name, "records", "number"))
                row("group", name, "low", people * fraction, share=round(100 * held[name] * 1e6 / total, 2), begins=round(begins), records=records)
                row("group", name, "list", people * fraction, share=round(100 * (held[name] * 1e6 + wealth) / (total + wealth), 2),
                    begins=round(begins), records=records)
            if fraction >= 0.01:
                wide, lowest, how = held[name] * 1e6 - richest + fitted_top, begins, PART_FITTED
            else:
                part, lows = per_adult.between(points, counts, [1 - fraction / 0.01, 1.0])
                wide, lowest, how = float(part[0]), float(lows[0]), ""
            row("group", name, "central", people * fraction, share=round(100 * wide / whole, 2), begins=round(float(lowest)), evidence=how)
        for line in self.lines:
            count = self.survey(v, year, f"{unit} above", str(line), f"{unit}", "number")
            if count is not None:
                excess = self.survey(v, year, f"{unit} above", str(line), "excess", "million peso") * 1e6
                records = int(self.survey(v, year, f"{unit} above", str(line), "records", "number"))
                row("amount", str(line), "low", count, excess=round(excess), records=records)
                row("amount", str(line), "list", count + billionaires, excess=round(excess + wealth - billionaires * line), records=records)
            elif line >= self.list_only:
                row("amount", str(line), "list", billionaires, excess=round(wealth - billionaires * line),
                    evidence="at least: the Forbes billionaires alone")
            if line >= self.survey(v, year, f"{one} top", "top 1%", "begins at", "peso"):
                above, excess = per_adult.above(points, counts, line)
                row("amount", str(line), "central", above, excess=round(float(excess)))
            elif count is not None:
                excess = self.survey(v, year, f"{unit} above", str(line), "excess", "million peso") * 1e6
                row("amount", str(line), "central", count, excess=round(excess - richest + fitted_top), evidence=PART_FITTED)

    @functools.lru_cache(maxsize=2)
    def _results(self, rows):
        return self.work(read_tables(rows))

    def results(self, rows):
        """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth
        of adults as (adults, mean, share of all net wealth)})."""
        return self._results(tuple(tuple(r) for r in rows))

    def adjustment_rows(self, rows):
        """The country's rows of inequality/adjustments.csv."""
        v = read_tables(rows)
        return [r for year in self.waves(v) for r in self.adjustments(v, year, "adults")]

    def read_figures(self):
        with open(ROOT / self.country / "figures.csv", encoding="utf-8", newline="") as f:
            return list(csv.reader(f))[1:]

    def write(self):
        """Rewrites the country's estimate.csv and top.csv and its rows of inequality/adjustments.csv."""
        rows = self.read_figures()
        estimate, top, _ = self.results(rows)
        with open(ROOT / self.country / "estimate.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(ESTIMATE_FIELDS)
            w.writerows(estimate)
        with open(ROOT / self.country / "top.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, TOP_FIELDS, lineterminator="\n")
            w.writeheader()
            w.writerows(top)
        shared = ROOT / "adjustments.csv"
        table = list(csv.reader(open(shared, encoding="utf-8", newline="")))
        at = next((i for i, r in enumerate(table) if r[0] == self.country), len(table))
        rest = [r for r in table if r[0] != self.country]
        rest[at:at] = self.adjustment_rows(rows)  # the rows stand where they stood
        with open(shared, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rest)
