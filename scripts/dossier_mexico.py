"""Mexico's source figures into inequality/mexico/figures.csv, with the 100 percentiles in extracts/percentiles.csv.

Run: python -I -X utf8 scripts/dossier_mexico.py <records folder> <WID folder>
The records folder holds INEGI's public ENFIH records unpacked into folders named 2019 and 2023 (scripts/enfih_tenths.py reads them). The WID
folder holds two exports from wid.world/data, 1980-2025, shares for equal-split adults: "wid_wealth.zip" (net personal wealth: p0p10, p10p20,
p0p50, p90p100, p99p100, for the countries it observes and Mexico) and "wid_income.zip" (pre-tax national income: p90p100, all countries).
Needs pandas and numpy. Only totals and averages of groups are written.

Our standard, per adult: INEGI's records of what each household owns, less every debt, with retirement accounts, savings life insurance and
household goods left out, split equally among its members aged 20 and over (scripts/enfih_tenths.py says what is counted and corrected).

It also rebuilds WID's Mexico twice: how WID makes it (wid_imputation: a weighted average of the countries it observes, by their likeness in
income inequality, then a billionaire correction; Bajard et al., technical note 2026/14), and what Mexico's own records give on WID's terms
(wid_recipe).
"""
import bisect
import collections
import csv
import io
import math
import site
import sys
import zipfile
from pathlib import Path

sys.path.append(site.getusersitepackages())
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402

import enfih_tenths as enfih  # noqa: E402
import mexico_tenths  # noqa: E402
import per_adult  # noqa: E402
from per_adult import np  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "mexico"
YEARS = (2019, 2023)
ADULT = 20
FIELDS = ["table", "year", "breakdown", "group", "item", "measure", "value"]
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (500_000, 1_000_000, 5_000_000, 10_000_000, 50_000_000, 100_000_000, 500_000_000, 1_000_000_000, 5_000_000_000)
FEWEST = 10  # a group or line with fewer records than this is not written: it would rest on a handful of households
FORBES = {2019: (17, 132.5e9), 2023: (14, 168.9e9)}  # Mexicans on the March 2019 and April 2023 lists, and their net worth together (USD)
PESOS = {2019: (19.3193 + 19.3261) / 2, 2023: (18.6368 + 18.3892 + 18.0948) / 3}  # per USD, monthly averages over the fieldwork (FRED)
OTHERS = [  # table, year, breakdown, group, item, measure, value: read by hand from the source named in sources.csv
    ("BIS-TC", 2019, "all", "all", "credit to households and NPISHs, 30 September", "million peso", 3986350),
    ("BIS-TC", 2023, "all", "all", "credit to households and NPISHs, 31 March", "million peso", 4849513),
    ("SAT-portfolio", 2023, "all", "all", "unpaid tax classed collectible, March 2023", "million peso", 503285),
    ("SAT-portfolio", 2023, "all", "all", "unpaid tax on record, March 2023", "million peso", 1849110),
    ("SAT-debtors", 2023, "all", "all", "unpaid tax on record, end 2023", "million peso", 2300000),
    ("SAT-debtors", 2023, "all", "all", "of which owed by individuals, end 2023", "million peso", 348910),
    *(("Forbes-list", y, "list", "all", item, measure, value) for y, (n, usd) in FORBES.items()
      for item, measure, value in (("families", "number", n), ("net worth", "USD", usd))),
    *(("FRED", y, "all", "all", "pesos per US dollar, over the fieldwork", "peso", round(v, 4)) for y, v in PESOS.items()),
    # INEGI's own result tables (2023, imputed), on its definition of net worth
    ("INEGI-tables", 2023, "all", "all", "net worth as INEGI counts it", "million peso", 37267140.86),
    ("INEGI-tables", 2023, "all", "all", "net worth as INEGI counts it, mean", "peso", 958770),
    ("INEGI-tables", 2023, "all", "all", "net worth as INEGI counts it, median", "peso", 448970),
    ("INEGI-tables", 2023, "wealth group", "90 to 95", "share of net worth", "per cent", 10.47),
    ("INEGI-tables", 2023, "wealth group", "95 to 100", "share of net worth", "per cent", 17.69),
]


def households(folder, year):
    """One year's households: their balance sheet (enfih_tenths.household_table), adults and couples."""
    t = enfih.household_table(Path(folder) / str(year), year)
    c = enfih.read(Path(folder) / str(year), "TCONCENTRADORA")
    keys = [k for k in ("UPM", "FOLIO", "VIV_SEL", "HOGAR") if k in c]
    key = lambda frame: list(zip(*(frame[n].str.strip().str.lstrip("0") for n in keys)))
    people = enfih.read(Path(folder) / str(year), "TSDEM")
    adults, partners = collections.Counter(), collections.Counter()
    for k, relation, age in zip(key(people), people["PAREN"].str.strip(), enfih.number(people, "EDAD")):
        if ADULT <= age < 130:
            adults[k] += 1
            partners[k] += relation in ("1", "2")  # the head and their partner
    t["adults"] = [max(1, adults[k]) for k in key(c)]
    t["partners"] = [min(max(1, partners[k]), 2) for k in key(c)]
    if (t.partners > t.adults).any():
        t["partners"] = np.minimum(t.partners, t.adults)
    t["lent"] = t[list(enfih.DEBTS)].sum(axis=1) - t["debt to people and suppliers"]
    return t


