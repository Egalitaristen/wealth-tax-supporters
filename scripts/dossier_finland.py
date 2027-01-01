"""Fills inequality/finland/figures.csv: Statistics Finland's wealth survey (registers and interviews), the population, the households' balance
sheet of the national accounts, and the European Central Bank's distributional wealth accounts, from their open data services; the Finnish
entries of the April 2023 Forbes list as the press gave them; and WID's figure rebuilt from these (scripts/finland_tenths.py).

Run: python scripts/dossier_finland.py
"""
import csv
import io
import urllib.request
from pathlib import Path

from fetch_inequality import only, px

OUT = Path(__file__).resolve().parent.parent / "inequality" / "finland" / "figures.csv"
PXDATA = "https://pxdata.stat.fi/PxWeb/api/v1/en/StatFin/"
DWA = "https://data-api.ecb.europa.eu/service/data/DWA/Q.FI.S14._Z._Z.NWA....?format=csvdata"
TENTH = {r: f"tenth {i}" for i, r in enumerate(("I (least wealthy)", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"), 1)}
TENTH |= {"X (wealthiest 10 %)": "tenth 10", "X (wealthiest)": "tenth 10", "All households": "all", "I-V (least wealthy 50 %)": "bottom half",
          "p91-95": "p91-95", "p96-100": "p96-100"}
MEASURES = {"Households in population": ("households", "number"), "Wealth share (%)": ("share of net wealth", "per cent"),
            "Mean, in nominal euros": ("mean", "EUR"), "Median, in nominal euros": ("median", "EUR"), "Upper limit, in nominal euros": ("upper limit", "EUR"),
            "Lower quartile of asset type, in nominal euros": ("lower quartile", "EUR"), "Mean of asset type, in nominal euros": ("mean", "EUR"),
            "Median of asset type, in nominal euros": ("median", "EUR"), "Upper quartile of asset type, in nominal euros": ("upper quartile", "EUR"),
            "Average household size": ("average size", "persons"), "Sample size": ("sample", "number")}
TYPES = {"All households": "all households", "1.1 One-person households, under the age of 35": "one person under 35",
         "1.2 One-person households, 35-64 years": "one person 35-64", "1.3 One-person households, over the age of 64": "one person 65 and over",
         "2.1 Childless couples, under the age of 35": "couple without children under 35",
         "2.2 Childless couples, 35-64 years": "couple without children 35-64",
         "2.3 Childless couples, over the age of 64": "couple without children 65 and over",
         "3.1 Couples with children, all children under the age of 7": "couple, all children under 7",
         "3.2 Couples with children, youngest child under the age of 7": "couple, youngest child under 7",
         "3.3 Couples with children, youngest child 7-12 years": "couple, youngest child 7-12",
         "3.4 Couples with children, youngest child 13-17 years": "couple, youngest child 13-17", "6. Other households": "other households"}
# households' balance sheet: instrument code -> our name
ASSETS = {"F2": "cash and deposits", "F3": "debt securities", "F511": "listed shares", "F512": "unlisted shares", "F519": "other equity",
          "F52": "mutual funds", "F62": "life insurance and annuities", "F63": "pension entitlements", "F8": "other financial assets"}
REAL = {"N0": "non-financial assets", "N111": "residential buildings", "N211": "land"}
BALANCE_YEARS = ("2009", "2013", "2016", "2019", "2023")


def column(k, start):
    return next(x for c, x in k.items() if c.startswith(start))


def deciles():
    for k, value in px(PXDATA + "vtutk/152a.px",
                       lambda c, v, t: only(t, v, ["Net wealth"]) if c.startswith("vtutk_varlaji")
                       else [x for x, y in zip(v, t) if "real terms" not in y] if c == "contentscode" else None):
        group = TENTH.get(column(k, "desiilit"))
        if group and value is not None:
            item, measure = MEASURES[k["contentscode"]]
            yield "152a", k["timeperiod_y"], "net wealth", group, item, measure, value


def types():
    for k, value in px(PXDATA + "vtutk/151t.px",
                       lambda c, v, t: only(t, v, ["Net wealth"]) if c.startswith("vtutk_varlaji")
                       else only(t, v, list(TYPES)) if c.startswith("elinvaihe")
                       else only(t, v, [m for m in MEASURES if m in t]) if c == "contentscode" else None):
        if value is not None:
            item, measure = MEASURES[k["contentscode"]]
            yield "151t", k["timeperiod_y"], "by type of household", TYPES[column(k, "elinvaihe")], item, measure, value


def components():
    wanted = ("Mean of asset type, in nominal euros", "Households in population")
    for k, value in px(PXDATA + "vtutk/151v.px",
                       lambda c, v, t: only(t, v, wanted) if c == "contentscode" else None):
        group = TENTH.get(column(k, "desiilit"))
        asset = column(k, "vtutk_varlaji")
        if group and value is not None and (k["contentscode"] == wanted[0] or asset == "Net wealth"):
            item = asset if k["contentscode"] == wanted[0] else "households"
            yield "151v", k["timeperiod_y"], "by net wealth tenth", group, item, "EUR a household" if k["contentscode"] == wanted[0] else "number", value


def population(years):
    years = sorted(set(years) | {"2005"})  # 2005 is the first year with figures on who lives in a household
    for k, value in px(PXDATA + "vaerak/11rc.px",
                       lambda c, v, t: years if c == "timeperiod_y" else ["SSS"] if c.startswith("sukupuoli")
                       else ["SSS", "0-4", "5-9", "10-14", "15-19"] if c.startswith("ikaryhma") else None):
        age = column(k, "ikaryhma")
        yield "11rc", k["timeperiod"] if "timeperiod" in k else k["timeperiod_y"], "population at 31 December", "all" if age == "Total" else age, \
            "persons", "number", value
    names = ("Household-dwelling units", "Number of dwelling population")
    meta_years = [y for y in years if int(y) >= 2005]
    for k, value in px(PXDATA + "asku/15fd.px",
                       lambda c, v, t: only(t, v, ["WHOLE COUNTRY"]) if c.startswith("alue") else meta_years if c == "timeperiod_y"
                       else only(t, v, names) if c == "contentscode" else None):
        yield ("115a", k.get("timeperiod", k.get("timeperiod_y")), "living in households", "all",
               "households" if k["contentscode"] == names[0] else "persons", "number", value)


def balance_sheet():
    def pick(creditor, debtor, codes):
        return lambda c, v, t: (list(BALANCE_YEARS) if c == "timeperiod_y"
                                else [a for a, b in zip(v, t) if b.startswith(creditor + " ")] if c.startswith("sektoriluokitus_7_20230101-rtp")
                                else [a for a, b in zip(v, t) if b.startswith(debtor + " ")] if c.endswith("vastinsektori")
                                else [a for a, b in zip(v, t) if b.startswith("Stocks")] if c == "contentscode"
                                else [a for a, b in zip(v, t) if b.split()[0] in codes])

    for creditor, debtor, codes, side in (("S14", "S0", ASSETS, "assets"), ("S0", "S14", {"F4": "loans"}, "debts")):
        for k, value in px(PXDATA + "rtp/11qp.px", pick(creditor, debtor, codes)):
            code = column(k, "varojenluokitus").split()[0]
            name = (ASSETS | {"F4": "loans"})[code]
            yield "11qp", k.get("timeperiod", k.get("timeperiod_y")), "households' balance sheet", side, name, "million EUR", value
    for k, value in px(PXDATA + "rtp/11zx.px",
                       lambda c, v, t: list(BALANCE_YEARS) if c == "timeperiod_y" else ["S14"] if c.startswith("sektoriluokitus")
                       else ["KK"] if c == "contentscode" else [a for a, b in zip(v, t) if b.split()[0] in REAL]):
        code = column(k, "varojenluokitus").split()[0]
        yield "11zx", k.get("timeperiod", k.get("timeperiod_y")), "households' balance sheet", "assets", REAL[code], "million EUR", value


def central_bank():
    req = urllib.request.Request(DWA, headers={"User-Agent": "household-wealth-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        found = list(csv.DictReader(io.StringIO(r.read().decode("utf-8"))))
    names = {"B50": ("bottom half", "share of net wealth"), "T10": ("top 10%", "share of net wealth"), "T5": ("top 5%", "share of net wealth")}
    last = max(x["TIME_PERIOD"] for x in found)
    for x in found:
        code = x["KEY"].split(".")[7]
        if code in names and (x["TIME_PERIOD"].endswith("Q4") or x["TIME_PERIOD"] == last):
            year, quarter = x["TIME_PERIOD"].split("-")
            group, item = names[code]
            yield "DWA", year, quarter, group, item, "per cent", float(x["OBS_VALUE"])


TYPED = [
    # Forbes, April 2023, as Taloustaito (19 April 2023) tabled it: seven Finns, 4.1, 2.0, 1.9, 1.7, 1.6, 1.4 and 1.3 billion dollars
    ("Forbes-2023", 2023, "April 2023 list", "all", "billionaires", "number", 7),
    ("Forbes-2023", 2023, "April 2023 list", "all", "net worth", "billion USD", 14.0),
    ("EXR-2023", 2023, "annual average", "all", "US dollars per euro", "rate", 1.0813),
    # Finnish Tax Administration: income tax individuals owed at the end of 2023
    ("Vero-2023", 2023, "end of year", "individuals", "unpaid income tax", "billion EUR", 1.3),
]
# wid.world, net personal wealth shares for Finland, per cent, 1987-2025, read from its data page
WID_YEARS = range(1987, 2026)
WID = {
    "p0p10": "0.01 0.01 0.01 0.01 0.01 0.01 0.01 0.01 -2.70 -2.35 -1.99 -2.01 -1.77 -1.67 -1.71 -2.10 -2.31 -2.65 -2.71 -2.90 -2.66 -2.80 -2.61 "
             "-2.57 -2.67 -2.25 -1.95 -1.78 -1.87 -2.11 -2.26 -2.26 -2.27 -2.28 -2.26 -2.28 -2.27 -2.27 -2.27",
    "p10p20": "0.02 0.02 0.02 0.02 0.02 0.02 0.02 0.02 -0.22 -0.13 -0.06 -0.06 -0.04 -0.04 -0.05 -0.12 -0.17 -0.27 -0.25 -0.26 -0.19 -0.18 -0.15 "
              "-0.14 -0.16 -0.09 -0.06 -0.06 -0.10 -0.17 -0.20 -0.20 -0.20 -0.20 -0.20 -0.20 -0.20 -0.20 -0.20",
    "p0p50": "3.07 3.08 3.08 3.12 3.15 3.17 3.37 3.36 2.94 3.36 3.83 3.51 3.68 3.67 3.69 2.89 2.32 1.66 1.78 1.64 2.22 2.45 2.76 2.53 2.40 3.05 "
             "3.33 3.40 3.00 2.34 2.04 2.04 2.05 2.05 2.03 2.06 2.06 2.06 2.06",
    "p90p100": "50.70 50.66 50.60 50.00 49.50 49.10 45.90 46.20 52.93 53.68 54.21 55.90 56.70 56.97 56.12 56.41 57.03 57.22 56.98 56.98 55.88 53.71 "
               "53.92 55.20 54.65 54.24 54.88 54.92 55.14 55.60 56.08 56.06 55.82 55.87 56.23 55.66 55.57 55.60 55.55",
    "p99p100": "16.10 15.95 15.80 15.30 15.20 15.30 13.70 13.90 14.01 15.09 15.93 17.24 18.09 17.98 17.41 17.31 17.60 17.65 18.15 18.80 18.30 16.70 "
               "17.75 18.60 17.56 17.40 17.97 18.12 17.96 18.10 18.58 18.59 18.20 18.18 18.75 17.96 17.95 17.99 17.89"}


def wid_rows():
    for group, values in WID.items():
        found = [float(x) for x in values.split()]
        assert len(found) == len(WID_YEARS), group
        for year, value in zip(WID_YEARS, found):
            yield ["wid-data", year, "adults, couples split", group, "share of all net wealth", "per cent", value]


def main():
    import finland_tenths
    rows = [list(r) for r in deciles()]
    years = sorted({r[1] for r in rows})
    rows += [list(r) for source in (types(), components(), population(years), balance_sheet(), central_bank()) for r in source]
    rows += [list(r) for r in TYPED] + list(wid_rows())
    rows = [[r[0], int(r[1]), *r[2:]] for r in rows]
    rows += finland_tenths.wid_recipe(rows)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["table", "year", "breakdown", "group", "item", "measure", "value"])
        w.writerows([*r[:6], int(r[6]) if float(r[6]).is_integer() else r[6]] for r in rows)
    print(f"{len(rows)} rows written to {OUT}")


if __name__ == "__main__":
    main()
