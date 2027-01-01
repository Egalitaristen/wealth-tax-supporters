"""Fills inequality/denmark/figures.csv with the Danish figures and checks that they agree with each other.

Statistics Denmark's site does not answer from the machine this was built on, so its register figures are taken from the government's answers to
parliament (ft.dk), read as web pages and typed in here. Each table keeps the answer's own numbers; the checks below add them up. Also here: the
rich list's totals (Oekonomisk Ugebrev, read from its PDF) and WID's series as wid.world shows it.

Run: python scripts/dossier_denmark.py
"""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "denmark" / "figures.csv"
TENTHS = [f"tenth {t}" for t in range(1, 11)]
PERCENTILES = [f"percentile {p}" for p in range(91, 101)]
PERMILLES = [f"per-mille {p}" for p in range(991, 1001)]
PEOPLE = {"tenth": 477_700, "percentile": 47_770, "per-mille": 4_777}  # adults in each group in 2022; the answer rounds to hundreds
numbers = lambda text: [float(x) for x in text.split()]

# Tax committee, question 229 (20 February 2026): average own net wealth, DKK 1,000 in the year's prices, everyone 18 and over, pensions net of
# tax, Statistics Denmark's cap added back. 2020-2024 per row.
YEARS = range(2020, 2025)
OEM_229 = {"tenth 1": "-412 -436 -436 -400 -405", "tenth 2": "25 29 24 28 33", "tenth 3": "113 125 109 117 129",
           "tenth 4": "272 302 272 287 312", "tenth 5": "524 585 541 569 616", "tenth 6": "850 948 888 937 1017",
           "tenth 7": "1270 1408 1328 1408 1532", "tenth 8": "1868 2052 1940 2065 2252", "tenth 9": "2888 3143 2973 3181 3476",
           "tenth 10": "9941 12266 11388 12164 13306", "all": "1734 2042 1903 2036 2227", "top 1%": "45807 63002 57582 60750 66321",
           "top 100 people": "3576762 4226519 3701801 3928886 4372247"}

# Tax committee, question 130 (18 December 2023): the same for 2022 by component, capped at DKK 1.82bn a person. Columns are the groups above.
ITEMS = ("net wealth", "homes net of mortgages", "listed shares", "unlisted shares", "other securities and net deposits", "pensions", "cars")
OEM_130 = {
    "tenth": ("-436 24 109 272 541 888 1328 1940 2973 10973", "-126 -2 3 35 130 270 458 720 1132 2751", "2 1 3 5 7 10 16 27 60 739",
              "4 0 1 2 4 6 10 19 46 3653", "-458 -8 9 19 36 71 128 222 391 1476", "126 27 79 183 327 487 665 892 1274 2258",
              "16 6 16 28 36 44 53 60 69 96"),
    "percentile": ("3932 4200 4516 4896 5372 6009 6925 8474 11978 53432", "1486 1590 1697 1848 2027 2250 2551 3031 3896 7139",
                   "105 117 142 166 201 258 350 514 920 4615", "87 102 124 158 203 294 446 797 2131 32189",
                   "555 607 670 732 838 963 1152 1494 2132 5620", "1623 1707 1804 1909 2019 2154 2331 2538 2783 3710",
                   "76 78 80 83 85 89 94 101 115 160"),
    "per-mille": ("16176 17599 19366 21632 24627 28883 35294 46057 69308 255418", "4816 4995 5275 5597 5844 6497 6865 7590 9185 14731",
                  "1400 1459 1625 1830 2010 2207 2679 3239 4923 24782", "3992 4982 5947 7195 9254 11976 16690 24535 42258 195092",
                  "2863 3101 3394 3624 4143 4674 5253 6445 8204 14495", "2977 2928 2993 3246 3231 3378 3652 4079 4546 6066",
                  "127 134 132 140 144 152 155 168 192 252")}

# Finance committee, question 77 (21 December 2023): 2022, DKK million, the average of each tenth's 100 groups, with unlisted shares left out.
# Both columns are the same groups, ranked with pensions counted, so their difference is the pensions each group holds.
FIM_77 = {"with pensions": "-0.457 0.023 0.107 0.266 0.531 0.872 1.303 1.894 2.868 7.46",
          "without pensions": "-0.591 -0.004 0.029 0.085 0.206 0.39 0.645 1.014 1.619 5.155"}

