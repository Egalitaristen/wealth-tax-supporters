"""Tabulate Chile's wealth tenths, per household and per adult, from the public records of the Banco Central's Household Finance Survey (EFH),
every wave that covers the towns of the whole country: 2007, 2011-2012, 2014, 2017, 2021 and 2024. (The 2008-2010 waves cover Santiago only.)

The records are not in this repository: the bank allows them for research only and forbids passing them on. Download from the bank's EFH page,
for each of those years, "Base imputada EFH <year>" (the balance sheet) and "Base no imputada EFH <year>" (every household member's age), save
them as efh<year>_imp.dta and efh<year>_personas.dta in one folder, and point this at it. Only totals and averages are written to
inequality/chile/figures.csv; a group or line resting on fewer than 30 household records is left out. Needs pandas.

Each household's net worth is the survey's own: its assets less its debts. It is also split equally among its members of 20 and over (all of
them; at least one). The survey fills missing answers 30 times over; every figure is worked out in each of the 30 sets and then averaged, as the
bank does. Households, and adults, are ranked by net worth as the survey counts it; a record on a boundary is split between the two tenths.

Figures read from publications are written beside them: lenders' totals of household debt (Bank for International Settlements; the central bank's
bank home loans), the average dollar of each survey year (the tax agency) and Forbes' billionaires.

Run: python scripts/efh_tenths.py <folder>
"""
import csv
import site
import sys
from pathlib import Path

sys.path.append(site.getusersitepackages())
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "chile" / "figures.csv"
TOPS = {"top 10%": 0.1, "top 5%": 0.05, "top 1%": 0.01, "top 0.1%": 0.001, "top 0.01%": 0.0001}
UNITS = {"adults": "adult", "households": "household"}
LINES = (100_000_000, 200_000_000, 500_000_000, 1_000_000_000, 2_000_000_000, 5_000_000_000, 10_000_000_000, 50_000_000_000, 100_000_000_000)
FEWEST = 30

# each wave's names for the parts of the balance sheet, the total of assets and of debts, the home loans, and a member's age
OLD = dict(parts={"vp": "main home", "otp": "other property", "a_auto": "vehicles", "a_var": "shares and funds", "a_fijo": "fixed-income savings"},
           assets="atoth", debts="dtoth", home=("dhip_vp", "dhip_otp"), age="edad")
MIDDLE = dict(parts={"act_vp": "main home", "act_otp": "other property", "act_auto": "vehicles", "act_otros": "other real assets",
                     "act_finvar": "shares and funds", "act_finfija": "fixed-income savings", "act_ahcta": "money in current accounts"},
              assets="act_toth", debts="d_toth", home=("d_hip",), age="a4")
NEW = dict(parts={"act_vp": "main home", "act_otp": "other property", "act_vehic": "vehicles", "act_otros": "other real assets",
                  "act_var": "shares and funds", "act_fijo": "fixed-income savings", "act_ahcta": "money in current accounts"},
           assets="act_toth", debts="d_toth", home=("d_tothip",), age="edad")
WAVES = {2007: OLD, 2011: OLD, 2014: MIDDLE, 2017: MIDDLE, 2021: NEW, 2024: dict(NEW, age="a6")}

# billion pesos, 30 September of each year: all credit to households and NPISHs (BIS), and banks' home loans (central bank)
LENDERS = {2007: (24_821.584, 12_722), 2011: (39_483.095, 21_160), 2014: (55_951.343, 30_181), 2017: (76_349.561, 42_708),
           2021: (103_835.010, 62_872), 2024: (136_761.659, 83_844)}
# pesos a US dollar, the average of the twelve monthly averages the tax agency publishes
DOLLAR = {2007: 522.47, 2011: 483.67, 2014: 570.37, 2017: 648.85, 2021: 759.07, 2024: 943.74}
# Forbes' Chilean billionaires nearest each wave's fieldwork: (the list's year, entries, total USD billion, the smallest)
FORBES = {2007: (2007, 3, 12.8, 1.2), 2011: (2012, 5, 41.3, 1.2), 2014: (2014, 12, 41.25, 1.35), 2017: (2017, 12, 41.2, 1.3),
          2021: (2021, 8, 40.3, 1.3), 2024: (2025, 5, 35.1, 1.3)}


