"""Can WID's poorest tenth in Portugal be reproduced? A simulation, written to inequality/portugal/wid_scaling.csv.

The method is that of wid_scaling_austria.py. THE HOUSEHOLDS ARE SIMULATED from the survey's published figures. Here renters are drawn
separately, from what the poorest fifth holds, because drawing everyone alike gave lower groups far richer than the survey's.

WID builds Portugal from the 2017 survey (and carries it forward), so the scaling is run on that. The 2024 survey is drawn only as the
survey records it, to test the modelled tenths.

Two ways of scaling are compared. The first puts one factor on everything that is not financial. The second scales homes to WID's own
figure for household dwellings, which is what buildings are worth without the land under them, and puts the rest of WID's non-financial
total on businesses and vehicles.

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
from wid_scaling_austria import lognormal, percentiles  # noqa: E402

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
                wid_financial=63684, wid_debt=23353, wid_net=159539, wid_p0p10=-28382, wid_p10p20=665,
                # WID data page, household sector totals 2017, euros: dwellings and net wealth (the latter over wid_net gives its adults)
                wid_dwellings=338_768_199_680, wid_net_total=1_330_132_287_488,
                survey_homes=round(real * (0.543 + 0.217), -2), survey_rest=round(real * (0.190 + 0.044 + 0.006), -2),
                wid_percentiles=(-107240, -54872, -39560, -27688, -20294, -14017, -9409, -5647, -3448, -1640),
                fifth1=800, fifth2=33000, p10=900, p20=11100, below=3.1)


YEARS = {
    # medians: survey 2024 tables. Means: worked out from the tables' shares of assets and debt. Loan-to-value: ECB tables F1 and F2
    2024: dict(owners=70.2, mortgaged=24.7, owe_unsecured=26.0, renters_with_car=56.9,
               financial=(5800, 33000), home=(177800, 217000), car=(9200, 12900), property=(101700, 239000), business=(27100, 211000),
               unsecured=(4000, 9600), renter_car=(2800, 4500), ltv_median=0.303, ltv_p90=0.644,
               survey_financial=32400, survey_debt=24700, survey_net=278300,
               wid_financial=65574, wid_debt=21314, wid_net=184683, wid_p0p10=-33048, wid_p10p20=792,
               fifth1=2200, fifth2=59400, p10=1300, p20=16000, below=3.4),
    2017: from_2017(),
}
SAME = [("main case", {}), ("renters save 10% of average", dict(renters=0.1)), ("savings and home value move together", dict(link=0.6))]
# the last two move loan-to-value below and above what the survey published
VARIANTS = {2024: SAME, 2017: SAME + [("lower loan-to-value", dict(ltv_median=0.40, ltv_p90=0.80)),
                                      ("higher loan-to-value", dict(ltv_median=0.55, ltv_p90=1.00)),
                                      # assumed, not published: households with a mortgage are larger than average
                                      ("2.5 adults where there is a mortgage", dict(mortgaged_adults=2.5)),
                                      ("3 adults where there is a mortgage", dict(mortgaged_adults=3.0))]}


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


def dwellings_factors(y):
    """Factors that scale homes to WID's dwellings and give the rest of its non-financial total to businesses and vehicles."""
    homes = y["wid_dwellings"] / (y["wid_net_total"] / y["wid_net"]) * ADULTS  # WID's dwellings per household
    nonfinancial = (y["wid_net"] - y["wid_financial"] + y["wid_debt"]) * ADULTS
    return homes / y["survey_homes"], (nonfinancial - homes) / y["survey_rest"]


