"""Simulated Portuguese households matching the survey's published figures, written to inequality/portugal/wid_scaling.csv.

Two uses: a second route to the modelled tenths (method.md), and the households wid_trace.py rebuilds WID's figure from. THEY ARE
SIMULATED. Renters are drawn separately, from what the poorest fifth holds, because drawing everyone alike gave lower groups far richer than
the survey's.

Run: python scripts/wid_scaling_portugal.py
"""
import csv
import math
import random
import sys
from pathlib import Path
from statistics import NormalDist

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from wid_scaling_austria import lognormal  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "portugal" / "wid_scaling.csv"
N = 200_000
ADULTS = 2.05  # adults per household, an assumption; it cancels in debt against other assets


def from_2017():
    """2017 inputs. Medians and shares are the ECB survey tables'; each mean is worked out from the same tables' totals and shares."""
    assets, debt = 186_400, 52_800 * 0.457  # mean total assets and mean debt per household
    real = assets * 0.877
    held = lambda share_of_real, holders: round(real * share_of_real / holders, -2)
    return dict(owners=74.5, mortgaged=31.8, owe_unsecured=22.6, renters_with_car=49.9,  # renters' cars: the poorest fifth, national tables
                financial=(4600, round(assets * 0.123 / 0.966, -2)), home=(99700, held(0.543, 0.745)), car=(5000, held(0.044, 0.746)),
                property=(50000, held(0.217, 0.292)), business=(23700, held(0.190, 0.141)), unsecured=(3100, round(debt * 0.064 / 0.226, -2)),
                renter_car=(2000, 3200), ltv_median=0.468, ltv_p90=0.912,
                survey_financial=round(assets * 0.123, -2), survey_debt=round(debt, -2), survey_net=162_300,
                wid_financial=63684, wid_debt=23353, wid_net=159539,  # WID data page, per adult, 2017
                wid_percentiles=(-107240, -54872, -39560, -27688, -20294, -14017, -9409, -5647, -3448, -1640),
                fifth1=800, fifth2=33000, p10=900, p20=11100, below=3.1)


YEARS = {
    # medians: survey 2024 tables. Means: worked out from the tables' shares of assets and debt. Loan-to-value: ECB tables F1 and F2
    2024: dict(owners=70.2, mortgaged=24.7, owe_unsecured=26.0, renters_with_car=56.9,
               financial=(5800, 33000), home=(177800, 217000), car=(9200, 12900), property=(101700, 239000), business=(27100, 211000),
               unsecured=(4000, 9600), renter_car=(2800, 4500), ltv_median=0.303, ltv_p90=0.644,
               survey_financial=32400, survey_debt=24700, survey_net=278300,
               fifth1=2200, fifth2=59400, p10=1300, p20=16000, below=3.4),
    2017: from_2017(),
}
SAME = [("main case", {}), ("renters save 10% of average", dict(renters=0.1)), ("savings and home value move together", dict(link=0.6))]
VARIANTS = SAME

def households(y, ltv_median, ltv_p90, link, renters):
    rng = random.Random(1)
    draw = lambda pair, z=None: math.exp(lognormal(*pair)[0] + lognormal(*pair)[1] * (rng.gauss(0, 1) if z is None else z))
    sigma = (math.log(ltv_p90) - math.log(ltv_median)) / NormalDist().inv_cdf(0.9)
    share = y["owners"] / 100
    # among owners: who holds a car or a second property, so that all households' holdings match the tables
    car, second = 0.9 if y is YEARS[2024] else 0.85, 0.38 if y is YEARS[2024] else 0.35
    business = 0.16 if y is YEARS[2024] else 0.17
    out = []
    for _ in range(N):
        u, zh = rng.random() * 100, rng.gauss(0, 1)
        owner, mortgaged = u < y["owners"], u < y["mortgaged"]
        h = dict.fromkeys(("home", "vehicles", "other property", "business", "mortgage", "unsecured"), 0)
        if owner:
            z = link * zh + math.sqrt(1 - link ** 2) * rng.gauss(0, 1)
            h["financial"] = draw(y["financial"], z) * (1 - renters * (1 - share)) / share
            h["home"] = draw(y["home"], zh)
            h["vehicles"] = draw(y["car"]) if rng.random() < car else 0
            h["other property"] = draw(y["property"]) if rng.random() < second else 0
            h["business"] = draw(y["business"]) if rng.random() < business else 0
        else:
            h["financial"] = draw(y["financial"]) * renters
            h["vehicles"] = draw(y["renter_car"]) if rng.random() * 100 < y["renters_with_car"] else 0
        if mortgaged:
            h["mortgage"] = h["home"] * math.exp(rng.gauss(math.log(ltv_median), sigma))
        if rng.random() * 100 < y["owe_unsecured"]:
            h["unsecured"] = draw(y["unsecured"])
        out.append(h)
    return out


def part(values, share_from, share_to):
    chosen = values[int(N * share_from):int(N * share_to)]
    return sum(chosen) / len(chosen)


def fit_2017():
    """The 2017 households set against debt ratios the survey published (they are not used to build them)."""
    y = YEARS[2017]
    hh = households(y, y["ltv_median"], y["ltv_p90"], 0.0, 0.3)
    owned = lambda h: h["financial"] + h["home"] + h["vehicles"] + h["other property"] + h["business"]
    ratios = sorted((h["mortgage"] + h["unsecured"]) / max(owned(h), 1) for h in hh if h["mortgage"] + h["unsecured"] > 0)
    print(f"check 2017: debt to assets among the indebted, median {100 * ratios[len(ratios) // 2]:.0f}% (survey 31.5), "
          f"90th percentile {100 * ratios[int(len(ratios) * 0.9)]:.0f}% (88.6), above 75%: {100 * sum(r > 0.75 for r in ratios) / len(ratios):.0f}% (16.0)")


def main():
    fit_2017()
    rows = []
    for year, y in YEARS.items():
        base = dict(ltv_median=y["ltv_median"], ltv_p90=y["ltv_p90"], link=0.0, renters=0.3)
        for name, change in VARIANTS:
            values = sorted(h["financial"] + h["home"] + h["vehicles"] + h["other property"] + h["business"] - h["mortgage"] - h["unsecured"]
                            for h in households(y, **{**base, **change}))
            rows.append(dict(year=year, variant=name, poorest_tenth_per_household=round(part(values, 0, 0.1), -2),
                             fifth1_per_household=round(part(values, 0, 0.2), -2), fifth2_per_household=round(part(values, 0.2, 0.4), -2),
                             p10=round(values[N // 10], -2), p20=round(values[N // 5], -2),
                             below_zero_percent=round(100 * sum(x < 0 for x in values) / N, 1)))
        rows.append(dict(year=year, variant="the survey as published", poorest_tenth_per_household="", fifth1_per_household=y["fifth1"],
                         fifth2_per_household=y["fifth2"], p10=y["p10"], p20=y["p20"], below_zero_percent=y["below"]))
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(*r.values())


if __name__ == "__main__":
    main()
