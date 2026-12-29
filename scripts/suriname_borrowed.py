"""Suriname's two poorest tenths, borrowed from countries where, as in Suriname, few households owe debts.

The 2022 Suriname Survey of Living Conditions records who owns their home, who has a car and who is repaying a loan, and no values. So the
shape is borrowed: from the same four countries as Algeria's, every country here whose files record a survey finding fewer than one
household in four with any debt. Figures are percentages of an average household's wealth, never money.

Run: python scripts/suriname_borrowed.py               rewrites inequality/suriname/estimate.csv
     python scripts/suriname_borrowed.py <folder>      also retabulates the records into inequality/suriname/figures.csv

The records are not in this repository. Download "2022 RT001_Housing_plus" and "2022 RT002_Persons" from the Inter-American Development
Bank's open data page (https://data.iadb.org/dataset/2022-suriname-survey-of-living-conditions) and save them in one folder as
rt001-housing.dta and rt002-persons.dta. Tabulating needs pandas.
"""
import csv
import site
import sys
from pathlib import Path
from statistics import median

import algeria_borrowed
import nigeria_borrowed

ROOT = Path(__file__).resolve().parent.parent / "inequality"
OUT = ROOT / "suriname"
PEERS, LIMIT = algeria_borrowed.PEERS, algeria_borrowed.LIMIT
STEP = algeria_borrowed.STEP
YEAR = 2022
TABLE = "SSLC-2022"
# answers to "which of the following categories indicates your ownership of this dwelling?"
TENURE = {"own their home with a mortgage": (1,), "own their home without one": (2,), "live in an inherited family estate": (3,),
          "rent": (4, 5), "live rent-free, squat or other": (6, 7, 8)}


def tabulate(folder):
    """The records' facts as rows of figures.csv. Prints nothing about any household."""
    sys.path.append(site.getusersitepackages())
    import pandas as pd
    from pandas.io.stata import StataReader

    def read(name, columns):
        with StataReader(folder / name, convert_categoricals=False) as reader:
            reader.variable_labels()  # reads the header
            reader._encoding = "latin-1"  # one free-text answer in the persons file is not the UTF-8 the file says it is
            return reader.read(columns=columns, convert_categoricals=False)

    homes = read("rt001-housing.dta", ["hhid", "weight2", "q13_02", "q13_23i"]).set_index("hhid")
    people = read("rt002-persons.dta", ["hhid", "q10_27b", "q10_32", "q10_33"])
    repaying = people[people.q10_32 == 1]
    homes["repaying"] = homes.index.isin(repaying.hhid)
    homes["borrowed"] = repaying.groupby("hhid").q10_33.sum().reindex(homes.index)
    homes["saver"] = homes.index.isin(people[people.q10_27b == 1].hhid)
    weight = homes.weight2
    percent = lambda mask: round(float(100 * weight[mask].sum() / weight.sum()), 1)
    landless = ~homes.q13_02.isin([1, 2, 3])  # neither own nor share an inherited home
    rows = [("households", "number", round(float(weight.sum()))), ("household records", "number", len(homes))]
    rows += [(f"households that {name}", "percent", percent(homes.q13_02.isin(codes))) for name, codes in TENURE.items()]
    rows += [("households with a car", "percent", percent(homes.q13_23i > 0)),
             ("households with a savings account", "percent", percent(homes.saver)),
             ("households repaying a loan or mortgage", "percent", percent(homes.repaying)),
             ("households repaying a loan with no home of their own or their family's", "percent", percent(homes.repaying & landless)),
             ("households with no such home, no car and no loan", "percent", percent(landless & (homes.q13_23i == 0) & ~homes.repaying))]
    got = homes[homes.repaying & (homes.borrowed > 0)].sort_values("borrowed")
    middle = got.borrowed[got.weight2.cumsum() >= got.weight2.sum() / 2].iloc[0]
    rows.append(("amount first borrowed, middle household repaying", "Surinamese dollars", round(float(middle))))
    return [(TABLE, YEAR, "all", *r) for r in rows]


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def debt_share():
    """Percent of Surinamese households repaying a loan or mortgage from a formal lender."""
    return next(float(r["value"]) for r in read_csv(OUT / "figures.csv") if r["item"] == "households repaying a loan or mortgage")


def estimate():
    """Rows of estimate.csv: (deepest, central, shallowest) as percent of an average household's wealth, to one decimal."""
    peers = nigeria_borrowed.shares(PEERS)
    rows = []
    for i, group in enumerate(("0-10%", "10-20%")):
        deep, central, shallow = zip(*(s[i] for s in peers.values()))
        values = [round(10 * x, 1) for x in (min(deep), median(central), max(shallow))]
        for step in (STEP, "Our estimate"):
            rows.append(dict(year=YEAR, group=group, step=step, deepest=values[0], central=values[1], shallowest=values[2]))
    return rows


def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerows(rows)


def main(folder=None):
    if folder:
        write(OUT / "figures.csv", [("table", "year", "group", "item", "measure", "value"), *tabulate(Path(folder))])
    debt = debt_share()
    assert debt < LIMIT, f"Suriname: {debt}% of households repay a loan, not under {LIMIT}%"
    for slug, share in algeria_borrowed.peers_with_debt().items():
        assert share < LIMIT, f"{slug}: {share}% of households have debt"
    rows = estimate()
    write(OUT / "estimate.csv", [list(rows[0]), *[list(r.values()) for r in rows]])
    print(f"Suriname: {debt}% of households repay a loan or mortgage")
    for r in rows:
        if r["step"] == "Our estimate":
            print(r["group"], r["deepest"], r["central"], r["shallowest"], "% of average household wealth")


if __name__ == "__main__":
    main(*sys.argv[1:2])
