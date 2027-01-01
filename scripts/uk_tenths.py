"""Great Britain per adult, with its top, from inequality/united-kingdom/figures.csv (filled by scripts/dossier_uk.py).

The Office for National Statistics publishes its Wealth and Assets Survey by household. Four things are done to it, each our own:
1. Pensions and household goods come out of each household tenth's average; vehicles stay, at their part of physical wealth. The tenths keep the
   office's ranking.
2. Private businesses, which the official total leaves out, and the very rich the survey misses are added to the top, by the factor the Wealth
   Tax Commission's background paper finds for 2016-18.
3. Households by type are placed on the ranking from their published quarter points, and the adults in a household are set band by band, so that
   each wealth band holds its published number of adults.
4. Each household's wealth is split equally among its adults, and the adults are ranked.
scripts/test_per_adult.py shows how close steps 3 and 4 come on Italian and Mexican household records.

Run: python scripts/uk_tenths.py     rewrites inequality/united-kingdom/estimate.csv and top.csv and the United Kingdom's rows of
inequality/adjustments.csv
"""
import csv
import functools
from pathlib import Path

import per_adult
from per_adult import np

OUT = Path(__file__).resolve().parent.parent / "inequality" / "united-kingdom"
TENTHS = [f"tenth {t}" for t in range(1, 11)]

# the household types of table 2.9, and the adults each name settles
TYPES = ("single, over pension age", "single, under pension age", "couple, both over pension age", "couple, both under pension age",
         "couple, one over pension age", "couple, dependent children", "couple, non-dependent children", "lone parent, dependent children",
         "lone parent, non-dependent children", "other or two or more households")
BASE = (1, 1, 2, 2, 2, 2, 2, 1, 1, 2)
OPEN = (6, 8, 9)  # grown children or further adults on top: how many is set in each wealth band
BANDS = (20e3, 85e3, 200e3, 300e3, 500e3, 1e6)  # the limits between the wealth bands of tables 2.5 and 2.11
BAND_NAMES = ("under 20000", "20000 to 85000", "85000 to 200000", "200000 to 300000", "300000 to 500000", "500000 to 1000000", "1000000 and over")
AGES = {"16-24": 5 / 9, "25-34": 1, "35-44": 1, "45-54": 1, "55-64": 1, "65+": 1}  # the part of each age group that is 20 or over
PARTS = ("property", "financial", "pension", "physical")  # the four parts of the office's total
ANCHOR = 2017  # the round (2016-18) for which the paper gives the top with businesses and rich list
AAM_YEAR = {2007: 2006, 2009: 2009, 2011: 2012, 2013: 2012, 2015: 2012, 2017: 2012}  # the estate study's nearest figures; they end in 2013
LINES = (2.5e5, 5e5, 1e6, 2e6, 5e6, 1e7, 5e7, 1e8, 2.5e8, 1e9)
FEWEST = 100  # an amount with fewer units above it is left out

ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]
SURVEY_STEP = {"adults": "Survey without pensions and household goods, split per adult", "households": "Survey without pensions and household goods"}
ADDED = "Private businesses and the very rich"
CONSUMER, STUDENT = "Consumer debt the survey misses", "Student loans the survey misses"
TAX, CARS = "Unpaid tax and council tax", "Vehicles, if more or less than a fifth of physical wealth"
ONS = "https://www.ons.gov.uk/peoplepopulationandcommunity/personalandhouseholdfinances/incomeandwealth/datasets/"


# ---- the model: pure functions, also run on household records by scripts/test_per_adult.py

def shaped(means, floor, number, add=(0, 0)):
    """Household tenth means as brackets for per_adult.households().

    The limits between tenths are not published, so the middle between two means stands for them. floor: the least wealth in the richest tenth, as
    a share of its mean; above it the tail thins as a Pareto tail does, which also gives the top 1%. add: wealth added to the next 9% and to the
    top 1% (all households together), for what the survey leaves out.
    """
    edges = [(a + b) / 2 for a, b in zip(means[:8], means[1:9])] + [floor * means[9]]
    brackets = [(k / 10, (k + 1) / 10, means[k], None if k == 0 else edges[k - 1], edges[k]) for k in range(9)]
    p99 = floor * means[9] * 10 ** (1 - floor)
    top = p99 / floor
    following = (10 * means[9] - top) / 9
    raised = following + add[0] / (0.09 * number)
    p99 *= raised / following
    return brackets + [(0.9, 0.99, raised, edges[8], p99), (0.99, 1.0, top + add[1] / (0.01 * number), p99, None)]


