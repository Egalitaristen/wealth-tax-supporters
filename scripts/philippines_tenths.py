"""Model the Philippines' wealth tenths from the central bank's Consumer Finance Survey report and lenders' totals.

The survey (fieldwork 2022) asks households what they own and owe, but releases no household records. This starts from two things its report
publishes, and is a model, not a measurement. Every input is a row of inequality/philippines/figures.csv with its source in sources.csv.

1. The published tenths: households are spread inside the report's net worth bands (log-uniform, a Pareto tail on the open band set so the
   mean comes out as published), then cut into ten equal groups.
2. To our standard: household goods, valuables, insurance savings and pensions come out, at their share of assets in the report's three
   wealth groups. Assets are the published net worth plus the debt the survey records for the group.
3. Debt the survey misses: banks and savings and loan associations report about twenty times what households do. Each kind goes where the
   thing it follows is: home loans with property, vehicle loans with vehicles, card debt with high incomes, salary and other loans with
   income. Cards and pensions of the state funds' loans are dealt with in the range and the gaps.
Tenths are not re-sorted after the steps.

Run: python scripts/philippines_tenths.py     rewrites the model rows of figures.csv and the Philippine rows of adjustments.csv.
"""
import csv
import io
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "inequality"
OUT = ROOT / "philippines"
MODEL, YEAR, N = "CFS-model", 2022, 100_000
REPORT = "https://www.bsp.gov.ph/Media_And_Research/Consumer%20Finance%20Survey/CFS_2021.pdf"
BANKS = "https://www.bsp.gov.ph/Lists/Report%20on%20the%20Philippine%20Financial%20System/Attachments/31/StatRep_2Sem2022.pdf"
GROUP = ["bottom 30%"] * 3 + ["middle 40%"] * 4 + ["top 30%"] * 3
INCOME = {"income bottom 30%": .3, "income middle 40%": .4, "income top 30%": .3}
BANDS = [(1, 5000), (5001, 10000), (10001, 25000), (25001, 50000), (50001, 100000), (100001, 300000), (300001, 450000), (450001, 1000000),
         (1000001, 1700000), (1700001, 3000000), (3000001, 4000000)]
TOP = 4_000_000
GOODS, PENSION = ("appliances and equipment", "precious objects"), ("insurance and pension",)
PARTS = {"home": ("principal residence",), "other property": ("other real property",), "vehicles": ("vehicles",),
         "business assets": ("business assets",), "other assets": ("other non-financial",),
         "savings": ("deposit accounts", "financial investments", "accounts receivable", "cash at home")}
FORMAL = ("credit card", "housing loans", "vehicle loans", "other loans", "loans of unspecified type")  # of survey debt, lenders' kinds
CASES = {
    "central": {},
    "unsecured follows the survey's own debts": dict(unsecured="survey"),
    "unsecured follows what households own": dict(unsecured="assets"),
    "half of card balances paid off each month": dict(cards=0.5),
    "property and vehicles worth more": dict(property=1.25, vehicles=1.3),
    "property and vehicles worth less": dict(property=0.75, vehicles=0.7),
}


def inputs():
    with open(OUT / "figures.csv", encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if not r["table"].startswith(MODEL)]
    return rows, {(r["table"], r["group"], r["item"], r["measure"]): float(r["value"]) for r in rows}


