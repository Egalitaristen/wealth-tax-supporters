"""The top of the distribution, finer than tenths, into inequality/tops.csv (shares of groups) and inequality/lines.csv (above set sums).

United States: from the country's own top table, which adds the Forbes 400 the survey leaves out.
Norway: Statistics Norway's top groups (inequality/norway/figures.csv). Netherlands: Statistics Netherlands table 84476NED.
United Kingdom: shares from inequality/united-kingdom (scripts/uk_tenths.py); amounts above set sums from data/united-kingdom/wealth.csv.
"""
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBES_URL = "https://www.forbes.com/sites/forbes-spotlights/2025/09/09/forbes-unveils-2025-forbes-400-ranking-of-richest-americans/"
UK_URL = "https://www.ons.gov.uk/peoplepopulationandcommunity/personalandhouseholdfinances/incomeandwealth/datasets/totalwealthwealthingreatbritain"
CBS = "https://opendata.cbs.nl/ODataApi/odata/84476NED/"
LINES = [1e6, 5e6, 1e7, 5e7, 1e8, 1e9]
SHARE_FIELDS = ["country", "year", "group", "households", "share_pct", "threshold", "share_without_list_pct", "basis", "source_url"]
LINE_FIELDS = ["country", "year", "above", "currency", "households", "wealth_above_bn", "basis", "source_url"]


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "household-wealth-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=120) as r:
        return r.read()


def united_states():
    """Families, to our standard, with the Forbes 400, as inequality/united-states/top.csv has them (scripts/us_tenths.py)."""
    import us_tenths
    figures = us_tenths.read_figures()
    _, top, _ = us_tenths.results(figures)
    v = us_tenths.read_tables(figures)
    year = us_tenths.waves(v)[-1]
    whole = sum(us_tenths.tenths(v, year, "families")[1])  # the survey's own total, without the list
    mine = [r for r in top if r["year"] == year and r["unit"] == "families" and r["case"] == "central"]
    basis = "survey plus Forbes 400, retirement accounts out"
    shares = [dict(country="united-states", year=year, group=r["name"].capitalize(), households=r["units_above"], share_pct=round(r["share_pct"], 1),
                   threshold=r["begins_at"], share_without_list_pct=round(100 * v["SCF", year, "family top", r["name"], "survey", "total, USD"] / whole, 1),
                   basis=basis, source_url=FORBES_URL)
              for r in mine if r["kind"] == "group"]
    lines = [dict(country="united-states", year=year, above=int(r["name"]), currency="USD", households=r["units_above"],
                  wealth_above_bn=round(r["excess"] / 1e9), basis=basis, source_url=FORBES_URL)
             for r in mine if r["kind"] == "amount" and int(r["name"]) in LINES]
    return shares, lines


def norway():
    figures = list(csv.DictReader(open(ROOT / "inequality" / "norway" / "figures.csv", encoding="utf-8")))
    cell = {(r["year"], r["group"], r["measure"]): float(r["value"]) for r in figures if r["table"] == "10318"}
    year = max(y for y, _, _ in cell)
    shares = [dict(country="norway", year=int(year), group=name, households=round(cell[(year, group, "Number of households")]),
                   share_pct=cell[(year, group, "Share of total net wealth (per cent)")],
                   threshold=round(cell[(year, group, "Lowest value in decile (NOK)")]), share_without_list_pct="",
                   basis="registers", source_url="https://www.ssb.no/en/statbank/table/10318")
              for name, group in (("Top 10%", "Decile 10"), ("Top 5%", "Top 5 per cent"), ("Top 1%", "Top 1 per cent"), ("Top 0.1%", "Top 0,1 per cent"))]
    return shares, []


def netherlands():
    get = lambda u: json.loads(fetch(u))["value"]
    concept = next(x["Key"] for x in get(CBS + "InkomensEnVermogensbegrippen") if x["Title"] == "Vermogen")
    everyone = get(CBS + "KenmerkenVanHuishoudens")[0]["Key"]
    wanted = f"InkomensEnVermogensbegrippen eq '{concept}' and KenmerkenVanHuishoudens eq '{everyone}'"
    last = get(CBS + "TypedDataSet?$filter=" + urllib.parse.quote(wanted))[-1]
    year, households, total = int(last["Perioden"][:4]), last["ParticuliereHuishoudens_6"] * 1000, last["TotaalBedrag_11"]
    shares = [dict(country="netherlands", year=year, group=name, households=round(households * fraction), share_pct=round(100 * last[key] / total, 1),
                   threshold="", share_without_list_pct="", basis="registers",
                   source_url="https://opendata.cbs.nl/statline/#/CBS/nl/dataset/84476NED/table")
              for name, fraction, key in (("Top 10%", 0.1, "TotaalBedragTop10_12"), ("Top 1%", 0.01, "TotaalBedragTop1_13"),
                                          ("Top 0.1%", 0.001, "TotaalBedragTop01_14"))]
    return shares, []


def united_kingdom():
    """Households, to our standard, with businesses and the very rich added (scripts/uk_tenths.py, from inequality/united-kingdom); the amounts
    above set sums are the rich-list based figures the calculator uses (data/united-kingdom/wealth.csv)."""
    import uk_tenths
    _, top, _ = uk_tenths.results(uk_tenths.read_figures())
    groups = [r for r in top if r["kind"] == "group" and r["unit"] == "households"]
    year = max(r["year"] for r in groups)
    alone = {r["name"]: r["share_pct"] for r in groups if r["year"] == year and r["case"] == "low"}
    shares = [dict(country="united-kingdom", year=year, group=r["name"].capitalize(), households=r["units_above"], share_pct=round(r["share_pct"], 1),
                   threshold=r["begins_at"], share_without_list_pct=round(alone[r["name"]], 1),
                   basis="survey with businesses and rich list added, pensions out, fitted tail", source_url=UK_URL)
              for r in groups if r["year"] == year and r["case"] == "central" and r["name"] != "top 0.01%"]
    rows = csv.DictReader(open(ROOT / "data" / "united-kingdom" / "wealth.csv", encoding="utf-8"))
    return shares, [dict(country="united-kingdom", year=2026, above=int(float(r["threshold"])), currency="GBP", households=int(r["payers"]),
                         wealth_above_bn=round(float(r["base_above"]) / 1e9), basis="rich list, extended statistically", source_url=r["source_url"])
                    for r in rows if r["dataset_id"] == "uk-itt-2026"]


def main():
    shares, lines = [], []
    for source in (united_states, norway, netherlands, united_kingdom):
        s, l = source()
        shares += s
        lines += l
    for name, fields, rows in (("tops", SHARE_FIELDS, shares), ("lines", LINE_FIELDS, lines)):
        with open(ROOT / "inequality" / f"{name}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fields, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print(f"{name}: {len(rows)} rows")


if __name__ == "__main__":
    main()
