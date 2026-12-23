"""The US household-level survey broken down as far as it goes, into inequality/united-states/figures.csv.

Source: the Federal Reserve's Survey of Consumer Finances 2025, public summary file (five rows per family, pooled with their weights).
Families are ranked by net wealth on each basis: "survey" is the survey's own net worth, "standard" leaves out account-type retirement
savings, "no_cars" keeps them and leaves out vehicles. Every percentile rests on about 44 interviews, so single percentiles are rough, the more so at the very bottom and top.
"""
import csv
import io
import urllib.request
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "united-states" / "figures.csv"
SCF = "https://www.federalreserve.gov/econres/files/scfp2025excel.zip"
ASSETS = ["LIQ", "CDS", "STOCKS", "NMMF", "BOND", "SAVBND", "RETQLIQ", "CASHLI", "OTHMA", "OTHFIN",
          "HOUSES", "ORESRE", "NNRESRE", "BUS", "VEHIC", "OTHNFIN"]
DEBTS = ["MRTHEL", "RESDBT", "OTHLOC", "CCBAL", "INSTALL", "ODEBT"]
PARTS = ["VEH_INST", "EDN_INST", "OTH_INST", "BNPL"]  # parts of installment and card debt, shown separately
FIELDS = ["year", "basis", "breakdown", "group", "item", "measure", "value"]


def load():
    request = urllib.request.Request(SCF, headers={"User-Agent": "household-wealth-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=120) as r:
        archive = zipfile.ZipFile(io.BytesIO(r.read()))
    with archive.open(archive.namelist()[0]) as f:
        rows = []
        for x in csv.DictReader(io.TextIOWrapper(f, "utf-8")):
            row = {k: float(x[k]) for k in ASSETS + DEBTS + PARTS + ["WGT", "NETWORTH", "ASSET", "DEBT", "LEASE"]}
            row["family"] = x["YY1"]
            rows.append(row)
    return rows


def cut(rows, value, n):
    """The rows in n equal weighted groups, poorest first, as lists of (row, weight); a row on a boundary is split."""
    ordered = sorted(rows, key=value)
    step = sum(r["WGT"] for r in ordered) / n
    groups, room = [[] for _ in range(n)], step
    i = 0
    for r in ordered:
        w = r["WGT"]
        while w > 1e-9:
            part = w if i == n - 1 else min(w, room)
            groups[i].append((r, part))
            w -= part
            room -= part
            if room <= 1e-6 and i < n - 1:
                i, room = i + 1, step
    return groups


def main():
    rows = load()
    for r in rows[:2000]:
        assert abs(sum(r[k] for k in ASSETS) - r["ASSET"]) < 2 and abs(sum(r[k] for k in DEBTS) - r["DEBT"]) < 2, "parts do not add up"
    bases = {"survey": lambda r: r["NETWORTH"], "standard": lambda r: r["NETWORTH"] - r["RETQLIQ"],
             "no_cars": lambda r: r["NETWORTH"] - r["VEHIC"]}  # pensions in and cars out, as the World Inequality Database defines it
    out = []

    def add(basis, breakdown, group, item, measure, value):
        out.append(dict(year=2025, basis=basis, breakdown=breakdown, group=group, item=item, measure=measure, value=value))

    for basis, value in bases.items():
        whole = sum(value(r) * r["WGT"] for r in rows)
        families = sum(r["WGT"] for r in rows)
        for breakdown, n in (("percentile", 100), ("tenth", 10), ("all", 1)):
            for i, group in enumerate(cut(rows, value, n), start=1):
                weight = sum(w for _, w in group)
                total = sum(value(r) * w for r, w in group)
                put = lambda item, measure, v: add(basis, breakdown, i, item, measure, v)
                put("net wealth", "families", round(weight))
                put("net wealth", "mean_usd", round(total / weight))
                put("net wealth", "share_pct", round(100 * total / whole, 4))
                put("net wealth", "lowest_usd", round(value(group[0][0])))
                put("net wealth", "families_below_zero_pct", round(100 * sum(w for r, w in group if value(r) < 0) / weight, 2))
                put("net wealth", "interviews", len({r["family"] for r, _ in group}))
                if breakdown == "percentile":
                    continue
                for item in ASSETS + DEBTS + PARTS:
                    if (basis, item) in (("standard", "RETQLIQ"), ("no_cars", "VEHIC")):
                        continue
                    put(item, "total_bn_usd", round(sum(r[item] * w for r, w in group) / 1e9, 3))
                    put(item, "families_holding_pct", round(100 * sum(w for r, w in group if r[item] > 0) / weight, 2))
                put("vehicle lease", "families_holding_pct", round(100 * sum(w for r, w in group if r["LEASE"] == 1) / weight, 2))
        assert abs(families - sum(r["WGT"] for r in rows)) < 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} rows written to {OUT}")


if __name__ == "__main__":
    main()
