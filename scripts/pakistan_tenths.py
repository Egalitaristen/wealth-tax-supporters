"""Tabulate Pakistan's wealth tenths from the public household records of the Household Integrated Economic Survey (HIES).

The records are not in this repository. Download "Stata data" for HIES 2024-25 and 2018-19 from the Pakistan Bureau of Statistics
(https://www.pbs.gov.pk/hies/), unpack each into its own folder and point this at them. Only totals and averages of groups, each of
hundreds of household records, are written to inequality/pakistan/figures.csv. Needs pandas.

Run: python scripts/pakistan_tenths.py <2024-25 folder> <2018-19 folder>
     python scripts/pakistan_tenths.py                     works estimate.csv and top.csv out again from figures.csv

What a household's net wealth is here: what it says it would get for its homes, shops and land; farmland it reports only by area, at the
middle price per acre that neighbours put on theirs; its animals; its business's premises, equipment and stock; its vehicles, each at the
middle price households got for one that year; its savings and securities; less the loans it says it owes. Gold and jewellery, household
goods, pensions and provident funds are left out.

One repair. Some households say they own the home they live in and then that nobody in them owns a house. That is 1.5% of owners in
2018-19 and 18% in 2024-25, falling month by month from 39% in the first month of fieldwork and bunched in places where no owner has one,
so it is read as a fault in collecting the answers: such a home is counted at the middle value that owners in the same province, town or
country, with as many rooms, put on theirs. The figures "homes as answered" leave it out.
"""
import csv
import site
import sys
from pathlib import Path

sys.path.append(site.getusersitepackages())
try:
    import pandas as pd  # noqa: E402  only reading the records needs it
except ImportError:
    pd = None

OUT = Path(__file__).resolve().parent.parent / "inequality" / "pakistan" / "figures.csv"
PROPERTY = {903: "homes", 904: "commercial buildings", 902: "non-farm land", 901: "farmland"}
ANIMALS = [151, 152, 153, 154, 155, 156, 157, 158, 159, 160]
VEHICLES = {728: "motorcycle", 729: "scooter", 730: "car", 731: "van, truck or bus", 733: "tractor", 735: "animal cart"}
BORROWED_PRICE = {729: 728, 731: 730}  # too few were sold to price these: a scooter as a motorcycle, a van as a car
MAX_VEHICLES = 6     # more of one kind in one home is read as a slip
MAX_ACRES = 1000     # a farm reported larger than this is read as a slip and not priced
ADULT = 20           # an adult is a household member of this age or more, as WID counts
LENDERS = 913.2 + 933.2  # billion rupees of consumer and farm loans outstanding in 2025, added in the deep case (figures.csv)
# Amounts above which households are counted, in the survey's own unit. Set from 2024-25 and then kept: 1 and 5 in each power of ten from
# the one below where the top tenth of households begins (PKR 13 million), and 1 million, the threshold of the 2013 levy on movable assets.
LINES = [1e6, 1e7, 5e7, 1e8, 5e8, 1e9]
FEWEST = 30          # a group at the top resting on fewer household records than this is not published
PARTS = ["homes", "commercial buildings", "non-farm land", "farmland", "animals", "business", "vehicles", "savings", "securities", "loans"]


def layout(folder):
    """The two rounds name their files and columns differently."""
    new = (folder / "sec_10a_agrisheet.dta").exists()
    return dict(year=2025 if new else 2019,
                agri="sec_10a_agrisheet.dta" if new else "sec_10a.dta", agri_code="code" if new else "codes",
                stock="sec_10b_livestock.dta" if new else "sec_10b.dta", stock_code="code" if new else "codes",
                firm="sec_11ab_nonagri.dta" if new else "sec_11ab.dta", firm_code="code" if new else "codes",
                goods="sec_7.dta" if new else "sec_7a.dta", goods_code="itc" if new else "code",
                owned="s7m_b" if new else "c02", sold="s7m_c" if new else "c03",
                acres="s9aq02b" if new else "s9aq2a",
                house="sec_05m1_housingchar.dta" if new else "sec_5a.dta", tenure="s5m1q01" if new else "s5aq01",
                rooms="s5m1q04" if new else "s5aq04",
                people="plist_roster.dta" if new else "plist.dta", weight="weight" if new else "weights",
                age="s1aq51" if new else "age", member="s1aq10" if new else "s1aq11")


