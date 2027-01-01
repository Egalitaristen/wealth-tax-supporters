"""The United States' source figures, from the Survey of Consumer Finances and the sources beside it, into
inequality/united-states/figures.csv, with the 100 percentiles in extracts/percentiles.csv.

Run: python scripts/dossier_us.py <folder of downloads>
The folder holds, from federalreserve.gov, scf{year}s.zip (the full public data) and scfp{year}excel.zip (the summary extract) for every
wave from 1989 to 2025, and dfa.zip (Distributional Financial Accounts). Needs pandas. Only totals and averages of groups are written.

What a family is worth here (our standard): the survey's net worth less account-type retirement savings, the cash value of life insurance,
and art, jewellery and other collectibles. Cars and car loans stay. Wealth is split equally among the adults, aged 20 and over, of the
survey's unit: the family and anyone who shares its finances. Other adults under the same roof are not in the survey and are not counted.
The summary extract gives every wave's money in dollars of 2025.

It also rebuilds WID's own recipe on the survey's records (wid_recipe), to trace why its figures differ from ours.
"""
import csv
import io
import site
import sys
import zipfile
from pathlib import Path

sys.path.append(site.getusersitepackages())
import numpy as np  # noqa: E402

try:
    import pandas as pd  # noqa: E402  only reading the records needs it
except ImportError:
    pd = None

OUT = Path(__file__).resolve().parent.parent / "inequality" / "united-states"
WAVES = [1989, 1992, 1995, 1998, 2001, 2004, 2007, 2010, 2013, 2016, 2019, 2022, 2025]
ADULT = 20
# each person in the household listing: their age, and whether they share the family's finances (1) or not (5); the first is the
# respondent, and the second place is only ever a spouse or partner
AGES = ["X8022", "X104", "X110", "X116", "X122", "X128", "X134", "X204", "X210", "X216", "X222", "X228"]
SHARED = ["X8098", "X107", "X113", "X119", "X125", "X131", "X137", "X207", "X213", "X219", "X225", "X231"]
SUMMARY = ["WGT", "NETWORTH", "RETQLIQ", "CASHLI", "OTHNFIN", "VEHIC", "INSTALL", "CCBAL", "OTHLOC", "ODEBT", "INCOME", "HOUSES", "ORESRE",
           "NNRESRE", "BUS", "STOCKS", "NMMF", "LIQ", "CDS", "BOND", "SAVBND", "OTHMA", "OTHFIN", "MRTHEL", "RESDBT"]
LINES = (500_000, 1_000_000, 5_000_000, 10_000_000, 32_000_000, 50_000_000, 100_000_000, 500_000_000, 1_000_000_000)
LINES_YEAR = 2025  # amounts above set sums are tabulated for the newest wave
ESTATES_YEAR = 2019  # the newest year of the IRS's estimate of wealth from estate tax returns
LIST_ENTRIES = 400  # the Forbes 400, added in us_tenths.py: each entry is taken as one family of two adults
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
FIELDS = ["table", "year", "breakdown", "group", "item", "measure", "value"]
OTHERS = [  # table, year, breakdown, group, item, measure, value: read by hand from the source named in sources.csv
    *(("Kennickell-2001", year, "Forbes 400", "list", "average net worth", "million USD of 2001", value)
      for year, value in ((1989, 921), (1992, 937), (1995, 1025), (1998, 1997), (2001, 2366))),
    *(("Forbes-400", year, "all", "list", "net worth", "USD", value)
      for year, value in ((2004, 1_000_000_000_000), (2007, 1_540_000_000_000), (2010, 1_370_000_000_000), (2013, 2_020_000_000_000),
                          (2016, 2_400_000_000_000), (2019, 2_960_000_000_000), (2022, 4_000_000_000_000), (2025, 6_600_000_000_000))),
    ("Forbes-400", 2025, "all", "list", "cut-off", "USD", 3_800_000_000),
    ("G19", 2025, "all", "all", "consumer credit", "USD", 5_060_000_000_000),
    ("IRS-debt", 2025, "all", "all", "assessed tax, penalties and interest unpaid", "USD", 212_000_000_000),
    ("IRS-estates", 2019, "size of net worth", "20m to 50m", "individuals", "number", 72012),
    ("IRS-estates", 2019, "size of net worth", "20m to 50m", "net worth", "USD", 2_095_767_000_000),
    ("IRS-estates", 2019, "size of net worth", "50m and over", "individuals", "number", 20209),
    ("IRS-estates", 2019, "size of net worth", "50m and over", "net worth", "USD", 3_058_267_000_000),
    # the authors' published shares, tables E1, E2, E2b and E2c (2022 vintage), per adult with married couples split
    *(("SZ-tables", year, "shares", group, "share of all net wealth", "per cent", value)
      for year, values in ((2016, (-0.40, 72.79, 35.52, 18.53)), (2019, (0.22, 71.42, 34.88, 17.61)))
      for group, value in zip(("bottom half", "top 10%", "top 1%", "top 0.1%"), values)),
    *(("SZ-tables", 2019, "parts", group, part, "per cent", value)
      for group, values in (("bottom half", (0.16, -2.42, 0.66, 0.28, 1.53)), ("top 1%", (12.44, 8.94, 5.75, 3.92, 3.84)),
                            ("top 0.1%", (8.02, 4.89, 1.76, 2.15, 0.79)))
      for part, value in zip(("equities", "deposits and bonds, less other debts", "homes, less mortgages", "business", "pensions"), values)),
]


