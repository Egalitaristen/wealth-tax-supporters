"""Why is WID's poorest tenth in Austria so far below the survey's? A simulation, written to inequality/austria/wid_scaling.csv.

WID takes the household survey and multiplies each kind of asset and debt by one factor until the totals match the national accounts.
We cannot repeat that on the survey's records, which we do not have. Instead we draw households that match the survey's published
figures, apply WID's factors and see what the poorest tenth becomes. THE HOUSEHOLDS ARE SIMULATED. Their links between items are our
assumptions, so read the result for its size, not its digits.

Run: python scripts/wid_scaling_austria.py
"""
import csv
import math
import random
from pathlib import Path
from statistics import NormalDist

OUT = Path(__file__).resolve().parent.parent / "inequality" / "austria" / "wid_scaling.csv"
N = 200_000
# Austrian National Bank, survey 2023, table 1: share holding (percent), median and mean among holders (euros)
ITEMS = {"financial": (100.0, 17000, 43000), "home": (48.2, 317600, 437200), "vehicles": (80.5, 12000, 17600),
         "other property": (11.9, 200000, 392400), "business": (5.2, 196800, 710500), "unsecured": (18.0, 2700, 10000)}
MORTGAGED = 14.0  # percent of households with a mortgage on their home
# Survey 2021, table A6b: median loan-to-value of main-home mortgages, and the share of holders at 90 percent or more
LTV_MEDIAN, LTV_90 = 0.192, 0.036
# WID data page, average per adult, 2023
WID_FINANCIAL, WID_DEBT, WID_NET, WID_P0P10, WID_P10P20 = 122047, 31532, 271359, -51766, 4648
# Survey 2023 per household: mean financial assets, debt, and all other assets (mean net wealth 336,000 plus debt less financial)
SURVEY_FINANCIAL, SURVEY_DEBT, SURVEY_NET = 43000, 17700, 336000
ADULTS = 1.75  # adults per household, an assumption: about 7.2 million adults in about 4.1 million households
# Renters' savings as a multiple of the all-household figure (owners' raised to keep the total). Not published: chosen so that the
# simulated households reproduce the survey's own lower five tenths
RENTERS = 0.3
SURVEY_TENTHS = [-4800, 8300, 18000, 36700, 84400]  # survey 2023, per household (method.md)
BASE = dict(ltv_median=LTV_MEDIAN, ltv_90=LTV_90, link=0.0, home=1.0, renters=RENTERS)
VARIANTS = [("main case", {}), ("renters save 60% of average", dict(renters=0.6)), ("renters save 20% of average", dict(renters=0.2)),
            ("savings and home value move together", dict(link=0.5)), ("mortgaged homes worth a quarter less", dict(home=0.75)),
            ("lower loan-to-value (median 15%)", dict(ltv_median=0.15)), ("fewer above 90% (2%, as in 2023)", dict(ltv_90=0.02))]


def lognormal(median, mean):
    return math.log(median), math.sqrt(2 * math.log(mean / median))


def households(ltv_median, ltv_90, link, home, renters):
    """Draw households: assets and debts in euros, as the survey would record them."""
    rng = random.Random(1)
    params = {k: lognormal(med, mean) for k, (_, med, mean) in ITEMS.items()}
    ltv_mu = math.log(ltv_median)
    ltv_sigma = (math.log(0.9) - ltv_mu) / NormalDist().inv_cdf(1 - ltv_90)
    out = []
    for _ in range(N):
        u, zh = rng.random() * 100, rng.gauss(0, 1)
        mortgaged, owner = u < MORTGAGED, u < ITEMS["home"][0]
        zf = link * zh * owner + math.sqrt(1 - (link * owner) ** 2) * rng.gauss(0, 1)
        share = ITEMS["home"][0] / 100
        saving = math.exp(params["financial"][0] + params["financial"][1] * zf)
        h = {"financial": saving * ((1 - renters * (1 - share)) / share if owner else renters)}
        for item in ("vehicles", "other property", "business"):
            h[item] = math.exp(rng.gauss(*params[item])) if rng.random() * 100 < ITEMS[item][0] else 0
        h["home"] = math.exp(params["home"][0] + params["home"][1] * zh) if owner else 0
        h["mortgage"] = 0
        if mortgaged:
            h["home"] *= home
            h["mortgage"] = h["home"] * math.exp(rng.gauss(ltv_mu, ltv_sigma))
        # the report says very few hold both kinds of debt: unsecured debt goes to households without a mortgage
        holds = not mortgaged and rng.random() * 100 < ITEMS["unsecured"][0] / (1 - MORTGAGED / 100)
        h["unsecured"] = math.exp(rng.gauss(*params["unsecured"])) if holds else 0
        out.append(h)
    return out