def households(folder):
    """One row a household: its weight, where it is, and the value of each part of its wealth."""
    way = layout(folder)

    def read(name):
        return pd.read_stata(folder / name, convert_categoricals=False)

    people = read(way["people"])
    home = people.groupby("hhcode").agg(weight=(way["weight"], "first"), people=("idc", "size"), province=("province", "first"),
                                        region=("region", "first"))
    for part in PARTS:
        home[part] = 0.0

    # Who shares the household's wealth: every adult equally, or (for comparison with WID) only the head and the head's spouse.
    grown = people[(people[way["member"]] == 1) & (people[way["age"]] >= ADULT)]
    adults = grown.groupby("hhcode").size().reindex(home.index).fillna(0)
    couple = grown[grown.s1aq02.isin([1, 2])].groupby("hhcode").size().reindex(home.index).fillna(0)
    home["adults"] = adults.clip(lower=1)
    home["couple"] = couple.where(couple > 0, home.adults)  # no adult head or spouse: all share

    def add(part, values):
        home[part] = home[part].add(values.reindex(home.index).fillna(0))

    property_ = read("sec_9a.dta")
    for code, part in PROPERTY.items():
        add(part, property_[property_.code == code].groupby("hhcode").s9aq06.sum())

    # Farmland on the farm sheet has an area and no value: price the acres not already valued above.
    agri = read(way["agri"])
    # the answer to "how much land do you own?" (question 102) sits in the sheet's first column
    owned = agri[agri[way["agri_code"]] == 102].groupby("hhcode").s10c1.sum()
    owned = owned[owned <= MAX_ACRES]
    land = property_[property_.code == 901]
    priced = land[(land.s9aq06 > 0) & (land[way["acres"]] > 0)]
    price = (priced.s9aq06 / priced[way["acres"]]).groupby([priced.province, priced.region]).median()
    valued = land[land.s9aq06 > 0].groupby("hhcode")[way["acres"]].sum()
    has_value = set(land[land.s9aq06 > 0].hhcode)
    rows = home.loc[home.index.intersection(owned.index)]
    more = owned.reindex(rows.index) - valued.reindex(rows.index).fillna(0)
    # a household with a value and no area has valued its land already
    more[[h for h in rows.index if h in has_value and not valued.get(h, 0) > 0]] = 0
    per_acre = pd.Series([price.get((p, r), price.median()) for p, r in zip(rows.province, rows.region)], index=rows.index)
    imputed = (more.clip(lower=0) * per_acre)
    add("farmland", imputed)
    home["farmland from area"] = imputed.reindex(home.index).fillna(0)

    stock = read(way["stock"])
    add("animals", stock[stock[way["stock_code"]].isin(ANIMALS)].groupby("hhcode").s10c1.sum())

    # A business's premises (290), equipment (291) and unsold stock (231), one sheet per business; the household's share of a shared one.
    firm = read(way["firm"])
    sheet = ["hhcode", "idc", "sheetno"] if "sheetno" in firm else ["hhcode", "idc", "snoestab"]
    code = way["firm_code"]
    values = firm[firm[code].isin([231, 290, 291])].groupby(sheet).s11a.sum()
    shared = firm[firm[code] == 292].groupby(sheet).s11a.max()
    kept = firm[firm[code] == 293].groupby(sheet).s11a.max()
    share = (kept / 100).where(shared.reindex(kept.index) == 1)
    share = share.where((share > 0) & (share <= 1)).reindex(values.index).fillna(1.0)
    add("business", (values * share).groupby(level="hhcode").sum())

    # Vehicles are only counted: each at the middle price households got for one of its kind that year.
    goods = read(way["goods"])
    prices = {}
    for item in VEHICLES:
        sales = goods[(goods[way["goods_code"]] == item) & (goods[way["sold"]] > 0)][way["sold"]]
        prices[item] = float(sales.median()) if len(sales) >= 5 else None
    for item, like in BORROWED_PRICE.items():
        prices[item] = prices[item] or prices[like]
    for item, name in VEHICLES.items():
        count = goods[goods[way["goods_code"]] == item].groupby("hhcode")[way["owned"]].sum()
        add("vehicles", count.where(count <= MAX_VEHICLES, 1) * (prices[item] or 0))

    money = read("sec_9b.dta")

    def answer(number):
        return money[money.code == number].groupby("hhcode").c02.sum()

    add("savings", answer(951))
    add("securities", answer(958))
    add("loans", answer(963))
    home["gold"] = answer(955).reindex(home.index).fillna(0)

    home["assets"] = home[PARTS[:-1]].sum(axis=1)
    home["net"] = home.assets - home.loans

    # An owner who says nobody in the household owns a house: what owners like them put on theirs, for the shallow case.
    house = read(way["house"]).drop_duplicates("hhcode").set_index("hhcode")
    home["tenure"] = house[way["tenure"]].reindex(home.index)
    home["rooms"] = house[way["rooms"]].reindex(home.index).clip(upper=6)
    owner = home.tenure.isin([1, 2])  # owner-occupied, bought or self-hired
    stated = home[owner & (home.homes > 0)].groupby(["province", "region", "rooms"]).homes.median()
    home["home not valued"] = owner & (home.homes == 0)
    home["home if theirs"] = [stated.get((p, r, n), stated.median()) if missing else 0.0
                             for p, r, n, missing in zip(home.province, home.region, home.rooms, home["home not valued"])]
    return way["year"], home, prices, price


