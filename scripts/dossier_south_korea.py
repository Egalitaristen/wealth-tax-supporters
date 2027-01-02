"""Writes inequality/south-korea/figures.csv: what we read from Korea's published tables.

Ministry of Data and Statistics, Survey of Household Finances and Living Conditions 2026 (wealth at 31 March): the mean and share of each net
worth tenth and where each ends (KOSIS, read on screen), households by band of net worth (release, table 1-2), and what households hold by net
worth fifth and by number of members (the release's appendix tables). Population from the official projection; national accounts, arrears, the
Forbes list, KB's wealth report, UBS's databook and the Lee-Kim estate series as their sources publish them. Earlier rows of figures.csv that are
not written here are dropped: every figure used is written here.

Run: python scripts/dossier_south_korea.py
"""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "south-korea" / "figures.csv"
UNIT = "10,000 won"

# KOSIS: mean net worth (10,000 won) and share of all net worth (percent) of each household tenth, poorest first; then all households
MEANS = (-574, 3150, 7901, 13353, 20312, 28762, 40369, 58751, 91648, 234203)
SHARES = (-0.1, 0.6, 1.6, 2.7, 4.1, 5.8, 8.1, 11.8, 18.4, 47.0)
MEAN = 49799
LIMITS = (1280, 5333, 10598, 16595, 24256, 33868, 47900, 71600, 119500)  # P10 to P90
# release, table 1-2: households by band of net worth, percent
BANDS = (("below -100m won", 0.1), ("-100m to 0", 2.6), ("0 to 100m", 25.9), ("100m to 200m", 15.9), ("200m to 300m", 11.8),
         ("300m to 400m", 8.4), ("400m to 500m", 6.3), ("500m to 600m", 4.7), ("600m to 700m", 3.6), ("700m to 800m", 3.0),
         ("800m to 900m", 2.6), ("900m to 1,000m", 2.4), ("1,000m or more", 12.7))
# release, appendix tables: share of households, members, and what the average household owns and owes, 10,000 won
ITEMS = ("households", "members", "assets", "savings", "rent deposits paid to landlords", "property", "other physical assets", "debt",
         "financial debt", "rent deposits received from tenants", "net worth")
GROUPS = {
    "all": (100.0, 2.259, 59477.852, 11044.492, 3845.087, 41793.384, 2794.888, 9679.027, 7009.209, 2669.818, 49798.825),
    "fifth 1": (19.988, 1.506, 3870.677, 1009.52, 1354.691, 1031.453, 475.013, 2583.241, 2363.012, 220.229, 1287.436),
    "fifth 2": (20.01, 1.918, 15538.371, 3573.505, 3917.218, 6759.213, 1288.435, 4903.906, 4599.365, 304.541, 10634.465),
    "fifth 3": (20.001, 2.315, 32117.843, 6794.538, 3685.438, 19418.613, 2219.253, 7580.181, 6752.421, 827.759, 24537.662),
    "fifth 4": (19.991, 2.696, 60230.751, 11536.876, 4219.2, 40919.717, 3554.958, 10673.535, 8385.167, 2288.367, 49557.216),
    "fifth 5": (20.01, 2.862, 185560.703, 32295.843, 6046.483, 140783.64, 6434.737, 22646.645, 12942.23, 9704.415, 162914.058),
    "1 person": (33.382, 1.0, 23665.671, 5075.235, 2984.458, 14649.208, 956.77, 4064.298, 3081.376, 982.922, 19601.373),
    "2 persons": (29.039, 2.0, 63150.43, 10930.723, 2905.669, 46576.644, 2737.394, 8297.372, 5700.444, 2596.928, 54853.058),
    "3 persons": (19.956, 3.0, 83802.088, 15518.739, 5573.876, 58442.197, 4267.277, 14275.154, 10639.741, 3635.413, 69526.934),
    "4 persons": (14.064, 4.0, 94869.067, 18150.891, 5262.932, 66912.308, 4542.937, 17360.864, 12284.273, 5076.591, 77508.203),
    "5 or more persons": (3.558, 5.161, 89175.87, 14792.355, 4286.055, 64755.759, 5341.701, 17490.52, 13328.395, 4162.126, 71685.35),
}
# KOSIS table DT_1BPA001, medium projection, 2026
POPULATION = {"all ages": 51846054, "0 to 4": 1274885, "5 to 9": 1607130, "10 to 14": 2216679, "15 to 19": 2345794}
# UBS Global Wealth Databook 2023, table 4-5: shares of net wealth by tenth of adults, 2022
UBS = (-0.2, 0.4, 1.3, 2.4, 3.4, 5.6, 7.7, 10.2, 15.8, 53.3)