def member(path):
    """The one file inside a downloaded archive, in memory."""
    with zipfile.ZipFile(path) as z:
        return io.BytesIO(z.read(z.namelist()[0]))


def load(folder, year):
    """One wave's records (five to a family): weight, the family's number, its net worth on each basis, and how many adults share it."""
    case, record = ("XX1", "X1") if year == 1989 else ("YY1", "Y1")
    with pd.io.stata.StataReader(member(folder / f"scf{year}s.zip")) as reader:
        names = {n.upper(): n for n in reader.variable_labels()}
        wanted = [n for n in (record, "X4006", *AGES, *SHARED) if n in names]
        full = reader.read(columns=[names[n] for n in wanted], convert_categoricals=False)
    full.columns = wanted
    summary = pd.read_csv(member(folder / f"scfp{year}excel.zip"), usecols=lambda n: n.upper() in {record, case, *SUMMARY})
    summary.columns = [n.upper() for n in summary.columns]
    rows = summary.merge(full, on=record, validate="one_to_one")
    assert len(rows) == len(summary) == len(full), f"{year}: the two files do not hold the same records"

    zero = 0 * rows.WGT
    ages = [rows[a] if a in rows else zero for a in AGES]
    shared = [rows[s] if s in rows else zero for s in SHARED]
    grown = [(a >= ADULT).astype(float) for a in ages]
    ours = sum(g * (1 if i == 0 else (shared[i] == 1)) for i, g in enumerate(grown))
    everyone = sum(grown)
    couple = grown[0] + grown[1] * (shared[1] == 1)
    rows["adults"] = np.maximum(ours, 1)
    rows["household adults"] = np.maximum(everyone, 1)
    rows["couple"] = np.where(couple > 0, couple, rows.adults)
    rows["standard"] = rows.NETWORTH - rows.RETQLIQ - rows.CASHLI - rows.OTHNFIN
    rows["wid"] = rows.NETWORTH - rows.VEHIC  # pensions in and cars out, as the World Inequality Database defines it
    rows["consumer"] = rows.INSTALL + rows.CCBAL + rows.OTHLOC + rows.ODEBT
    rows["case"] = rows[case]
    # the extract's money is the full file's restated in dollars of 2025: one field copied unchanged gives the factor
    held = rows.X4006 > 1000
    ratio = rows.CASHLI[held] / rows.X4006[held]
    assert ratio.max() - ratio.min() < 1e-6, f"{year}: no single price factor"
    rows.attrs["dollars of 2025"] = float(ratio.median())
    return rows


class Ranked:
    """Units (families or adults) from poorest to richest, each with a weight, its family's number and the consumer debt it carries."""

    def __init__(self, value, weight, case, debt):
        order = np.argsort(value, kind="stable")
        self.value, self.weight, self.case, self.debt = (np.asarray(a, dtype=float)[order] for a in (value, weight, case, debt))
        self.end = np.cumsum(self.weight)
        self.number = self.end[-1]
        self.total = (self.value * self.weight).sum()

    def between(self, low, high):
        """What is held between these shares of the units, poorest first. A unit on a boundary is split."""
        part = np.clip(np.minimum(self.end, high * self.number) - np.maximum(self.end - self.weight, low * self.number), 0, None)
        inside = part > 1e-6
        return dict(total=(self.value * part).sum(), number=part.sum(), lowest=self.value[inside][0],
                    interviews=len(np.unique(self.case[inside])), below=part[self.value < 0].sum(), debt=(self.debt * part).sum())

    def above(self, line):
        """Units worth more than `line`, what they hold beyond it, and the families interviewed among them."""
        over = self.value > line
        return self.weight[over].sum(), ((self.value[over] - line) * self.weight[over]).sum(), len(np.unique(self.case[over]))