def groups(values, weights, number):
    """Weighted groups of equal size, poorest first, as {household: weight} dictionaries; a household on a boundary is split."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    step = sum(weights) / number
    out, i, room = [dict() for _ in range(number)], 0, step
    for n in order:
        left = weights[n]
        while left > 1e-6:
            part = left if i == number - 1 else min(left, room)
            out[i][n] = part
            left -= part
            room -= part
            if room <= 1e-6 and i < number - 1:
                i, room = i + 1, step
    return out


def quantile(values, weights, p):
    run, total = 0.0, sum(weights)
    for value, w in sorted(zip(values, weights)):
        run += w
        if run >= p * total:
            return value


def tabulate(home):
    """All figures of one round as rows of (group, item, measure, value)."""
    weight = home.weight.astype(float).tolist()
    as_answered = home.net.astype(float).tolist()
    home = home.assign(homes=home.homes + home["home if theirs"], net=home.net + home["home if theirs"])
    column = {name: home[name].astype(float).tolist() for name in PARTS + ["net", "assets", "gold", "farmland from area", "home if theirs"]}
    everyone = sum(weight)
    total = lambda values: sum(v * w for v, w in zip(values, weight))
    net = column["net"]
    out = [("all", "households", "number", round(everyone)), ("all", "household records", "number", len(weight)),
           ("all", "people", "number", round(sum(w * n for w, n in zip(weight, home.people)))),
           ("all", "net worth, mean", "rupee", round(total(net) / everyone)),
           ("all", "households below zero", "percent", round(100 * sum(w for v, w in zip(net, weight) if v < 0) / everyone, 2)),
           ("all", "households with nothing or less", "percent", round(100 * sum(w for v, w in zip(net, weight) if v <= 0) / everyone, 2))]
    for p in (10, 50, 90, 99):
        out.append(("all", f"net worth, p{p}", "rupee", round(quantile(net, weight, p / 100))))
    for name in PARTS + ["net", "gold", "farmland from area", "home if theirs"]:
        label = {"net": "net worth", "home if theirs": "homes counted that the records leave without a value"}.get(name, name)
        out.append(("all", label, "million rupee", round(total(column[name]) / 1e6)))
    for name in ("loans", "savings", "vehicles", "homes"):
        out.append(("all", f"households with {name}", "percent", round(100 * sum(w for v, w in zip(column[name], weight) if v > 0) / everyone, 1)))
    unvalued = home["home not valued"].tolist()
    out.append(("all", "households that own their home and report no value for one", "percent",
                round(100 * sum(w for u, w in zip(unvalued, weight) if u) / everyone, 1)))

    def one(label, members):
        count = sum(members.values())
        mean = lambda values: sum(values[n] * w for n, w in members.items()) / count
        out.append((label, "households", "number", round(count)))
        out.append((label, "household records", "number", len(members)))
        out.append((label, "net worth", "rupee", round(mean(net))))
        out.append((label, "net worth, all households of the group", "million rupee", round(mean(net) * count / 1e6, 1)))
        out.append((label, "households with loans", "percent", round(100 * sum(w for n, w in members.items() if column["loans"][n] > 0) / count, 1)))
        out.append((label, "households below zero", "percent", round(100 * sum(w for n, w in members.items() if net[n] < 0) / count, 1)))
        out.append((label, "households that own their home and report no value for one", "percent",
                    round(100 * sum(w for n, w in members.items() if unvalued[n]) / count, 1)))
        for name in PARTS:
            out.append((label, name, "rupee", round(mean(column[name]))))
        out.append((label, "share of all loans", "percent", round(100 * mean(column["loans"]) * count / total(column["loans"]), 2)))
        out.append((label, "gold and jewellery, not counted", "rupee", round(mean(column["gold"]))))

    for t, members in enumerate(groups(net, weight, 10), 1):
        one(f"tenth {t}", members)
    for t, members in enumerate(groups(net, weight, 5), 1):
        one(f"fifth {t}", members)
    for t, members in enumerate(groups(net, weight, 100)[99:], 100):
        one("top 1%", members)

    # The other readings of the same records, each ranked anew.
    for label, values in (("homes as answered", as_answered),
                          ("gold and jewellery counted", [n + g for n, g in zip(net, column["gold"])]),
                          ("vehicles left out", [n - v for n, v in zip(net, column["vehicles"])]),
                          ("farmland by area left out", [n - f for n, f in zip(net, column["farmland from area"])])):
        whole = sum(v * w for v, w in zip(values, weight))
        for t, members in enumerate(groups(values, weight, 10), 1):
            count = sum(members.values())
            amount = sum(values[n] * w for n, w in members.items())
            out.append((f"{label}, tenth {t}", "net worth", "rupee", round(amount / count)))
            out.append((f"{label}, tenth {t}", "share of all net worth", "percent", round(100 * amount / whole, 2)))

    # The study this file is checked against (Joubert and Kanth) counts gold, keeps homes as answered and cuts each part at its 99th in 100.
    theirs = ["homes", "commercial buildings", "non-farm land", "farmland", "animals", "business", "savings", "securities", "gold"]
    original = home.assign(homes=home.homes - home["home if theirs"])
    cut = {}
    for name in theirs + ["loans"]:
        top = quantile(original[name].tolist(), weight, 0.99)
        cut[name] = original[name].clip(upper=top) if top > 0 else original[name]
    worth = sum(cut[name] for name in theirs) - cut["loans"]
    all_ = total(worth.tolist())
    for label, names in (("homes", ["homes"]), ("land", ["non-farm land", "farmland"]), ("savings, securities and gold", ["savings", "securities", "gold"]),
                         ("loans", ["loans"])):
        out.append(("all, as the study counts", f"{label} against net worth", "percent", round(100 * sum(total(cut[n].tolist()) for n in names) / all_, 1)))
    return out


def adult_units(home, couples):
    """(position of the household, what part of its wealth one adult gets, how many adults that stands for), for every household."""
    out = []
    for i, (weight, adults, couple) in enumerate(zip(home.weight, home.adults, home.couple)):
        share = couple if couples else adults
        out.append((i, 1 / share, weight * share))
        if couples and adults > couple:
            out.append((i, 0.0, weight * (adults - couple)))
    return out


def per_adult(home, couples):
    """The same figures as tabulate(), for adults instead of households: each adult holds an equal part of the household's wealth and
    debts, and the tenths are tenths of adults."""
    as_answered = home.net.astype(float).tolist()
    home = home.assign(homes=home.homes + home["home if theirs"], net=home.net + home["home if theirs"])
    column = {name: home[name].astype(float).tolist() for name in PARTS + ["net", "gold", "farmland from area"]}
    units = adult_units(home, couples)
    weight = [u[2] for u in units]
    of = lambda values: [values[i] * part for i, part, _ in units]
    net = of(column["net"])
    everyone = sum(weight)
    total = lambda values: sum(v * w for v, w in zip(values, weight))
    out = [("all", "adults", "number", round(everyone)), ("all", "net worth, mean", "rupee per adult", round(total(net) / everyone)),
           ("all", "adults below zero", "percent", round(100 * sum(w for v, w in zip(net, weight) if v < 0) / everyone, 2)),
           ("all", "adults with nothing or less", "percent", round(100 * sum(w for v, w in zip(net, weight) if v <= 0) / everyone, 2)),
           ("all", "net worth", "million rupee", round(total(net) / 1e6)), ("all", "loans", "million rupee", round(total(of(column["loans"])) / 1e6))]

    parts = {name: of(column[name]) for name in PARTS}

    def one(label, members):
        count = sum(members.values())
        mean = lambda values: sum(values[n] * w for n, w in members.items()) / count
        out.append((label, "adults", "number", round(count)))
        out.append((label, "household records", "number", len({units[n][0] for n in members})))
        out.append((label, "net worth", "rupee per adult", round(mean(net))))
        out.append((label, "net worth, all adults of the group", "million rupee", round(mean(net) * count / 1e6, 1)))
        out.append((label, "share of all net worth", "percent", round(100 * mean(net) * count / total(net), 3)))
        out.append((label, "adults below zero", "percent", round(100 * sum(w for n, w in members.items() if net[n] < 0) / count, 1)))
        for name in PARTS:
            out.append((label, name, "rupee per adult", round(mean(parts[name]))))
        out.append((label, "share of all loans", "percent", round(100 * mean(parts["loans"]) * count / total(parts["loans"]), 2)))

    for t, members in enumerate(groups(net, weight, 10), 1):
        one(f"tenth {t}", members)

    # The very top: its share and where it begins.
    for label, number in (("top 10%", 10), ("top 1%", 100), ("top 0.1%", 1000), ("top 0.01%", 10000)):
        members = groups(net, weight, number)[-1]
        records = len({units[n][0] for n in members})
        out.append((label, "household records", "number", records))
        if records >= FEWEST:
            out.append((label, "share of all net worth", "percent", round(100 * sum(net[n] * w for n, w in members.items()) / total(net), 2)))
            out.append((label, "net worth where the group begins", "rupee per adult", round(min(net[n] for n in members))))
            out.append((label, "adults", "number", round(sum(members.values()))))

    if not couples:
        for label, values in (("homes as answered", as_answered),
                              ("gold and jewellery counted", [n + g for n, g in zip(column["net"], column["gold"])]),
                              ("vehicles left out", [n - v for n, v in zip(column["net"], column["vehicles"])]),
                              ("farmland by area left out", [n - f for n, f in zip(column["net"], column["farmland from area"])])):
            values = of(values)
            whole = total(values)
            for t, members in enumerate(groups(values, weight, 10), 1):
                count = sum(members.values())
                amount = sum(values[n] * w for n, w in members.items())
                out.append((f"{label}, tenth {t}", "net worth", "rupee per adult", round(amount / count)))
                out.append((f"{label}, tenth {t}", "share of all net worth", "percent", round(100 * amount / whole, 3)))
    return out


def above_lines(home):
    """Households above set amounts and what they hold over them. The low case leaves out the homes counted for owners without a value."""
    weight = home.weight.astype(float).tolist()
    out = []
    for suffix, values in (("", home.net + home["home if theirs"]), (", homes as answered", home.net)):
        net = values.astype(float).tolist()
        for line in LINES:
            over = [(v - line, w) for v, w in zip(net, weight) if v > line]
            if len(over) < FEWEST:
                continue
            label = f"above {line:.0f}{suffix}"
            out.append((label, "household records", "number", len(over)))
            out.append((label, "households", "number", round(sum(w for _, w in over))))
            out.append((label, "wealth in excess of the amount", "million rupee", round(sum(v * w for v, w in over) / 1e6)))
    return out


TENTHS = [f"tenth {t}" for t in range(1, 11)]
HOMES_STEP = "Owners\u2019 unrecorded homes left out"
LOANS_STEP = "Lenders\u2019 loans added on top"


def results(rows):
    """Everything the country's page and files show, worked out from figures.csv alone: (rows of estimate.csv, rows of top.csv, each
    tenth's deep-case steps for adults as {tenth: (home rupees, share of all loans)})."""
    value = {(r[0], int(r[1]), r[2], r[3]): float(r[5]) for r in rows if r[0].startswith("HIES-")}
    estimate, top, deep = [], [], {}
    for year in (2019, 2025):
        at = lambda basis, group, item: value[(f"HIES-{year}{basis}", year, group, item)]
        adults = [at("-adults", g, "adults") for g in TENTHS]
        central = [at("-adults", g, "net worth") for g in TENTHS]
        # The deep case takes homes as answered and, for 2024-25, adds all lenders' loans, spread as reported loans are.
        homes = [c - at("-adults", f"homes as answered, {g}", "net worth") for c, g in zip(central, TENTHS)]
        loans = [(at("-adults", g, "share of all loans") / 100 * LENDERS * 1e9 / n) if year == 2025 else 0 for g, n in zip(TENTHS, adults)]
        low = [c - h - l for c, h, l in zip(central, homes, loans)]
        whole = lambda means: sum(m * n for m, n in zip(means, adults))
        for i, g in enumerate(TENTHS):
            if year == 2025:
                deep[i + 1] = (homes[i], at("-adults", g, "share of all loans") / 100)
            mean = lambda step, d, c: estimate.append((year, "adults", g, "rupees", step, round(d), round(c), round(c)))
            mean("Records as counted", central[i], central[i])
            if year == 2025:
                mean(HOMES_STEP, -homes[i], 0)
                mean(LOANS_STEP, -loans[i], 0)
            mean("Our estimate", low[i], central[i])
            # as the site does: the tenth's own figure in each case, against the other tenths' central figures
            share = lambda means: round(100 * means[i] * adults[i] / (whole(central) + (means[i] - central[i]) * adults[i]), 3)
            estimate.append((year, "adults", g, "percent of all net wealth", "Our estimate", share(low), share(central), share(central)))
            households = [at("", t, "net worth, all households of the group") for t in TENTHS]
            estimate.append((year, "households", g, "rupees", "Our estimate", "", round(at("", g, "net worth")), ""))
            estimate.append((year, "households", g, "percent of all net wealth", "Our estimate", "", round(100 * households[i] / sum(households), 3), ""))
            estimate.append((year, "adults, couples only", g, "rupees", "Our estimate", "", round(at("-couples", g, "net worth")), ""))
            estimate.append((year, "adults, couples only", g, "percent of all net wealth", "Our estimate", "", round(at("-couples", g, "share of all net worth"), 3), ""))

        survey = "survey records"
        for name in ("top 10%", "top 1%", "top 0.1%", "top 0.01%"):
            records = int(at("-adults", name, "household records"))
            seen = records >= FEWEST
            top.append(dict(year=year, unit="adults", kind="group", name=name, case="central", units_above=round(at("-adults", name, "adults")) if seen else "",
                            excess_rupees="", share_pct=at("-adults", name, "share of all net worth") if seen else "",
                            begins_at_rupees=round(at("-adults", name, "net worth where the group begins")) if seen else "", records=records,
                            evidence=survey if seen else f"not measured: fewer than {FEWEST} records"))
        for line in LINES:
            for suffix, case in (("", "central"), (", homes as answered", "low")):
                key = (f"HIES-{year}-lines", year, f"above {line:.0f}{suffix}", "households")
                if key not in value:
                    continue
                top.append(dict(year=year, unit="households", kind="amount", name=f"{line:.0f}", case=case, units_above=round(value[key]),
                                excess_rupees=round(at("-lines", f"above {line:.0f}{suffix}", "wealth in excess of the amount") * 1e6), share_pct="",
                                begins_at_rupees="", records=int(at("-lines", f"above {line:.0f}{suffix}", "household records")), evidence=survey))
    declared = [r for r in rows if r[0] == "FBR-2025"]
    for r in declared:
        top.append(dict(year=int(r[1]), unit="individuals", kind="amount", name="10000000000", case="declared", units_above=int(float(r[5])), excess_rupees="",
                        share_pct="", begins_at_rupees="", records="", evidence="tax returns, as quoted by the Federal Board of Revenue's chairman"))
    return estimate, top, deep