def main():
    rows = []
    add = lambda table, year, group, item, measure, value, breakdown="": rows.append([table, year, breakdown, group, item, measure, value])
    for t, (mean, share) in enumerate(zip(MEANS, SHARES), 1):
        add("KOSIS-tenths", 2026, f"tenth {t}", "net worth", f"mean per household, {UNIT}", mean)
        add("KOSIS-tenths", 2026, f"tenth {t}", "net worth", "share, percent", share)
    add("KOSIS-tenths", 2026, "all", "net worth", f"mean per household, {UNIT}", MEAN)
    for t, limit in enumerate(LIMITS, 1):
        add("KOSIS-limits", 2026, f"tenth {t}", "net worth", f"ends at, {UNIT}", limit)
    add("MODS-report", 2025, "tenth 10", "net worth", "share, percent", 46.1)
    add("MODS-appendix", 2025, "all", "net worth", f"mean per household, {UNIT}", 47143.703)
    # NH Investment & Securities' reading of the 2025 survey's own records (wealth at 31 March 2025)
    for group, limit in (("top 1%", 348000), ("top 0.5%", 474000), ("top 0.1%", 971000)):
        add("NH-2025", 2025, group, "net worth", f"begins at, {UNIT}", limit)
    add("NH-2025", 2025, "top 1%", "net worth", f"mean per household, {UNIT}", 608000)
    add("NH-2025", 2025, "top 1%", "members", "per household", 2.84)
    for band, share in BANDS:
        add("MODS-report", 2026, band, "households", "percent", share)
    for group, values in GROUPS.items():
        for item, value in zip(ITEMS, values):
            measure = {"households": "percent of households", "members": "per household"}.get(item, f"mean per household, {UNIT}")
            add("MODS-appendix", 2026, group, item, measure, value)
    for age, number in POPULATION.items():
        add("KOSIS-population", 2026, age, "population", "number", number)
    add("Households", 2027, "all", "projected households", "households", 22807000)
    add("Households", 2027, "all", "growth from 2026", "percent", 0.9)
    add("BOK-credit", 2026, "all", "household loans at 31 March, sales credit left out", "trillion won", 1865.8)
    add("BOK-funds", 2025, "all", "financial assets of households and non-profit bodies", "trillion won", 6201.9)
    for item, share in (("deposits", 43.2), ("insurance and pension reserves", 26.6), ("equity and investment funds", 26.5), ("bonds", 2.9)):
        add("BOK-funds", 2025, "all", f"{item}, share of financial assets", "percent", share)
    add("NTS-arrears", 2025, "all", "national tax arrears being collected", "billion won", 22474.2)
    add("NTS-arrears", 2025, "all", "national tax arrears suspended", "billion won", 91622.7)
    add("MOIS-arrears", 2025, "all", "local tax arrears", "billion won", 11100)
    add("Forbes-2026", 2026, "all", "entries", "number", 50)
    add("Forbes-2026", 2026, "all", "net worth in dollars", "billion dollars", 175)
    add("Forbes-2026", 2026, "all", "smallest entry", "billion dollars", 1.0)
    add("Forbes-2026", 2026, "all", "exchange rate", "won per dollar", 1477.6)
    add("KB-2026", 2025, "1bn won of financial assets or more", "people", "number", 545000)
    add("KB-2026", 2025, "1bn won of financial assets or more", "financial assets", "trillion won", 3436)
    add("WIL-2026-24", 2024, "top 1%", "share of net wealth, estates, individual adults, lowest of the series since 1999", "percent", 21)
    add("WIL-2026-24", 2024, "top 1%", "share of net wealth, estates, individual adults, highest of the series since 1999", "percent", 27)
    add("WIL-2026-24", 2024, "top 0.1%", "share of net wealth, estates, individual adults", "percent", 12.0)
    add("WIL-2026-24", 2022, "top 1%", "share of net wealth, household survey (Luxembourg Wealth Study), lowest year", "percent", 9.5)
    add("WIL-2026-24", 2022, "top 1%", "share of net wealth, household survey (Luxembourg Wealth Study), highest year", "percent", 10.7)
    for t, share in enumerate(UBS, 1):
        add("UBS-databook", 2022, f"tenth {t}", "share of net wealth", "percent", share)
    for group, share in (("top 5%", 41.0), ("top 1%", 22.3)):
        add("UBS-databook", 2022, group, "share of net wealth", "percent", share)
    add("UBS-databook", 2022, "all adults", "adults", "number", 42859000)

    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["table", "year", "breakdown", "group", "item", "measure", "value"], *rows])

    bad = []
    if abs(sum(MEANS) / 10 - MEAN) > 20:
        bad.append("the ten tenths do not average to the published mean")
    if abs(sum(s for _, s in BANDS) - 100) > 0.35:
        bad.append("the bands do not add to 100")
    for name, values in GROUPS.items():
        v = dict(zip(ITEMS, values))
        owned = v["savings"] + v["rent deposits paid to landlords"] + v["property"] + v["other physical assets"]
        owed = v["financial debt"] + v["rent deposits received from tenants"]
        if abs(owned - v["assets"]) > 2 or abs(owed - v["debt"]) > 2 or abs(owned - owed - v["net worth"]) > 3:
            bad.append(f"{name}: the parts do not add up")
    for q in range(1, 6):
        group = dict(zip(ITEMS, GROUPS[f"fifth {q}"]))
        if abs((MEANS[2 * q - 2] + MEANS[2 * q - 1]) / 2 - group["net worth"]) > max(2, 0.001 * abs(group["net worth"])):
            bad.append(f"fifth {q}: its two tenths do not average to it")
    sizes = [dict(zip(ITEMS, GROUPS[g])) for g in list(GROUPS)[6:]]
    if abs(sum(s["households"] for s in sizes) - 100) > 0.01:
        bad.append("household sizes do not add to 100")
    for item in ("members", "net worth"):
        whole = sum(s["households"] * s[item] for s in sizes) / 100
        if abs(whole / dict(zip(ITEMS, GROUPS["all"]))[item] - 1) > 0.005:
            bad.append(f"household sizes do not average to all households: {item}")
    print("\n".join(bad) or "ok: the tables hang together", f"\nwrote {len(rows)} rows")


if __name__ == "__main__":
    main()
