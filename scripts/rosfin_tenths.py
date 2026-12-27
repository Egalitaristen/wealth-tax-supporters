"""Tabulate Russia's wealth tenths from the Bank of Russia's published answers to its household finance survey, waves 2022 and 2024.

The answers are not in this repository. Download from the bank's survey page anketa_6.zip and anketa_6_1.zip (2024: households, individuals)
and anketa_5.zip and in_anketa_5.zip (2022), unpack all into one folder and point this at it. Only totals and averages of tenths, each of several hundred households, are written to
inequality/russia/figures.csv. Needs pandas.

Net worth is what the survey values, on our standard: the home, other flats, houses, land and garages at what they would sell for; vehicles
the same way; savings, securities, a business and money lent out; less every loan and debt reported. Private pension savings are left out.
Where a household says it owns something, or owes something, and gives no amount, it gets the middle amount of those who did (homes: within
the same size of town; vehicles: within the same type). A home shared with people outside the household counts half.

For home, other property and study loans the survey asks what is left to pay with future interest. A debt is what is owed now, so that interest
is taken out: for the home loan from its own rate, term and year; for the others by the typical home loan's ratio. What was taken out is kept
in the figures as "future interest", for the deep end of the range.

Run: python scripts/rosfin_tenths.py <folder with the four .csv files>
"""
import csv
import site
import sys
from pathlib import Path

sys.path.append(site.getusersitepackages())
import pandas as pd  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "russia" / "figures.csv"
WAVES = {2024: ("database_FB_household*6wave.csv", "database_FB_individual*6wave.csv"), 2022: ("5th_wave_hh*.csv", "5thwave_ind*.csv")}
OWN_HOME = {"ЖИЛЬЁ ПРИНАДЛЕЖИТ ТОЛЬКО ЧЛЕНАМ ДОМОХОЗЯЙСТВА": 1.0, "ЖИЛЬЁ ПРИНАДЛЕЖИТ КАК ЧЛЕНАМ, ТАК И НЕ ЧЛЕНАМ ДОМОХОЗЯЙСТВА": 0.5}
ASSETS = ("home", "other flats", "other houses", "land", "garages", "vehicles", "savings", "securities", "business", "money lent")
DEBTS = ("home loans", "other property loans", "consumer loans", "car loans", "card debt", "small lender debt", "education loans",
         "private debts")
PRIVATE = ("private debts",)  # owed to people, so not in the lenders' totals


def number(frame, column):
    """A column as numbers; a text answer (don't know, refused, loan repaid) is missing."""
    return pd.to_numeric(frame[column], errors="coerce") if column in frame else pd.Series(float("nan"), index=frame.index)


def middle(values):
    values = values[values > 0]
    return float(values.median()) if len(values) else 0.0


def owned(households, yes_columns, count_columns, value_columns, filled):
    """The value of the flats, houses or plots a household says it owns: its own amounts, and the middle amount for any it left out."""
    typical = middle(number(households, value_columns[0]))
    count = sum(number(households, c).where(households[y] == "Да").fillna((households[y] == "Да").astype(float))
                for y, c in zip(yes_columns, count_columns)).clip(upper=len(value_columns))
    given = pd.concat([number(households, c) for c in value_columns], axis=1)
    answered = given.notna().sum(axis=1)
    missing = (count - answered).clip(lower=0)
    filled.append(int((missing > 0).sum()))
    return given.fillna(0).sum(axis=1) + missing * typical


def read(folder, pattern):
    path = next(folder.glob(pattern))
    try:
        return pd.read_csv(path, low_memory=False, encoding="utf-8")
    except UnicodeDecodeError:  # the 2022 files are in the Windows Cyrillic encoding
        return pd.read_csv(path, low_memory=False, encoding="cp1251")


def principal_ratio(h, year):
    """For each home loan, what is owed now as a part of what is left to pay with interest (an ordinary equal-payment loan)."""
    term, taken, rate = number(h, "a62"), number(h, "a60"), number(h, "a64")
    term, taken, rate = term.where(term.between(1, 50)), taken.where(taken.between(1990, year)), rate.where(rate.between(0.1, 40))
    months = ((term - (year + 0.5 - taken)).clip(lower=1) * 12).astype(float)
    monthly = rate / 1200
    return (1 - (1 + monthly) ** -months) / (months * monthly)


