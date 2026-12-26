"""Tabulate South Africa's wealth tenths from the public household records of NIDS wave 5 (2017).

The records are not in this repository: each user registers at DataFirst (catalog 712), downloads the Stata files, and points this at the zip.
Only totals and averages of tenths, each of about 900 households or more, are written to inequality/south-africa/figures.csv. Needs pandas.

Run: python scripts/nids_tenths.py <path to nids-w5-v1.0.0-stata14.zip>
"""
import csv
import site
import sys
import zipfile
from io import BytesIO
from pathlib import Path

sys.path.append(site.getusersitepackages())
import pandas as pd  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "south-africa" / "figures.csv"
YEAR = 2017
ASSETS = dict(re="real estate", b="business assets", v="vehicles", f="financial assets", lvstk="livestock")
REMOVED = dict(s="retirement annuities and pensions", p="household goods")


def member(archive, stem, columns=None):
    name = next(n for n in archive.namelist() if Path(n).name.lower().startswith(stem))
    return pd.read_stata(BytesIO(archive.read(name)), convert_categoricals=False, columns=columns)


def tenths(values, weights):
    """For each tenth of households from the poorest: the weight each record puts into it. A record on a boundary is split."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    step = sum(weights) / 10
    out, i, room = [dict() for _ in range(10)], 0, step
    for n in order:
        left = weights[n]
        while left > 1e-9:
            part = left if i == 9 else min(left, room)
            out[i][n] = part
            left -= part
            room -= part
            if room <= 1e-9 and i < 9:
                i, room = i + 1, step
    return out


def quantile(values, weights, p):
    run, total = 0.0, sum(weights)
    for value, w in sorted(zip(values, weights)):
        run += w
        if run >= p * total:
            return value


def main(path):
    archive = zipfile.ZipFile(path)
    house = member(archive, "hhderived")
    house = house[house.w5_wgt.notna() & (house.w5_wgt > 0) & house.w5_net_worth.notna()].sort_values("w5_hhid")
    column = lambda name: house[name].fillna(0).astype(float).tolist()
    weight = house.w5_wgt.astype(float).tolist()
    survey = house.w5_net_worth.astype(float).tolist()
    kinds = {name: column(f"w5_{key}_ass") for key, name in {**ASSETS, **REMOVED}.items()}
    mortgage = column("w5_re_deb")
    other = [a + b + c for a, b, c in zip(column("w5_b_deb"), column("w5_v_deb"), column("w5_f_deb"))]
    debts = {"home loans": mortgage, "other debts": other}
    # to our standard: pensions and household goods taken out, household by household
    standard = [net - s - p for net, s, p in zip(survey, *(kinds[n] for n in REMOVED.values()))]
    total = lambda values: sum(v * w for v, w in zip(values, weight))
    rows = []
    add = lambda group, item, measure, value: rows.append(("NIDS-W5", YEAR, group, item, measure, value))
    add("all", "households", "number", round(sum(weight)))
    add("all", "household records", "number", len(weight))
    add("all", "household records with no itemised assets or debts", "number",
        int((((house.w5_tot_ass.fillna(0) == 0) & (house.w5_tot_deb.fillna(0) == 0)) & (house.w5_net_worth != 0)).sum()))
    for p in (10, 25, 50, 75):
        add("all", f"net worth as the survey counts it, p{p}", "rand", round(quantile(survey, weight, p / 100)))
    for label, values in (("as the survey counts it", survey), ("to our standard", standard)):
        add("all", f"households below zero, {label}", "percent", round(100 * sum(w for v, w in zip(values, weight) if v < 0) / sum(weight), 1))
        add("all", f"net worth, {label}", "million rand", round(total(values) / 1e6, 1))
    for name, values in debts.items():
        add("all", name, "million rand", round(total(values) / 1e6, 1))
    tax = member(archive, "adult", ["w5_hhid", "w5_a_dtunpdtax_b"])
    tax = tax[tax.w5_a_dtunpdtax_b > 0].groupby("w5_hhid").w5_a_dtunpdtax_b.sum()
    add("all", "unpaid tax households report", "million rand",
        round(sum(float(tax.get(h, 0)) * w for h, w in zip(house.w5_hhid, weight)) / 1e6, 1))
    for label, values in (("survey", survey), ("standard", standard)):
        for t, part in enumerate(tenths(values, weight), 1):
            group = f"{label} {t}"
            households = sum(part.values())
            mean = lambda xs: sum(xs[n] * w for n, w in part.items()) / households
            add(group, "households", "number", round(households))
            add(group, "household records", "number", len(part))
            add(group, "net worth", "rand", round(mean(values)))
            add(group, "net worth, all households of the tenth", "million rand", round(mean(values) * households / 1e6, 1))
            if label == "survey":
                continue
            for name, xs in kinds.items():
                add(group, name, "rand", round(mean(xs)))
            for name, xs in debts.items():
                add(group, name, "rand", round(mean(xs)))
                add(group, f"share of all {name}", "percent", round(100 * mean(xs) * households / total(xs), 2))
            add(group, "households with debt", "percent", round(100 * sum(w for n, w in part.items() if mortgage[n] + other[n] > 0) / households, 1))
    kept = []
    if OUT.exists():  # the figures read from publications stay
        kept = [r for r in list(csv.reader(open(OUT, encoding="utf-8", newline="")))[1:] if r[0] != "NIDS-W5"]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["table", "year", "group", "item", "measure", "value"])
        w.writerows(rows + kept)
    print(len(rows), "rows from the records,", len(kept), "kept")


if __name__ == "__main__":
    main(sys.argv[1])
