"""Great Britain's source figures into inequality/united-kingdom/figures.csv.

Run: python -I -X utf8 scripts/dossier_uk.py <folder of downloads>
The folder holds, from the Office for National Statistics' "Wealth in Great Britain" datasets, totalwealth.xlsx, physicalwealth.xlsx and
householddebt.xlsx, and pct.xlsx (ad hoc request 3134, percentile points of 2020-22). Needs openpyxl. Every figure is a published total,
average or percentile; no household records are read.

The Bank of England's monthly series are kept from the figures.csv already there. The figures from the studies are typed in below.

It also rebuilds WID's own recipe from the office's tables (wid_recipe), to trace why its figures differ from ours.
"""
import csv
import re
import site
import sys
import warnings
from pathlib import Path

sys.path.append(site.getusersitepackages())
sys.path.insert(0, str(Path(__file__).resolve().parent))
import openpyxl  # noqa: E402

import per_adult  # noqa: E402
import uk_tenths  # noqa: E402

OUT = uk_tenths.OUT
FIELDS = ["table", "year", "breakdown", "group", "item", "measure", "value"]
ROUNDS = {("July", 2006): 2007, ("July", 2008): 2009, ("July", 2010): 2011, ("July", 2012): 2013, ("April", 2014): 2015,
          ("April", 2016): 2017, ("April", 2018): 2019, ("April", 2020): 2021}  # July 2014 to June 2016 overlaps the April round: left out
PART_NAMES = {"total wealth": "total", "property wealth": "property", "financial wealth": "financial", "physical wealth": "physical",
              "private pension wealth": "pension"}
TYPE_LABELS = 10
DEBT_ITEMS_7_2 = {"Credit, store and charge cards2": "credit, store and charge cards", "Mail order": "mail order", "Hire purchase": "hire purchase",
                  "All loans (excl student loans)": "loans other than student loans", "Overdrawn current accounts": "overdrafts",
                  "Student loans from Student Loan Company": "student loans"}


def typed():
    """table, year, breakdown, group, item, measure, value: read by hand from the source named in sources.csv."""
    # Advani, Bangham and Leslie (2021): the survey with businesses and goods revalued, then the Sunday Times rich list and a fitted tail
    for item, value in (("total wealth", 15.1e12),):
        yield "WTC", 2017, "all", "all", item, "GBP", value
    for item, value in (("share of the richest tenth, survey", 51), ("share of the richest 1%, survey", 18),
                        ("share of the richest tenth, with rich list", 55), ("share of the richest 1%, with rich list", 23),
                        ("share of the richest tenth, with rich list, without pensions", 61),
                        ("share of the richest 1%, with rich list, without pensions", 31)):
        yield "WTC", 2017, "all", "all", item, "per cent", value
    for part, survey, accounts in (("property, net", 5.1, 3.9), ("pension", 6.1, 3.7), ("financial, net", 1.7, 2.4), ("business", 1.0, 0.04)):
        yield "WTC", 2017, "balance sheet", "survey", part, "GBP trillion", survey
        yield "WTC", 2017, "balance sheet", "national accounts", part, "GBP trillion", accounts
    # Alvaredo, Atkinson and Morelli (2018), table G1: estate tax records; 2006 is 2005-07, 2009 is 2008-10, 2012 is 2011-13
    for year, values in ((2006, (52.0, 38.6, 19.9)), (2009, (54.0, 40.3, 20.6)), (2012, (51.9, 39.0, 19.9))):
        for group, value in zip(("top 10%", "top 5%", "top 1%"), values):
            yield "AAM", year, "estate method", group, "share of all net wealth", "per cent", value
    # Advani, Hughson and Tarrant, table 4: wealth above each line, individuals, worked back from the revenue of a 5% tax
    for line, count, excess in ((250_000, 15_537_000, 8688.9e9), (500_000, 8_240_000, 5844.4e9), (1_000_000, 3_035_000, 3266.7e9),
                                (2_000_000, 631_000, 1822.2e9), (5_000_000, 83_000, 1177.8e9), (10_000_000, 22_000, 977.8e9)):
        yield "Advani-2020", 2017, "above", line, "individuals", "number", count
        yield "Advani-2020", 2017, "above", line, "wealth above it", "GBP", excess
    # Tippet and Zucman (2026), table 2: households
    for line, count, excess in ((50_000_000, 1710, 610.4e9), (100_000_000, 946, 547.9e9), (250_000_000, 444, 455.2e9),
                                (1_000_000_000, 129, 288.5e9)):
        yield "Tippet-Zucman", 2026, "above", line, "households", "number", count
        yield "Tippet-Zucman", 2026, "above", line, "wealth above it", "GBP", excess
    yield "ONS-households", 2021, "UK", "all", "households", "million", 28.1
    yield "ONS-financial", 2021, "surveyed", "all", "financial liabilities", "GBP billion", 146
    yield "HMRC", 2021, "UK", "all", "tax debt balance", "GBP billion", 57.5
    yield "LocalGov", 2021, "England", "all", "council tax outstanding", "GBP billion", 4.4
    yield "Welsh-Government", 2021, "Wales", "all", "council tax outstanding", "GBP million", 157
    yield "DfE", 2021, "England", "all", "Plan 2 lending not expected to be repaid", "per cent", 53