ESTIMATE_FIELDS = ["year", "unit", "group", "measure", "step", "deepest", "central", "shallowest"]
TOP_FIELDS = ["year", "unit", "kind", "name", "case", "units_above", "excess_rupees", "share_pct", "begins_at_rupees", "records", "evidence"]


def adjustment_rows(rows):
    """Pakistan's rows of inequality/adjustments.csv: what the deep case takes off each tenth of adults."""
    value = {(r[0], int(r[1]), r[2], r[3]): float(r[5]) for r in rows if r[0].startswith("HIES-")}
    _, _, deep = results(rows)
    out = []
    for t, (homes, share) in deep.items():
        adults = value[("HIES-2025-adults", 2025, f"tenth {t}", "adults")]
        out.append(["pakistan", 2025, HOMES_STEP, t, 0, 0, round(homes * adults / 1e9, 2), 1, 1, 1, "assumption", "https://www.pbs.gov.pk/hies/",
                    "Some owners say nobody in the household owns a house: 1.5% of owners in 2018-19 and 18% in 2024-25, falling month by month "
                    "through the fieldwork. We read it as a fault in collecting the answers and count each such home at what similar owners say "
                    "theirs would sell for. The deepest case takes the records as answered"])
        out.append(["pakistan", 2025, LOANS_STEP, t, 0, 0, round(LENDERS, 1), round(share, 4), round(share, 4), round(share, 4), "assumption",
                    "https://www.thenews.com.pk/print/1373010-consumer-lending-hits-record-high-on-monetary-easing-economic-recovery|"
                    "https://www.brecorder.com/news/40360247/senate-functional-committee-meets-sbp-nbp-present-various-plans-to-promote-agri-aiding-farmers",
                    "Households report PKR 2.0tn of loans, from lenders and relatives alike. Lenders alone had about PKR 0.9tn of consumer loans out "
                    "in June 2025 and PKR 0.9tn of farm loans in February 2025. Informal loans are in neither total. The deepest case adds all the "
                    "lenders\u2019 loans on top, spread as reported loans are; the central and shallow cases add nothing"])
    return out


