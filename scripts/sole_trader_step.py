"""One rule for sole traders' business loans inside the debt the survey misses, applied at the shallow end only (inequality/sole_traders.md).

The accounts count a sole trader's business loan as household debt; the survey has already taken it off the value of the business.
The rule, per household of the poorest half:
- take the share sole traders have of banks' consumer and other loans to households (inequality/sole_traders.csv);
- apply it to the accounts figure the shallow case starts from, and take that much back out of the shallow debt step, never more than the step;
- deep and central stay as they are, since the accounts may well have put these loans on other households.

Run: python scripts/sole_trader_step.py     rewrites each country's estimate.csv and prints the figures. Running it again changes nothing.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "inequality"
STEP = "Sole traders' business loans taken back out"
DEBT_STEPS = ("Debt the survey misses", "Bank and card debt the survey misses")
CASES = ("deepest", "central", "shallowest")
# Not here: Spain and Italy (their shallow cases already leave business loans out), France (its accounts already put much of this debt on
# the self-employed), Ireland (its shallow case takes nothing from the accounts), Latvia and Hungary (no missed debt is added) and Czechia
# (no sole-trader series).
EUROPE = ("germany", "austria", "belgium", "portugal", "greece", "estonia", "lithuania", "croatia", "slovenia", "cyprus", "luxembourg",
          "malta", "slovakia")
PER_HOUSEHOLD = ("EUR_R_NH", "thousand euro per household", "euro thousand per household")  # all three are in thousands


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def loans(country):
    return [r for r in read(ROOT / "sole_traders.csv") if r["country"] == country]


def share(country):
    """Sole traders' share of banks' consumer and other loans to households, averaged over the quarters the debt step uses."""
    mine = loans(country)
    return sum(float(r["sole_traders_other_million"]) / (float(r["households_consumer_million"]) + float(r["households_other_million"]))
               for r in mine) / len(mine)


def accounts(country):
    """The accounts' non-mortgage loans the shallow case starts from, per household of the poorest half, in euros."""
    figures = [r for r in read(ROOT / country / "figures.csv") if r["table"] == "ECB DWA" and r["item"] in ("F4X", "F4X L")]
    quarters = [r["quarter"] for r in loans(country)]
    if country == "estonia":  # its shallow case sets the accounts' total for all households against the survey's, over the poorest half
        total = next(float(r["value"]) for r in figures if r["group"] == "_Z" and r["measure"] == "million euro") * 1e6
        worth = {r["measure"]: float(r["value"]) for r in read(ROOT / country / "figures.csv")
                 if r["table"] == "ECB DWA" and r["group"] == "_Z" and r["item"] == "NWA"}
        households = worth["million euro"] * 1e6 / (worth["euro thousand per household"] * 1000)
        return total / (households / 2)
    values = [abs(float(r["value"])) for r in figures if r["group"] == "B50" and r["measure"] in PER_HOUSEHOLD
              and (r["year"] in quarters or "-Q" not in r["year"])]
    return 1000 * sum(values) / len(values)


def removed(country, estimate):
    """{group: what the rule takes back out of the shallow debt step, to the hundred}."""
    key = next(k for k in ("fifth", "tenth", "group") if k in estimate[0])
    debt = {r[key]: -float(r["shallowest"]) for r in estimate if r["step"] in DEBT_STEPS}
    gap = next(iter(debt.values()))  # the poorest group's shallow step is the whole gap, spread evenly
    out = min(gap, share(country) * accounts(country))
    return {g: float(round(out * d / gap, -2)) for g, d in debt.items()}


def apply(country):
    """Put the step after the debt step in every group of the country's estimate.csv and move the shallow estimate by it."""
    path = ROOT / country / "estimate.csv"
    table = read(path)
    fields = list(table[0])
    key = next(k for k in ("fifth", "tenth", "group") if k in fields)
    back = removed(country, table)
    before = {r[key]: float(r["shallowest"]) for r in table if r["step"] == STEP}
    out = []
    for r in table:
        if r["step"] == STEP:
            continue
        if r["step"] == "Our estimate":
            r = dict(r, shallowest=f"{float(r['shallowest']) - before.get(r[key], 0) + back[r[key]]:.1f}")
        out.append(r)
        if r["step"] in DEBT_STEPS and any(back.values()):
            out.append(dict(r, step=STEP, deepest="0.0", central="0.0", shallowest=f"{back[r[key]]:.1f}"))
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    return [(r[key], *(float(r[c]) for c in CASES)) for r in out if r["step"] == "Our estimate"]


def check(country, estimate):
    """Problems, for a country's check.py: every group with a debt step must carry what the rule gives."""
    key = next(k for k in ("fifth", "tenth", "group") if k in estimate[0])
    steps = {r[key]: tuple(float(r[c]) for c in CASES) for r in estimate if r["step"] == STEP}
    return [f"{g}: sole traders' loans taken out are {steps.get(g, (0, 0, 0))}, the rule gives (0, 0, {back:.0f})"
            for g, back in removed(country, estimate).items() if steps.get(g, (0, 0, 0)) != (0, 0, back)]


def main():
    for country in EUROPE:
        print(f"{country}: sole traders' share {share(country):.0%}, accounts {accounts(country):,.0f} per household")
        for group, deep, central, shallow in apply(country):
            print(f"    {group:18} {deep:10,.0f} {central:10,.0f} {shallow:10,.0f}")


if __name__ == "__main__":
    main()
