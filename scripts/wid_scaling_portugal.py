"""How much of the gap to WID in Portugal can WID's scaling explain? A simulation, written to inequality/portugal/wid_scaling.csv.

The method is that of wid_scaling_austria.py. THE HOUSEHOLDS ARE SIMULATED from the 2024 survey's published figures. Here renters are
drawn separately, from what the poorest fifth holds, because drawing everyone alike gave lower groups far richer than the survey's.

WID carries the 2017 survey's pattern forward, and mortgages were then larger against home values. We lack the 2017 loan-to-value
figures, so the "higher loan-to-value" variant is an assumption, not a measurement.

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
from wid_scaling_austria import lognormal, nets  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "portugal" / "wid_scaling.csv"
N = 200_000
ADULTS = 2.05  # adults per household, an assumption
OWNERS, MORTGAGED, OWE_UNSECURED, RENTERS_WITH_CAR = 70.2, 24.7, 26.0, 56.9
# median and mean among holders, euros. Medians: survey 2024 tables. Means: worked out from the tables' shares of assets and debt
FINANCIAL, HOME, CAR = (5800, 33000), (177800, 217000), (9200, 12900)
PROPERTY, BUSINESS, UNSECURED, RENTER_CAR = (101700, 239000), (27100, 211000), (4000, 9600), (2800, 4500)
# WID data page 2024, per adult; survey 2024 per household: financial assets, debt, net wealth
WID_FINANCIAL, WID_DEBT, WID_NET, WID_P0P10, WID_P10P20 = 65574, 21314, 184683, -33048, 792
SURVEY_FINANCIAL, SURVEY_DEBT, SURVEY_NET = 32400, 24700, 278300
BASE = dict(ltv_median=0.303, ltv_p90=0.644, link=0.0, renters=0.3)  # loan-to-value: ECB survey tables F1 and F2
VARIANTS = [("main case", {}), ("renters save 10% of average", dict(renters=0.1)),
            ("savings and home value move together", dict(link=0.6)), ("higher loan-to-value (assumed)", dict(ltv_median=0.45, ltv_p90=0.90))]


def households(ltv_median, ltv_p90, link, renters):
    rng = random.Random(1)
    draw = lambda pair, z=None: math.exp(lognormal(*pair)[0] + lognormal(*pair)[1] * (rng.gauss(0, 1) if z is None else z))
    sigma = (math.log(ltv_p90) - math.log(ltv_median)) / NormalDist().inv_cdf(0.9)
    share = OWNERS / 100
    out = []
    for _ in range(N):
        u, zh = rng.random() * 100, rng.gauss(0, 1)
        owner, mortgaged = u < OWNERS, u < MORTGAGED
        h = dict.fromkeys(("home", "vehicles", "other property", "business", "mortgage", "unsecured"), 0)
        if owner:
            z = link * zh + math.sqrt(1 - link ** 2) * rng.gauss(0, 1)
            h["financial"] = draw(FINANCIAL, z) * (1 - renters * (1 - share)) / share
            h["home"] = draw(HOME, zh)
            h["vehicles"] = draw(CAR) if rng.random() < 0.9 else 0
            h["other property"] = draw(PROPERTY) if rng.random() < 0.38 else 0
            h["business"] = draw(BUSINESS) if rng.random() < 0.16 else 0
        else:
            h["financial"] = draw(FINANCIAL) * renters
            h["vehicles"] = draw(RENTER_CAR) if rng.random() * 100 < RENTERS_WITH_CAR else 0
        if mortgaged:
            h["mortgage"] = h["home"] * math.exp(rng.gauss(math.log(ltv_median), sigma))
        if rng.random() * 100 < OWE_UNSECURED:
            h["unsecured"] = draw(UNSECURED)
        out.append(h)
    return out


def part(values, share_from, share_to):
    chosen = values[int(N * share_from):int(N * share_to)]
    return sum(chosen) / len(chosen)


def main():
    a = ADULTS
    factors = (WID_FINANCIAL * a / SURVEY_FINANCIAL, (WID_NET - WID_FINANCIAL + WID_DEBT) * a / (SURVEY_NET + SURVEY_DEBT - SURVEY_FINANCIAL),
               WID_DEBT * a / SURVEY_DEBT)
    rows = []
    for name, change in VARIANTS:
        hh = households(**{**BASE, **change})
        for method, use, capped in (("as the survey records", (1, 1, 1), False), ("scaled as WID does", factors, False),
                                    ("scaled with a cap on debt", factors, True)):
            values = [x for x, _ in nets(hh, *use, capped=capped)]
            rows.append(dict(variant=name, method=method, factor_financial=round(use[0], 2), factor_other_assets=round(use[1], 2),
                             factor_debt=round(use[2], 2), poorest_tenth_per_household=round(part(values, 0, 0.1), -2),
                             poorest_tenth_per_adult=round(part(values, 0, 0.1) / a, -2), second_tenth_per_adult=round(part(values, 0.1, 0.2) / a, -2),
                             fifth1_per_household=round(part(values, 0, 0.2), -2), fifth2_per_household=round(part(values, 0.2, 0.4), -2),
                             p10=round(values[N // 10], -2), p20=round(values[N // 5], -2), below_zero_percent=round(100 * sum(x < 0 for x in values) / N, 1)))
    published = dict.fromkeys(rows[0], "")
    published.update(variant="published", method="survey 2024", fifth1_per_household=2200, fifth2_per_household=59400, p10=1300, p20=16000,
                     below_zero_percent=3.4)
    rows.append(published)
    rows.append(dict(dict.fromkeys(rows[0], ""), variant="published", method="WID 2024", poorest_tenth_per_adult=WID_P0P10, second_tenth_per_adult=WID_P10P20))
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f'{r["variant"][:36]:36} {r["method"]:26} p0p10 {r["poorest_tenth_per_adult"]!s:>9} p10p20 {r["second_tenth_per_adult"]!s:>7} '
              f'fifths {r["fifth1_per_household"]!s:>8} {r["fifth2_per_household"]!s:>8} p10 {r["p10"]!s:>7} p20 {r["p20"]!s:>7} below {r["below_zero_percent"]}')


if __name__ == "__main__":
    main()