def write_results(folder, rows):
    """estimate.csv and top.csv in the country's folder, and Pakistan's rows of the shared adjustments.csv."""
    estimate, top, _ = results(rows)
    with open(folder / "estimate.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(ESTIMATE_FIELDS)
        w.writerows(estimate)
    with open(folder / "top.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, TOP_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(top)
    shared = folder.parent / "adjustments.csv"
    table = list(csv.reader(open(shared, encoding="utf-8", newline="")))
    with open(shared, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([table[0]] + [r for r in table[1:] if r[0] != "pakistan"] + adjustment_rows(rows))


def main(new, old):
    rows = []
    for folder in (new, old):
        year, home, prices, price = households(Path(folder))
        table = f"HIES-{year}"
        rows += [(table, year, *r) for r in tabulate(home)]
        rows += [(f"{table}-adults", year, *r) for r in per_adult(home, couples=False)]
        rows += [(f"{table}-couples", year, *r) for r in per_adult(home, couples=True)]
        rows += [(f"{table}-lines", year, *r) for r in above_lines(home)]
        rows += [(table, year, "price", VEHICLES[item], "rupee each", round(value)) for item, value in prices.items() if value]
        rows += [(table, year, f"price, province {p} region {r}", "farmland", "rupee an acre", round(value)) for (p, r), value in price.items()]
    OUT.parent.mkdir(exist_ok=True)
    kept = []
    if OUT.exists():  # the figures read from publications stay
        kept = [r for r in list(csv.reader(open(OUT, encoding="utf-8", newline="")))[1:] if not r[0].startswith("HIES-")]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["table", "year", "group", "item", "measure", "value"])
        w.writerows(rows + kept)
    write_results(OUT.parent, rows + kept)
    print(len(rows), "rows from the records,", len(kept), "kept")


if __name__ == "__main__":
    if len(sys.argv) == 1:  # no records: work the results out again from figures.csv
        write_results(OUT.parent, list(csv.reader(open(OUT, encoding="utf-8", newline="")))[1:])
    else:
        main(sys.argv[1], sys.argv[2])
