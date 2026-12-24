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


def main():
    rows = [dict(country=c, year=y, tenth=t, removed_per_household=round(v), what=w)
            for source in (canada, finland, united_states) for c, y, t, v, w in source()]
    with open(ROOT / "standard_basis.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written")


if __name__ == "__main__":
    main()
