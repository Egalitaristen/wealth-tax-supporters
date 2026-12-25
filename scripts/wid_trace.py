"""WID's poorest tenth rebuilt from the recipe its paper states, written to inequality/<country>/wid_trace.csv.

The recipe (Blanchet and Martinez-Toledano, appendix A.11): take the household survey (the 2017 wave is the last one used; Greek interviews in 2018), multiply each part by one
factor until it matches a national total, count homes, businesses and financial assets less debts (cars and valuables left out), and split
each household's wealth equally among its members. WID then rescales the percentiles to today's average, so only shares can be compared:
every figure here is a percentile's average as a multiple of the average over all adults.

We use WID's own totals for financial assets and debt, and the survey's businesses as they are. The one number we do not have is the paper's
national figure for homes, so we show several values and solve for the one that gives WID's share. THE HOUSEHOLDS ARE SIMULATED.

Run: python scripts/wid_trace.py
"""
import csv
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wid_scaling_austria as austria  # noqa: E402
import wid_scaling_greece as greece  # noqa: E402
import wid_scaling_ireland as ireland  # noqa: E402
import wid_scaling_portugal as portugal  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent / "inequality"
N = 200_000
GRID = (0.55, 0.70, 0.85, 1.00, 1.25)  # home values as a multiple of the survey's
GREEK_GRID = (0.70, 1.00, 1.25, 1.50, 2.00)
IRISH_GRID = (0.40, 0.55, 0.70, 1.00, 1.25)


def inputs(country):
    """Households as the last survey WID uses records them, and what else the recipe needs."""
    if country in ("estonia", "lithuania", "latvia", "croatia", "slovenia", "cyprus", "malta", "slovakia"):
        import wid_homes  # imported here: wid_homes imports this module
        # WID's ten percentiles (wid.world) for the one year it marks as data for the survey used, each as a multiple of the average adult
        code, year, grid, wid = {
            "estonia": ("EE", 2017, IRISH_GRID, [-1.35, -0.70, -0.47, -0.36, -0.27, -0.20, -0.15, -0.10, -0.07, -0.05]),
            "lithuania": ("LT", 2018, GREEK_GRID, [-0.96, -0.25, -0.10, -0.04, -0.01, 0.00, 0.01, 0.03, 0.05, 0.07]),
            "latvia": ("LV", 2017, GREEK_GRID, [-0.52, -0.07, -0.04, -0.02, -0.01, 0.00, 0.00, 0.00, 0.00, 0.00]),
            "croatia": ("HR", 2017, GRID, [-1.36, -0.42, -0.21, -0.10, -0.03, -0.01, 0.00, 0.00, 0.00, 0.00]),
            "slovenia": ("SI", 2017, GRID, [-1.55, -0.47, -0.27, -0.18, -0.11, -0.06, -0.01, 0.00, 0.00, 0.00]),
            "cyprus": ("CY", 2017, GREEK_GRID, [-0.52, -0.11, -0.07, -0.05, -0.03, -0.01, 0.00, 0.00, 0.00, 0.00]),
            "malta": ("MT", 2017, GRID, [-0.24, -0.09, -0.04, 0.00, 0.00, 0.00, 0.00, 0.01, 0.01, 0.02]),
            "slovakia": ("SK", 2017, GRID, [-1.57, -0.83, -0.62, -0.39, -0.27, -0.19, -0.12, -0.06, -0.02, 0.00])}[country]
        with open(ROOT / "wid_homes_inputs.csv", encoding="utf-8", newline="") as f:
            r = next(r for r in csv.DictReader(f) if r["country"] == code)
        x, ratios = wid_homes.recipe(r, wid_homes.calibrate(r)[-1])  # totals already per adult in the survey year's euros
        return dict(x, wid=wid, wid_net=1.0, year=year, grid=grid, price_variants=False,
                    dwellings_without_land=ratios["without_land"], dwellings_with_land=ratios["with_land"])
    if country == "greece":
        y = greece.YEARS[2018]
        greece.N = N
        households = greece.households(y, y["ltv_median"], y["ltv_p90"], 0.0, 0.5)
        return dict(households=households, adults=greece.ADULTS, mortgaged=y["mortgaged"] / 100, larger=2.5, financial=y["survey_financial"],
                    debt=y["survey_debt"], wid_financial=y["wid_financial"], wid_debt=y["wid_debt"], wid_net=y["wid_net"],
                    wid=y["wid_percentiles"], prices=1.20, year=2018, grid=GREEK_GRID)
    if country == "ireland":
        y = ireland.Y
        ireland.N = N
        households = [dict(h, mortgage=h["mortgage"] + h["other mortgage"]) for h in ireland.households(y)]
        a = ireland.ADULTS  # the totals are the ECB accounts' per household, in the survey year's euros: no price change to apply
        return dict(households=households, adults=a, mortgaged=y["mortgaged"] / 100, larger=2.4, financial=y["survey_financial"],
                    debt=y["survey_debt"], wid_financial=y["accounts_financial"] / a, wid_debt=y["accounts_debt"] / a, wid_net=y["wid_net"],
                    wid=y["wid_percentiles"], prices=1.0, year=2018, grid=IRISH_GRID, price_variants=False,
                    # the statistics office's stock of dwellings EXCLUDING LAND (net, 2018), over what the accounts put on homes with their land
                    dwellings_without_land=257322 / 537100,
                    # the same households with the loan-to-value spread exactly as the survey's table prints it
                    as_published=[dict(h, mortgage=h["mortgage"] + h["other mortgage"]) for h in ireland.households(y, ltv_p90=0.939)])
    if country == "portugal":
        y = portugal.YEARS[2017]
        portugal.N = N
        households = portugal.households(y, y["ltv_median"], y["ltv_p90"], 0.0, 0.3)
        return dict(households=households, adults=2.05, mortgaged=y["mortgaged"] / 100, larger=2.5, financial=y["survey_financial"],
                    debt=y["survey_debt"], wid_financial=y["wid_financial"], wid_debt=y["wid_debt"], wid_net=y["wid_net"],
                    wid=y["wid_percentiles"], prices=1.23, year=2017, grid=GRID)
    austria.N, austria.ITEMS, austria.MORTGAGED = N, austria.ITEMS_2017, austria.MORTGAGED_2017
    households = austria.households(austria.LTV_MEDIAN_2017, austria.LTV_90_2017, 0.0, 1.0, austria.RENTERS_2017)
    return dict(households=households, adults=austria.ADULTS, mortgaged=austria.MORTGAGED_2017 / 100, larger=3.0,
                financial=austria.SURVEY_2017["financial"], debt=austria.SURVEY_2017["debt"], wid_financial=austria.WID_2017["financial"],
                wid_debt=austria.WID_2017["debt"], wid_net=austria.WID_2017["net"], wid=austria.WID_PERCENTILES_2017, prices=1.28, year=2017, grid=GRID)