def household_table(folder, year):
    h, p = (read(folder, pattern) for pattern in WAVES[year])
    filled, out = [], pd.DataFrame({"id": h.id_h, "weight": h.hhwgt.astype(float), "people": h.hh_size.str[0].astype(int)})

    share = h.a6.map(OWN_HOME).fillna(0)
    home = number(h, "a46a_s_r")
    by_town = home[(share > 0) & (home > 0)].groupby(h["size"]).median()
    filled.append(int(((share > 0) & home.isna()).sum()))
    out["home"] = share * home.fillna(h["size"].map(by_town)).fillna(middle(home)).where(share > 0, 0)
    out["other flats"] = owned(h, ["b1_11a", "b1_12a"], ["b1_11b", "b1_12b"], [f"b136a{i}_s_r" for i in (1, 2, 3)], filled)
    out["other houses"] = owned(h, ["b2_11a", "b2_12a"], ["b2_11b", "b2_12b"], [f"b246a{i}_s_r" for i in (1, 2, 3)], filled)
    out["land"] = owned(h, ["b3_11a", "b3_12a"], ["b3_11b", "b3_12b"], [f"b337a{i}_s_r" for i in (1, 2, 3)], filled)
    garages = number(h, "b4_35a_s_r")
    out["garages"] = garages.fillna((h.b4_1 == "Да") * middle(garages)).fillna(0)

    loans = number(h, "a66a_s_r")
    has_loan = pd.to_numeric(h.a57, errors="coerce") >= 1
    filled.append(int((has_loan & loans.isna()).sum()))
    with_interest = loans.fillna(has_loan * middle(loans)).fillna(0)
    ratio = principal_ratio(h, year)
    typical_ratio = float(ratio.dropna().median())
    others = sum(number(h, c).fillna(0) for c in ("b1_47a_s_r", "b2_57a_s_r", "b3_48a_s_r"))
    out["home loans"] = with_interest * ratio.fillna(typical_ratio)
    out["other property loans"] = others * typical_ratio

    def people_sum(values):
        return out.id.map(values.fillna(0).groupby(p.id_h).sum()).fillna(0)

    vehicles = pd.Series(0.0, index=p.index)
    typical = {}
    for k in (1, 2, 3):
        value, kind = number(p, f"e28a{k}_s_r"), p[f"e2_{k}"] if f"e2_{k}" in p else pd.Series(index=p.index, dtype=object)
        if k == 1:
            typical = value[value > 0].groupby(kind).median().to_dict()
        has = kind.isin(typical)
        filled.append(int((has & value.isna()).sum()))
        vehicles += value.fillna(kind.map(typical)).where(has, 0).fillna(0)
    out["vehicles"] = people_sum(vehicles)

    accounts = [f"p1028a{i}_s_r" for i in range(1, 6)] + ["p6_39n_s_r", "p11_12n_s_r", "p126a1_s_r", "p126a2_s_r"]
    held = people_sum(sum(number(p, c).fillna(0) for c in accounts))
    stated = number(h, "h34_n_s_r").fillna(0)  # the household's own figure for all its savings, cash among them
    out["savings"] = pd.concat([held, stated], axis=1).max(axis=1)
    out["securities"] = people_sum(sum(number(p, c).fillna(0) for c in ("p1_8an_s_r", "p1_16n_s_r", "p2_10n_s_r", "p1210n_s_r")))
    out["business"] = people_sum(number(p, "k17_n_s_r"))
    out["money lent"] = people_sum(number(p, "c5_5n_s_r"))

    consumer = sum(number(p, f"p911a{i}_s_r").fillna(0) for i in (1, 2, 3))
    owes = (p.p9_1 == "Да") & number(p, "p911a1_s_r").isna()
    filled.append(int(owes.sum()))
    out["consumer loans"] = people_sum(consumer + owes * middle(number(p, "p911a1_s_r")))
    out["car loans"] = people_sum(sum(number(p, f"e24a{i}_s_r").fillna(0) for i in (1, 2, 3)))
    out["card debt"] = people_sum(sum(number(p, f"p615a{i}_s_r").fillna(0) for i in (1, 2, 3)))
    out["small lender debt"] = people_sum(number(p, "c3_3n_s_r"))
    study = people_sum(number(p, "k72_n_s_r"))
    out["education loans"] = study * typical_ratio
    out["future interest"] = with_interest + others + study - out["home loans"] - out["other property loans"] - out["education loans"]
    out["private debts"] = people_sum(number(p, "c5_3n_s_r"))
    out["net"] = out[list(ASSETS)].sum(axis=1) - out[list(DEBTS)].sum(axis=1)
    return out, len(p), filled


