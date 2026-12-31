"""Morocco's two poorest tenths: the middle of the countries that have wealth data of their own.

No Moroccan wealth survey was found, and nothing read counts how many households owe money, so no narrower set can be chosen on a
Moroccan fact. Central is the median share over the countries whose figures rest on their own surveys or registers, as listed here on
29 December 2026; deep and shallow are the lower and upper quartiles, the middle half of them. Figures are percentages of an average
household's wealth, never money.

Run: python scripts/morocco_borrowed.py     rewrites inequality/morocco/estimate.csv.
"""
import csv
from pathlib import Path
from statistics import median, quantiles

import build_site
import inequality_pages

OUT = Path(__file__).resolve().parent.parent / "inequality" / "morocco"
PEERS = ("austria", "belgium", "canada", "chile", "china", "croatia", "cyprus", "czechia", "denmark", "estonia", "finland", "france",
         "germany", "greece", "hungary", "iceland", "india", "ireland", "italy", "japan", "latvia", "lithuania", "luxembourg", "malta",
         "mexico", "netherlands", "new-zealand", "norway", "poland", "portugal", "russia", "slovakia", "slovenia", "south-africa",
         "south-korea", "spain", "sweden", "switzerland", "taiwan", "united-kingdom", "united-states", "uruguay")
STEP = "Middle of 42 countries with their own wealth data"
YEAR = 2024


def shares():
    """{country: (poorest tenth, second tenth)} as percent of all net wealth; None where a country has no second tenth."""
    europe, fifths = build_site.load_europe(), build_site.load_fifths()
    _, details = inequality_pages.build(build_site.load_inequality(), europe, fifths, [])
    bottom = {c["slug"]: c for c in europe}
    out = {}
    for slug in PEERS:
        d = details[slug]
        if d["means"]:
            out[slug] = tuple(100 * d["means"][i] / sum(d["means"]) for i in range(2))
        else:  # a country with only its bottom estimated
            groups = {g["key"]: g["estimate"][1] for g in d["groups"]}
            average = inequality_pages.average_wealth(bottom[slug], fifths)
            out[slug] = tuple(100 * groups[k] / (10 * average) if k in groups else None for k in ("tenth1", "tenth2"))
    # Switzerland's second tenth is zero because its tax statistic floors the bottom, not because anything measured it
    out["switzerland"] = (out["switzerland"][0], None)
    return out


def estimate():
    """Rows of estimate.csv: (deepest, central, shallowest) as percent of an average household's wealth, to one decimal."""
    held = shares()
    rows = []
    for i, group in enumerate(("0-10%", "10-20%")):
        values = [s[i] for s in held.values() if s[i] is not None]
        low, _, high = quantiles(values, n=4)
        three = [round(10 * x, 1) for x in (low, median(values), high)]
        for step in (STEP, "Our estimate"):
            rows.append(dict(year=YEAR, group=group, step=step, deepest=three[0], central=three[1], shallowest=three[2]))
    return rows


def main():
    rows = estimate()
    with open(OUT / "estimate.csv", "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    for r in rows:
        if r["step"] == "Our estimate":
            print(r["group"], r["deepest"], r["central"], r["shallowest"], "% of average household wealth")


if __name__ == "__main__":
    main()