def model(total, counted, floor, number, types, per_band, add=(0, 0), apart=False):
    """One year's adults and households, each poorest first as (values, number at each), and the adults added per household of an open type.

    total: mean wealth of each household tenth as the office ranks them (pensions and goods in), which places the household types;
    counted: the same tenths' means on the basis wanted. types: {type: (households, 25th, 50th, 75th percentile of total wealth)}.
    per_band: adults per household in each wealth band. apart: only the adults a type's name settles (a single person or a couple) share the
    household's wealth, and the other adults are counted with none, as the nearest the tables allow to giving each their own.
    """
    placing, weights = per_adult.households(shaped(total, floor, number), number)
    values, _ = per_adult.households(shaped(counted, floor, number, add), number)
    names, placed = per_adult.place_by_quartiles(placing, weights, types)
    size = np.tile(np.array([BASE[TYPES.index(t)] for t in names], dtype=float), (len(weights), 1))
    open_types = np.array([TYPES.index(t) in OPEN for t in names])
    band = np.searchsorted(BANDS, placing, side="right")
    extra = []
    for b in range(len(BANDS) + 1):
        here = band == b
        if not here.any():
            extra.append(0.0)
            continue
        held = placed[here].sum(axis=0)
        more = max(0.0, (per_band[b] * held.sum() - (held * size[here][0]).sum()) / held[open_types].sum())
        size[np.ix_(here, open_types)] += more
        extra.append(float(more))
    order = np.argsort(values, kind="stable")
    households = (values[order], weights[order])
    if not apart:
        return per_adult.adults(values, placed, names, size), households, extra
    own = np.tile(np.array([BASE[TYPES.index(t)] for t in names], dtype=float), (len(weights), 1))
    shared, count = per_adult.adults(values, placed, names, own)
    others = (placed * (size - own)).sum()
    shared, count = np.append(shared, 0.0), np.append(count, others)
    order = np.argsort(shared, kind="stable")
    return (shared[order], count[order]), households, extra


# ---- the office's tables

def read_tables(rows):
    return {(table, int(year), breakdown, group, item, measure): float(value) for table, year, breakdown, group, item, measure, value in rows}


def waves(v):
    return sorted({k[1] for k in v if k[0] == "ONS-total"})


def held(v, year, t, item):
    """A household tenth's aggregate of one part, in pounds (tables 2.2)."""
    return v["ONS-total", year, "wealth tenth", f"tenth {t}", item, "GBP million"] * 1e6


def households(v, year, t):
    return v["ONS-total", year, "wealth tenth", f"tenth {t}", "households", "households"]


def vehicles(v, year):
    return v["ONS-physical", year, "all households", "all", "vehicles, part of physical wealth", "per cent"] / 100


def standard(v, year):
    """Our standard, as the part of each of the office's four parts that is counted."""
    return {"property": 1, "financial": 1, "pension": 0, "physical": vehicles(v, year)}


def means(v, year, weights=None):
    """Mean wealth of each household tenth, counting each part as `weights` says; without weights, the office's own total."""
    if weights is None:
        return [held(v, year, t, "total") / households(v, year, t) for t in range(1, 11)]
    return [sum(weights[p] * held(v, year, t, p) for p in PARTS) / households(v, year, t) for t in range(1, 11)]


def number(v, year):
    return sum(households(v, year, t) for t in range(1, 11))


def floor(v):
    """The least total wealth in the richest tenth, as a share of the tenth's mean (2020-22, the one round with percentile points)."""
    return v["ONS-percentiles", 2021, "percentile", "90", "total wealth", "GBP"] / means(v, 2021)[9]


def types(v, year):
    def at(t, item, measure):
        return v["ONS-total", year, "household type", t, item, measure]

    return {t: (at(t, "households", "households"), *(at(t, f"{q} percentile", "GBP") for q in ("25th", "50th", "75th"))) for t in TYPES}


def per_band(v, year):
    """Adults, 20 and over, per household in each wealth band (tables 2.5 and 2.11)."""
    out = []
    for band in BAND_NAMES:
        people = 0
        for age, part in AGES.items():
            across = sum(v["ONS-total", year, "age by wealth band", age, b, "per cent"] for b in BAND_NAMES)  # whole per cents, as printed
            people += v["ONS-total", year, "age by wealth band", age, band, "per cent"] / across * v[
                "ONS-total", year, "age by wealth band", age, "all", "people"] * part
        out.append(people / v["ONS-total", year, "wealth band", band, "households", "households"])
    return out


def top_of(v, year):
    """The survey's own top 1% and next 9% of households, in pounds, on the office's total."""
    richest = means(v, year)[9] * households(v, year, 10)
    one = richest * 10 ** -floor(v)  # the top 1% of a tenth shaped as shaped() shapes it
    return one, richest - one