def quantile(values, weights, p):
    run, total = 0.0, sum(weights)
    for value, w in sorted(zip(values, weights)):
        run += w
        if run >= p * total:
            return value


def tabulate(t, population):
    weight = t.weight.tolist()
    everyone = sum(weight)
    size = sum(w * n for w, n in zip(weight, t.people)) / everyone  # five or more counts as five
    households = population / size
    scale = households / everyone
    net = t.net.tolist()
    column = {name: t[name].tolist() for name in ASSETS + DEBTS + ("future interest",)}
    owed = [sum(column[name][i] for name in DEBTS if name not in PRIVATE) for i in range(len(net))]
    total = lambda values: sum(v * w for v, w in zip(values, weight))
    out = {("all", "households", "number"): households, ("all", "household records", "number"): len(weight),
           ("all", "people per household", "number"): size, ("all", "net worth, mean", "ruble"): total(net) / everyone,
           ("all", "households below zero", "percent"): 100 * sum(w for v, w in zip(net, weight) if v < 0) / everyone,
           ("all", "net worth", "million ruble"): total(net) * scale / 1e6,
           ("all", "debts to lenders", "million ruble"): total(owed) * scale / 1e6}
    for name in DEBTS + ("future interest",):
        out["all", name, "million ruble"] = total(column[name]) * scale / 1e6
    for p in (10, 50, 90):
        out["all", f"net worth, p{p}", "ruble"] = quantile(net, weight, p / 100)
    order = sorted(range(len(net)), key=lambda i: net[i])
    step, groups, i, room = everyone / 10, [dict() for _ in range(10)], 0, everyone / 10
    for n in order:  # a household on a boundary is split between the two tenths
        left = weight[n]
        while left > 1e-9:
            share = left if i == 9 else min(left, room)
            groups[i][n] = share
            left -= share
            room -= share
            if room <= 1e-9 and i < 9:
                i, room = i + 1, step
    for k, members in enumerate(groups, 1):
        group, held = f"tenth {k}", sum(members.values())
        mean = lambda values: sum(values[n] * w for n, w in members.items()) / held
        out[group, "households", "number"] = held * scale
        out[group, "household records", "number"] = len(members)
        out[group, "net worth", "ruble"] = mean(net)
        out[group, "net worth, all households of the tenth", "million ruble"] = mean(net) * held * scale / 1e6
        out[group, "households below zero", "percent"] = 100 * sum(w for n, w in members.items() if net[n] < 0) / held
        out[group, "households with debt", "percent"] = 100 * sum(w for n, w in members.items() if any(column[d][n] > 0 for d in DEBTS)) / held
        for name, values in column.items():
            out[group, name, "ruble"] = mean(values)
        out[group, "share of all debts to lenders", "percent"] = 100 * mean(owed) * held / total(owed)
    return out


def main(folder):
    existing = list(csv.reader(open(OUT, encoding="utf-8", newline="")))[1:]
    rows = []
    for year in sorted(WAVES, reverse=True):
        table, name = f"CBR-{year}", "WB-population"
        population = next(float(r[5]) for r in existing if r[0] == name and int(r[1]) == year)
        households, people, filled = household_table(Path(folder), year)
        for (group, item, measure), value in tabulate(households, population).items():
            digits = 2 if measure == "percent" or item == "people per household" else 1 if measure == "million ruble" else 0
            rows.append((table, year, group, item, measure, round(value, digits) if digits else round(value)))
        rows.append((table, year, "all", "individual records", "number", people))
        print(year, len(households), "households,", people, "people; answers filled in by item:", filled)
    kept = [r for r in existing if not r[0].startswith("CBR-")]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["table", "year", "group", "item", "measure", "value"])
        w.writerows(rows + kept)
    print(len(rows), "rows from the answers,", len(kept), "kept")


if __name__ == "__main__":
    main(sys.argv[1])
