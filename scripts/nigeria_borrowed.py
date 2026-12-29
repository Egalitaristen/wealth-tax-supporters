"""Nigeria's two poorest tenths, borrowed whole: no source read gives Nigerian households' net wealth or debts.

For India, Indonesia and the Philippines we take what the poorest and second tenth hold as a share of all net wealth, from our own estimates.
Nigeria gets the median (central), the lowest of their deep ends and the highest of their shallow ends. No level of Nigerian wealth is used:
the figures are percentages of an average household's wealth, never money.

Run: python scripts/nigeria_borrowed.py     rewrites inequality/nigeria/estimate.csv and prints the comparators.
"""
import csv
from pathlib import Path
from statistics import median

import build_site
import inequality_pages

OUT = Path(__file__).resolve().parent.parent / "inequality" / "nigeria"
PEERS = ("india", "indonesia", "philippines")
STEP = "Share held in India, Indonesia and the Philippines"
YEAR = 2022  # the newest of the three borrowed from


def shares(peers=PEERS):
    """{country: [(deep, central, shallow) of the poorest tenth, the same of the second]} as percent of all net wealth."""
    europe, fifths = build_site.load_europe(), build_site.load_fifths()
    _, details = inequality_pages.build(build_site.load_inequality(), europe, fifths, [])
    by_slug = {c["slug"]: c for c in europe}
    out = {}
    for slug in peers:
        d = details[slug]
        if d["means"]:  # as the country's own page does it: each end's share is of the total with that tenth changed
            means, total = d["means"], sum(d["means"])
            out[slug] = [tuple(100 * x / (total - means[i] + x) for x in d["ranges"][i]) for i in range(2)]
        else:  # a country with only its bottom estimated
            groups = {g["key"]: g["estimate"] for g in d["groups"]}
            average = inequality_pages.average_wealth(by_slug[slug], fifths)
            out[slug] = [tuple(100 * x / (10 * average) for x in groups[key]) for key in ("tenth1", "tenth2")]
    return out


def estimate():
    """Rows of estimate.csv: (deepest, central, shallowest) as percent of an average household's wealth, to one decimal."""
    peers = shares()
    rows = []
    for i, group in enumerate(("0-10%", "10-20%")):
        deep, central, shallow = zip(*(s[i] for s in peers.values()))
        values = [round(10 * x, 1) for x in (min(deep), median(central), max(shallow))]
        for step in (STEP, "Our estimate"):
            rows.append(dict(year=YEAR, group=group, step=step, deepest=values[0], central=values[1], shallowest=values[2]))
    return rows


def main():
    for slug, tenths in shares().items():
        print(f"{slug:12}", "   ".join(f"tenth {i + 1}: {c:6.2f}% ({lo:.2f} to {hi:.2f})" for i, (lo, c, hi) in enumerate(tenths)))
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