def text(cell):
    return " ".join(str(cell).split()) if cell is not None else ""


def round_of(cell):
    found = re.search(r"(July|April) (\d{4})", text(cell))
    return ROUNDS.get((found[1], int(found[2]))) if found else None


def sheet(folder, name, title):
    return list(openpyxl.load_workbook(folder / name, read_only=True, data_only=True)[title].iter_rows(values_only=True))


def columns(rows):
    """The header row of rounds: its index and {column: year}."""
    for i, row in enumerate(rows):
        found = {c: round_of(cell) for c, cell in enumerate(row) if round_of(cell)}
        if len(found) > 3:
            return i, found
    raise SystemExit("no header row of survey rounds")


def blocks(rows):
    """(block heading, row label, {year: value}) for each row under the header; the heading is the last text seen in the first column."""
    at, cols = columns(rows)
    heading = ""
    for row in rows[at + 1:]:
        heading = text(row[0]) or heading
        yield heading, text(row[1]), {year: row[c] for c, year in cols.items() if isinstance(row[c], (int, float))}


def total_wealth(folder):
    book = "totalwealth.xlsx"
    for heading, label, values in blocks(sheet(folder, book, "Table 2.2")):
        decile = re.search(r"Decile (\d+)", label)
        if not decile:
            continue
        for year, value in values.items():
            if heading.startswith("Weighted"):
                yield "ONS-total", year, "wealth tenth", f"tenth {decile[1]}", "households", "households", value
            elif heading.startswith("Aggregate"):
                part = next(short for long, short in PART_NAMES.items() if f"Aggregate {long}" in heading.replace("total wealth", "total wealth")
                            or (long == "private pension wealth" and "private pension" in heading))
                yield "ONS-total", year, "wealth tenth", f"tenth {decile[1]}", part, "GBP million", value
    for heading, label, values in blocks(sheet(folder, book, "Table 2.4")):
        point = re.search(r"(\d+th) percentile", heading)
        if point:
            basis = "without pensions" if "excluding" in label else "with pensions"
            for year, value in values.items():
                yield "ONS-total", year, f"percentile point, {basis}", point[1], "total wealth", "GBP", value
    seen = 0
    for heading, label, values in blocks(sheet(folder, book, "Table 2.5")):
        if heading.startswith("Weighted") and not label.startswith("All"):
            for year, value in values.items():
                yield "ONS-total", year, "wealth band", uk_tenths.BAND_NAMES[seen], "households", "households", value
            seen += 1
    assert seen == len(uk_tenths.BAND_NAMES), "table 2.5: unexpected bands"
    counts = {}
    for heading, label, values in blocks(sheet(folder, book, "Table 2.9")):
        point = re.search(r"(\d+th) percentile", heading)
        if label.startswith("All") or not label or not (point or heading.startswith("Weighted")):
            continue
        item, measure = (f"{point[1]} percentile", "GBP") if point else ("households", "households")
        i = counts.get(item, 0)
        counts[item] = i + 1
        for year, value in values.items():
            yield "ONS-total", year, "household type", uk_tenths.TYPES[i], item, measure, value
    assert set(counts.values()) == {TYPE_LABELS}, "table 2.9: unexpected types"
    year = None
    for row in sheet(folder, book, "Table 2.11"):
        if text(row[0]):
            year = round_of(row[0])
        age = text(row[1])
        if year and (age in uk_tenths.AGES):
            for band, value in zip(uk_tenths.BAND_NAMES, row[2:9]):
                yield "ONS-total", year, "age by wealth band", age, band, "per cent", float(value)
            yield "ONS-total", year, "age by wealth band", age, "all", "people", float(row[10])