def added(v, year):
    """What businesses and the rich list add to (the next 9%, the top 1%), in pounds."""
    def paper(item):
        return v["WTC", ANCHOR, "all", "all", item, "GBP" if item == "total wealth" else "per cent"]

    total = paper("total wealth")
    one, following = top_of(v, ANCHOR)
    more_one = paper("share of the richest 1%, with rich list") / 100 * total - one
    more_tenth = paper("share of the richest tenth, with rich list") / 100 * total - (one + following)
    factors = (max(0.0, more_tenth - more_one) / following, more_one / one)
    one_now, following_now = top_of(v, year)
    return factors[0] * following_now, factors[1] * one_now


@functools.lru_cache(maxsize=64)
def _model(key, year, weights, top, apart):
    v = dict(key)
    chosen = dict(weights)
    return model(means(v, year), means(v, year, chosen), floor(v), number(v, year), types(v, year),
                 per_band(v, year), added(v, year) if top else (0, 0), apart)


def run(v, year, weights=None, top=True, apart=False):
    """model() on one year's tables. weights: what is counted (our standard if none); top: add what the survey leaves out."""
    return _model(tuple(sorted(v.items())), year, tuple(sorted((weights or standard(v, year)).items())), top, apart)


# ---- the files

def adjustments(v, year):
    """What the estimate takes off the two poorest tenths, as rows of adjustments.csv in GBP billion."""
    series = {code: [value for k, value in v.items() if k[0] == "BoE" and k[4] == code]
              for code in ("consumer credit excluding student loans", "consumer credit including student loans")}
    without, including = (sum(x) / len(x) / 1e3 for x in series.values())
    part = number(v, year) / 1e6 / v["ONS-households", year, "UK", "all", "households", "million"]
    students = v["ONS-debt", year, "surveyed", "all", "student loans", "GBP billion"]
    surveyed = v["ONS-financial", year, "surveyed", "all", "financial liabilities", "GBP billion"] - students
    gaps = {CONSUMER: without * part - surveyed, STUDENT: (including - without) * part - students}
    owed = v["HMRC", year, "UK", "all", "tax debt balance", "GBP billion"] * 0.38 + v[
        "LocalGov", year, "England", "all", "council tax outstanding", "GBP billion"] + v[
        "Welsh-Government", year, "Wales", "all", "council tax outstanding", "GBP million"] / 1e3
    debt = [v["ONS-debt", year, "wealth tenth", f"tenth {t}", "financial debt", "GBP billion"] for t in range(1, 11)]
    boe, survey = "https://www.bankofengland.co.uk/boeapps/database/", ONS + "householddebtwealthingreatbritain"
    notes = {
        CONSUMER: (f"Lenders' consumer credit averaged GBP {without:.1f}bn over the survey period (Bank of England, whole UK), the survey records "
                   f"{surveyed:.0f}bn for Great Britain. The tenth holds {{share:.1%}} of the financial debt the survey does record, and we give it that "
                   "part of the gap: none, half or all of it. Part of the gap is card balances paid off each month, so the deepest case is an outer bound"),
        STUDENT: (f"Student Loans Company loans averaged GBP {including - without:.1f}bn (whole UK), the survey records {students:.0f}bn. The tenth "
                  "holds {share:.1%} of the financial debt the survey does record, and we give it that part of the gap: none, half or all of it. "
                  "Borrowers abroad or in student halls are not surveyed, and the government expects about half of recent lending never to be repaid, "
                  "so the deepest case is an outer bound")}
    tax_url = ("https://www.gov.uk/government/publications/hmrc-annual-report-and-accounts-2020-to-2021/hmrcs-annual-report-and-accounts-2020-to-2021-"
               "performance-overview|https://www.localgov.co.uk/Council-tax-debt-rises-to-4.4bn/52523|"
               "https://www.gov.wales/council-tax-collection-rates-april-2020-march-2021")
    tax_note = ("HMRC was owed GBP 57.5bn in March 2021, businesses and pandemic deferrals included; we take individuals to owe 38% of it. "
                "Households in England and Wales owed 4.6bn of council tax. Nothing says who owes it, so everyone gets the average")
    out = []
    for t in (1, 2):
        share = round(debt[t - 1] / sum(debt), 3)
        for item in (CONSUMER, STUDENT):
            out.append(["united-kingdom", year, item, t, 0, round(gaps[item] / 2, 2), round(gaps[item], 2), share, share, share, "sources",
                        f"{boe}|{survey}", notes[item].format(share=share)])
        out.append(["united-kingdom", year, TAX, t, 0, round(owed / 2, 2), round(owed, 2), 0.1, 0.1, 0.1, "sources", tax_url, tax_note])
        cars = round(vehicles(v, year) * held(v, year, t, "physical") / 1e9, 2)
        out.append(["united-kingdom", year, CARS, t, -cars, 0, cars, 1, 1, 1, "assumption", "",
                    f"How much of this tenth's physical wealth is vehicles is not published. Central: {vehicles(v, year):.0%}, as for all households. "
                    "Shallowest: twice that. Deepest: none"])
    return out