def published(v):
    """The ten tenths of net worth that the report's bands and mean describe."""
    share = lambda band: v["CFS-2021", "all households", f"net worth {band}", "percent of households"]
    known = 100 - share("unspecified")
    size = lambda band: round(share(band) / known * N)
    mean = v["CFS-2021", "all households", "net worth", "pesos, mean"]
    worth = [0.0] * size("negative or zero")  # the report gives no amounts below zero
    for low, high in BANDS:
        n = size(f"{low} to {high}")
        u = [(k + .5) / n for k in range(n)]
        worth += [low + (high - low) * x for x in u] if low == 1 else [low * (high / low) ** x for x in u]
    n = N - len(worth)
    top = (mean * N - sum(worth)) / n  # the open band's mean is what makes the published mean
    alpha = top / (top - TOP)
    tail = [TOP * (1 - (k + .5) / n) ** (-1 / alpha) - TOP for k in range(n)]
    worth += [TOP + x * (top - TOP) * n / sum(tail) for x in tail]
    worth.sort()
    return [sum(worth[t * N // 10:(t + 1) * N // 10]) / (N // 10) for t in range(10)]


def model(v, case):
    start = published(v)
    cfs = lambda group, item, measure="percent of assets": v["CFS-2021", group, item, measure]
    bsp = lambda item, group="banks, end of 2022": v["BSP-2022", group, item, "million pesos"] * 1e6
    households = v["PSA-2020", "all households", "households", "number"]
    each = households / 10
    owed = [max(cfs(g, "total assets", "pesos, mean") - cfs(g, "net worth", "pesos, mean"), 0) for g in GROUP]  # survey debt a household
    gross = [s + d for s, d in zip(start, owed)]
    out = []
    for t, g in enumerate(GROUP):
        items = {name: sum(cfs(g, i) for i in kinds) for name, kinds in {**PARTS, "goods": GOODS, "pension": PENSION}.items()}
        whole = sum(items.values())
        out.append({name: gross[t] * x / whole for name, x in items.items()})
        out[t]["other property"] *= case.get("property", 1)
        out[t]["home"] *= case.get("property", 1)
        out[t]["vehicles"] *= case.get("vehicles", 1)

    def shares(key):
        return [k / sum(key) for k in key]

    income = shares([sum(share * cfs(g, f"households in net worth tenth {t}", "percent") * cfs(g, "monthly income", "pesos, mean")
                         for g, share in INCOME.items()) for t in range(1, 11)])
    high = shares([cfs("income top 30%", f"households in net worth tenth {t}", "percent") for t in range(1, 11)])
    formal = sum(owed) * each * sum(v["CFS-2021", "all households", f"share of debt: {k}", "percent"] for k in FORMAL) / 100
    cards = bsp("credit card receivables") * case.get("cards", 1)
    salaried = bsp("salary-based loans") + bsp("other consumer loans") + bsp("loans", "savings and loan associations, end of 2022") - formal
    if case.get("unsecured") == "survey":
        card_key = loan_key = shares(owed)
    elif case.get("unsecured") == "assets":
        card_key = loan_key = shares([sum(x[n] for n in PARTS) for x in out])
    else:
        card_key, loan_key = high, income
    property_key = shares([x["home"] + x["other property"] for x in out])
    vehicle_key = shares([x["vehicles"] for x in out])
    for t, x in enumerate(out):
        x["published"] = start[t]
        x["survey debt"] = owed[t]
        x["missed"] = (bsp("housing loans") * property_key[t] + bsp("motor vehicle loans") * vehicle_key[t]
                       + cards * card_key[t] + salaried * loan_key[t]) / each
        x["net"] = sum(x[n] for n in PARTS) - x["survey debt"] - x["missed"]
    return out, households, each


def main():
    kept, v = inputs()
    made = {name: model(v, case) for name, case in CASES.items()}
    central, households, each = made["central"]
    rows = []
    add = lambda group, item, measure, value: rows.append([MODEL, YEAR, group, item, measure, value])
    add("all", "households", "number", round(households))
    for t, x in enumerate(central, 1):
        g = f"tenth {t}"
        add(g, "households", "number", round(each))
        add(g, "net worth, as published", "pesos, published", round(x["published"]))
        add(g, "debt the survey records", "pesos, published", round(x["survey debt"]))
        add(g, "debt the survey misses", "pesos, published", round(x["missed"]))
        for item in PARTS:
            add(g, item, "pesos", round(x[item]))
        add(g, "debt", "pesos", round(x["survey debt"] + x["missed"]))
        add(g, "net worth", "pesos", round(x["net"]))
    with open(OUT / "figures.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["table", "year", "group", "item", "measure", "value"])
        w.writerows([[r[k] for k in ("table", "year", "group", "item", "measure", "value")] for r in kept] + rows)

    bn = lambda x: round(x * each / 1e9, 3)
    notes = [
        ("Household goods, jewellery and art removed", "sources", REPORT,
         "Appliances, equipment and valuables, at their share of assets in the report's three wealth groups"),
        ("Insurance savings and pensions removed", "sources", REPORT, "Their share of assets in the report's three wealth groups"),
        ("Debt the survey misses", "assumption", f"{BANKS}|{REPORT}",
         "Lenders' consumer loans less what households report: home loans follow property, vehicle loans vehicles, card debt high incomes, "
         "salary and other loans income. One end halves card debt, as if the rest were paid off each month"),
        ("Who holds the missing debt", "assumption", REPORT,
         "One end places cards and salary loans where the survey's own debts are, which are far heavier at the bottom; the other where "
         "the assets are, which leaves the bottom almost none"),
        ("Property and vehicles valued higher or lower", "assumption", REPORT,
         "Homes and other property a quarter higher or lower, vehicles 30% higher or lower"),
    ]
    lines = []
    for t in range(10):
        c = central[t]
        gap = lambda name: c["net"] - made[name][0][t]["net"]  # what the case takes away, a household
        half = gap("half of card balances paid off each month")
        who = [gap("unsecured follows the survey's own debts"), gap("unsecured follows what households own")]
        worth = [gap("property and vehicles worth more"), gap("property and vehicles worth less")]
        removed, pension, missed = c["goods"], c["pension"], c["missed"]
        values = [(removed,) * 3, (pension,) * 3, (missed + min(half, 0), missed, missed + max(half, 0)),
                  (min(0, *who), 0, max(0, *who)), (min(0, *worth), 0, max(0, *worth))]
        for (label, basis, url, note), (low, mid, high) in zip(notes, values):
            out = io.StringIO()
            csv.writer(out, lineterminator="").writerow(["philippines", YEAR, label, t + 1, bn(low), bn(mid), bn(high), 1, 1, 1, basis, url, note])
            lines.append(out.getvalue())
    path = ROOT / "adjustments.csv"
    old = [l for l in path.read_text(encoding="utf-8").rstrip("\n").split("\n") if not l.startswith("philippines,")]
    path.write_text("\n".join(old + lines) + "\n", encoding="utf-8", newline="\n")

    print("published tenths:", " ".join(f"{x['published']:,.0f}" for x in central))
    print(f"bottom 30% of the published tenths: {sum(x['published'] for x in central[:3]) / 3:,.0f} (report, per person ranking: 18,535)")
    for name, (out, _, _) in made.items():
        total = sum(x["net"] for x in out)
        print(f"{name:45s} " + " ".join(f"{x['net']:>10,.0f}" for x in out[:5]) + f" | t10 {out[9]['net']:>11,.0f}"
              f"  t1 {100 * out[0]['net'] / total:6.2f}%  top10 {100 * out[9]['net'] / total:.1f}%")
    print("poorest tenth:", {k: round(central[0][k]) for k in ("published", "goods", "pension", "survey debt", "missed", "net")})


if __name__ == "__main__":
    main()