def other_tables(folder):
    for heading, label, values in blocks(sheet(folder, "physicalwealth.xlsx", "4.9")):
        first = next((c for c in (heading, label) if c.startswith("Vehicles")), None)
        if first:
            for year, value in values.items():
                if value <= 100:  # the percentage block; the pounds block stands above it
                    yield "ONS-physical", year, "all households", "all", "vehicles, part of physical wealth", "per cent", value
    rows = sheet(folder, "householddebt.xlsx", "7.3")
    at = next(i for i, row in enumerate(rows) if sum(bool(round_of(c)) for c in row) > 3)
    starts = {c: round_of(cell) for c, cell in enumerate(rows[at]) if round_of(cell)}
    billions = False
    for row in rows[at + 1:]:
        if text(row[1]) or text(row[0]):
            if "Billion" in " ".join(text(c) for c in row[:3]):
                billions = True
                continue
            if "percentile" in " ".join(text(c) for c in row[:3]):
                billions = False
        decile = re.search(r"Decile (\d+)", " ".join(text(c) for c in row[:1]))
        if billions and decile:
            for c, year in starts.items():
                yield "ONS-debt", year, "wealth tenth", f"tenth {decile[1]}", "property debt", "GBP billion", row[c]
                yield "ONS-debt", year, "wealth tenth", f"tenth {decile[1]}", "financial debt", "GBP billion", row[c + 1]
    rows = sheet(folder, "householddebt.xlsx", "7.2 ")
    found = 0
    for row in rows:
        name = DEBT_ITEMS_7_2.get(text(row[0]) or text(row[1]))
        values = [c for c in row if isinstance(c, (int, float))]
        if name and values and found < len(DEBT_ITEMS_7_2):
            found += 1
            yield "ONS-debt", 2021, "surveyed", "all", name, "GBP billion", values[-1]
    for row in sheet(folder, "pct.xlsx", "Table 1"):
        point = re.match(r"(\d+)(st|nd|rd|th)\b", text(row[0]))
        if point and (int(point[1]) % 10 == 0 or int(point[1]) in (25, 75, 95, 99)):
            yield "ONS-percentiles", 2021, "percentile", point[1], "total wealth", "GBP", row[5]


def bank_series():
    """The Bank of England's monthly figures, as already in figures.csv."""
    codes = {"consumer credit excluding student loans (LPMBI2O)": "consumer credit excluding student loans",
             "consumer credit including student loans (LPMVZRI)": "consumer credit including student loans"}
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        for r in list(csv.reader(f))[1:]:
            if r[0] == "BoE database":
                yield "BoE", 2021, r[1], "UK", codes[r[3]], "GBP million", r[5]
            elif r[0] == "BoE":
                yield tuple(r)


def rounded(value):
    value = float(value)
    return int(value) if value == int(value) else value