# Tax committee, question 243 (25 February 2026): a wealth tax on the 2024 registers carried to 2026 (2027 revenue), pensions in the base,
# married couples sharing an unused allowance. Floor in DKK million: people paying, DKK bn at 0.5% and at 1%.
SAU_243 = {10: (93000, 13.7, 27.5), 15: (47000, 11.5, 23.1), 20: (31000, 10.2, 20.5), 25: (22000, 9.3, 18.7), 30: (17000, 8.6, 17.3),
           35: (14000, 8.1, 16.2)}
# Tax committee, question 378 (8 April 2024): the same on the 2022 registers carried to 2024 (2025 revenue), 0.5% only.
SAU_378 = {5: (245000, 14.3), 10: (70000, 10.2), 15: (35000, 8.5)}


def rows():
    for group, values in OEM_229.items():
        for year, value in zip(YEARS, numbers(values)):
            yield "OEM-229", year, "current prices", group, "net wealth", "1000 DKK", value
    for kind, columns in OEM_130.items():
        groups = {"tenth": TENTHS, "percentile": PERCENTILES, "per-mille": PERMILLES}[kind]
        for item, values in zip(ITEMS, columns):
            for group, value in zip(groups, numbers(values)):
                yield "OEM-130", 2022, "by component", group, item, "1000 DKK", value
    for breakdown, values in FIM_77.items():
        for group, value in zip(TENTHS, numbers(values)):
            yield "FIM-77", 2022, breakdown, group, "net wealth, unlisted shares left out", "1000 DKK", round(value * 1000)
    for floor, (people, low, high) in SAU_243.items():
        for item, measure, value in (("people paying", "number", people), ("revenue at 0.5%", "billion DKK", low),
                                     ("revenue at 1%", "billion DKK", high)):
            yield "SAU-243", 2024, f"floor {floor} million", "all adults", item, measure, value
    yield "SAU-243", 2024, "cap", "all adults", "wealth left out by the cap", "billion DKK", 235
    for floor, (people, revenue) in SAU_378.items():
        yield "SAU-378", 2022, f"floor {floor} million", "all adults", "people paying", "number", people
        yield "SAU-378", 2022, f"floor {floor} million", "all adults", "revenue at 0.5%", "billion DKK", revenue
    # Tax committee, question 706 (26 September 2024): unlisted shares held directly, grouped by share wealth, 2022 at 2024 level, capped
    for group, value in (("all adults", 1834), ("top 1%", 1689), ("top 0.1%", 1002)):
        yield "SAU-706", 2022, "grouped by share wealth", group, "unlisted shares", "billion DKK", value
    # Oekonomisk Ugebrev, "Danmarks 100 Rigeste": the 2025/26 and 2026/27 editions as the latter gives them
    yield "ugebrev", 2025, "edition 2025/26", "100 richest families", "total wealth", "billion DKK", 1225
    yield "ugebrev", 2026, "edition 2026/27", "100 richest families", "total wealth", "billion DKK", 1293


WID_YEARS = range(1980, 2026)
# wid.world, net personal wealth shares for Denmark, per cent, equal-split adults, 1980-2025 (values after 2012 carry quality 0)
WID = {
    "p0p10": "0.09 0.04 0.10 0.17 0.14 0.12 0.04 0.01 0.00 -1.58 -1.75 -1.57 -1.60 0.02 0.00 0.02 0.02 0.00 0.04 0.02 0.05 0.04 0.00 0.04 "
             "0.07 0.10 0.11 0.10 0.08 0.02 0.04 0.02 0.06 0.06 0.06 0.06 0.06 0.06 0.06 0.06 0.06 0.06 0.06 0.06 0.06 0.06",
    "p0p50": "5.35 3.99 5.83 7.72 7.06 6.40 3.85 0.65 0.09 -0.16 -1.06 -0.44 -0.84 0.75 1.75 2.67 2.60 1.89 1.83 2.51 3.54 3.21 2.29 3.41 "
             "4.18 5.20 5.56 5.35 4.79 2.99 3.46 2.95 4.13 4.10 4.06 4.07 4.07 4.04 4.04 4.06 4.05 3.99 3.98 4.07 4.03 4.05",
    "p90p100": "44.10 45.32 44.54 44.37 42.18 42.19 44.38 48.37 50.65 52.31 52.94 53.75 54.30 54.42 53.27 52.23 52.55 55.07 55.03 55.61 54.23 "
               "51.96 51.24 50.62 50.95 51.62 51.16 51.11 48.90 50.92 51.07 50.04 49.36 49.86 50.33 50.21 50.23 50.54 50.62 50.29 50.42 51.32 "
               "51.45 50.26 50.78 50.63",
    "p99p100": "13.39 14.19 13.95 15.17 12.44 12.64 13.08 14.57 16.78 19.01 18.96 20.14 19.26 20.74 20.11 19.63 20.03 22.31 22.47 24.04 23.05 "
               "19.34 17.92 17.59 19.03 21.48 21.54 21.02 17.43 19.11 20.63 19.06 19.50 20.22 20.88 20.66 20.75 21.24 21.39 20.91 21.04 22.06 "
               "22.20 20.73 21.27 21.02",
    "p99.9p100": "4.44 5.01 5.16 6.46 4.81 5.19 5.10 5.46 6.92 8.62 8.69 9.49 8.64 9.95 9.58 9.77 9.91 11.59 11.52 12.82 12.19 9.24 8.00 7.74 "
                 "9.01 10.75 10.24 9.81 6.98 8.06 10.17 8.77 9.27 10.03 10.72 10.46 10.59 11.15 11.33 10.82 10.92 11.82 11.93 10.53 10.96 10.68"}