def read(folder, year):
    """One wave's households in its thirty filled-in sets, each with its adults."""
    wave = WAVES[year]
    records = pd.read_stata(folder / f"efh{year}_imp.dta", convert_categoricals=False,
                            columns=["id", "imp", "factor", *wave["parts"], wave["assets"], wave["debts"], *wave["home"]])
    members = pd.read_stata(folder / f"efh{year}_personas.dta", convert_categoricals=False, columns=["id", wave["age"]])
    old = pd.to_numeric(members[wave["age"]], errors="coerce") >= 20
    adults = old.groupby(members.id).sum()
    missing = ~records.id.isin(adults.index)
    if missing.any():
        sys.exit(f"{year}: {records.id[missing].nunique()} households have no members")
    records["adults"] = np.maximum(adults.reindex(records.id).to_numpy(float), 1)
    return records[records.imp > 0]


def one_set(part, wave):
    """All figures of one filled-in set, as {(unit or breakdown, group, item, measure): value}."""
    w = part.factor.to_numpy(float)
    number = lambda c: part[c].fillna(0).to_numpy(float)
    column = {name: number(c) for c, name in wave["parts"].items()}
    home = sum(number(c) for c in wave["home"])
    debt = number(wave["debts"])
    unlisted = number(wave["assets"]) - sum(column.values())
    column.update({"home loans": home, "other debts": debt - home})
    net = number(wave["assets"]) - debt
    out = {}
    for unit, size in (("households", np.ones(len(w))), ("adults", part.adults.to_numpy(float))):
        one = UNITS[unit]
        value, weight = net / size, w * size
        order = np.argsort(value, kind="stable")
        ranked = value[order]
        share = np.concatenate([[0], np.cumsum(weight[order])]) / weight.sum()
        below = (share[1:] + share[:-1]) / 2
        # what the units between two places in the ranking hold of a household amount, a record on a boundary split
        held = lambda amount, edges: np.diff(np.interp(edges, share, np.concatenate([[0], np.cumsum((w * amount)[order])])))
        people = weight.sum()
        out[unit, "all", unit, "number"] = people
        out[unit, "all", "household records", "number"] = len(w)
        out[unit, "all", "net worth", "million peso"] = (w * net).sum() / 1e6
        out[unit, "all", "net worth, mean", "peso"] = (w * net).sum() / people
        out[unit, "all", "below zero", "percent"] = 100 * weight[value < 0].sum() / people
        out[unit, "all", "assets outside the parts listed", "million peso"] = (w * unlisted).sum() / 1e6
        for name in column:
            out[unit, "all", name, "million peso"] = (w * column[name]).sum() / 1e6
        edges = np.linspace(0, 1, 11)
        tenths = held(net, edges)
        for t in range(10):
            group = f"tenth {t + 1}"
            out[unit, group, "net worth", "peso"] = tenths[t] / (people / 10)
            out[unit, group, "household records", "number"] = ((below >= edges[t]) & (below < edges[t + 1])).sum()
            for name, amount in column.items():
                out[unit, group, name, "peso"] = held(amount, edges)[t] / (people / 10)
            for name in ("home loans", "other debts"):
                out[unit, group, f"share of {name}", "percent"] = 100 * held(column[name], edges)[t] / (w * column[name]).sum()
            if unit == "households":  # read by the borrowed estimates, which choose neighbours by how many households owe
                out[unit, group, "households with debt", "percent"] = 100 * held((debt > 0).astype(float), edges)[t] / (people / 10)
        for name, fraction in TOPS.items():
            begins = ranked[min(np.searchsorted(share, 1 - fraction, side="right") - 1, len(ranked) - 1)]
            out[f"{one} top", name, "net worth", "million peso"] = held(net, [1 - fraction, 1])[0] / 1e6
            out[f"{one} top", name, "begins at", "peso"] = begins
            out[f"{one} top", name, "records", "number"] = (value >= begins).sum()
        for line in LINES:
            over = value > line
            out[f"{unit} above", str(line), unit, "number"] = weight[over].sum()
            out[f"{unit} above", str(line), "excess", "million peso"] = ((value - line) * weight)[over].sum() / 1e6
            out[f"{unit} above", str(line), "records", "number"] = over.sum()
    return out


