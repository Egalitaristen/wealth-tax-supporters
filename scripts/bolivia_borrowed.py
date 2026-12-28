"""Bolivia's two poorest tenths: the shape borrowed from eight Latin American neighbours, held under a ceiling from Bolivia's own survey.

Bolivia's one wealth study (Fundación ARU and Oxfam, on the 2016 family budget survey) counts assets and no debts. For each neighbour we take
what its poorest and second tenth hold as a share of all net wealth, from our own estimates. Bolivia gets the median (central) and the lowest
(deep). The shallow end of the poorest tenth is Bolivia's own: what it owns by our standard with no debts at all; of the second tenth, the
highest neighbour. The shares are applied to the study's average household assets, household goods taken out.

Run: python scripts/bolivia_borrowed.py     rewrites inequality/bolivia/estimate.csv and prints the neighbours' shares.
"""
import csv
import math
from pathlib import Path
from statistics import median

import build_site
import inequality_pages

OUT = Path(__file__).resolve().parent.parent / "inequality" / "bolivia"
PEERS = ("argentina", "brazil", "chile", "colombia", "ecuador", "mexico", "peru", "uruguay")
STEP = "Neighbours' share of all wealth, on Bolivia's average"
YEAR = 2016


def figures():
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return {(r["group"], r["item"]): float(r["value"]) for r in csv.DictReader(f)}


def shares():
    """{country: (poorest tenth, second tenth)} as percent of all net wealth, from our own estimates."""
    _, details = inequality_pages.build(build_site.load_inequality(), build_site.load_europe(), build_site.load_fifths(), [])
    out = {}
    for slug in PEERS:
        d = details[slug]
        if d["shares"]:
            out[slug] = (d["shares"][0], d["shares"][1])
        else:  # a country with only its bottom estimated
            second = next(g for g in d["groups"] if g["key"] == "tenth2")["estimate"][1]
            out[slug] = (d["poorest"], 10 * second / d["average"])
    return out


def average():
    """An average Bolivian household's assets, household goods taken out, to the hundred bolivianos."""
    v = figures()
    each = v["all households", "gross assets per adult, mean"] * (1 - v["all households", "household goods, part of wealth"])
    return round(each * v["all households", "adults per household"], -2)


def ceiling(group):
    """What a tenth owns by our standard, as percent of all wealth: the most its net wealth can be."""
    v = figures()
    owned = 1000 * v[group, "gross assets per adult"] * (1 - v[group, "household goods, part of its assets"])
    return 10 * owned * v["all households", "adults per household"] / average()


def estimate():
    """Rows of estimate.csv: (deepest, central, shallowest) bolivianos a household, to the hundred."""
    peers = shares()
    mean = average()
    hundred = lambda x: float(math.floor(x / 100 + 0.5) * 100)
    rows = []
    for i, (group, name) in enumerate((("0-10%", "poorest tenth"), ("10-20%", "second tenth"))):
        held = [s[i] for s in peers.values()]
        high = ceiling(name) if i == 0 else min(max(held), ceiling(name))
        values = [hundred(x / 100 * mean) for x in (min(held) * 10, median(held) * 10, high * 10)]
        for step in (STEP, "Our estimate"):
            rows.append(dict(year=YEAR, group=group, step=step, deepest=values[0], central=values[1], shallowest=values[2]))
    return rows


def main():
    for slug, (first, second) in shares().items():
        print(f"{slug:10} poorest tenth {first:6.2f}%   second {second:6.2f}%")
    print(f"average household {average():,.0f} BOB; ceilings {ceiling('poorest tenth'):.2f}% and {ceiling('second tenth'):.2f}%")
    rows = estimate()
    with open(OUT / "estimate.csv", "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    for r in rows:
        if r["step"] == "Our estimate":
            print(r["group"], r["deepest"], r["central"], r["shallowest"])


if __name__ == "__main__":
    main()
