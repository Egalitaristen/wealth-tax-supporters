"""Sets UBS's estimate of Thai household wealth beside ours, and shows what our model gives with UBS's totals put into it. Writes the rows of
inequality/thailand/figures.csv that the comparison in the country's README rests on.

UBS's figures are from the Global Wealth Databook 2023, the last edition that names its sources: end of 2022, in US dollars. We turn them into
baht at RATE. The model's are from scripts/ses_tenths.py, with the top fitted as in scripts/thailand_tenths.py.

Run: python scripts/thailand_ubs.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ses_tenths as model  # noqa: E402
import thailand_tenths  # noqa: E402
from mexico_tenths import tail  # noqa: E402

OUT = model.OUT
RATE = 34.6  # baht a dollar, about where the baht stood at the end of 2022
# the databook's row for Thailand, end of 2022, dollars
ADULTS = 54_741_000
PER_ADULT = {"financial assets": 10_181, "non-financial assets": 21_317, "debt": 5_543, "net wealth": 25_956, "median net wealth": 9_602}
TENTHS = (0.1, 0.3, 0.7, 1.4, 2.4, 4.5, 5.8, 7.8, 12.2, 64.9)  # per cent of net wealth held by each tenth of adults
TOP = {"top 5%": 55.3, "top 1%": 37.9}
MILLIONAIRES = (("1 to 5 million", 76_297), ("5 to 10 million", 5_610), ("10 to 50 million", 4_409), ("50 to 100 million", 467),
                ("100 to 500 million", 273), ("over 500 million", 44))
SURVEY_2006 = (("bottom 20%", 0.5), ("bottom 40%", 3.5), ("bottom 60%", 12.5), ("bottom 80%", 30.5))
BANK_DEBT_2022 = 15.09e12  # household debt at the end of 2022, Bank of Thailand


def fitted(d, case):
    """The model's adults under one case, with the top fitted: (tenth totals, richest 1%'s wealth, what the fit adds), in baht."""
    model.CASES = {"central": case}
    out = model.run(d)["central"][0]["adults"]
    top = thailand_tenths.TOP
    listed, wealth = model.LIST_ENTRIES * top.each("adults"), model.LIST_USD * model.RATE
    points, counts, _ = tail(out["begins top 1%"], 0.01 * out["units"].sum(), listed, wealth, top.list_from / top.each("adults"))
    added = float((points * counts).sum()) - out["held top 1%"]
    tenth = out["net worth"].copy()
    tenth[9] += added
    return tenth, float((points * counts).sum()), added


def main():
    _, d = model.inputs()
    ubs = {k: v * ADULTS * RATE for k, v in PER_ADULT.items() if k != "median net wealth"}
    vehicles = d["totals"]["vehicles"]
    real = d["totals"]["home"] + d["totals"]["business property and land"] + vehicles
    higher = (ubs["non-financial assets"] - vehicles) / (real - vehicles)  # what homes and business property would have to be times
    lower = dict(d, lenders=ubs["debt"])
    for part in ("business loans", "property and vehicle loans"):
        lower[part] = d[part] * ubs["debt"] / d["lenders"]

    rows = []
    add = lambda t, year, breakdown, group, item, measure, value: rows.append([t, year, breakdown, group, item, measure, value])
    ubs_row = lambda group, item, measure, value: add("UBS-databook", 2022, "", group, item, measure, value)
    ubs_row("all adults", "adults", "number", ADULTS)
    for item, value in PER_ADULT.items():
        ubs_row("all adults", f"{item} per adult", "dollars", value)
    for t, share in enumerate(TENTHS, 1):
        ubs_row(f"tenth {t}", "share of net wealth", "percent", share)
    for group, share in TOP.items():
        ubs_row(group, "share of net wealth", "percent", share)
    for label, count in MILLIONAIRES:
        ubs_row(f"wealth of {label} dollars", "adults", "number", count)
    for group, share in SURVEY_2006:
        add("UBS-databook", 2006, "survey the shares rest on", group, "share of net wealth", "percent", share)
    add("UBS-databook", 2005, "", "all adults", "only year with observed totals", "year", 2005)
    add("BOT-2022", 2022, "", "households, end of 2022", "household debt", "baht mn", round(BANK_DEBT_2022 / 1e6))

    for name, case_d, case in (("ours", d, dict(model.CENTRAL)), ("with UBS's debt", lower, dict(model.CENTRAL)),
                               ("with UBS's property", d, dict(model.CENTRAL, homes=higher)),
                               ("with both", lower, dict(model.CENTRAL, homes=higher))):
        tenth, top1, added = fitted(case_d, case)
        total = tenth.sum()
        put = lambda group, item, measure, value: add("UBS-comparison", model.YEAR, name, group, item, measure, value)
        put("all adults", "net wealth", "baht mn", round(float(total) / 1e6))
        put("all adults", "added at the top", "baht mn", round(added / 1e6))
        for group, held in (("tenth 1", tenth[0]), ("bottom half", tenth[:5].sum()), ("top 10%", tenth[9]), ("top 1%", top1)):
            put(group, "share of net wealth", "percent", round(100 * float(held / total), 1))
        print(f"{name:22s} total {total / 1e12:5.1f}tn  " + "  ".join(f"{r[3]} {r[6]}" for r in rows[-4:]))

    with open(OUT, encoding="utf-8", newline="") as f:
        header, *old = list(csv.reader(f))
    kept = [r for r in old if r[0] not in ("UBS-databook", "UBS-comparison", "BOT-2022")]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([header, *kept, *rows])
    print("UBS, baht tn:", {k: round(v / 1e12, 2) for k, v in ubs.items()}, "| property would need to be", round(higher, 3), "times")


if __name__ == "__main__":
    main()
