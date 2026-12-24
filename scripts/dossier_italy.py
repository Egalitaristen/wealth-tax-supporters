"""Italy's household wealth by tenth, tabulated by us from the Bank of Italy's 2022 household survey, into inequality/italy/.

figures.csv holds every breakdown; estimate.csv our estimate for the five poorest tenths. Read: the survey's anonymised records (SHIW 2022,
ASCII zip, research use, cite "Banca d'Italia, Survey on Household Income and Wealth") and the ECB's distributional wealth accounts for
Italy (CSV). With a folder as argument, `ind22_ascii.zip` and `dwa_it.csv` are read from it instead of being fetched. No household record
is written out, only totals by group.
"""
import csv
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "italy"
SHIW = "https://www.bancaditalia.it/statistiche/tematiche/indagini-famiglie-imprese/bilanci-famiglie/distribuzione-microdati/documenti/ind22_ascii.zip"
DWA = "https://data-api.ecb.europa.eu/service/data/DWA/Q.IT........?startPeriod=2022-Q4&endPeriod=2022-Q4&format=csvdata"
FIELDS = ["table", "year", "group", "item", "measure", "value"]
# Bank of Italy statistics portal, household debt as % of gross disposable income, Italy 2020 (the nearest year shown)
CONSUMER_CREDIT, OTHER_DEBT = 12.904, 17.144
BASES = {"survey": lambda h: h["W"], "standard": lambda h: h["AR1"] + h["AR2"] + h["BD1"] + h["AF"] - h["PF"],
         "no_cars": lambda h: h["AR1"] + h["AR2"] + h["AF"] - h["PF"]}


# national-accounts debt over survey debt: our accounts figure, and the 30% coverage Acciari, Alvaredo and Morelli report
DEBT_FACTORS = {2.24: "ECB accounts", 3.33: "30% coverage"}


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "household-wealth-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=180) as r:
        return r.read()


def households(data):
    z = zipfile.ZipFile(io.BytesIO(data))
    read = lambda name: {r["NQUEST"]: r for r in csv.DictReader(io.StringIO(z.read("CSV/" + name).decode("latin-1")))}
    number = lambda v: float(v) if v else 0.0
    weights, debts, leases = read("q22a.csv"), read("debiti22.csv"), read("q22e.csv")
    out = []
    for key, r in read("ricfam22.csv").items():
        h = {k: number(v) for k, v in r.items() if k != "NQUEST"}
        assert abs(h["W"] - (h["AR"] + h["AF"] - h["PF"])) < 2, key
        d = debts.get(key, {})
        h["mortgage"], h["business_debt"] = number(d.get("PFIMM")), number(d.get("PFAZ"))
        h["consumer_debt"] = h["PF"] - h["mortgage"] - h["business_debt"]
        h["leasing"] = 1.0 if leases.get(key, {}).get("LEASING") == "1" else 0.0
        h["weight"] = number(weights[key]["pesofit"])
        out.append(h)
    return out


def groups(rows, rank, value, count=10):
    """Weighted mean of value in each of `count` equal groups of households ranked by rank; a household on a boundary is split."""
    total = sum(h["weight"] for h in rows)
    size, out, before = total / count, [0.0] * count, 0.0
    for h in sorted(rows, key=rank):
        after = before + h["weight"]
        for i in range(int(before / size), min(int(after / size) + 1, count)):
            out[i] += max(0.0, min(after, (i + 1) * size) - max(before, i * size)) * value(h)
        before = after
    return [v / size for v in out]


