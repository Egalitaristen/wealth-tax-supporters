"""Does WID value homes without their land outside Ireland? Writes inequality/wid_homes.csv.

For each country built from the household survey, simulate households that match the 2017-wave tables, apply the recipe of WID's paper
(each part multiplied to a national total), and solve for the one unknown: what the survey's home values must be multiplied by to give WID's
share for the poorest tenth. Set that beside what national accounts give: dwellings without land, and dwellings plus land. THE HOUSEHOLDS
ARE SIMULATED, so a factor is evidence only where the simulation is close to what the survey published.

Inputs: inequality/wid_homes_inputs.csv (ECB survey tables, Eurostat and ECB totals, WID's figures).
Run: python scripts/wid_homes.py
"""
import csv
import math
import random
import sys
from pathlib import Path
from statistics import NormalDist

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wid_trace  # noqa: E402
from wid_scaling_austria import lognormal  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent / "inequality"
N = 60_000
SKIP = {"BE": "WID's series is from another study", "LU": "WID publishes no debt or financial series"}


def households(r, saving, spread):
    """Households drawn from one country's table values (thousand euros). `saving`: renters' savings as a share of the draw.
    `spread`: how wide the loan-to-value ratio is, against the published one."""
    v = lambda key, default=0.0: float(r[key]) if r[key] else default
    rng = random.Random(1)
    real = v("assets_mean") * v("real_share") / 100
    own, other, car, biz, fin = (v(k) / 100 for k in ("hmr_percent", "other_percent", "vehicles_percent", "business_percent", "financial_percent"))
    pair = lambda median, mean: (median, max(mean, 1.05 * median))
    home = pair(v("hmr_median"), real * v("hmr_share") / 100 / own)
    second = pair(v("other_median"), real * v("other_share") / 100 / other)
    vehicle = pair(v("vehicles_median"), real * v("vehicles_share") / 100 / car)
    business = pair(v("business_median"), real * v("business_share") / 100 / biz)
    money = pair(v("financial_median"), v("assets_mean") * v("financial_share") / 100 / fin)
    owed = v("debt_mean") * v("debt_percent") / 100
    unsecured_rate = v("unsecured_percent") / 100
    unsecured = pair(v("unsecured_median"), (1 - v("mortgage_share") / 100) * owed / unsecured_rate)
    ltv = v("ltv_median") / 100
    sigma = spread * math.log(v("ltv_p90", 2.3 * v("ltv_median")) / v("ltv_median")) / NormalDist().inv_cdf(0.9)
    draw = lambda p, z=None: math.exp(lognormal(*p)[0] + lognormal(*p)[1] * (rng.gauss(0, 1) if z is None else z))
    # renters' other property: what their published mean net wealth needs beyond savings and cars
    renter_car = 0.65 * car
    needed = v("renters_mean") - saving * money[1] * fin - renter_car * vehicle[1] + unsecured_rate * unsecured[1]
    renter_second = min(max(needed / second[1], 0.0), other)
    owner_second = min(max((other - (1 - own) * renter_second) / own, 0.0), 1.0)
    owner_car = min((car - (1 - own) * renter_car) / own, 1.0)
    owner_business = min(biz / own, 1.0)
    out = []
    for _ in range(N):
        u = rng.random() * 100
        owner, mortgaged = u < 100 * own, u < v("mortgage_percent")
        h = dict.fromkeys(("financial", "home", "vehicles", "other property", "business", "mortgage", "unsecured"), 0.0)
        if owner:
            h["home"] = draw(home)
            h["financial"] = draw(money) * (1 - saving * (1 - own)) / own if rng.random() < fin else 0.0
        elif rng.random() < fin:
            h["financial"] = draw(money) * saving
        if rng.random() < (owner_car if owner else renter_car):
            h["vehicles"] = draw(vehicle)
        if rng.random() < (owner_second if owner else renter_second):
            h["other property"] = draw(second)
        if owner and rng.random() < owner_business:
            h["business"] = draw(business)
        if mortgaged:
            h["mortgage"] = h["home"] * math.exp(rng.gauss(math.log(ltv), sigma))
        if rng.random() < unsecured_rate:
            h["unsecured"] = draw(unsecured)
        out.append(h)
    return out


