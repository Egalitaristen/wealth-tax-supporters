"""Brazil per adult, with its top, from inequality/brazil/figures.csv (the model rows written by scripts/pof_tenths.py from IBGE's records and the
central bank's loan file).

The household budget survey behind the model barely reaches the very rich and counts no business of one's own. So the richest 1% is replaced by a
Pareto tail that starts where the model's does and ends in the people of the Forbes Brasil list, as for Mexico. The model alone, and the model
with only the listed fortunes added, are kept beside it. Each tenth's range comes from changing one assumption of the model at a time.

Run: python scripts/brazil_tenths.py     rewrites inequality/brazil/estimate.csv and top.csv and Brazil's rows of inequality/adjustments.csv
"""
import csv
import functools
from pathlib import Path

import per_adult
from mexico_tenths import tail
from per_adult import np

OUT = Path(__file__).resolve().parent.parent / "inequality" / "brazil"
YEAR = 2025
TENTHS = [f"tenth {t}" for t in range(1, 11)]
UNITS = ("adults", "households")
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
LINES = (500_000, 1_000_000, 2_000_000, 5_000_000, 10_000_000, 50_000_000, 100_000_000, 500_000_000, 1_000_000_000)
FEWEST = 30  # a survey figure resting on fewer household records is not shown
ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess", "share_pct", "begins_at", "records", "evidence"]
SOURCE = {"adults": "Budget survey model, split among adults", "households": "Budget survey model"}
LIST, FITTED = "Billionaires on the Forbes list", "Fortunes between the survey and the list, fitted"
# range item -> (the model cases behind it, whether it rests on a source or an assumption, links, note)
IBGE = "https://ftp.ibge.gov.br/Orcamentos_Familiares/Pesquisa_de_Orcamentos_Familiares_2024_2025/Microdados/"
RANGES = (
    ("Homes and vehicles valued higher or lower", ("homes and vehicles worth more", "homes and vehicles worth less"), "assumption",
     f"{IBGE}|https://www.moneytimes.com.br/aluguel-residencial-desacelera-mas-ainda-acumula-alta-acima-da-inflacao-aponta-fipezap-igdl/",
     "A home is worth twelve months of its estimated rent divided by a rental yield of 5.9% (8% and 5% at the ends); a vehicle, the yearly tax "
     "paid on it divided by 3% (4% and 2.5%)"),
    ("Bank debt shared out by income instead", ("bank debt shared by income",), "assumption",
     "https://www.bcb.gov.br/pda/desig/scrdata_2025.zip|https://gabriel-zucman.eu/files/PalomoEtal2025.pdf",
     "We give each income band's bank debt to the households in it that record repaying. Palomo and others spread it over everyone in the band "
     "by income; that is the other end. It barely moves the poorest tenth and puts far more debt on the second"),
    ("Only the overdue debts banks report", ("only overdue debts banks report",), "sources",
     "https://www.contabeis.com.br/noticias/73656/brasil-registra-77-milhoes-de-inadimplentes-maior-numero-da-historia/|"
     "https://www.correiobraziliense.com.br/economia/2025/06/7176674-inadimplencia-atinge-77-milhoes-de-brasileiros-segundo-serasa.html",
     "The central figure counts everything on the credit bureau Serasa's records, BRL 465bn owed by 77 million people in May 2025 (press "
     "reports). The other end counts only the BRL 164bn that banks class as in default"),
    ("Tenants twice as often in default", ("tenants twice as often in default",), "assumption", "",
     "We draw the people in default evenly among adults. The other end makes tenants and people in lent homes twice as likely as owners, with "
     "the same number in default"))
LIST_URL = "https://timesbrasil.com.br/brasil/forbes-ranking-lista-os-dez-maiores-bilionarios-do-brasil-em-2025-veja-quem-sao/"


def read_tables(rows):
    return {(table, int(year), breakdown, group, item): float(value) for table, year, breakdown, group, item, _, value in rows}


