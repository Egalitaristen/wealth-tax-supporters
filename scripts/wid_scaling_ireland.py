"""Simulated Irish households matching the 2018 survey's published figures, written to inequality/ireland/wid_scaling.csv.

Used by wid_trace.py to rebuild WID's figure. THEY ARE SIMULATED. Irish figures by wealth tenth are published (no model is needed for
the estimate); this is only to test what the recipe of WID's paper does with them.

Run: python scripts/wid_scaling_ireland.py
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

OUT = Path(__file__).resolve().parent.parent / "inequality" / "ireland" / "wid_scaling.csv"
N = 200_000
ADULTS = 2.0  # adults per household, an assumption

# Interviews in 2018 (the ECB labels it wave 2017). Medians and shares holding are the ECB survey tables'; means are worked out from the same
# tables' totals and shares. (median, mean) among holders, euros. Loan-to-value: ECB tables F1 and F2.
Y = dict(owners=68.8, mortgaged=34.3, other_mortgaged=10.0, owe_unsecured=67.7, owners_car=0.92, renters_with_car=40.0,
         owners_property=0.29, renters_property=0.05, owners_business=0.23, renters_business=0.07, valuables=0.886,
         financial=(9500, 61700), home=(250000, 293000), car=(8000, 12000), property=(261200, 458000), business=(20000, 216000),
         unsecured=(4900, 13100), other_mortgage=(134600, 147000), renter_car=(5000, 7000), valuable=(5000, 8500),
         ltv_median=0.472, ltv_p90=1.0,  # table F2 prints 93.9; set a little wider, so that the poorest tenth matches
          survey_financial=59000, survey_debt=78500, survey_net=336900,
         # published: the two bottom fifths' means and percentiles (ECB), the poorest tenth's share of net wealth (CSO, -1.3%)
         fifth1=-15600, fifth2=47300, p10=400, p20=8300, below=7.9, tenth1=-43500,
         # WID data page, per adult, 2018; the accounts' totals per household, fourth quarter of 2018 (WID publishes no Irish debt series)
         wid_net=256406, wid_percentiles=(-582512, -221801, -160292, -139622, -117366, -96817, -77923, -65019, -53701, -40570),
         accounts_financial=130900, accounts_debt=87050)


def households(y, link=0.0, renters=0.1, ltv_p90=None):
    """Draw households: assets and debts in euros, as the survey would record them. `renters`: their savings as a share of the average's."""
    rng = random.Random(1)
    draw = lambda pair, z=None: math.exp(lognormal(*pair)[0] + lognormal(*pair)[1] * (rng.gauss(0, 1) if z is None else z))
    sigma = (math.log(ltv_p90 or y["ltv_p90"]) - math.log(y["ltv_median"])) / NormalDist().inv_cdf(0.9)
    share = y["owners"] / 100
    out = []
    for _ in range(N):
        u, zh = rng.random() * 100, rng.gauss(0, 1)
        owner, mortgaged = u < y["owners"], u < y["mortgaged"]
        h = dict.fromkeys(("home", "vehicles", "other property", "business", "valuables", "mortgage", "other mortgage", "unsecured"), 0)
        if owner:
            z = link * zh + math.sqrt(1 - link ** 2) * rng.gauss(0, 1)
            h["financial"] = draw(y["financial"], z) * (1 - renters * (1 - share)) / share
            h["home"] = draw(y["home"], zh)
            h["vehicles"] = draw(y["car"]) if rng.random() < y["owners_car"] else 0
        else:
            h["financial"] = draw(y["financial"]) * renters
            h["vehicles"] = draw(y["renter_car"]) if rng.random() * 100 < y["renters_with_car"] else 0
        group = "owners" if owner else "renters"
        if rng.random() < y[f"{group}_property"]:
            h["other property"] = draw(y["property"])
            if rng.random() * 100 < y["other_mortgaged"] / (share * y["owners_property"] + (1 - share) * y["renters_property"]):
                h["other mortgage"] = draw(y["other_mortgage"])
        h["business"] = draw(y["business"]) if rng.random() < y[f"{group}_business"] else 0
        h["valuables"] = draw(y["valuable"]) if rng.random() < y["valuables"] else 0
        if mortgaged:
            h["mortgage"] = h["home"] * math.exp(rng.gauss(math.log(y["ltv_median"]), sigma))
        if rng.random() * 100 < y["owe_unsecured"]:
            h["unsecured"] = draw(y["unsecured"])
        out.append(h)
    return out


def net(h):
    return (h["financial"] + h["home"] + h["vehicles"] + h["other property"] + h["business"] + h["valuables"]
            - h["mortgage"] - h["other mortgage"] - h["unsecured"])


def part(values, share_from, share_to):
    chosen = values[int(N * share_from):int(N * share_to)]
    return sum(chosen) / len(chosen)


VARIANTS = [("main case", {}), ("renters save more", dict(renters=0.25)), ("savings and home value move together", dict(link=0.6)),
            ("loan-to-value spread as published", dict(ltv_p90=0.939))]


def main():
    rows = []
    for name, change in VARIANTS:
        hh = households(Y, **change)
        values = sorted(net(h) for h in hh)
        bottom = sorted(hh, key=net)[:N // 10]
        rows.append(dict(variant=name, poorest_tenth=round(part(values, 0, 0.1), -2), fifth1=round(part(values, 0, 0.2), -2),
                         fifth2=round(part(values, 0.2, 0.4), -2), p10=round(values[N // 10], -2), p20=round(values[N // 5], -2),
                         below_zero_percent=round(100 * sum(x < 0 for x in values) / N, 1),
                         tenth_owners_percent=round(100 * sum(h["home"] > 0 for h in bottom) / len(bottom), 1),
                         mean_net=round(sum(values) / N, -2), mean_debt=round(sum(h["mortgage"] + h["other mortgage"] + h["unsecured"] for h in hh) / N, -2)))
    rows.append(dict(variant="the survey as published", poorest_tenth=Y["tenth1"], fifth1=Y["fifth1"], fifth2=Y["fifth2"], p10=Y["p10"],
                     p20=Y["p20"], below_zero_percent=Y["below"], tenth_owners_percent=19.2, mean_net=Y["survey_net"], mean_debt=Y["survey_debt"]))
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(*r.values())


if __name__ == "__main__":
    main()