class Ranked:
    """Units (adults or households) from the poorest up: each record's value per unit and the units it stands for."""

    def __init__(self, value, count):
        self.order = np.argsort(value, kind="stable")
        self.value, self.count = value[self.order], count[self.order]
        self.total = float((self.value * self.count).sum())
        self.units = float(self.count.sum())
        self.end = np.cumsum(self.count)

    def held(self, low, high, extra=None):
        """The sum over the units between two population shares of `extra` (per unit, in record order), by default of the value itself."""
        per = self.value if extra is None else extra[self.order]
        start = self.end - self.count
        inside = np.clip(np.minimum(self.end, high * self.units) - np.maximum(start, low * self.units), 0, None)
        return float((inside * per).sum()), float(inside.sum()), int((inside > 1e-9).sum())

    def at(self, share):
        return float(self.value[min(np.searchsorted(self.end, share * self.units), len(self.value) - 1)])


def tabulate(t, year):
    """Every group of one year, for adults and for households."""
    rows = []
    add = lambda breakdown, group, item, measure, value: rows.append((f"ENFIH-{year}", year, breakdown, group, item, measure, value))
    weight = t.weight.to_numpy(float)
    net, reported, lent = (t[c].to_numpy(float) for c in ("net", "net as reported", "lent"))
    for unit, size in (("adult", t.adults.to_numpy(float)), ("household", np.ones(len(t)))):
        count, value = weight * size, net / size
        ranked, as_reported = Ranked(value, count), Ranked(reported / size, count)
        if unit == "household":  # other files here choose their neighbours by this
            owes = t[list(enfih.DEBTS)].sum(axis=1).to_numpy(float) > 0
            add("all", "all", "households with debt", "percent", round(100 * float(weight[owes].sum() / weight.sum()), 2))
        add("all", "all", f"{unit}s", "number", round(ranked.units))
        add("all", "all", f"{unit}s, net worth", "million peso", round(ranked.total / 1e6, 1))
        add("all", "all", f"{unit}s, debts to lenders", "million peso", round(float((lent * weight).sum()) / 1e6, 1))
        for k in range(10):
            held, units, records = ranked.held(k / 10, (k + 1) / 10)
            group = f"tenth {k + 1}"
            add(f"{unit} tenth", group, f"{unit}s", "number", round(units))
            add(f"{unit} tenth", group, "records", "number", records)
            add(f"{unit} tenth", group, "net worth", "peso", round(held / units))
            add(f"{unit} tenth", group, "share of debts to lenders", "percent",
                round(100 * ranked.held(k / 10, (k + 1) / 10, lent / size)[0] / float((lent * weight).sum()), 2))
            held, units, _ = as_reported.held(k / 10, (k + 1) / 10)
            add(f"{unit} tenth, loans as reported", group, "net worth", "peso", round(held / units))
        for name, share in TOPS.items():
            held, units, records = ranked.held(1 - share, 1)
            if records >= FEWEST:
                add(f"{unit} top", name, "net worth", "million peso", round(held / 1e6, 1))
                add(f"{unit} top", name, "begins at", "peso", round(ranked.at(1 - share)))
                add(f"{unit} top", name, "records", "number", records)
        for line in LINES:
            over = ranked.value > line
            if over.sum() >= FEWEST:
                add(f"{unit}s above", str(line), f"{unit}s", "number", round(float(ranked.count[over].sum())))
                add(f"{unit}s above", str(line), "excess", "million peso", round(float(((ranked.value[over] - line) * ranked.count[over]).sum()) / 1e6, 1))
                add(f"{unit}s above", str(line), "records", "number", int(over.sum()))
    return rows


def percentiles(t, year):
    """The 100 percentiles of adults and households: mean and lowest wealth."""
    out = []
    weight = t.weight.to_numpy(float)
    for unit, size in (("adults", t.adults.to_numpy(float)), ("households", np.ones(len(t)))):
        ranked = Ranked(t.net.to_numpy(float) / size, weight * size)
        for p in range(100):
            held, units, records = ranked.held(p / 100, (p + 1) / 100)
            if records >= FEWEST:
                out.append((year, unit, p + 1, round(held / units), round(ranked.at(p / 100)) if p else ""))
    return out


