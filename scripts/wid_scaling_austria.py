"""Why is WID's poorest tenth in Austria so far below the survey's? A simulation, written to inequality/austria/wid_scaling.csv.

WID takes the household survey and multiplies each kind of asset and debt by one factor until the totals match the national accounts.
We cannot repeat that on the survey's records, which we do not have. Instead we draw households that match the survey's published
figures, apply WID's factors and see what the poorest tenth becomes. THE HOUSEHOLDS ARE SIMULATED. Their links between items are our
assumptions, so read the result for its size, not its digits.

It is run on the 2023 survey and on the 2017 survey, the last one WID builds Austria from.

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
# The same from the 2017 survey (ECB survey tables, wave 2017; means worked out from their totals and shares) and WID 2017
ITEMS_2017 = {"financial": (100.0, 15500, 38700), "home": (45.9, 250000, 289400), "vehicles": (78.7, 8000, 13200),
              "other property": (13.0, 123700, 297600), "business": (7.0, 108100, 658000), "unsecured": (20.3, 2300, 11000)}
MORTGAGED_2017 = 15.6
LTV_MEDIAN_2017, LTV_90_2017 = 0.240, 0.052  # median loan-to-value; the share at 90% or more, from the median and 90th percentile (67.9%)
WID_2017 = dict(financial=120820, debt=33702, net=254003, p0p10=-49196, p10p20=4411)
SURVEY_2017 = dict(financial=38700, debt=18700, net=250300)
RENTERS_2017 = 0.2  # fits the 2017 survey's poorest fifth (-2,900) and percentiles better than 0.3
VARIANTS_2017 = [("main case", {}), ("renters save 30% of average", dict(renters=0.3)), ("renters save 60% of average", dict(renters=0.6)),
                 ("savings and home value move together", dict(link=0.5)), ("mortgaged homes worth a quarter less", dict(home=0.75)),
                 # WID publishes no dwellings figure for Austria; this borrows the factor on homes that reproduces Portugal
                 ("homes scaled by 0.69 only", dict(homes_factor=0.69)),
                 ("3 adults where there is a mortgage", dict(mortgaged_adults=3.0))]
# WID data page 2017: the poorest tenth percentile by percentile, euros per adult
WID_PERCENTILES_2017 = (-327930, -80851, -38790, -22499, -13276, -6279, -2347, -420, 23, 404)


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


def percentiles(ranked, average, mortgaged_adults=None, share=0.0):
    """Average net wealth per adult of each of the lowest twenty percentiles of adults, wealth split equally within a household.

    By default every household has `average` adults. Given `mortgaged_adults`, households with a mortgage have that many and the others
    correspondingly fewer: the number of adults does not move a tenth's average much, but it shapes what happens inside it.
    """
    others = average if mortgaged_adults is None else (average - share * mortgaged_adults) / (1 - share)
    points = sorted(((x / n, n) for x, n in ((x, mortgaged_adults if mortgaged_adults and h["mortgage"] > 0 else others) for x, h in ranked)),
                    key=lambda point: point[0])
    total = sum(n for _, n in points)
    sums, counts, seen = [0.0] * 20, [0.0] * 20, 0.0
    for value, n in points:
        k = int(seen / total * 100)
        if k >= 20:
            break
        sums[k] += value * n
        counts[k] += n
        seen += n
    return [s / c for s, c in zip(sums, counts)]


def run(year, variants, base, wid, survey):
    """The three methods for every variant of one survey year."""
    rows = []
    for name, change in variants:
        v = {**base, **change}
        homes_factor = v.pop("homes_factor", None)
        mortgaged_adults = v.pop("mortgaged_adults", None)
        hh = households(**v)
        a = ADULTS
        f_fin = wid["financial"] * a / survey["financial"]
        f_debt = wid["debt"] * a / survey["debt"]
        f_other = (wid["net"] - wid["financial"] + wid["debt"]) * a / (survey["net"] + survey["debt"] - survey["financial"])
        for method, factors, capped in (("as the survey records", (1, 1, 1), False), ("scaled as WID does", (f_fin, f_other, f_debt), False),
                                        ("scaled with the central bank's cap", (f_fin, f_other, f_debt), True)):
            used = hh
            if homes_factor and factors[0] != 1:  # the home values after the mortgages were set, so debts stay as they are
                k = homes_factor / factors[1]
                used = [dict(h, home=h["home"] * k, **{"other property": h["other property"] * k}) for h in hh]
            ranked = nets(used, *factors, capped=capped)
            values = [x[0] for x in ranked]
            poorest = ranked[:N // 10]
            pc = percentiles(ranked, a, mortgaged_adults, MORTGAGED / 100)
            rows.append(dict(year=year, variant=name, method=method, factor_financial=round(factors[0], 2), factor_other_assets=round(factors[1], 2),
                             factor_debt=round(factors[2], 2), poorest_tenth_per_household=round(bottom(values, 0, .1), -2),
                             poorest_tenth_per_adult=round(sum(pc[:10]) / 10, -2), second_tenth_per_adult=round(sum(pc[10:]) / 10, -2),
                             below_zero_percent=round(100 * sum(x < 0 for x in values) / N, 1),
                             poorest_tenth_with_mortgage_percent=round(100 * sum(h["mortgage"] > 0 for _, h in poorest) / len(poorest)),
                             poorest_tenth_share_of_debt_percent=round(100 * sum(h["mortgage"] + h["unsecured"] for _, h in poorest)
                                                                       / sum(h["mortgage"] + h["unsecured"] for h in hh))))
            for i in range(10):  # average per adult of each percentile of the poorest tenth
                rows[-1][f"p{i}p{i + 1}"] = round(pc[i], -2)
    return rows


def published(rows, year, p0p10, p10p20):
    return dict(dict.fromkeys(rows[0], ""), year=year, variant="published", method="WID", poorest_tenth_per_adult=p0p10, second_tenth_per_adult=p10p20)


def main():
    global ITEMS, MORTGAGED
    rows = run(2023, VARIANTS, BASE, dict(financial=WID_FINANCIAL, debt=WID_DEBT, net=WID_NET),
               dict(financial=SURVEY_FINANCIAL, debt=SURVEY_DEBT, net=SURVEY_NET))
    rows.append(published(rows, 2023, WID_P0P10, WID_P10P20))
    newer = ITEMS, MORTGAGED
    ITEMS, MORTGAGED = ITEMS_2017, MORTGAGED_2017
    base = dict(ltv_median=LTV_MEDIAN_2017, ltv_90=LTV_90_2017, link=0.0, home=1.0, renters=RENTERS_2017)
    rows += run(2017, VARIANTS_2017, base, WID_2017, SURVEY_2017)
    rows.append(published(rows, 2017, WID_2017["p0p10"], WID_2017["p10p20"]))
    rows[-1].update({f"p{i}p{i + 1}": v for i, v in enumerate(WID_PERCENTILES_2017)})
    fit = [x for x, _ in nets(households(**base), 1, 1, 1)]
    print(f"check 2017: simulated fifths {bottom(fit, 0, 0.2):.0f}, {bottom(fit, 0.2, 0.4):.0f} (survey -2,900, 19,400); "
          f"P10 {fit[N // 10]:.0f}, P20 {fit[N // 5]:.0f} (survey 2,000, 8,400)")
    ITEMS, MORTGAGED = newer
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
