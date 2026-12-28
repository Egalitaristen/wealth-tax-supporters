"""Romania's two poorest tenths, borrowed from neighbouring countries: no survey records Romanian household wealth that we may use.

For each neighbour we take what its poorest and second tenth hold as a share of all net wealth, from our own estimates. Romania gets the
median (central), the lowest (deep) and the highest (shallow) of those shares, applied to its own household net wealth: the central bank's
totals, with pension funds taken out. Every input is a row of inequality/romania/figures.csv or a neighbour's own file. It is the weakest
method in the database.

Run: python scripts/romania_borrowed.py     rewrites inequality/romania/estimate.csv and prints the neighbours' shares.
"""
import csv
import math
from pathlib import Path
from statistics import median

import build_site
import inequality_pages

OUT = Path(__file__).resolve().parent.parent / "inequality" / "romania"
PEERS = ("croatia", "czechia", "estonia", "hungary", "latvia", "lithuania", "poland", "slovakia", "slovenia")
STEP = "Neighbours' share of all wealth, on Romania's average"
YEAR = 2025


def figures():
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        return {(r["table"], r["item"]): float(r["value"]) for r in csv.DictReader(f)}


def shares():
    """{country: (poorest tenth, second tenth)} as percent of all net wealth, from our own estimates."""
    europe = {c["slug"]: c for c in build_site.load_europe()}
    fifths = build_site.load_fifths()
    out = {}
    for slug in PEERS:
        c = europe[slug]
        groups = {g["key"]: g["estimate"][1] for g in c["groups"]}
        entry = next((f for f in fifths if f["name"] == c["name"]), None)
        average = c["average"] or entry["groups"][-1][1] * 0.1 / (entry["groups"][-1][2] / 100)
        out[slug] = (10 * groups["tenth1"] / average, 10 * groups["tenth2"] / average)
    return out


def romania():
    """(total household net wealth to our standard, households)."""
    v = figures()
    bnr = lambda item: v["BNR-FSR-2026", item]
    total = (bnr("financial assets") + bnr("fixed non-financial assets") - bnr("financial liabilities")
             - bnr("financial assets") * bnr("pension funds, share of financial assets") / 100) * 1e9
    return total, v["households-2016", "households"] * 1e6


def estimate():
    """Rows of estimate.csv."""
    total, households = romania()
    each = households / 10
    peers = shares()
    hundred = lambda x: math.floor(x / 100 + 0.5) * 100
    rows = []
    for i, group in enumerate(("0-10%", "10-20%")):
        held = [s[i] for s in peers.values()]
        values = [float(hundred(x / 100 * total / each)) for x in (min(held), median(held), max(held))]
        for step in (STEP, "Our estimate"):
            rows.append(dict(year=YEAR, group=group, step=step, deepest=values[0], central=values[1], shallowest=values[2]))
    return rows


def main():
    for slug, (first, second) in shares().items():
        print(f"{slug:10} poorest tenth {first:6.2f}%   second {second:6.2f}%")
    total, households = romania()
    print(f"Romania: {total / 1e9:,.0f}bn lei over {households / 1e6:.2f}m households, {total / households:,.0f} a household")
    rows = estimate()
    with open(OUT / "estimate.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        if r["step"] == "Our estimate":
            print(r["group"], r["deepest"], r["central"], r["shallowest"])


if __name__ == "__main__":
    main()
