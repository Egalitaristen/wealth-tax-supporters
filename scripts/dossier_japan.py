"""Writes inequality/japan/figures.csv: what we read from Japan's published tables, as read on screen.

Statistics Bureau of Japan, National Survey of Family Income, Consumption and Wealth 2024, on e-Stat: mean assets and debts by tenth of households
ranked by net worth and for the richest 5% and 1% (table 7-82), where each group begins (7-64), households by number of members (7-61-1-1) and by
type (7-61-1-7). The Bank of Japan's flow of funds from its data interface; population, the Forbes list, Nomura Research Institute's estimate and
UBS's databook as their sources publish them. Earlier rows of figures.csv that are not written here are kept.

Run: python scripts/dossier_japan.py
"""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "japan" / "figures.csv"
GROUPS = [f"tenth {t}" for t in range(1, 11)] + ["top 5%", "top 1%"]

# table 7-82, thousand yen a household: all (households of known net worth), then the twelve groups above
MEANS = {
    "net worth": (31872, -4805, 710, 3644, 8053, 13404, 20165, 28741, 40901, 61585, 146326, 198618, 380740),
    "net financial assets": (10622, -12179, -1019, -675, 49, 2663, 5437, 9733, 15293, 25503, 61417, 80824, 149988),
    "financial assets": (15368, 1615, 1033, 3235, 5000, 6798, 9522, 13226, 18771, 28866, 65614, 85792, 157914),
    "deposits": (9245, 949, 736, 2273, 3373, 4602, 6642, 8854, 12454, 18264, 34298, 43061, 75558),
    "life and other insurance": (2456, 399, 199, 591, 930, 1265, 1746, 2367, 3164, 4597, 9297, 11747, 19421),
    "securities": (3504, 246, 87, 331, 651, 776, 1037, 1832, 2920, 5656, 21501, 30441, 62465),
    "debt": (4746, 13794, 2052, 3910, 4951, 4135, 4085, 3494, 3478, 3363, 4197, 4968, 7926),
    "debt for homes and land": (4146, 11382, 1810, 3482, 4575, 3815, 3745, 3168, 3221, 2938, 3330, 3650, 4830),
    "other debt": (377, 1525, 121, 216, 168, 146, 177, 192, 141, 337, 750, 1193, 3019),
    "instalment debt": (222, 887, 121, 213, 208, 174, 164, 133, 116, 89, 117, 125, 77),
    "homes and land": (21250, 7374, 1729, 4319, 8004, 10740, 14729, 19008, 25608, 36083, 84909, 117794, 230752),
}
# table 7-64, ten thousand yen: where each part of the ranking ends (the tenths) or begins (the richest 5% and 1%)
LIMITS = {"tenth 1": 0, "tenth 2": 190, "tenth 3": 565, "tenth 4": 1055, "tenth 5": 1652, "tenth 6": 2406, "tenth 7": 3395, "tenth 8": 4910,
          "tenth 9": 7844, "top 5%": 11436, "top 1%": 23618}
# table 7-61-1-1: households by number of members (1, 2, 3, 4, 5, 6 or more), for the twelve groups
SIZES = (
    (2124497, 949745, 845175, 795517, 299520, 113281), (3280872, 920907, 441777, 338585, 99218, 46376),
    (2617029, 1160020, 639664, 507827, 161316, 41879), (2156817, 1277352, 793397, 634263, 197408, 68497),
    (1803902, 1520529, 875841, 641062, 193178, 93224), (1689390, 1607325, 877984, 649755, 223882, 79400),
    (1638700, 1702315, 914720, 613838, 181701, 76460), (1602070, 1750930, 921178, 609058, 182958, 61543),
    (1591835, 1807002, 952442, 561690, 145369, 69397), (1590223, 1897666, 934083, 485999, 142331, 77433),
    (797768, 952240, 455181, 265739, 65787, 27152), (129789, 219684, 88495, 57325, 9553, 7929))
# table 7-61-1-7: households by type, for the twelve groups
TYPES = ("head under 65, living alone", "head under 65, one adult with children", "head under 65, two or more adults only",
         "head under 65, two or more adults with children", "head 65 or over, living alone", "head 65 or over, two or more members")
BY_TYPE = (
    (1815268, 128606, 1062164, 1532771, 309229, 279698), (2787190, 142771, 735039, 599836, 493682, 369217),
    (2072030, 68610, 982634, 906586, 544999, 552875), (1451717, 57615, 999639, 975510, 705101, 938153),
    (980248, 39426, 1054946, 893955, 823654, 1335506), (800829, 33445, 1064214, 866515, 888561, 1474171),
    (759477, 22774, 1017067, 767290, 879224, 1681905), (680167, 26736, 1007888, 766572, 921903, 1724471),
    (685557, 15991, 999715, 653181, 906277, 1867014), (649289, 33621, 994307, 485309, 940934, 2024275),
    (275585, 19552, 487034, 250919, 522183, 1008594), (50429, 0, 117369, 28897, 79359, 236718))