def wid_recipe(t, year):
    """What Mexico's own records give on WID's terms, step by step (cumulative), the last adding the cars back."""
    weight = t.weight.to_numpy(float)
    adults, partners = t.adults.to_numpy(float), t.partners.to_numpy(float)
    net, cars = t.net.to_numpy(float), t["vehicles"].to_numpy(float)
    pensions = (t["retirement accounts"] + t["savings life insurance"]).to_numpy(float)
    lent = t.lent.to_numpy(float)
    lenders = next(r[6] for r in OTHERS if r[0] == "BIS-TC" and r[1] == year) * 1e6
    stretched = (lenders / float((lent * weight).sum()) - 1) * lent  # every loan raised to the lenders' total
    families, usd = FORBES[year]
    list_wealth, list_adults = usd * PESOS[year], 2 * families
    steps = [("the survey alone, split among all adults", net, False, False, False),
             ("retirement accounts and life insurance put back", net + pensions, False, False, False),
             ("cars left out, as WID leaves out all durable goods", net + pensions - cars, False, False, False),
             ("split between partners; other adults at home apart, with nothing", net + pensions - cars, True, False, False),
             ("debts stretched to what lenders report", net + pensions - cars - stretched, True, False, False),
             ("the billionaires of the Forbes list added", net + pensions - cars - stretched, True, True, False),
             ("the fortunes between the survey and the list fitted, as in our figure", net + pensions - cars - stretched, True, True, True),
             ("with cars added back", net + pensions - stretched, True, True, True)]
    for name, value, apart, billionaires, fitted in steps:
        size = partners if apart else adults
        v, n = value / size, weight * size
        if apart:  # the other adults, with nothing
            v, n = np.concatenate([v, np.zeros(len(t))]), np.concatenate([n, weight * (adults - partners)])
        if fitted:  # the richest 1% give way to the tail, as in mexico_tenths.py; the billionaires are in it
            order = np.argsort(v, kind="stable")
            v, n = v[order], n[order]
            end = np.cumsum(n)
            below = np.clip(0.99 * end[-1] - (end - n), 0, n)
            points, counts, _ = mexico_tenths.tail(float(v[np.searchsorted(end, 0.99 * end[-1])]), 0.01 * end[-1], list_adults, list_wealth,
                                                   1e9 * PESOS[year] / 2)
            v, n = np.concatenate([v[below > 0], points]), np.concatenate([below[below > 0], counts])
        elif billionaires:
            v, n = np.append(v, list_wealth / list_adults), np.append(n, list_adults)
        order = np.argsort(v, kind="stable")
        s = per_adult.summary(v[order], n[order])
        for group, key in (("poorest tenth", "tenth 1"), ("bottom half", "bottom half"), ("top 10%", "tenth 10"), ("top 1%", "top 1%")):
            yield "WID-recipe", year, name, group, "share of all net wealth", "per cent", round(float(s[key][0]), 2)


# ---- WID's imputation

OBSERVED = dict(  # the years each country's distribution is observed whole (technical note 2026/14, table A1), from 1980
    AT=(2010, 2017), BE=(1995, 2025), CH=(1981, 2017), CN=(1980, 2015), CY=(2010, 2017), DE=(1993, 2018), DK=(1980, 2012), EE=(2013, 2017),
    ES=(1984, 2015), FI=(1995, 2017), FR=(1980, 2014), GB=(1995, 2018), GR=(2009, 2018), HR=(2017, 2017), HU=(2014, 2017), ID=(2000, 2014),
    IE=(2013, 2018), IN=(1980, 2022), IS=(1997, 2019), IT=(1995, 2016), KR=(2000, 2013), LT=(2018, 2018), LU=(2010, 2018), LV=(2014, 2017),
    MT=(2010, 2017), NL=(1980, 2019), PL=(2014, 2016), PT=(2010, 2017), RU=(1995, 2015), SE=(1980, 2020), SI=(2010, 2017), SK=(2010, 2017),
    US=(1980, 2025), UY=(2009, 2016), ZA=(1993, 2017))
WID_GROUPS = {"poorest tenth": "p0p10", "bottom half": "p0p50", "top 10%": "p90p100", "top 1%": "p99p100"}
BANDWIDTH = 0.27


def wid_export(path):
    """{(country, percentile, year): share} from a wid.world/data export."""
    with zipfile.ZipFile(path) as z:
        name = next(i.filename for i in z.infolist() if not i.filename.split("/")[-1].startswith("WID_Metadata"))
        text = z.read(name).decode("utf-8-sig")
    rows = csv.reader(io.StringIO(text[text.index("\n") + 1:]), delimiter=";")
    next(rows)
    return {(r[1].split()[0].split("_992_j_")[1], r[2].strip(), int(r[3])): float(r[4]) for r in rows if len(r) > 4 and r[4].strip()}


