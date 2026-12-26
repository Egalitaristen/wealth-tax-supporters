"""Tabulate Chile's wealth tenths from the public household records of the Banco Central's Household Finance Survey (EFH) 2024.

The records are not in this repository: the bank publishes them for research only and forbids passing them on. Download "Base imputada
EFH 2024" (Stata) from the bank's EFH page and point this at it. Only totals and averages of tenths, each of several hundred household
records, are written to inequality/chile/figures.csv. The survey fills missing answers 30 times over; every figure here is worked out in each
of the 30 sets and then averaged, as the bank does. Needs pandas.

Run: python scripts/efh_tenths.py <path to the .dta file>
"""
import csv
import site
import sys
from pathlib import Path

sys.path.append(site.getusersitepackages())
import pandas as pd  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "chile" / "figures.csv"
YEAR = 2024
PARTS = dict(act_vp="main home", act_otp="other property", act_vehic="vehicles", act_otros="other real assets", act_var="shares and funds",
             act_fijo="fixed-income savings", act_ahcta="money in current accounts", d_tothip="home loans", d_nhip="other debts")


def quantile(values, weights, p):
    run, total = 0.0, sum(weights)
    for value, w in sorted(zip(values, weights)):
        run += w
        if run >= p * total:
            return value


def one_set(part):
    """All figures of one of the thirty filled-in sets, as {(group, item, measure): value}."""
    weight = part.factor.astype(float).tolist()
    column = {name: part[key].fillna(0).astype(float).tolist() for key, name in PARTS.items()}
    net = [a - d for a, d in zip(part.act_toth.fillna(0).astype(float), part.d_toth.fillna(0).astype(float))]
    debt = part.d_toth.fillna(0).astype(float).tolist()
    total = lambda values: sum(v * w for v, w in zip(values, weight))
    everyone = sum(weight)
    out = {("all", "households", "number"): everyone, ("all", "household records", "number"): len(weight),
           ("all", "net worth, mean", "peso"): total(net) / everyone,
           ("all", "households below zero", "percent"): 100 * sum(w for v, w in zip(net, weight) if v < 0) / everyone,
           ("all", "net worth", "million peso"): total(net) / 1e6,
           ("all", "home loans", "million peso"): total(column["home loans"]) / 1e6,
           ("all", "other debts", "million peso"): total(column["other debts"]) / 1e6}
    for p in (10, 50, 75):
        out["all", f"net worth, p{p}", "peso"] = quantile(net, weight, p / 100)
    order = sorted(range(len(net)), key=lambda i: net[i])
    step, groups, i, room = everyone / 10, [dict() for _ in range(10)], 0, everyone / 10
    for n in order:  # a record on a boundary is split between the two tenths
        left = weight[n]
        while left > 1e-6:
            share = left if i == 9 else min(left, room)
            groups[i][n] = share
            left -= share
            room -= share
            if room <= 1e-6 and i < 9:
                i, room = i + 1, step
    for t, members in enumerate(groups, 1):
        group, households = f"tenth {t}", sum(members.values())
        mean = lambda values: sum(values[n] * w for n, w in members.items()) / households
        out[group, "households", "number"] = households
        out[group, "household records", "number"] = len(members)
        out[group, "net worth", "peso"] = mean(net)
        out[group, "net worth, all households of the tenth", "million peso"] = mean(net) * households / 1e6
        out[group, "households with debt", "percent"] = 100 * sum(w for n, w in members.items() if debt[n] > 0) / households
        for name, values in column.items():
            out[group, name, "peso"] = mean(values)
        for name in ("home loans", "other debts"):
            out[group, f"share of all {name}", "percent"] = 100 * mean(column[name]) * households / total(column[name])
    return out


def main(path):
    columns = ["imp", "factor", "act_toth", "d_toth", *PARTS]
    records = pd.read_stata(path, columns=columns, convert_categoricals=False)
    sets = [one_set(part) for imp, part in records.groupby("imp") if imp > 0]  # set 0 is the answers as given
    rows = []
    for key in sets[0]:
        value = sum(s[key] for s in sets) / len(sets)
        group, item, measure = key
        digits = 2 if measure == "percent" else 1 if measure == "million peso" else 0
        rows.append(("EFH-2024", YEAR, group, item, measure, round(value, digits) if digits else round(value)))
    kept = []
    if OUT.exists():  # the figures read from publications stay
        kept = [r for r in list(csv.reader(open(OUT, encoding="utf-8", newline="")))[1:] if r[0] != "EFH-2024"]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["table", "year", "group", "item", "measure", "value"])
        w.writerows(rows + kept)
    print(len(sets), "filled-in sets,", len(rows), "rows from the records,", len(kept), "kept")


if __name__ == "__main__":
    main(sys.argv[1])