def families(rows, basis):
    return Ranked(rows[basis], rows.WGT, rows.case, rows.consumer)


def adults(rows, basis):
    return Ranked(rows[basis] / rows.adults, rows.WGT * rows.adults, rows.case, rows.consumer / rows.adults)


def couples(rows, basis):
    """Only the head and a spouse or partner share the family's wealth; its other adults have none."""
    others = rows.adults - rows.couple
    return Ranked(np.concatenate([rows[basis] / rows.couple, 0 * rows.WGT]), np.concatenate([rows.WGT * rows.couple, rows.WGT * others]),
                  np.concatenate([rows.case, rows.case]), np.concatenate([rows.consumer / rows.couple, 0 * rows.WGT]))


def tabulate(rows, year):
    """(rows of figures.csv, rows of the percentiles extract) for one wave."""
    out, fine = [], []

    def put(breakdown, group, item, measure, value):
        out.append(("SCF", year, breakdown, group, item, measure, value))

    everyone = adults(rows, "standard")
    put("all", "all", "dollars of 2025 for one of the year", "ratio", round(rows.attrs["dollars of 2025"], 5))
    put("all", "all", "families", "number", round(rows.WGT.sum()))
    put("all", "all", "adults", "number", round(everyone.number))
    put("all", "all", "household adults", "number", round((rows.WGT * rows["household adults"]).sum()))
    put("all", "all", "net worth", "total, USD", round(everyone.total))
    put("all", "all", "net worth, as the survey counts it", "total, USD", round((rows.NETWORTH * rows.WGT).sum()))
    put("all", "all", "consumer debt", "total, USD", round((rows.consumer * rows.WGT).sum()))

    if year == ESTATES_YEAR:  # beside the IRS's estimate: everything counted, and the IRS's lines in that year's own dollars
        whole = adults(rows, "NETWORTH")
        for line in (20_000_000, 50_000_000):
            count, _, interviews = whole.above(line * rows.attrs["dollars of 2025"])
            put("adults above, everything counted", str(line), "net worth", "units", round(count))
            put("adults above, everything counted", str(line), "net worth", "interviews", interviews)

    for label, ranked in (("adult", everyone), ("family", families(rows, "standard")), ("couples", couples(rows, "standard")),
                          ("WID definition, couples", couples(rows, "wid"))):
        main = label in ("adult", "family")
        for t in range(10):
            g, name = ranked.between(t / 10, (t + 1) / 10), f"tenth {t + 1}"
            put(f"{label} tenth", name, "net worth", "total, USD", round(g["total"]))
            put(f"{label} tenth", name, "net worth", "units", round(g["number"]))
            if main:
                put(f"{label} tenth", name, "net worth", "lowest, USD", round(g["lowest"]))
                put(f"{label} tenth", name, "net worth", "interviews", g["interviews"])
                put(f"{label} tenth", name, "below zero", "per cent", round(100 * g["below"] / g["number"], 2))
                put(f"{label} tenth", name, "consumer debt", "total, USD", round(g["debt"]))
        put(f"{label} top", "all", "net worth", "units", round(ranked.number))
        each = 1 if label == "family" else 2  # a list entry counts as this many units
        for name, fraction in TOPS.items():
            items = [("survey", fraction)]
            if fraction > each * LIST_ENTRIES / ranked.number:
                items.append(("beside the list", fraction - each * LIST_ENTRIES / ranked.number))
            for item, part in items:
                g = ranked.between(1 - part, 1)
                put(f"{label} top", name, item, "total, USD", round(g["total"]))
                put(f"{label} top", name, item, "lowest, USD", round(g["lowest"]))
                put(f"{label} top", name, item, "interviews", g["interviews"])
        if not main:
            continue
        plural = "adults" if label == "adult" else "families"
        for p in range(100):
            g = ranked.between(p / 100, (p + 1) / 100)
            fine.append((year, plural, p + 1, round(g["total"] / g["number"]), round(100 * g["total"] / ranked.total, 4),
                         round(g["lowest"]), g["interviews"], round(100 * g["below"] / g["number"], 2)))
        if year == LINES_YEAR:
            for line in LINES:
                count, excess, interviews = ranked.above(line)
                put(f"{plural} above", str(line), "net worth", "units", round(count))
                put(f"{plural} above", str(line), "net worth", "excess, USD", round(excess))
                put(f"{plural} above", str(line), "net worth", "interviews", interviews)
    return out, fine