def scaled(hh, financial, homes, rest, debt, capped=False):
    """As nets() in the Austrian file, with homes and other real assets on separate factors."""
    out = []
    for h in hh:
        home, other = h["home"] + h["other property"], h["vehicles"] + h["business"]
        owed = h["mortgage"] + h["unsecured"]
        rise = owed * (debt - 1)
        if capped:  # no household's debt rises by more than its assets; the others' is not raised further, unlike the Austrian file
            rise = min(rise, max(h["financial"] * (financial - 1) + home * (homes - 1) + other * (rest - 1), 0))
        out.append((h["financial"] * financial + home * homes + other * rest - owed - rise, h))
    return sorted(out, key=lambda x: x[0])


def row(year, variant, method, ranked, factors, mortgaged_adults):
    a = ADULTS
    values = [x for x, _ in ranked]
    pc = percentiles(ranked, a, mortgaged_adults, YEARS[year]["mortgaged"] / 100)
    result = dict(year=year, variant=variant, method=method, factor_financial=round(factors[0], 2), factor_homes=round(factors[1], 2),
                  factor_other_assets=round(factors[2], 2), factor_debt=round(factors[3], 2),
                  poorest_tenth_per_household=round(part(values, 0, 0.1), -2), poorest_tenth_per_adult=round(sum(pc[:10]) / 10, -2),
                  second_tenth_per_adult=round(sum(pc[10:]) / 10, -2), fifth1_per_household=round(part(values, 0, 0.2), -2),
                  fifth2_per_household=round(part(values, 0.2, 0.4), -2), p10=round(values[N // 10], -2), p20=round(values[N // 5], -2),
                  below_zero_percent=round(100 * sum(x < 0 for x in values) / N, 1))
    for i in range(10):  # average per adult of each percentile of the poorest tenth
        result[f"p{i}p{i + 1}"] = round(pc[i], -2)
    return result


def main():
    fit_2017()
    a, rows = ADULTS, []
    for year, y in YEARS.items():
        base = dict(ltv_median=y["ltv_median"], ltv_p90=y["ltv_p90"], link=0.0, renters=0.3)
        for name, change in VARIANTS[year]:
            settings = {**base, **change}
            adults = settings.pop("mortgaged_adults", None)
            hh = households(y, **settings)
            rows.append(row(year, name, "as the survey records", scaled(hh, 1, 1, 1, 1), (1, 1, 1, 1), adults))
            if year != 2017:
                continue
            financial = y["wid_financial"] * a / y["survey_financial"]
            other = (y["wid_net"] - y["wid_financial"] + y["wid_debt"]) * a / (y["survey_net"] + y["survey_debt"] - y["survey_financial"])
            debt = y["wid_debt"] * a / y["survey_debt"]
            homes, rest = dwellings_factors(y)
            rows.append(row(year, name, "one factor on all non-financial", scaled(hh, financial, other, other, debt), (financial, other, other, debt), adults))
            for method, capped in (("homes scaled to WID's dwellings", False), ("the same, with a cap on debt", True)):
                rows.append(row(year, name, method, scaled(hh, financial, homes, rest, debt, capped), (financial, homes, rest, debt), adults))
    blank = dict.fromkeys(rows[0], "")
    for year, y in YEARS.items():
        rows.append(dict(blank, year=year, variant="published", method="survey", fifth1_per_household=y["fifth1"],
                         fifth2_per_household=y["fifth2"], p10=y["p10"], p20=y["p20"], below_zero_percent=y["below"]))
        wid = dict(blank, year=year, variant="published", method="WID", poorest_tenth_per_adult=y["wid_p0p10"], second_tenth_per_adult=y["wid_p10p20"])
        for i, value in enumerate(y.get("wid_percentiles", [])):
            wid[f"p{i}p{i + 1}"] = value
        rows.append(wid)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f'{r["year"]} {r["variant"][:24]:24} {r["method"][:32]:32} p0p10 {r["poorest_tenth_per_adult"]!s:>9} below {r["below_zero_percent"]!s:>4} | '
              + " ".join(str(round(r[f"p{i}p{i + 1}"] / 1000)) if r[f"p{i}p{i + 1}"] != "" else "-" for i in range(10)))


if __name__ == "__main__":
    main()
