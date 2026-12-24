"""Simulated Greek households matching the survey's published figures, written to inequality/greece/wid_scaling.csv.

Two uses: a second route to the modelled tenths (method.md), and the households wid_trace.py rebuilds WID's figure from. THEY ARE
SIMULATED. Renters are drawn separately, holding less, because drawing everyone alike gives lower groups far richer than the survey's.
Who holds what among owners and renters is our setting, chosen to stay near the published overall shares and renters' mean net wealth.

Run: python scripts/wid_scaling_greece.py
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

OUT = Path(__file__).resolve().parent.parent / "inequality" / "greece" / "wid_scaling.csv"
N = 200_000
ADULTS = 2.1  # adults per household, an assumption; it cancels in debt against other assets

# Medians and shares holding are the ECB survey tables'; each mean is worked out from the same tables' totals and shares.
# home, car, property, business, unsecured: (median, mean) among holders, euros. Loan-to-value: ECB table F1 (and F2 for 2017).
YEARS = {
    # "2025" is the survey the ECB labels wave 2023 (Greek interviews February to July 2025). The 90th percentile of the loan-to-value
    # ratio is table F2's.
    2025: dict(owners=68.2, mortgaged=9.4, owe_unsecured=11.5, renters_with_car=65.0, owners_car=0.87, owners_property=0.45,
               owners_business=0.26, renters_property=0.35, financial=(3000, 14100), home=(100000, 126500), car=(6000, 9700), property=(71200, 124600),
               business=(40600, 81600), unsecured=(2000, 5400), renter_car=(3500, 6000), ltv_median=0.263, ltv_p90=0.636,
               survey_financial=14000, survey_debt=5100, survey_net=170200,
               fifth1=4900, fifth2=47900, p10=4300, p20=16800, below=0.6),
    # Interviews in 2018, the last Greek survey WID's series uses
    2018: dict(owners=72.0, mortgaged=10.9, owe_unsecured=10.4, renters_with_car=55.0, owners_car=0.80, owners_property=0.46,
               owners_business=0.22, renters_property=0.20, financial=(1000, 6600), home=(60000, 71300), car=(4000, 6100), property=(41300, 76600),
               business=(29500, 54700), unsecured=(2900, 12400), renter_car=(2500, 4000), ltv_median=0.566, ltv_p90=1.402,
               survey_financial=6600, survey_debt=7400, survey_net=93900,
               fifth1=-3900, fifth2="", p10=1000, p20=7800, below=3.1,
               wid_financial=35847, wid_debt=16964, wid_net=92349,  # WID data page, per adult, 2018
               wid_percentiles=(-459419, -138869, -99204, -73195, -51940, -35817, -21286, -9784, -2916, -20)),
}
SAME = [("main case", {}), ("renters save less", dict(renters=0.2)), ("savings and home value move together", dict(link=0.6))]
VARIANTS = SAME


def households(y, ltv_median, ltv_p90, link, renters):
    """Draw households: assets and debts in euros, as the survey would record them. `renters`: their savings as a share of the average's."""
    rng = random.Random(1)
    draw = lambda pair, z=None: math.exp(lognormal(*pair)[0] + lognormal(*pair)[1] * (rng.gauss(0, 1) if z is None else z))
    sigma = (math.log(ltv_p90) - math.log(ltv_median)) / NormalDist().inv_cdf(0.9)
    share = y["owners"] / 100
    out = []
    for _ in range(N):
        u, zh = rng.random() * 100, rng.gauss(0, 1)
        owner, mortgaged = u < y["owners"], u < y["mortgaged"]
        h = dict.fromkeys(("home", "vehicles", "other property", "business", "mortgage", "unsecured"), 0)
        if owner:
            z = link * zh + math.sqrt(1 - link ** 2) * rng.gauss(0, 1)
            h["financial"] = draw(y["financial"], z) * (1 - renters * (1 - share)) / share
            h["home"] = draw(y["home"], zh)
            h["vehicles"] = draw(y["car"]) if rng.random() < y["owners_car"] else 0
            h["other property"] = draw(y["property"]) if rng.random() < y["owners_property"] else 0
            h["business"] = draw(y["business"]) if rng.random() < y["owners_business"] else 0
        else:
            h["financial"] = draw(y["financial"]) * renters
            h["vehicles"] = draw(y["renter_car"]) if rng.random() * 100 < y["renters_with_car"] else 0
            # many Greek renters own property elsewhere
            h["other property"] = draw(y["property"]) if rng.random() < y["renters_property"] else 0
        if mortgaged:
            h["mortgage"] = h["home"] * math.exp(rng.gauss(math.log(ltv_median), sigma))
        if rng.random() * 100 < y["owe_unsecured"]:
            h["unsecured"] = draw(y["unsecured"])
        out.append(h)
    return out


def part(values, share_from, share_to):
    chosen = values[int(N * share_from):int(N * share_to)]
    return sum(chosen) / len(chosen)


def main():
    rows = []
    for year, y in YEARS.items():
        base = dict(ltv_median=y["ltv_median"], ltv_p90=y["ltv_p90"], link=0.0, renters=0.5)
        for name, change in VARIANTS:
            values = sorted(h["financial"] + h["home"] + h["vehicles"] + h["other property"] + h["business"] - h["mortgage"] - h["unsecured"]
                            for h in households(y, **{**base, **change}))
            rows.append(dict(year=year, variant=name, poorest_tenth_per_household=round(part(values, 0, 0.1), -2),
                             fifth1_per_household=round(part(values, 0, 0.2), -2), fifth2_per_household=round(part(values, 0.2, 0.4), -2),
                             p10=round(values[N // 10], -2), p20=round(values[N // 5], -2),
                             below_zero_percent=round(100 * sum(x < 0 for x in values) / N, 1)))
        rows.append(dict(year=year, variant="the survey as published", poorest_tenth_per_household="", fifth1_per_household=y["fifth1"],
                         fifth2_per_household=y["fifth2"], p10=y["p10"], p20=y["p20"], below_zero_percent=y["below"]))
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(*r.values())


if __name__ == "__main__":
    main()