def wid_rows():
    for group, values in WID.items():
        found = numbers(values)
        assert len(found) == len(WID_YEARS), group
        for year, value in zip(WID_YEARS, found):
            yield "wid-data", year, "equal-split adults", group, "share of all net wealth", "per cent", value


def recipe(v):
    """The registers as they are closest to WID's definition: each adult's own wealth, pensions counted, the cap added back."""
    for year in YEARS:
        means = [v["OEM-229", year, "current prices", t, "net wealth"] for t in TENTHS]
        total = sum(means)
        shares = {"poorest tenth": means[0] / total, "bottom half": sum(means[:5]) / total, "top 10%": means[9] / total,
                  "top 1%": v["OEM-229", year, "current prices", "top 1%", "net wealth"] / (10 * total)}
        if year == 2022:
            cap = (v["OEM-229", year, "current prices", "top 1%", "net wealth"] - v["OEM-130", year, "by component", "percentile 100", "net wealth"])
            permille = v["OEM-130", year, "by component", "per-mille 1000", "net wealth"] + cap * PEOPLE["percentile"] / PEOPLE["per-mille"]
            shares["top 0.1%"] = permille * PEOPLE["per-mille"] / (total * PEOPLE["tenth"])
        for group, share in shares.items():
            yield ("WID-recipe", year, "the registers: each adult's own wealth, pensions counted", group, "share of all net wealth", "per cent",
                   round(100 * share, 2))


def check(v):
    for year in YEARS:
        mean = sum(v["OEM-229", year, "current prices", t, "net wealth"] for t in TENTHS) / 10
        assert abs(mean - v["OEM-229", year, "current prices", "all", "net wealth"]) <= 1, f"{year}: the tenths do not average to all adults"
    for groups in (TENTHS, PERCENTILES, PERMILLES):
        for g in groups:
            parts = sum(v["OEM-130", 2022, "by component", g, i] for i in ITEMS[1:])
            assert abs(parts - v["OEM-130", 2022, "by component", g, "net wealth"]) <= 2, f"{g}: the components do not add up ({parts})"
    mean = lambda groups: sum(v["OEM-130", 2022, "by component", g, "net wealth"] for g in groups) / len(groups)
    assert abs(mean(PERCENTILES) - v["OEM-130", 2022, "by component", "tenth 10", "net wealth"]) <= 2, "percentiles against the top tenth"
    assert abs(mean(PERMILLES) - v["OEM-130", 2022, "by component", "percentile 100", "net wealth"]) <= 6, "per-milles against the top percentile"
    for t in TENTHS[:9]:
        assert v["OEM-229", 2022, "current prices", t, "net wealth"] == v["OEM-130", 2022, "by component", t, "net wealth"], t
    # the cap, worked out from the top tenth and from the top percentile, is the same money
    by_tenth = (v["OEM-229", 2022, "current prices", "tenth 10", "net wealth"] - v["OEM-130", 2022, "by component", "tenth 10", "net wealth"])
    by_percentile = (v["OEM-229", 2022, "current prices", "top 1%", "net wealth"]
                     - v["OEM-130", 2022, "by component", "percentile 100", "net wealth"])
    assert abs(by_tenth * PEOPLE["tenth"] / (by_percentile * PEOPLE["percentile"]) - 1) < 0.01, "the cap does not agree"


def main():
    found = list(rows()) + list(wid_rows())
    v = {r[:5]: r[6] for r in found}
    check(v)
    found += list(recipe(v))
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["table", "year", "breakdown", "group", "item", "measure", "value"])
        w.writerows([*r[:6], int(r[6]) if float(r[6]).is_integer() else r[6]] for r in found)
    print(f"{len(found)} rows written to {OUT}")


if __name__ == "__main__":
    main()