# WID's recipe, rebuilt. WID takes the United States from Saez and Zucman (2020) and, for recent years, from their Real-time Inequality
# series: every asset and debt adds up to the national balance sheet, durables (so cars) and unfunded pensions are left out while all debts
# stay, and only married spouses split. Here the survey's records stand in for their tax records.
RECIPE_YEARS = [2010, 2013, 2016, 2019, 2022, 2025]
PARTS_YEAR = 2019  # the newest year of the authors' published parts
LISTS = {year: value for table, year, _, _, item, _, value in OTHERS if table == "Forbes-400" and item == "net worth"}
# our name of a part -> (the survey's columns, the national total in the Federal Reserve's accounts)
ASSETS = {"homes": (["HOUSES"], "Real estate"), "equities": (["STOCKS", "NMMF"], "Corporate equities and mutual fund shares"),
          "business": (["BUS", "ORESRE", "NNRESRE"], "Unincorporated businesses"), "accounts": (["RETQLIQ"], "DC pension entitlements"),
          "other": (["LIQ", "CDS", "BOND", "SAVBND", "CASHLI", "OTHMA", "OTHFIN"], "Other assets")}
DEBTS = {"mortgages": (["MRTHEL", "RESDBT"], "Home mortgages"), "consumer": (["CCBAL", "INSTALL", "OTHLOC"], "Consumer credit"),
         "other debt": (["ODEBT"], "Other liabilities")}
# the parts as the authors' tables group them: (assets added, debts taken off)
GROUPED = {"equities": (["equities"], []), "deposits and bonds, less other debts": (["other"], ["consumer", "other debt"]),
           "homes, less mortgages": (["homes"], ["mortgages"]), "business": (["business"], []), "pensions": (["accounts"], [])}
DB_GROUPS = (("Bottom50", 0, 0.5), ("Next40", 0.5, 0.9), ("Next9", 0.9, 0.99), ("RemainingTop1", 0.99, 0.999), ("TopPt1", 0.999, 1.01))


def levels(folder, year):
    """The national household balance sheet in the third quarter of a year, by the Federal Reserve's own groups, in that year's dollars."""
    with zipfile.ZipFile(folder / "dfa.zip") as z:
        rows = list(csv.DictReader(io.StringIO(z.read("dfa-networth-levels.csv").decode("utf-8-sig"))))
    return {r["Category"]: {k: float(v) * 1e6 for k, v in r.items() if k not in ("Date", "Category")} for r in rows if r["Date"] == f"{year}:Q3"}