def pof(v, breakdown, group, item):
    return v.get(("POF-2025", YEAR, breakdown, group, item))


def means(v, unit, case=None):
    return [pof(v, unit if case is None else f"{unit}, {case}", t, "net worth") for t in TENTHS]


def fitted(v, unit):
    """The richest 1% with the tail up to the listed fortunes: (values, units, listed units, listed wealth, the model's top 1% wealth)."""
    each = 2 if unit == "adults" else 1  # a listed person or family as a household of two adults
    entries = v["Forbes-Brasil-2025", YEAR, "", "all", "entries"]
    listed, wealth = entries * each, v["Forbes-Brasil-2025", YEAR, "", "all", "net worth"] * 1e9
    everyone = 0.01 * pof(v, unit, "all", unit)
    points, counts, _ = tail(pof(v, unit, "top 1%", "begins at"), everyone, listed, wealth, 1e9 / each)
    return points, counts, listed, wealth, pof(v, unit, "top 1%", "net worth held") * 1e6


def gaps(v, unit, names):
    """The model's central case less each changed case, per unit of each tenth."""
    central = means(v, unit)
    return [[c - o for c, o in zip(central, means(v, unit, n))] for n in names]


def adjustments(v):
    """The ranges of each tenth of adults and what the top adds, as rows of adjustments.csv in BRL billion (positive is taken off)."""
    units = [pof(v, "adults", t, "adults") for t in TENTHS]
    points, counts, _, wealth, top1 = fitted(v, "adults")
    added = float((points * counts).sum()) - top1
    out = []
    for t in range(1, 11):
        for label, names, basis, url, note in RANGES:
            found = [g[t - 1] * units[t - 1] / 1e9 for g in gaps(v, "adults", names)]
            out.append(["brazil", YEAR, label, t, round(min(0, *found), 2), 0, round(max(0, *found), 2), 1, 1, 1, basis, url, note])
    for label, amount, basis, note in (
            (LIST, wealth, "sources", "The 300 people and families of the August 2025 Forbes Brasil list, BRL 2.0tn at 30 June 2025; the budget "
             "survey does not reach them"),
            (FITTED, added - wealth, "assumption", "The richest 1% of adults replaced by a Pareto curve that starts where the model's does and has "
             "as many households above BRL 1bn as the list; it stands for the fortunes between the survey and the list")):
        bn = round(-amount / 1e9, 2)
        out.append(["brazil", YEAR, label, 10, bn, bn, bn, 1, 1, 1, basis, LIST_URL, note])
    return out