HOUSEHOLDS = (5127735,) * 10 + (2563868, 512774)
# Bank of Japan flow of funds, households' assets at the end of September 2024, 100 million yen
BOJ_ASSETS = {"currency and deposits": 11166581, "debt securities": 302158, "equity": 2931322, "insurance, pension and guarantees": 5642359,
              "deposits money": 182299, "trade credits": 28336, "others": 18815, "derivatives and stock options": 26829,
              "financial assets, total": 21974108}


def main():
    rows = []
    add = lambda table, year, group, item, measure, value, breakdown="": rows.append([table, year, breakdown, group, item, measure, value])
    for item, values in MEANS.items():
        for group, value in zip(["all"] + GROUPS, values):
            add("ESTAT-7-82", 2024, group, item, "mean per household, thousand yen", value)
    for group, limit in LIMITS.items():
        add("ESTAT-7-64", 2024, group, "begins at" if group.startswith("top") else "ends at", "ten thousand yen", limit)
    for group, sizes, types, households in zip(GROUPS, SIZES, BY_TYPE, HOUSEHOLDS):
        add("ESTAT-7-61", 2024, group, "households", "number", households)
        for members, count in enumerate(sizes, 1):
            add("ESTAT-7-61", 2024, group, f"households of {members}{' or more' if members == 6 else ''}", "number", count)
        for name, count in zip(TYPES, types):
            add("ESTAT-7-61", 2024, group, name, "number", count)
    for item, value in BOJ_ASSETS.items():
        add("BOJ-FF-assets", 2024, "all", item, "100 million yen", value)
    add("Population-2024", 2024, "all", "population", "thousand", 123802)
    add("Population-2024", 2024, "all", "under 15", "thousand", 13830)
    add("Population-2024", 2024, "all", "15 to 19, Japanese nationals", "thousand", 5325.159)
    add("Forbes-2024", 2024, "all", "entries", "number", 50)
    add("Forbes-2024", 2024, "all", "net worth", "billion yen", 31136)
    add("Forbes-2024", 2024, "all", "net worth in dollars", "billion dollars", 200)
    add("Forbes-2024", 2024, "all", "smallest entry", "million dollars", 980)
    for group, households, trillion in (("100 to 500 million yen of net financial assets", 1535000, 334),
                                        ("500 million yen or more of net financial assets", 118000, 135)):
        add("NRI-2023", 2023, group, "households", "number", households)
        add("NRI-2023", 2023, group, "net financial assets", "trillion yen", trillion)
    ubs = lambda group, item, measure, value: add("UBS-databook", 2022, group, item, measure, value)
    ubs("all adults", "adults", "number", 104511000)
    for item, value in (("financial assets", 145912), ("non-financial assets", 97478), ("debt", 27312), ("net wealth", 216078),
                        ("median net wealth", 103681)):
        ubs("all adults", f"{item} per adult", "dollars", value)
    for tenth, share in enumerate((0.1, 0.8, 1.6, 2.7, 3.9, 5.6, 7.5, 11.0, 16.4, 50.4), 1):
        ubs(f"tenth {tenth}", "share of net wealth", "percent", share)
    for group, share in (("top 5%", 37.6), ("top 1%", 18.9)):
        ubs(group, "share of net wealth", "percent", share)

    written = {r[0] for r in rows}
    with open(OUT, encoding="utf-8", newline="") as f:
        header, *old = list(csv.reader(f))
    kept = [r if len(r) == 7 else [r[0], r[1], "", *r[2:]] for r in old]
    kept = [r for r in kept if r[0] not in written]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "breakdown", "group", "item", "measure", "value"], *rows, *kept])

    # each group's assets less its debts are its net worth, and its households add up over sizes and types
    bad = []
    for i, group in enumerate(["all"] + GROUPS):
        v = {item: values[i] for item, values in MEANS.items()}
        if abs(v["financial assets"] - v["debt"] + v["homes and land"] - v["net worth"]) > 2:
            bad.append(f"{group}: net worth")
        if abs(v["debt for homes and land"] + v["other debt"] + v["instalment debt"] - v["debt"]) > 2:
            bad.append(f"{group}: debts")
    for group, sizes, types, households in zip(GROUPS, SIZES, BY_TYPE, HOUSEHOLDS):
        if abs(sum(sizes) - households) > 5 or abs(sum(types) - households) > 5 or abs(types[0] + types[4] - sizes[0]) > 3:
            bad.append(f"{group}: households {sum(sizes)}, {sum(types)}, living alone {types[0] + types[4]} and {sizes[0]}")
    print("\n".join(bad) or "ok: the tables hang together", f"\nwrote {len(rows)} rows, kept {len(kept)}")


if __name__ == "__main__":
    main()