def wid_imputation(folder):
    wealth, income = wid_export(Path(folder) / "wid_wealth.zip"), wid_export(Path(folder) / "wid_income.zip")
    yield from impute(wealth, income, "MX", YEARS)


def impute(wealth, income, country, years):
    """WID's imputation for one country without wealth data, rebuilt: `wealth` and `income` as wid_export() gives them, `wealth` holding the
    country's own WID figures."""
    incomes = {(c, y): v for (c, _, y), v in income.items() if 1980 <= y <= 2025}
    ordered = sorted(incomes.values())
    rank = lambda v: (bisect.bisect_left(ordered, v) + bisect.bisect_right(ordered, v)) / 2 / len(ordered)
    observed = [(c, y) for c, (first, last) in OBSERVED.items() for y in range(first, last + 1)
                if (c, y) in incomes and all((c, g, y) in wealth for g in WID_GROUPS.values())]
    for year in years:
        here = rank(incomes[country, year])
        kernel = {p: math.exp(-0.5 * ((here - rank(incomes[p])) / BANDWIDTH) ** 2) for p in observed}

        def average(pairs, group):
            return 100 * sum(kernel[p] * wealth[p[0], WID_GROUPS[group], p[1]] for p in pairs) / sum(kernel[p] for p in pairs)

        theirs = {g: 100 * wealth[country, code, year] for g, code in WID_GROUPS.items()}
        imputed = {g: average(observed, g) for g in WID_GROUPS}
        added = max(0.0, (theirs["top 1%"] - imputed["top 1%"]) / (100 - imputed["top 1%"]))  # what the billionaire correction moved to the top
        corrected = {g: imputed[g] * (1 - added) + (100 * added if g.startswith("top") else 0) for g in WID_GROUPS}
        yield "WID-imputation", year, "billionaire correction", "all", "share of all wealth moved to the top", "per cent", round(100 * added, 2)
        yield "WID-imputation", year, "countries", "all", "observed", "number", len({c for c, _ in observed})
        for name, values in (("weighted average", imputed), ("with the billionaire correction", corrected),
                             ("without South Africa", {g: average([p for p in observed if p[0] != "ZA"], g) for g in WID_GROUPS}),
                             ("without South Africa or India", {g: average([p for p in observed if p[0] not in ("ZA", "IN")], g) for g in WID_GROUPS})):
            for g in WID_GROUPS:
                yield "WID-imputation", year, name, g, "share of all net wealth", "per cent", round(values[g], 2)
        weights = collections.Counter()
        for (c, _), k in kernel.items():
            weights[c] += k
        for c, k in weights.most_common(6):
            yield "WID-imputation", year, "weight", c, "weight", "per cent", round(100 * k / sum(weights.values()), 1)
            for g in WID_GROUPS:
                yield "WID-imputation", year, "country", c, g, "per cent", round(average([p for p in observed if p[0] == c], g), 2)
    gaps = collections.defaultdict(list)  # how close the rebuilding comes in every year
    for year in range(1980, 2026):
        if (country, year) not in incomes or any((country, g, year) not in wealth for g in WID_GROUPS.values()):
            continue
        here = rank(incomes[country, year])
        k = [math.exp(-0.5 * ((here - rank(incomes[p])) / BANDWIDTH) ** 2) for p in observed]
        m = {g: sum(w * wealth[c, code, y] for w, (c, y) in zip(k, observed)) / sum(k) for g, code in WID_GROUPS.items()}
        added = max(0.0, (wealth[country, "p99p100", year] - m["top 1%"]) / (1 - m["top 1%"]))
        for g, code in WID_GROUPS.items():
            if g != "top 1%":  # the correction is read from the top 1%, so that group fits by construction
                gaps[g].append(abs(100 * (m[g] * (1 - added) + (added if g.startswith("top") else 0) - wealth[country, code, year])))
    for g, values in gaps.items():
        yield "WID-imputation", 2025, "fit, 1980-2025", g, "mean gap to WID", "points", round(sum(values) / len(values), 2)
        yield "WID-imputation", 2025, "fit, 1980-2025", g, "largest gap to WID", "points", round(max(values), 2)


def main(records, wid):
    rows, points = [], []
    for year in YEARS:
        t = households(records, year)
        rows += tabulate(t, year) + list(wid_recipe(t, year))
        points += percentiles(t, year)
        print(year, len(t), "household records")
    rows += OTHERS + list(wid_imputation(wid))
    (OUT / "extracts").mkdir(exist_ok=True)
    for path, header, table in ((OUT / "figures.csv", FIELDS, rows),
                                (OUT / "extracts" / "percentiles.csv", ["year", "unit", "percentile", "mean", "lowest"], points)):
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)
            w.writerows(table)
    print(len(rows), "figures,", len(points), "percentiles")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
