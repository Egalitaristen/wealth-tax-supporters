"""Shared by the country scripts whose model stops short of a rich list (brazil_tenths.py, argentina_tenths.py).

The model barely reaches the very rich and counts no business of one's own. So the richest 1% is replaced by a Pareto tail that starts where the
model's does and ends in the people of a rich list, as for Mexico. The model alone, and the model with only the listed fortunes added, are kept
beside it. Each tenth's range comes from changing one assumption of the model at a time.

A country script gives a FittedTop and hands on its results, adjustment_rows and read_figures, which check_inequality.py and
fetch_inequality.py use; run on its own it calls write().
"""
import csv
import functools
from dataclasses import dataclass
from pathlib import Path

import per_adult
from mexico_tenths import tail
from per_adult import np

ROOT = Path(__file__).resolve().parent.parent / "inequality"
TENTHS = [f"tenth {t}" for t in range(1, 11)]
UNITS = ("adults", "households")
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
FEWEST = 30  # a survey figure resting on fewer household records is not shown
ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]
LIST, FITTED = "Billionaires on the Forbes list", "Fortunes between the survey and the list, fitted"


@dataclass(frozen=True)
class FittedTop:
    country: str       # the folder's name
    year: int          # the model's year
    table: str         # figures.csv's table of the model's rows
    list_table: str    # its table of the rich list: "entries", and "net worth" in billions of the currency
    list_year: int
    list_from: float   # the wealth from which a person or family is on the list
    evidence: str      # what the model is, for the "How we know" columns
    lines: tuple       # the round amounts counted above
    ranges: tuple      # (label, model cases behind it, "sources" or "assumption", links, note)
    list_label: str
    list_note: str
    fitted_note: str
    list_url: str
    measured: object = None  # a function of figures.csv's values giving further rows of top.csv, measured ones
    list_name: str = "Forbes list"
    measured_tables: tuple = ()  # figures.csv's tables that `measured` reads
    per_entry: int = 2  # adults an entry of the list stands for: two for a family on a rich list, one for a person in a tax register

    def each(self, unit):
        """The units one entry of the list stands for."""
        return self.per_entry if unit == "adults" else max(self.per_entry / 2, 1)

    def means(self, v, unit, case=None):
        return [self.value(v, unit if case is None else f"{unit}, {case}", t, "net worth") for t in TENTHS]

    def value(self, v, breakdown, group, item):
        return v.get((self.table, self.year, breakdown, group, item))

    def fitted(self, v, unit):
        """The richest 1% with the tail up to the listed fortunes: (values, units, listed units, listed wealth, the model's top 1% wealth)."""
        each = self.each(unit)
        entries = v[self.list_table, self.list_year, "", "all", "entries"]
        listed, wealth = entries * each, v[self.list_table, self.list_year, "", "all", "net worth"] * 1e9
        everyone = 0.01 * self.value(v, unit, "all", unit)
        points, counts, _ = tail(self.value(v, unit, "top 1%", "begins at"), everyone, listed, wealth, self.list_from / each)
        return points, counts, listed, wealth, self.value(v, unit, "top 1%", "net worth held") * 1e6

    def gaps(self, v, unit, names):
        """The model's central case less each changed case, per unit of each tenth."""
        central = self.means(v, unit)
        return [[c - o for c, o in zip(central, self.means(v, unit, n))] for n in names]

    def adjustments(self, v):
        """The ranges of each tenth of adults and what the top adds, as rows of adjustments.csv in billions (positive is taken off)."""
        units = [self.value(v, "adults", t, "adults") for t in TENTHS]
        points, counts, _, wealth, top1 = self.fitted(v, "adults")
        added = float((points * counts).sum()) - top1
        out = []
        for t in range(1, 11):
            for label, names, basis, url, note in self.ranges:
                found = [g[t - 1] * units[t - 1] / 1e9 for g in self.gaps(v, "adults", names)]
                out.append([self.country, self.year, label, t, round(min(0, *found), 2), 0, round(max(0, *found), 2), 1, 1, 1, basis, url, note])
        for label, amount, basis, note in ((self.list_label, wealth, "sources", self.list_note),
                                           (FITTED, added - wealth, "assumption", self.fitted_note)):
            bn = round(-amount / 1e9, 2)
            out.append([self.country, self.year, label, 10, bn, bn, bn, 1, 1, 1, basis, self.list_url, note])
        return out

    def work(self, v):
        estimate, top, tenths = [], [], {}
        for unit in UNITS:
            central = self.means(v, unit)
            units = [self.value(v, unit, t, unit) for t in TENTHS]
            points, counts, listed, wealth, top1 = self.fitted(v, unit)
            added = float((points * counts).sum()) - top1
            lists = [0.0] * 9 + [wealth / units[9]]
            between = [0.0] * 9 + [(added - wealth) / units[9]]
            full = [c + a + b for c, a, b in zip(central, lists, between)]
            steps = []
            for label, names, *_ in self.ranges:
                found = self.gaps(v, unit, names)
                steps.append((label, [-max(0, *(g[i] for g in found)) for i in range(10)],
                              [-min(0, *(g[i] for g in found)) for i in range(10)]))
            deep = [f + sum(low[i] for _, low, _ in steps) for i, f in enumerate(full)]
            shallow = [f + sum(high[i] for _, _, high in steps) for i, f in enumerate(full)]
            source = f"{self.evidence.capitalize()}, split among adults" if unit == "adults" else self.evidence.capitalize()
            for i, g in enumerate(TENTHS):
                def amount(step, d, c, s):
                    estimate.append((self.year, unit, g, "amount", step, round(d), round(c), round(s)))

                amount(source, central[i], central[i], central[i])
                if i == 9:
                    amount(self.list_label, *[lists[i]] * 3)
                    amount(FITTED, *[between[i]] * 3)
                for label, low, high in steps:
                    amount(label, low[i], 0, high[i])
                amount("Our estimate", deep[i], full[i], shallow[i])
                share = lambda value: round(100 * value * units[i] / (sum(f * n for f, n in zip(full, units)) + (value - full[i]) * units[i]), 3)
                estimate.append((self.year, unit, g, "percent of all net wealth", "Our estimate", share(deep[i]), share(full[i]), share(shallow[i])))
            if unit == "adults":
                held = [c * n for c, n in zip(central, units)]
                tenths[self.year] = [(units[i], central[i], 100 * held[i] / sum(held)) for i in range(10)]

            everyone = self.value(v, unit, "all", unit)
            total = self.value(v, unit, "all", "net worth, total") * 1e6
            whole = total + added

            def row(kind, name, case, number, excess="", share="", begins="", records="", evidence=""):
                top.append(dict(year=self.year, unit=unit, kind=kind, name=name, case=case, units_above=round(float(number)), excess=excess,
                                share_pct=share, begins_at=begins, records=records, evidence=evidence))

            listed_too = f"{self.evidence} plus the {self.list_name}"
            for name, fraction in TOPS.items():
                wealth_held, begins = self.value(v, unit, name, "net worth held") * 1e6, self.value(v, unit, name, "begins at")
                records = int(self.value(v, unit, name, "household records"))
                if records >= FEWEST:
                    row("group", name, "low", everyone * fraction, share=round(100 * wealth_held / total, 2), begins=round(begins), records=records,
                        evidence=self.evidence)
                    row("group", name, "list", everyone * fraction, share=round(100 * (wealth_held + wealth) / (total + wealth), 2),
                        begins=round(begins), records=records, evidence=listed_too)
                start = self.value(v, unit, "top 1%", "begins at")
                if fraction >= 0.01:
                    wide, lowest, how = wealth_held - top1 + float((points * counts).sum()), begins, "model, with the richest 1% fitted"
                else:
                    part, lows = per_adult.between(points, counts, [1 - fraction / 0.01, 1.0])
                    wide, lowest, how = float(part[0]), float(lows[0]), "fitted"
                row("group", name, "central", everyone * fraction, share=round(100 * wide / whole, 2), begins=round(float(lowest)), evidence=how)
            start = self.value(v, unit, "top 1%", "begins at")
            for line in (int(x) for x in self.lines):
                number, excess = self.value(v, unit, f"above {line}", unit), self.value(v, unit, f"above {line}", "excess") * 1e6
                records = int(self.value(v, unit, f"above {line}", "household records"))
                # above the smallest fortune on the list, its total does not say how many of its people hold that much
                known = line <= self.list_from / self.each(unit)
                if records >= FEWEST:
                    row("amount", str(line), "low", number, excess=round(excess), records=records, evidence=self.evidence)
                    if known:
                        row("amount", str(line), "list", number + listed, excess=round(excess + wealth - listed * line), records=records,
                            evidence=listed_too)
                if not known:
                    continue
                if line >= start:
                    above, over = per_adult.above(points, counts, line)
                    row("amount", str(line), "central", above, excess=round(float(over)), evidence="fitted")
                else:
                    row("amount", str(line), "central", number, excess=round(excess - top1 + float((points * counts).sum())),
                        evidence="model, with the richest 1% fitted")
        if self.measured:
            top.extend(self.measured(v))
        return estimate, top, tenths

    @functools.lru_cache(maxsize=4)
    def _results(self, rows):
        return self.work(read_tables(rows))

    def results(self, rows):
        """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
        adults as (adults, mean, share of all net wealth), as the model has them before the top is fitted})."""
        return self._results(tuple(tuple(r) for r in rows))

    def adjustment_rows(self, rows):
        """The country's rows of inequality/adjustments.csv."""
        return self.adjustments(read_tables(rows))

    def read_figures(self):
        with open(ROOT / self.country / "figures.csv", encoding="utf-8", newline="") as f:
            wanted = (self.table, self.list_table) + self.measured_tables
            return [r for r in list(csv.reader(f))[1:] if r[0] in wanted]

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


def read_tables(rows):
    return {(table, int(year), breakdown, group, item): float(value) for table, year, breakdown, group, item, _, value in rows}
