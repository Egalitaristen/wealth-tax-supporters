"""The top of the distribution, finer than tenths, into inequality/tops.csv (shares of groups) and inequality/lines.csv (above set sums).

United States: the Survey of Consumer Finances leaves the Forbes 400 out, so they are added as 400 families holding the list's total.
Norway: Statistics Norway's top groups (inequality/norway/figures.csv). Netherlands: Statistics Netherlands table 84476NED.
United Kingdom: the rich-list based figures the calculator already sources (data/united-kingdom/wealth.csv).
"""
import csv
import io
import json
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCF = "https://www.federalreserve.gov/econres/files/scfp2025excel.zip"
FORBES_URL = "https://www.forbes.com/sites/forbes-spotlights/2025/09/09/forbes-unveils-2025-forbes-400-ranking-of-richest-americans/"
FORBES_TOTAL, FORBES_FAMILIES, FORBES_CUTOFF = 6.6e12, 400, 3.8e9  # the 2025 list, valued 1 September 2025
CBS = "https://opendata.cbs.nl/ODataApi/odata/84476NED/"
LINES = [1e6, 5e6, 1e7, 5e7, 1e8, 1e9]
SHARE_FIELDS = ["country", "year", "group", "households", "share_pct", "threshold", "share_without_list_pct", "basis", "source_url"]
LINE_FIELDS = ["country", "year", "above", "currency", "households", "wealth_above_bn", "basis", "source_url"]


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "household-wealth-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=120) as r:
        return r.read()


def united_states():
    archive = zipfile.ZipFile(io.BytesIO(fetch(SCF)))
    with archive.open(archive.namelist()[0]) as f:
        records = sorted(((float(x["NETWORTH"]), float(x["WGT"])) for x in csv.DictReader(io.TextIOWrapper(f, "utf-8"))), reverse=True)
    assert records[0][0] < FORBES_CUTOFF, "a family in the survey is rich enough for the list: the two would overlap"
    families = sum(w for _, w in records)
    survey = sum(v * w for v, w in records)

    def richest(n):
        """Total wealth of the n richest families in the survey, and the net worth of the last one in."""
        total, count = 0.0, 0.0
        for value, weight in records:
            part = min(weight, n - count)
            total, count = total + part * value, count + part
            if count >= n - 1e-6:
                return total, value
        return total, records[-1][0]

    shares = []
    for group, fraction in (("Top 10%", 0.1), ("Top 1%", 0.01), ("Top 0.1%", 0.001), ("Top 0.01%", 0.0001)):
        n = fraction * families
        with_list, threshold = richest(n - FORBES_FAMILIES)
        shares.append(dict(country="united-states", year=2025, group=group, households=round(n),
                           share_pct=round(100 * (with_list + FORBES_TOTAL) / (survey + FORBES_TOTAL), 1), threshold=round(threshold),
                           share_without_list_pct=round(100 * richest(n)[0] / survey, 1), basis="survey plus Forbes 400", source_url=FORBES_URL))
    lines = []
    for line in LINES:
        count = sum(w for v, w in records if v > line)
        above = sum((v - line) * w for v, w in records if v > line)
        lines.append(dict(country="united-states", year=2025, above=round(line), currency="USD", households=round(count + FORBES_FAMILIES),
                          wealth_above_bn=round((above + FORBES_TOTAL - FORBES_FAMILIES * line) / 1e9), basis="survey plus Forbes 400",
                          source_url=FORBES_URL))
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
    rows = csv.DictReader(open(ROOT / "data" / "united-kingdom" / "wealth.csv", encoding="utf-8"))
    return [], [dict(country="united-kingdom", year=2026, above=int(float(r["threshold"])), currency="GBP", households=int(r["payers"]),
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
