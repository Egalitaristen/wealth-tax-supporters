"""Fills inequality/iceland/figures.csv from Statistics Iceland's open data service: families' wealth by tenth and by type of family and the
limits between percentiles (all from tax returns), and the households' balance sheet of the national accounts. Then WID's figure rebuilt from
these (scripts/iceland_tenths.py).

Run: python scripts/dossier_iceland.py
"""
import csv
from pathlib import Path

from fetch_inequality import only, px

OUT = Path(__file__).resolve().parent.parent / "inequality" / "iceland" / "figures.csv"
ROOT_URL = "https://px.hagstofa.is/pxen/api/v1/en/"
FAMILIES = ROOT_URL + "Samfelag/lifskjor/5_skuldastada_heimili/1_skuldir_eignir/"
ACCOUNTS = ROOT_URL + "Efnahagur/thjodhagsreikningar/fjarmalareikningar/fjarmalareikningar/THJ10001.px"
TENTH = {"Total": "all", "1st decile": "tenth 1", "2nd decile": "tenth 2", "3rd decile": "tenth 3", "4th decile": "tenth 4",
         "5th decile": "tenth 5", "6th decile": "tenth 6", "7th decile": "tenth 7", "8th decile": "tenth 8", "9th decile": "tenth 9",
         "10th decile": "tenth 10"}
ITEMS = {"Total Assets": "assets", "Real Estate": "property", "Vehicles": "vehicles", "Deposits": "deposits", "Securities": "securities",
         "Other Assets": "other assets", "Total Liabilities": "debts", "Mortgages": "mortgages", "Other Liabilities": "other debts",
         "Total Net Worth": "net wealth", "Total Net Worth (Total Assets - Total Liabilities)": "net wealth", "Labour Income": "labour income",
         "Number in Group": "families", "Number in group": "families"}
TYPES = {"Total": "all", "Individual": "individual", "Single parent": "single parent", "Couples without children": "couple without children",
         "Couples with children": "couple with children"}
LIMITS = {f"{p}%": f"p{p}" for p in (10, 20, 30, 40, 50, 60, 70, 80, 90, 99)}
BOOK = {"FA2 Currency and deposits": "currency and deposits", "FA3 Debt securities": "debt securities",
        "FA5 Equity and investment fund shares or units": "equity and investment funds",
        "FA6 Insurance, pension and standardized guaranteed schemes": "insurance and pension rights", "FL4 Loans": "loans owed"}


def pick(chosen):
    """For px(): of each variable, the values whose text is in `chosen` under that variable's code; all of them where it is not listed."""
    def choose(code, values, texts):
        for start, wanted in chosen.items():
            if code.startswith(start):
                return only(texts, values, wanted)
        return None
    return choose


def by_tenth():
    for k, value in px(FAMILIES + "THJ09005.px", pick({"Eignir": list(ITEMS)})):
        year, group, item = list(k.values())
        if value is not None:
            name = ITEMS[item]
            yield "THJ09005", year, "by net wealth tenth", TENTH[group], name, "number" if name == "families" else "million ISK", value


def by_type():
    wanted = ["Total Net Worth (Total Assets - Total Liabilities)", "Number in group"]
    for k, value in px(FAMILIES + "THJ09000.px", pick({"Fjölskyldu": list(TYPES), "Skuldir": wanted})):
        year, group, item = list(k.values())
        if value is not None:
            name = ITEMS[item]
            yield "THJ09000", year, "by family type", TYPES[group], name, "number" if name == "families" else "million ISK", value


def limits():
    for k, value in px(FAMILIES + "THJ09007.px", pick({"Eignir": ["Total Net Worth"]})):
        year, group, _ = list(k.values())
        if value is not None:
            yield "THJ09007", year, "percentile limits", LIMITS[group], "net wealth", "ISK", value


def balance_sheet():
    for k, value in px(ACCOUNTS, pick({"Efnahagsgeirar": ["S14 Households"], "Fjármálagerningar": list(BOOK), "Mælikvarði": ["Stocks 31/12"]})):
        labels = list(k.values())
        year = next(x for x in labels if x.isdigit())
        item = next(x for x in labels if x in BOOK)
        if value is not None:
            yield "THJ10001", year, "households' balance sheet", "households", BOOK[item], "million ISK", value


def denmark_split():
    """The richest 1% of adults' part of the top tenth's listed and unlisted shares in Denmark's registers, 2022 (inequality/denmark)."""
    with open(OUT.parent.parent / "denmark" / "figures.csv", encoding="utf-8", newline="") as f:
        held = {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f) if r["table"] == "OEM-130"}
    of = lambda group: held[group, "listed shares"] + held[group, "unlisted shares"]
    part = 100 * of("percentile 100") * 47_770 / (of("tenth 10") * 477_700)
    yield "Denmark-shares", 2022, "shares held", "top 1%", "part of the richest tenth's listed and unlisted shares", "per cent", round(part, 1)


def main():
    import iceland_tenths
    rows = [[r[0], int(r[1]), *r[2:]] for source in (by_tenth, by_type, limits, balance_sheet, denmark_split) for r in source()]
    rows += iceland_tenths.wid_recipe(rows)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["table", "year", "breakdown", "group", "item", "measure", "value"])
        w.writerows([*r[:6], int(r[6]) if float(r[6]).is_integer() else r[6]] for r in rows)
    print(f"{len(rows)} rows written to {OUT}")


if __name__ == "__main__":
    main()