def published(v):
    """The amounts two studies publish for the top, as rows of top.csv."""
    out = []
    for table, unit, count_name, evidence in (
            ("Advani-2020", "individuals, survey and rich list", "individuals", "published (Wealth Tax Commission), pensions included"),
            ("Tippet-Zucman", "households, rich lists", "households", "published (Tippet and Zucman)")):
        for key in sorted((k for k in v if k[0] == table and k[4] == count_name), key=lambda k: int(k[3])):
            excess = v[table, key[1], "above", key[3], "wealth above it", "GBP"]
            out.append(dict(year=key[1], unit=unit, kind="amount", name=key[3], case="central", units_above=round(v[key]), excess=round(excess),
                            share_pct="", begins_at="", records="", evidence=evidence))
    return out


@functools.lru_cache(maxsize=2)
def _results(rows):
    v = read_tables(rows)
    years = waves(v)
    last = years[-1]
    estimate, top, tenths = [], [], {}
    taken = adjustments(v, last)

    def rows_for(year, unit, survey, corrected, each):
        """The tenths of one unit: each step, and the share of all net wealth. each: units in a tenth."""
        def off(t, item, case):
            found = [r for r in taken if r[3] == t and r[2] == item] if year == last else []
            return sum(r[4 + case] * r[7] * 1e9 / each for r in found)

        items = (CONSUMER, STUDENT, TAX, CARS)
        cases = [[m - sum(off(t, i, c) for i in items) for t, m in enumerate(corrected, 1)] for c in (2, 1, 0)]  # deep, central, shallow
        deep, central, shallow = cases
        for i, g in enumerate(TENTHS):
            def amount(step, d, c, s):
                estimate.append((year, unit, g, "amount", step, round(d), round(c), round(s)))

            amount(SURVEY_STEP[unit], survey[i], survey[i], survey[i])
            if i >= 8:
                more = corrected[i] - survey[i]
                amount(ADDED, more, more, more)
            if year == last and i < 2:
                for item in items:
                    amount(item, *(-off(i + 1, item, c) for c in (2, 1, 0)))
            amount("Our estimate", deep[i], central[i], shallow[i])
            share = lambda value: round(100 * value / (sum(central) + value - central[i]), 3)
            estimate.append((year, unit, g, "percent of all net wealth", "Our estimate", share(deep[i]), share(central[i]), share(shallow[i])))

    for year in years:
        adults, homes, _ = run(v, year)
        plain_adults, plain_homes, _ = run(v, year, top=False)
        for unit, (with_list, alone) in (("adults", (adults, plain_adults)), ("households", (homes, plain_homes))):
            summary, plain = per_adult.summary(*with_list), per_adult.summary(*alone)
            units = with_list[1].sum()
            rows_for(year, unit, [plain[g][1] for g in TENTHS], [summary[g][1] for g in TENTHS], units / 10)
            if unit == "adults":
                tenths[year] = [(units / 10, summary[g][1], summary[g][0]) for g in TENTHS]
            for case, (values, count), evidence in (("central", with_list, "survey with businesses and rich list added; the tail is fitted"),
                                                    ("low", alone, "survey alone; the tail is fitted")):
                for name, fraction in (("top 10%", 0.1), ("top 5%", 0.05), ("top 1%", 0.01), ("top 0.1%", 0.001), ("top 0.01%", 0.0001)):
                    wealth, lowest = per_adult.between(values, count, [1 - fraction, 1.0])
                    top.append(dict(year=year, unit=unit, kind="group", name=name, case=case, units_above=round(count.sum() * fraction), excess="",
                                    share_pct=round(100 * wealth[0] / (values * count).sum(), 2), begins_at=round(float(lowest[0])), records="",
                                    evidence=evidence))
                for line in LINES:
                    over, excess = per_adult.above(values, count, line)
                    if over >= FEWEST:
                        top.append(dict(year=year, unit=unit, kind="amount", name=f"{line:.0f}", case=case, units_above=round(float(over)),
                                        excess=round(float(excess)), share_pct="", begins_at="", records="", evidence=evidence))
    return estimate, top + published(v), tenths


def results(rows):
    """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
    adults as (adults, mean, share of all net wealth)})."""
    return _results(tuple(tuple(r) for r in rows))


def adjustment_rows(rows):
    """The United Kingdom's rows of inequality/adjustments.csv."""
    v = read_tables(rows)
    return adjustments(v, waves(v)[-1])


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
    mine = [i for i, r in enumerate(table) if r[0] == "united-kingdom"]
    rest = [r for r in table if r[0] != "united-kingdom"]
    rest[mine[0]:mine[0]] = adjustment_rows(rows)  # the rows stand where they stood
    with open(shared, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rest)


if __name__ == "__main__":
    main()