def survey_figures(rows, accounts):
    total = sum(h["weight"] for h in rows)
    add = lambda group, item, measure, value: dict(table="SHIW 2022", year=2022, group=group, item=item, measure=measure, value=round(value, 2))
    tenth = [f"tenth {i}" for i in range(1, 11)]
    for base, net in BASES.items():
        means = groups(rows, net, net)
        for name, mean in zip(tenth, means):
            yield add(name, f"net wealth ({base})", "euro, mean", mean)
            yield add(name, f"net wealth ({base})", "percent of all wealth", 100 * mean / sum(means))
        yield add("all", f"net wealth ({base})", "euro, mean", sum(means) / 10)
        yield add("all", f"net wealth ({base})", "percent of households below zero", 100 * sum(h["weight"] for h in rows if net(h) < 0) / total)
        for label, count, keep in (("top 1%", 100, 1), ("top 5%", 20, 1)):
            top = groups(rows, net, net, count)[-keep]
            yield add(label, f"net wealth ({base})", "percent of all wealth", 100 * top * total / count / sum(net(h) * h["weight"] for h in rows))
    # debts (and, in one test, financial assets) multiplied up household by household, then ranked again
    totals = {r["INSTR_ASSET"]: abs(float(r["OBS_VALUE"])) * 1e6 for r in accounts if r["DWA_GRP"] == "_Z" and r["UNIT_MEASURE"] == "EUR" and r["OBS_VALUE"]}
    count = totals["F4X"] / (abs(next(float(r["OBS_VALUE"]) for r in accounts if (r["INSTR_ASSET"], r["UNIT_MEASURE"], r["DWA_GRP"]) == ("F4X", "EUR_R_NH", "_Z"))) * 1e3)
    mean = lambda key: sum(h[key] * h["weight"] for h in rows) / total
    mortgages, other = totals["F4B"] / (mean("mortgage") * count), totals["F4X"] / ((mean("PF") - mean("mortgage")) * count)
    savings = sum(totals[i] for i in ("F2M", "F3", "F5", "F62")) / (mean("AF") * count)
    by_type = lambda h: (mortgages - 1) * h["mortgage"] + (other - 1) * (h["PF"] - h["mortgage"])
    tests = {f"debts x{f}, {why}": (lambda h, f=f: (f - 1) * -h["PF"]) for f, why in DEBT_FACTORS.items()}
    tests["debts by type to the accounts"] = lambda h: -by_type(h)
    tests["debts and financial assets by type to the accounts"] = lambda h: (savings - 1) * h["AF"] - by_type(h)
    for name, change in tests.items():
        net = lambda h: BASES["standard"](h) + change(h)
        whole = sum(net(h) * h["weight"] for h in rows)
        hundredths, means = groups(rows, net, net, 100), groups(rows, net, net)
        label = f"net wealth ({name})"
        for group, part in (("p0p1", hundredths[:1]), ("p0p5", hundredths[:5]), ("p0p10", hundredths[:10]), ("p0p50", hundredths[:50])):
            yield add(group, label, "percent of all wealth", 100 * sum(part) * total / 100 / whole)
        yield add("tenth 1", label, "euro, mean", means[0])
        yield add("all", label, "percent of households below zero", 100 * sum(h["weight"] for h in rows if net(h) < 0) / total)
    print(f"accounts over survey: mortgages {mortgages:.2f}, other debt {other:.2f}, financial assets {savings:.2f}")
    standard = BASES["standard"]
    for item, key in (("dwellings and property", "AR1"), ("business", "AR2"), ("valuables", "AR3"), ("vehicles", "BD1"), ("furniture and appliances", "BD2"),
                      ("financial assets", "AF"), ("deposits", "AF1"), ("debts", "PF"), ("mortgages", "mortgage"), ("business loans", "business_debt"),
                      ("other debts", "consumer_debt"), ("trade debt", "PF2"), ("debt to other households", "PF3")):
        for name, mean, share in zip(tenth, groups(rows, standard, lambda h: h[key]), groups(rows, standard, lambda h: 100.0 * (h[key] > 0))):
            yield add(name, item, "euro, mean", mean)
            yield add(name, item, "percent of households", share)
        yield add("all", item, "euro, mean", sum(h[key] * h["weight"] for h in rows) / total)
    for name, share in zip(tenth, groups(rows, standard, lambda h: 100.0 * h["leasing"])):
        yield add(name, "any leasing contract", "percent of households", share)


def estimate(rows, accounts):
    a = {(r["INSTR_ASSET"], r["UNIT_MEASURE"], r["DWA_GRP"]): float(r["OBS_VALUE"]) for r in accounts if r["OBS_VALUE"]}
    all_loans = -a[("F4X", "EUR", "_Z")] * 1e6
    count = all_loans / (-a[("F4X", "EUR_R_NH", "_Z")] * 1e3)  # households
    half_loans = -a[("F4X", "EUR_R_NH", "B50")] * 1e3
    standard = BASES["standard"]
    published = groups(rows, standard, standard)
    consumer = groups(rows, standard, lambda h: h["consumer_debt"])
    other = groups(rows, standard, lambda h: h["PF"] - h["mortgage"])
    consumer_credit = all_loans * CONSUMER_CREDIT / (CONSUMER_CREDIT + OTHER_DEBT)
    missing = consumer_credit / count - sum(consumer) / 10  # per household, all households
    half_gap = half_loans - sum(other[:5]) / 5
    for i in range(5):
        cases = sorted([missing * consumer[i] / (sum(consumer) / 10), missing, half_gap])
        steps = [("Survey, to our standard",) + (published[i],) * 3, ("Debt the survey misses", -cases[2], -cases[1], -cases[0])]
        for item, deep, central, shallow in steps + [("Our estimate", *[sum(s[c] for s in steps) for c in (1, 2, 3)])]:
            yield dict(year=2022, tenth=i + 1, step=item, deepest=round(deep, -2) or 0, central=round(central, -2) or 0, shallowest=round(shallow, -2) or 0)
    print(f"{count / 1e6:.1f} million households; consumer credit missing {missing:.0f} per household; bottom-half gap {half_gap:.0f}")


def write(name, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT / name}")


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    read = lambda name, url: (folder / name).read_bytes() if folder else fetch(url)
    rows = households(read("ind22_ascii.zip", SHIW))
    accounts = list(csv.DictReader(io.StringIO(read("dwa_it.csv", DWA).decode("utf-8"))))
    figures = list(survey_figures(rows, accounts))
    figures += [dict(table="ECB DWA", year=r["TIME_PERIOD"], group=r["DWA_GRP"], item=f'{r["INSTR_ASSET"]} {r["ACCOUNT_ENTRY"]}', measure=r["UNIT_MEASURE"],
                     value=round(float(r["OBS_VALUE"]), 2)) for r in accounts if r["OBS_VALUE"] and r["UNIT_MEASURE"] in ("EUR", "EUR_R_NH", "PT", "EUR_T")]
    figures += [dict(table="BdI debt", year=2020, group="all", item=item, measure="percent of gross disposable income", value=v)
                for item, v in (("consumer credit", CONSUMER_CREDIT), ("other debt", OTHER_DEBT))]
    OUT.mkdir(parents=True, exist_ok=True)
    write("figures.csv", [{k: r[k] for k in FIELDS} for r in figures])
    write("estimate.csv", list(estimate(rows, accounts)))


if __name__ == "__main__":
    main()
