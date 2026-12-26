"""Writes inequality/standard_basis.csv: what to take out of each published or computed tenth so it matches our standard, which leaves out
pensions, savings-type life insurance, jewellery and other valuables. Only countries whose source gives the item by tenth are listed; the
tenths keep their published ranking. Run after fetch_inequality.py and the dossier scripts.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "inequality"
read = lambda name: list(csv.DictReader(open(ROOT / name, encoding="utf-8", newline="")))


def canada():
    tenths = {(r["year"], r["tenth"]): r for r in read("tenths.csv") if r["country"] == "canada" and not r["basis"]}
    for r in read("canada/standard.csv"):
        t = tenths[(r["year"], r["tenth"])]
        removed = (float(t["total_m"]) - float(r["net_worth_without_pensions_m_cad"])) * 1e6 / int(t["households"])
        yield "canada", r["year"], r["tenth"], removed, "private pensions"


def finland():
    order = ["I (least wealthy)", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X (wealthiest)"]
    items = ("7. Individual private pension wealth", "8. Savings and investment insurance policies")
    means = {}
    for r in read("finland/figures.csv"):
        parts = r["labels"].split(" | ")
        if r["table"] == "151v" and len(parts) == 3 and parts[0] in items and parts[1] in order and parts[2] == "Mean of asset type, in nominal euros":
            key = (r["year"], str(order.index(parts[1]) + 1))
            means[key] = means.get(key, 0) + float(r["value"])
    for (year, tenth), removed in means.items():
        yield "finland", year, tenth, removed, "individual pensions and savings insurance"


def united_states():
    # retirement accounts are already out of the tenths marked basis=narrow; take out cash-value life insurance and collectibles too
    rows = [r for r in read("united-states/figures.csv") if r["basis"] == "standard" and r["breakdown"] == "tenth"]
    families = {(r["year"], r["group"]): float(r["value"]) for r in rows if r["item"] == "net wealth" and r["measure"] == "families"}
    totals = {}
    for r in rows:
        if r["item"] in ("CASHLI", "OTHNFIN") and r["measure"] == "total_bn_usd":
            key = (r["year"], r["group"])
            totals[key] = totals.get(key, 0) + float(r["value"])
    for (year, tenth), total in totals.items():
        yield "united-states", year, tenth, total * 1e9 / families[(year, tenth)], "life insurance, art, jewellery and other collectibles"


def united_kingdom():
    # pensions are given by tenth; household goods are part of "physical wealth", which is not split by tenth: we take vehicles to be the
    # same part of it as among all households, and take out the rest
    figures = read("united-kingdom/figures.csv")
    value = {(r["group"], r["item"]): float(r["value"]) for r in figures if r["table"].startswith(("ONS total wealth", "ONS physical"))}
    vehicles = value[("all", "Vehicles (including number plates)")] / value[("all", "Total household gross physical wealth")]
    for t in map(str, range(1, 11)):
        total = value[(t, "private pension wealth")] + value[(t, "physical wealth")] * (1 - vehicles)
        yield ("united-kingdom", "2021", t, total * 1e6 / value[(t, "households")],
               "private pensions, and household contents and valuables (physical wealth less an assumed share for vehicles)")


def south_korea():
    # savings-type insurance and pensions sit inside savings, and valuables inside other physical assets, neither split: an assumed share of
    # each, from the fifth the tenth is in (what each net worth group owns is published by fifth only)
    figures = read("south-korea/figures.csv")
    value = {(r["group"], r["item"]): float(r["value"]) for r in figures if r["table"] in ("MODS-appendix", "BOK-funds")}
    insurance = value[("all", "insurance and pension reserves, share of financial assets")] / 100
    for t in range(1, 11):
        fifth = f"fifth {(t + 1) // 2}"
        total = value[(fifth, "savings")] * insurance + value[(fifth, "other physical assets")] * 0.1
        yield ("south-korea", "2026", str(t), total * 1e4,
               "savings-type insurance and pensions (an assumed share of savings) and valuables (an assumed tenth of other physical assets)")


def japan():
    # life and other insurance savings are published by tenth; household goods are not in the survey's net worth at all
    for r in read("japan/figures.csv"):
        if r["table"] == "ESTAT-4-21-2" and r["item"] == "life and other insurance" and r["group"] != "all":
            yield ("japan", "2024", r["group"], float(r["value"]) * 1000, "life insurance and other insurance savings")


def main():
    rows = [dict(country=c, year=y, tenth=t, removed_per_household=round(v), what=w)
            for source in (canada, finland, united_states, united_kingdom, south_korea, japan) for c, y, t, v, w in source()]
    with open(ROOT / "standard_basis.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written")


if __name__ == "__main__":
    main()