def wid_recipe(rows):
    """WID's own recipe for Britain, step by step from the office's tables (Blanchet and Martinez-Toledano, appendix A.10, after Alvaredo,
    Atkinson and Morelli): the survey with private pensions and without durable goods, each part scaled to the national accounts, couples
    split between the two of them and everyone else on their own, and the top 5% taken from estate tax records. Steps are cumulative; the last adds the cars back."""
    v = uk_tenths.read_tables(rows)

    def at(side, part):
        return v["WTC", 2017, "balance sheet", side, part, "GBP trillion"]

    def gross(year, part, debt_item, survey_part):
        """The office's tables with one part's assets scaled to the national accounts and its debts left as the survey has them. The accounts
        print only net amounts; their debts are taken to equal the survey's, so the assets make up the difference."""
        keys = [("ONS-total", year, "wealth tenth", f"tenth {t}", part, "GBP million") for t in range(1, 11)]
        debts = [v["ONS-debt", year, "wealth tenth", f"tenth {t}", debt_item, "GBP billion"] * 1e3 for t in range(1, 11)]
        anchor_debt = sum(v["ONS-debt", 2017, "wealth tenth", f"tenth {t}", debt_item, "GBP billion"] for t in range(1, 11)) / 1e3
        factor = (at("national accounts", survey_part) + anchor_debt) / (at("survey", survey_part) + anchor_debt)
        return {key: (v[key] + debt) * factor - debt for key, debt in zip(keys, debts)}

    pension = at("national accounts", "pension") / at("survey", "pension")
    for year in (y for y in uk_tenths.waves(v) if y <= 2017):
        cars = uk_tenths.vehicles(v, year)
        all_parts = {"property": 1, "financial": 1, "pension": 1, "physical": 0}
        plain = {**all_parts, "physical": cars}
        accounts = {**v, **(gross(year, "property", "property debt", "property, net") if year >= 2011 else {}),
                    **(gross(year, "financial", "financial debt", "financial, net") if year >= 2011 else {})}
        scaled = {**all_parts, "pension": pension}
        if year < 2011:  # no debts by tenth before 2010-12: net amounts are scaled
            scaled = {**scaled, "property": at("national accounts", "property, net") / at("survey", "property, net"),
                      "financial": at("national accounts", "financial, net") / at("survey", "financial, net")}
        steps = [("the survey alone, without businesses or the rich list", v, None, False, False),
                 ("private pensions put back", v, plain, False, False),
                 ("cars left out, as WID leaves out all durable goods", v, all_parts, False, False),
                 ("assets and debts scaled to the national accounts", accounts, scaled, False, False),
                 ("split between partners; other adults at home apart, with nothing", accounts, scaled, True, False),
                 ("the top 5% taken from estate tax records", accounts, scaled, True, True),
                 ("with cars added back", accounts, {**scaled, "physical": cars}, True, True)]
        for name, tables, weights, apart, estates in steps:
            adults, _, _ = uk_tenths.run(tables, year, weights, top=False, apart=apart)
            s = {g: r[0] for g, r in per_adult.summary(*adults).items()}
            shares = {"poorest tenth": s["tenth 1"], "bottom half": s["bottom half"], "top 10%": s["tenth 10"], "top 1%": s["top 1%"]}
            if estates:
                estate = lambda group: v["AAM", uk_tenths.AAM_YEAR[year], "estate method", group, "share of all net wealth", "per cent"]
                rest = (100 - estate("top 5%")) / (100 - s["top 5%"])  # the bottom 95% keeps its own distribution in what is left
                shares = {"poorest tenth": s["tenth 1"] * rest, "bottom half": s["bottom half"] * rest,
                          "top 10%": estate("top 5%") + (s["tenth 10"] - s["top 5%"]) * rest, "top 1%": estate("top 1%")}
            for group, value in shares.items():
                yield "WID-recipe", year, name, group, "share of all net wealth", "per cent", round(float(value), 2)


def main(folder):
    warnings.filterwarnings("ignore", module="openpyxl")
    kept = list(bank_series())
    rows = [(t, y, b, g, i, m, rounded(x)) for source in (total_wealth(folder), other_tables(folder), typed(), kept)
            for t, y, b, g, i, m, x in source if not str(x).startswith("[")]  # suppressed cells
    rows += list(wid_recipe([[str(c) for c in r] for r in rows]))
    with open(OUT / "figures.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        w.writerows(rows)
    print(len(rows), "figures")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