def wid_recipe(folder, rows, year):
    """Rows of figures.csv: the survey moved to WID's recipe one step at a time."""
    held = levels(folder, year)
    factor = rows.attrs["dollars of 2025"]
    national = {name: sum(group[name] for group in held.values()) * factor for name in held["Bottom50"]}
    weight = rows.WGT.to_numpy()
    survey = {name: sum(rows[c] for c in columns) for name, (columns, _) in {**ASSETS, **DEBTS}.items()}
    listed = LISTS[year] * factor
    stretch = {name: national[total] / float((survey[name] * weight).sum()) for name, (_, total) in {**ASSETS, **DEBTS}.items()}
    # the list holds shares and firms: its part leaves those two national totals before the survey is stretched to them
    both = national[ASSETS["equities"][1]] + national[ASSETS["business"][1]]
    for name in ("equities", "business"):
        stretch[name] *= (both - listed) / both
    # defined-benefit pensions, which the survey does not value: each Federal Reserve group of families shares its total equally
    order = np.argsort(rows.NETWORTH.to_numpy(), kind="stable")
    reached = np.cumsum(weight[order]) / weight.sum()
    pensions = np.zeros(len(rows))
    for group, low, high in DB_GROUPS:
        inside = order[(reached > low) & (reached <= high)]
        pensions[inside] = held[group]["DB pension entitlements"] * factor / weight[inside].sum()

    def net(assets=False, debts=False, db=False):
        owned = sum(survey[name] * (stretch[name] if assets else 1) for name in ASSETS)
        owed = sum(survey[name] * (stretch[name] if debts else 1) for name in DEBTS)
        return (owned - owed).to_numpy() + (pensions if db else 0)

    married = np.concatenate([weight * rows.couple.to_numpy(), weight * (rows.adults - rows.couple).to_numpy()])
    case = np.concatenate([rows.case, rows.case])

    def split(amount):
        """Each adult's amount: head and spouse split the family's, its other adults have none."""
        return np.concatenate([np.asarray(amount) / rows.couple.to_numpy(), np.zeros(len(rows))])

    def shares(amount):
        ranked = Ranked(split(amount), married, case, np.zeros(len(married)))
        top = lambda fraction: ranked.between(1 - (fraction - 2 * LIST_ENTRIES / ranked.number), 1)["total"]
        whole = ranked.total + listed - (ranked.between(0.9, 1)["total"] - top(0.1))  # the list takes the place of as many survey units
        held_by = {"poorest tenth": ranked.between(0, 0.1)["total"], "second tenth": ranked.between(0.1, 0.2)["total"],
                   "bottom half": ranked.between(0, 0.5)["total"], "top 10%": top(0.1) + listed, "top 1%": top(0.01) + listed,
                   "top 0.1%": top(0.001) + listed}
        return {group: round(float(100 * value / whole), 2) for group, value in held_by.items()}, ranked, whole

    out = []

    def put(breakdown, group, item, value):
        out.append(("WID-recipe", year, breakdown, group, item, "per cent", value))

    cars = rows.VEHIC.to_numpy()
    wid_terms = (rows.NETWORTH - rows.VEHIC).to_numpy()
    steps = (("survey on WID's terms", wid_terms), ("debts stretched to national totals", net(debts=True)),
             ("assets stretched as well", net(assets=True, debts=True)), ("with defined-benefit pensions", net(True, True, True)),
             ("with cars put back", net(True, True, True) + cars))
    for step, amount in steps:
        for group, value in shares(amount)[0].items():
            put(step, group, "share of all net wealth", value)
    put("stretch", "all", "consumer debt, national total over the survey's", round(stretch["consumer"], 2))
    if year != PARTS_YEAR:
        return out

    _, ranked, whole = shares(net(True, True, True))
    order = np.argsort(split(net(True, True, True)), kind="stable")
    end = np.cumsum(married[order])
    total = married.sum()
    spans = {"bottom half": (0, 0.5 * total), "top 1%": (total - (0.01 * total - 2 * LIST_ENTRIES), total),
             "top 0.1%": (total - (0.001 * total - 2 * LIST_ENTRIES), total)}
    for group, (low, high) in spans.items():
        part = np.clip(np.minimum(end, high) - np.maximum(end - married[order], low), 0, None)
        for label, (added, taken) in GROUPED.items():
            amount = sum((survey[n] * stretch[n] for n in added), 0 * rows.WGT) - sum((survey[n] * stretch[n] for n in taken), 0 * rows.WGT)
            amount = amount.to_numpy() + (pensions if label == "pensions" else 0)
            value = float((split(amount)[order] * part).sum())
            if group != "bottom half" and label in ("equities", "business"):  # the list's holdings, in the national proportion
                value += listed * national[ASSETS[label][1]] / both
            put("parts", group, label, round(100 * value / whole, 2))
    return out


def accounts(folder):
    """The Federal Reserve's distributional accounts: each group's share of net worth, by household, pensions and durables included."""
    with zipfile.ZipFile(folder / "dfa.zip") as z:
        rows = list(csv.DictReader(io.StringIO(z.read("dfa-networth-shares.csv").decode("utf-8-sig"))))
    names = {"TopPt1": "top 0.1%", "RemainingTop1": "next 0.9%", "Next9": "next 9%", "Next40": "next 40%", "Bottom50": "bottom half"}
    return [("DFA", year, "households, third quarter", names[r["Category"]], "share of net worth", "per cent", r["Net worth"])
            for year in (1989, 2025) for r in rows if r["Date"] == f"{year}:Q3"]


def main(folder):
    folder = Path(folder)
    figures, percentiles = [], []
    for year in WAVES:
        rows = load(folder, year)
        out, fine = tabulate(rows, year)
        if year in RECIPE_YEARS:
            out += wid_recipe(folder, rows, year)
        figures += out
        percentiles += fine
        outside = 1 - (rows.WGT * rows.adults).sum() / (rows.WGT * rows["household adults"]).sum()
        income = Ranked(rows.INCOME, rows.WGT, rows.case, rows.consumer).between(0.5, 0.501)["lowest"]
        print(year, f"families {rows.WGT.sum() / 1e6:.1f}m, adults {(rows.WGT * rows.adults).sum() / 1e6:.1f}m, "
              f"{100 * outside:.1f}% of household adults outside the survey's unit, median income {income:,.0f}")
    figures += accounts(folder) + OTHERS
    (OUT / "extracts").mkdir(parents=True, exist_ok=True)
    for path, head, table in ((OUT / "figures.csv", FIELDS, figures),
                              (OUT / "extracts" / "percentiles.csv",
                               ["year", "unit", "percentile", "mean", "share_pct", "lowest", "interviews", "below_zero_pct"], percentiles)):
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(head)
            w.writerows(table)
        print(path.name, len(table), "rows")


if __name__ == "__main__":
    main(sys.argv[1])