def main(folder):
    rows = []
    add = lambda table, year, breakdown, group, item, measure, value: rows.append([table, year, breakdown, group, item, measure, value])
    for year, wave in WAVES.items():
        sets = [one_set(part, wave) for _, part in read(Path(folder), year).groupby("imp")]
        mean = {key: sum(s[key] for s in sets) / len(sets) for key in sets[0]}
        table = f"EFH-{year}"
        for (breakdown, group, item, measure), value in mean.items():
            if breakdown.endswith((" top", " above")) and mean[breakdown, group, "records", "number"] < FEWEST:
                continue
            if breakdown in UNITS:  # a unit's totals and its tenths
                if group == "all":
                    item = item if item == breakdown else f"{breakdown}, {item}"
                    breakdown = "all"
                else:
                    breakdown = f"{UNITS[breakdown]} tenth"
            digits = 3 if measure == "percent" else 1 if measure == "million peso" else 0
            add(table, year, breakdown, group, item, measure, round(float(value), digits) if digits else round(float(value)))
        lent, banks = LENDERS[year]
        add("BIS-TC", year, "all", "all", "credit to households and NPISHs, 30 September", "million peso", round(lent * 1000))
        add("BCCh-loans", year, "all", "all", "bank home loans, September", "million peso", banks * 1000)
        add("SII-dollar", year, "all", "all", "pesos per US dollar, annual average", "peso", DOLLAR[year])
        listed, entries, total, smallest = FORBES[year]
        add("Forbes-list", year, "list", "all", "families", "number", entries)
        add("Forbes-list", year, "list", "all", "net worth", "USD", round(total * 1e9))
        add("Forbes-list", year, "list", "all", "smallest entry", "USD", round(smallest * 1e9))
        add("Forbes-list", year, "list", "all", "list's year", "number", listed)
        all_ = lambda item, measure="million peso": mean["households", "all", item, measure]
        print(year, f"households {mean['households', 'all', 'households', 'number']:,.0f}, adults {mean['adults', 'all', 'adults', 'number']:,.0f}, "
              f"mean household {all_('net worth, mean', 'peso'):,.0f}; poorest tenth of adults "
              f"{mean['adults', 'tenth 1', 'net worth', 'peso']:,.0f}, richest {mean['adults', 'tenth 10', 'net worth', 'peso']:,.0f}; outside the parts "
              f"{all_('assets outside the parts listed') / all_('net worth'):.2%}; home debt reported {all_('home loans') / 1000:,.0f}bn of {banks:,.0f}, "
              f"other {all_('other debts') / 1000:,.0f}bn of {lent - banks:,.0f}")
    kept = []
    if OUT.exists():  # figures read from publications by hand stay
        written = ("EFH-2007", "EFH-2011", "EFH-2014", "EFH-2017", "EFH-2021", "EFH-2024", "BIS-TC", "BCCh-loans", "SII-dollar", "Forbes-list")
        for r in list(csv.reader(open(OUT, encoding="utf-8", newline="")))[1:]:
            if r and r[0] not in written:
                kept.append(r if len(r) == 7 else [r[0], r[1], "all", *r[2:]])
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "breakdown", "group", "item", "measure", "value"], *rows, *kept])
    print(f"wrote {len(rows)} rows, {len(kept)} kept")


if __name__ == "__main__":
    main(sys.argv[1])