def build(x, homes, prices=None, cars=False, larger=True):
    """The poorest tenth as multiples of the average: (tenth, its ten percentiles, the factor on financial assets, on debt).

    `prices` turns WID's euros (recent prices) into the survey year's. `larger`: households with a mortgage have more members than average (assumed).
    """
    prices = prices or x["prices"]
    financial = x["wid_financial"] / prices * x["adults"] / x["financial"]
    debt = x["wid_debt"] / prices * x["adults"] / x["debt"]
    rows = [(h["financial"] * financial + (h["home"] + h["other property"]) * homes + h["business"] + (h["vehicles"] if cars else 0)
             - (h["mortgage"] + h["unsecured"]) * debt, h) for h in x["households"]]
    rows.sort(key=lambda r: r[0])
    mean = sum(v for v, _ in rows) / len(rows) / x["adults"]
    percentiles = austria.percentiles(rows, x["adults"], x["larger"] if larger else None, x["mortgaged"])
    shares = [p / mean for p in percentiles[:10]]
    return sum(shares) / 10, shares, financial, debt


def solve(x, target, **kwargs):
    """The home factor at which the poorest tenth has WID's share."""
    low, high = 0.2, 3.0
    for _ in range(20):
        middle = (low + high) / 2
        low, high = (middle, high) if build(x, middle, **kwargs)[0] < target else (low, middle)
    return (low + high) / 2


def main():
    for country in ("austria", "portugal", "greece", "ireland", "estonia", "lithuania", "latvia", "croatia", "slovenia", "cyprus", "malta", "slovakia"):
        x = inputs(country)
        target = sum(x["wid"]) / 10 / x["wid_net"]
        rows = []

        def add(variant, homes, prices=None, **kwargs):
            tenth, shares, financial, debt = build(x, homes, prices, **kwargs)
            rows.append(dict(variant=variant, price_rise=prices or x["prices"], home_factor=round(homes, 2), financial_factor=round(financial, 2),
                             debt_factor=round(debt, 2), poorest_tenth=round(tenth, 3), **{f"p{i}p{i + 1}": round(s, 3) for i, s in enumerate(shares)}))

        for homes in x["grid"]:
            add("homes at a set value", homes)
        if x.get("dwellings_without_land"):  # not fitted: a published total
            add("homes scaled to dwellings without land", x["dwellings_without_land"])
        if x.get("dwellings_with_land"):
            add("homes scaled to dwellings with land", x["dwellings_with_land"])
        if x.get("as_published"):
            for name, homes in (("without land", x["dwellings_without_land"]), ("at market value", 1.0)):
                tenth, shares, financial, debt = build(dict(x, households=x["as_published"]), homes)
                rows.append(dict(variant=f"published loan spread, homes {name}", price_rise=x["prices"], home_factor=round(homes, 2),
                                 financial_factor=round(financial, 2), debt_factor=round(debt, 2), poorest_tenth=round(tenth, 3),
                                 **{f"p{i}p{i + 1}": round(s, 3) for i, s in enumerate(shares)}))
        fitted = solve(x, target)
        add("fitted to WID's share", fitted)
        for prices in (x["prices"] - 0.05, x["prices"] + 0.05) if x.get("price_variants", True) else ():
            add("fitted, another price rise", solve(x, target, prices=prices), prices)
        add("fitted value, cars counted", fitted, cars=True)
        add("fitted value, households all one size", fitted, larger=False)
        rows.append(dict(dict.fromkeys(rows[0], ""), variant=f"WID {x['year']}", poorest_tenth=round(target, 3),
                         **{f"p{i}p{i + 1}": round(v / x["wid_net"], 3) for i, v in enumerate(x["wid"])}))
        with open(ROOT / country / "wid_trace.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print(country)
        for r in rows:
            print(f'  {r["variant"][:38]:38} prices {r["price_rise"]!s:5} homes {r["home_factor"]!s:5} debt {r["debt_factor"]!s:5} tenth {r["poorest_tenth"]:7.3f} | '
                  + " ".join(f"{r[f'p{i}p{i + 1}']:.2f}" for i in range(10)))


if __name__ == "__main__":
    main()