@functools.lru_cache(maxsize=2)
def _results(rows):
    v = read_tables(rows)
    estimate, top, tenths = [], [], {}
    for unit in UNITS:
        central = means(v, unit)
        units = [pof(v, unit, t, unit) for t in TENTHS]
        points, counts, listed, wealth, top1 = fitted(v, unit)
        added = float((points * counts).sum()) - top1
        lists = [0.0] * 9 + [wealth / units[9]]
        between = [0.0] * 9 + [(added - wealth) / units[9]]
        full = [c + a + b for c, a, b in zip(central, lists, between)]
        steps = []
        for label, names, *_ in RANGES:
            found = gaps(v, unit, names)
            steps.append((label, [-max(0, *(g[i] for g in found)) for i in range(10)], [-min(0, *(g[i] for g in found)) for i in range(10)]))
        deep = [f + sum(low[i] for _, low, _ in steps) for i, f in enumerate(full)]
        shallow = [f + sum(high[i] for _, _, high in steps) for i, f in enumerate(full)]
        for i, g in enumerate(TENTHS):
            def amount(step, d, c, s):
                estimate.append((YEAR, unit, g, "amount", step, round(d), round(c), round(s)))

            amount(SOURCE[unit], central[i], central[i], central[i])
            if i == 9:
                amount(LIST, *[lists[i]] * 3)
                amount(FITTED, *[between[i]] * 3)
            for label, low, high in steps:
                amount(label, low[i], 0, high[i])
            amount("Our estimate", deep[i], full[i], shallow[i])
            share = lambda value: round(100 * value * units[i] / (sum(f * n for f, n in zip(full, units)) + (value - full[i]) * units[i]), 3)
            estimate.append((YEAR, unit, g, "percent of all net wealth", "Our estimate", share(deep[i]), share(full[i]), share(shallow[i])))
        if unit == "adults":
            held = [c * n for c, n in zip(central, units)]
            tenths[YEAR] = [(units[i], central[i], 100 * held[i] / sum(held)) for i in range(10)]

        everyone = pof(v, unit, "all", unit)
        total = pof(v, unit, "all", "net worth, total") * 1e6
        whole = total + added

        def row(kind, name, case, number, excess="", share="", begins="", records="", evidence=""):
            top.append(dict(year=YEAR, unit=unit, kind=kind, name=name, case=case, units_above=round(float(number)), excess=excess,
                            share_pct=share, begins_at=begins, records=records, evidence=evidence))

        for name, fraction in TOPS.items():
            wealth_held, begins = pof(v, unit, name, "net worth held") * 1e6, pof(v, unit, name, "begins at")
            records = int(pof(v, unit, name, "household records"))
            if records >= FEWEST:
                row("group", name, "low", everyone * fraction, share=round(100 * wealth_held / total, 2), begins=round(begins), records=records,
                    evidence="budget survey model")
                row("group", name, "list", everyone * fraction, share=round(100 * (wealth_held + wealth) / (total + wealth), 2),
                    begins=round(begins), records=records, evidence="budget survey model plus the Forbes list")
            if fraction >= 0.01:
                wide, lowest, how = wealth_held - top1 + float((points * counts).sum()), begins, "model, with the richest 1% fitted"
            else:
                part, lows = per_adult.between(points, counts, [1 - fraction / 0.01, 1.0])
                wide, lowest, how = float(part[0]), float(lows[0]), "fitted"
            row("group", name, "central", everyone * fraction, share=round(100 * wide / whole, 2), begins=round(float(lowest)), evidence=how)
        start = pof(v, unit, "top 1%", "begins at")
        for line in LINES:
            number, excess = pof(v, unit, f"above {line}", unit), pof(v, unit, f"above {line}", "excess") * 1e6
            records = int(pof(v, unit, f"above {line}", "household records"))
            if records >= FEWEST:
                row("amount", str(line), "low", number, excess=round(excess), records=records, evidence="budget survey model")
                row("amount", str(line), "list", number + listed, excess=round(excess + wealth - listed * line), records=records,
                    evidence="budget survey model plus the Forbes list")
            if line >= start:
                above, over = per_adult.above(points, counts, line)
                row("amount", str(line), "central", above, excess=round(float(over)), evidence="fitted")
            else:
                row("amount", str(line), "central", number, excess=round(excess - top1 + float((points * counts).sum())),
                    evidence="model, with the richest 1% fitted")
    return estimate, top, tenths


def results(rows):
    """Everything the country's files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, {year: each tenth of
    adults as (adults, mean, share of all net wealth), as the model has them before the top is fitted})."""
    return _results(tuple(tuple(r) for r in rows))


def adjustment_rows(rows):
    """Brazil's rows of inequality/adjustments.csv."""
    return adjustments(read_tables(rows))


def read_figures():
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return [r for r in list(csv.reader(f))[1:] if r[0] in ("POF-2025", "Forbes-Brasil-2025")]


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
    at = next((i for i, r in enumerate(table) if r[0] == "brazil"), len(table))
    rest = [r for r in table if r[0] != "brazil"]
    rest[at:at] = adjustment_rows(rows)  # the rows stand where they stood
    with open(shared, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rest)


if __name__ == "__main__":
    main()