def fit(r, hh):
    """How far the households are from three published figures, and those figures as simulated."""
    nets = sorted(h["financial"] + h["home"] + h["vehicles"] + h["other property"] + h["business"] - h["mortgage"] - h["unsecured"] for h in hh)
    fifth = sum(nets[:N // 5]) / (N // 5)
    p10, below = nets[N // 10], 100 * sum(x < 0 for x in nets) / N
    scale = 0.05 * float(r["net_mean"])
    miss = (abs(fifth - float(r["fifth1_mean"])) + abs(p10 - float(r["net_p10"]))) / scale + abs(below - float(r["below_percent"])) / 4
    return miss, fifth, p10, below


def calibrate(r):
    """The renters' saving and loan spread that come closest to the published figures."""
    best = None
    for saving in (0.05, 0.2, 0.5):
        for spread in (0.8, 1.0, 1.2):
            hh = households(r, saving, spread)
            found = (*fit(r, hh), saving, spread, hh)
            if best is None or found[0] < best[0]:
                best = found
    return best


def recipe(r, hh):
    """What wid_trace.build needs. The factor on financial assets and on debt is WID's national total, per household in the survey year's
    euros, over the simulated households' mean. Ireland has no WID debt series: its totals are the ECB accounts' per household."""
    mean = lambda key: sum(h[key] for h in hh) / N
    homes, business, financial = mean("home") + mean("other property"), mean("business"), mean("financial")
    debt = mean("mortgage") + mean("unsecured")
    survey = float(r["assets_mean"]) * float(r["real_share"]) / 100 * (float(r["hmr_share"]) + float(r["other_share"])) / 100
    per_household = lambda key: float(r[key]) / float(r["households_thousand"]) if r[key] else None
    without, land = per_household("dwellings_meur"), per_household("land_meur")
    ratios = dict(without_land=without / survey if without else None, with_land=(without + land) / survey if without and land else None)
    adults = float(r["adults_thousand"]) / float(r["households_thousand"])
    if r["country"] == "IE":  # already per household, thousand euros
        national = {key: float(r[f"wid_{key}"]) / 1000 for key in ("net", "debt", "financial")}
    else:  # WID: per adult, its own year's money; to thousand euros per household in the survey year
        scale = float(r["price_index"]) / float(r["per_euro"]) * adults / 1000
        national = {key: float(r[f"wid_{key}"]) * scale for key in ("net", "debt", "financial")}
    # what the home factor would have to be for the scaled households to hold WID's total
    total = (national["net"] - national["financial"] + national["debt"] - business) / homes
    x = dict(households=hh, adults=adults, mortgaged=float(r["mortgage_percent"]) / 100, larger=adults + 0.4, financial=financial, debt=debt,
             wid_financial=national["financial"] / adults, wid_debt=national["debt"] / adults, prices=1.0)
    return x, dict(ratios, total=total)


def main():
    rows = []
    for r in csv.DictReader(open(ROOT / "wid_homes_inputs.csv", encoding="utf-8", newline="")):
        country = r["country"]
        if country in SKIP:
            continue
        miss, fifth, p10, below, saving, spread, hh = calibrate(r)
        x, ratios = recipe(r, hh)
        target = float(r["wid_tenth_share"]) / 10  # a share of all wealth, percent, as a multiple of the average
        at = lambda homes: round(wid_trace.build(x, homes)[0], 3) if homes else ""
        needed = wid_trace.solve(x, target)
        close = abs(fifth - float(r["fifth1_mean"])) <= 0.04 * float(r["net_mean"]) and abs(below - float(r["below_percent"])) <= 3
        rows.append(dict(country=country, wid_tenth=round(target, 3), home_factor_needed=round(needed, 2),
                         dwellings_without_land=round(ratios["without_land"], 2) if ratios["without_land"] else "",
                         dwellings_with_land=round(ratios["with_land"], 2) if ratios["with_land"] else "",
                         tenth_without_land=at(ratios["without_land"]), tenth_with_land=at(ratios["with_land"]), tenth_homes_as_surveyed=at(1.0),
                         homes_in_wid_total=round(ratios["total"], 2), financial_factor=round(x["wid_financial"] * x["adults"] / x["financial"], 2),
                         debt_factor=round(x["wid_debt"] * x["adults"] / x["debt"], 2), fit="close" if close else "poor",
                         fifth_simulated=round(fifth, 1), fifth_published=r["fifth1_mean"], below_simulated=round(below, 1),
                         below_published=r["below_percent"], renter_saving=saving, loan_spread=spread))
        print(*rows[-1].values(), flush=True)
    with open(ROOT / "wid_homes.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