def bottom(nets, share_from, share_to):
    part = nets[int(N * share_from):int(N * share_to)]
    return sum(part) / len(part)


def nets(hh, financial, other, debt, capped=False):
    """Net wealth of each household after multiplying each part by its factor, sorted.

    `capped` is our reading of the central bank's rule: no household's debt rises by more than its assets do, and the factor on everyone
    else's debt is raised until the total is reached again.
    """
    rows = []
    for h in hh:
        real = h["home"] + h["vehicles"] + h["other property"] + h["business"]
        rows.append((h["financial"] * financial + real * other, h["mortgage"] + h["unsecured"],
                     h["financial"] * (financial - 1) + real * (other - 1), h))
    raise_by = lambda owed, gain, factor: min(owed * (factor - 1), max(gain, 0)) if capped else owed * (factor - 1)
    if capped:
        target, low, high = debt * sum(r[1] for r in rows), debt, 1000.0
        for _ in range(50):
            mid = (low + high) / 2
            low, high = (mid, high) if sum(o + raise_by(o, g, mid) for _, o, g, _ in rows) < target else (low, mid)
        debt = low
    return sorted(((assets - owed - raise_by(owed, gain, debt), h) for assets, owed, gain, h in rows), key=lambda x: x[0])


def main():
    rows = []
    for name, change in VARIANTS:
        v = {**BASE, **change}
        hh = households(**v)
        a = ADULTS
        f_fin = WID_FINANCIAL * a / SURVEY_FINANCIAL
        f_debt = WID_DEBT * a / SURVEY_DEBT
        f_other = (WID_NET - WID_FINANCIAL + WID_DEBT) * a / (SURVEY_NET + SURVEY_DEBT - SURVEY_FINANCIAL)
        for method, factors, capped in (("as the survey records", (1, 1, 1), False), ("scaled as WID does", (f_fin, f_other, f_debt), False),
                                        ("scaled with the central bank's cap", (f_fin, f_other, f_debt), True)):
            ranked = nets(hh, *factors, capped=capped)
            values = [x[0] for x in ranked]
            poorest = ranked[:N // 10]
            rows.append(dict(variant=name, method=method, factor_financial=round(factors[0], 2), factor_other_assets=round(factors[1], 2),
                             factor_debt=round(factors[2], 2), poorest_tenth_per_household=round(bottom(values, 0, .1), -2),
                             poorest_tenth_per_adult=round(bottom(values, 0, .1) / a, -2), second_tenth_per_adult=round(bottom(values, .1, .2) / a, -2),
                             below_zero_percent=round(100 * sum(x < 0 for x in values) / N, 1),
                             poorest_tenth_with_mortgage_percent=round(100 * sum(h["mortgage"] > 0 for _, h in poorest) / len(poorest)),
                             poorest_tenth_share_of_debt_percent=round(100 * sum(h["mortgage"] + h["unsecured"] for _, h in poorest)
                                                                       / sum(h["mortgage"] + h["unsecured"] for h in hh))))
    rows.append(dict(rows[0], variant="published", method="WID 2023", factor_financial="", factor_other_assets="", factor_debt="",
                     poorest_tenth_per_household="", poorest_tenth_per_adult=WID_P0P10, second_tenth_per_adult=WID_P10P20,
                     below_zero_percent="", poorest_tenth_with_mortgage_percent="", poorest_tenth_share_of_debt_percent=""))
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    hh = households(**BASE)
    mortgages = sorted(h["mortgage"] for h in hh if h["mortgage"])
    tenths = [x for x, _ in nets(hh, 1, 1, 1)]
    print("check: simulated against survey tenths", [(round(bottom(tenths, i / 10, (i + 1) / 10), -2), t) for i, t in enumerate(SURVEY_TENTHS)])
    print(f"check: mortgage median {mortgages[len(mortgages) // 2]:.0f} (survey 68,600), mean {sum(mortgages) / len(mortgages):.0f} (survey 103,600)")
    print(f"check: mortgaged households below zero {100 * sum(1 for x, h in nets(hh, 1, 1, 1) if h['mortgage'] and x < 0) / len(mortgages):.1f}% (survey 0.7%)")
    print(f"check: all households' mean net wealth {sum(x for x, _ in nets(hh, 1, 1, 1)) / N:.0f} (survey 336,000)")


if __name__ == "__main__":
    main()
