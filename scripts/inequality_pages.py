"""What the Wealth Inequality Database's pages show: one short record per country for the explorer, and one file per country with
everything its own page draws. Built from the same loaders and files the downloads come from."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "inequality"
GITHUB = "https://github.com/Egalitaristen/wealth-tax-supporters/blob/main/inequality"

# two-letter code, region, and a place on the tile map (column, row)
PLACES = {
    "canada": ("CA", "North America", 0, 1), "united-states": ("US", "North America", 0, 2), "mexico": ("MX", "Latin America", 0, 3),
    "ecuador": ("EC", "Latin America", 0, 4), "colombia": ("CO", "Latin America", 1, 4), "peru": ("PE", "Latin America", 0, 5),
    "brazil": ("BR", "Latin America", 1, 5), "chile": ("CL", "Latin America", 0, 6), "argentina": ("AR", "Latin America", 1, 6),
    "uruguay": ("UY", "Latin America", 2, 6), "venezuela": ("VE", "Latin America", 2, 4), "lebanon": ("LB", "Middle East", 9, 7), "paraguay": ("PY", "Latin America", 2, 7), "morocco": ("MA", "Africa", 3, 6), "egypt": ("EG", "Africa", 6, 6), "kenya": ("KE", "Africa", 7, 7), "suriname": ("SR", "Latin America", 3, 4), "bolivia": ("BO", "Latin America", 2, 5),
    "iceland": ("IS", "Europe", 3, 0), "norway": ("NO", "Europe", 6, 0), "sweden": ("SE", "Europe", 7, 0), "finland": ("FI", "Europe", 8, 0),
    "ireland": ("IE", "Europe", 3, 1), "united-kingdom": ("GB", "Europe", 4, 1), "denmark": ("DK", "Europe", 6, 1), "estonia": ("EE", "Europe", 8, 1),
    "russia": ("RU", "Europe", 9, 1), "netherlands": ("NL", "Europe", 5, 2), "germany": ("DE", "Europe", 6, 2), "poland": ("PL", "Europe", 7, 2),
    "latvia": ("LV", "Europe", 8, 2), "belgium": ("BE", "Europe", 4, 3), "luxembourg": ("LU", "Europe", 5, 3), "czechia": ("CZ", "Europe", 6, 3),
    "slovakia": ("SK", "Europe", 7, 3), "lithuania": ("LT", "Europe", 8, 3), "france": ("FR", "Europe", 4, 4), "switzerland": ("CH", "Europe", 5, 4),
    "austria": ("AT", "Europe", 6, 4), "hungary": ("HU", "Europe", 7, 4), "romania": ("RO", "Europe", 8, 4), "portugal": ("PT", "Europe", 3, 5), "spain": ("ES", "Europe", 4, 5),
    "italy": ("IT", "Europe", 5, 5), "slovenia": ("SI", "Europe", 6, 5), "croatia": ("HR", "Europe", 7, 5), "malta": ("MT", "Europe", 5, 6),
    "greece": ("GR", "Europe", 7, 6), "cyprus": ("CY", "Europe", 8, 6), "turkiye": ("TR", "Europe", 9, 6),
    "china": ("CN", "Asia-Pacific", 11, 2), "south-korea": ("KR", "Asia-Pacific", 12, 2), "japan": ("JP", "Asia-Pacific", 13, 2),
    "taiwan": ("TW", "Asia-Pacific", 13, 3), "india": ("IN", "Asia-Pacific", 10, 4), "thailand": ("TH", "Asia-Pacific", 11, 4),
    "indonesia": ("ID", "Asia-Pacific", 12, 5), "malaysia": ("MY", "Asia-Pacific", 11, 5), "philippines": ("PH", "Asia-Pacific", 13, 4),
    "new-zealand": ("NZ", "Asia-Pacific", 13, 6), "singapore": ("SG", "Asia-Pacific", 11, 6), "pakistan": ("PK", "Asia-Pacific", 9, 4), "bangladesh": ("BD", "Asia-Pacific", 10, 5), "sri-lanka": ("LK", "Asia-Pacific", 10, 6),
    "south-africa": ("ZA", "Africa", 6, 7), "nigeria": ("NG", "Africa", 5, 7), "algeria": ("DZ", "Africa", 4, 6), "tunisia": ("TN", "Africa", 4, 7),
}
# the currency words the country models use as the unit of their money rows
MONEY_MEASURES = {"baht", "soles", "pesos", "real", "dollars"}


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8", newline=""))) if path.exists() else []


def number(value):
    return float(value) if value not in (None, "") else None


def wid_top(slug):
    own = ROOT / slug / "wid.csv"  # a converted country's WID figures are in the shared file
    series = read(own) if own.exists() else [r for r in read(ROOT / "wid.csv") if r["country"] == slug]
    rows = [r for r in series if r["group"] == "p90p100" and r["year"] == "2025"]
    return float(rows[0]["share_pct"]) if rows else None


def wid_then(slug, year, history):
    """Where WID's latest figures are not fit to compare, the year that is (country.json's wid_year), with our figures for it."""
    if not year:
        return None
    theirs = {r["group"]: float(r["share_pct"]) for r in read(ROOT / "wid.csv") if r["country"] == slug and r["year"] == str(year)}
    ours = next(h for h in history if h[0] == year)
    return dict(year=year, poorest=ours[1], top10=ours[2], wid_poorest=theirs["p0p10"], wid_top10=theirs["p90p100"])


def parts(slug, net_by_tenth, unit="households", beyond=0):
    """What each tenth owns and owes, for the countries we model that record it. The debt rows are chosen so that each tenth adds up. `beyond`
    is what a fitted top adds to the richest tenth beyond the model's own households, shown among its other assets."""
    net_by_tenth = net_by_tenth[:9] + [net_by_tenth[9] - beyond]
    by = {}
    for r in read(ROOT / slug / "figures.csv"):
        if r.get("breakdown", "") not in ("", unit):  # another unit or a changed case of the model
            continue
        if " " not in r["table"].strip() and r["group"].startswith("tenth ") and r["measure"] in MONEY_MEASURES:
            by.setdefault(int(r["group"].split()[1]), {})[r["item"]] = float(r["value"])
    if not by:
        return None
    out = []
    for t in range(1, 11):
        items = by.get(t, {})
        debts = {k: v for k, v in items.items() if k in ("debt", "housing") or any(w in k for w in ("debt", "loan", "card"))}
        assets = {k: v for k, v in items.items() if k not in debts and k not in ("net worth", "yearly income", "households")}
        total = sum(assets.values())
        # some files give both a total and its parts (bank debt and the loans in it): keep the set that adds up
        options = [debts, {k: v for k, v in debts.items() if k in ("bank debt", "overdue debt")}, {k: v for k, v in debts.items() if k != "bank debt"}]
        owed = min(options, key=lambda d: abs(total - sum(d.values()) - net_by_tenth[t - 1]))
        # an estimate's mean is rounded to the hundred, which on a tenth that holds next to nothing is more than any share of it
        if abs(total - sum(owed.values()) - net_by_tenth[t - 1]) > max(abs(net_by_tenth[t - 1]) * 0.05, total * 0.02, 51):
            raise SystemExit(f"inequality: {slug} tenth {t}: assets less debts do not make its net worth")
        of = lambda *names: sum(assets.get(n, 0) for n in names)
        homes, savings, vehicles = of("home"), of("savings", "abroad"), of("vehicles")
        out.append(dict(homes=round(homes), savings=round(savings), vehicles=round(vehicles), other=round(total - homes - savings - vehicles),
                        debts=round(sum(owed.values()))))
    out[9]["other"] += round(beyond)
    return out


def files(slug):
    if (ROOT / slug / "README.md").exists():
        at = f"{GITHUB}/{slug}/README.md"
        return dict(method=f"{at}#how-we-got-there", differences=f"{at}#where-we-differ-from-wid", gaps=f"{at}#what-is-missing")
    return {name: f"{GITHUB}/{slug}/{name}.md" for name in ("method", "differences", "gaps") if (ROOT / slug / f"{name}.md").exists()}


def sources(slug):
    return [{k: r.get(k, "") for k in ("publisher", "title", "url", "years", "used_for", "status")} for r in read(ROOT / slug / "sources.csv")]


def full_country(slug, c, wid):
    """A country with all ten tenths."""
    latest = max(c["years"])
    year = max(c["estimates"]) if c["estimates"] else latest
    published = c["narrow"].get(year) or c["years"][year]
    est = c["estimates"].get(year, {})
    means = [est[str(k)]["mean"][1] if str(k) in est else published[k - 1][1] for k in range(1, 11)]
    households = [published[k][0] for k in range(10)]
    totals = [est[str(k)]["start_total_m"] - est[str(k)]["missing_bn"][1] * 1000 if str(k) in est else published[k - 1][3] for k in range(1, 11)]
    whole = sum(totals)
    shares = [100 * t / whole for t in totals]
    # [deepest, central, shallowest] per household, where we have an estimate
    ranges = [[est[str(k)]["mean"][2], est[str(k)]["mean"][1], est[str(k)]["mean"][0]] if str(k) in est else None for k in range(1, 11)]
    share_range = None
    if "1" in est:
        of = lambda mean: 100 * (mean * households[0] / 1e6) / (whole - totals[0] + mean * households[0] / 1e6)
        share_range = [round(of(ranges[0][0]), 3), round(shares[0], 3), round(of(ranges[0][2]), 3)]
    steps = []
    if "1" in est:
        for item in est["1"]["items"]:
            low, central, high = item["missing_bn"]
            per = lambda bn: round(-bn * 1e9 / households[0])
            steps.append(dict(label=item["label"], central=per(central), deeper=per(high), shallower=per(low), note=item["note"],
                              basis=item["basis"], url=item["url"], bn=[round(-low, 4), round(-central, 4), round(-high, 4)]))
    # most countries adjust a published figure step by step; our models instead try choices around a central figure
    how_kind = "range" if all(abs(s["central"]) < 1 for s in steps) else "steps"
    kind = "model" if c.get("modelled") else "tabulated" if c.get("computed") else "converted" if c.get("converted") else "published"
    history = []
    for y in sorted(c["years"]):
        rows = c["narrow"].get(y) or c["years"][y]
        # where the source's own bottom is empty by construction (history_with_estimate), the history shows our estimate instead
        ours = c["estimates"].get(y, {}) if c.get("history_with_estimate") else {}
        rows = [[t[0], t[1], t[2], t[3] - ours[str(k)]["missing_bn"][1] * 1000] if str(k) in ours else t for k, t in enumerate(rows, 1)]
        total = sum(t[3] for t in rows)
        if total > 0:
            history.append([int(y), round(100 * rows[0][3] / total, 3), round(100 * rows[9][3] / total, 2)])
    summary = dict(kind=kind, coverage="tenths", year=int(year), currency=c["currency"], unit=c["unit"],
                   poorest=round(shares[0], 3), poorest_mean=round(means[0]), poorest_range=share_range, fifth_mean=None,
                   bottom_half=round(sum(shares[:5]), 2), top10=round(shares[9], 2))
    detail = dict(means=[round(m) for m in means], shares=[round(s, 3) for s in shares], ranges=ranges, steps=steps, how_kind=how_kind,
                  start_total_m=est["1"]["start_total_m"] if "1" in est else None, start=est["1"]["start"] if "1" in est else None,
                  published=[t[1] for t in c["years"][year]], history=history, parts=parts(slug, means, c["unit"], means[9] - c["years"][year][9][1] if c.get("fitted_top") else 0)
                  if kind == "model" else None,
                  about=c["kind"], source=c["source"], url=c["url"], licence=c["licence"], caveats=c["caveats"], definitions=c["definitions"],
                  removed=c.get("removed", "") if c["narrow"].get(year) else "", ranking=c.get("ranking", ""), latest=int(latest),
                  modelled_note=c.get("model_note", ""), kind_note=c.get("kind_note", ""), wid_then=wid_then(slug, c.get("wid_year"), history),
                  source_unit=c.get("source_unit", ""), split_note=c.get("split_note", ""),
                  wid_note=c.get("wid_note", ""))
    return summary, detail


def average_wealth(c, fifths):
    """A bottom-only country's average household wealth: its own figure, else from the euro-area survey's richest tenth of fifths table."""
    entry = next((f for f in fifths if f["name"] == c["name"]), None)
    return c["average"] or (entry["groups"][-1][1] * 0.1 / (entry["groups"][-1][2] / 100) if entry else None)


def bottom_country(c, fifths):
    """A country where only the bottom is estimated. Its share of all wealth needs the average household's: inequality/europe.json gives it,
    or the euro-area survey's table of fifths for its members; without either it is left blank."""
    groups = {g["key"]: g for g in c["groups"]}
    tenth, fifth = groups.get("tenth1"), groups.get("fifth1")
    average = average_wealth(c, fifths)
    estimate = tenth["estimate"] if tenth else None
    share = lambda mean: round(10 * mean / average, 3) if average else None
    steps = []
    if tenth:
        for i, (label, low, central, high) in enumerate(tenth["steps"]):
            steps.append(dict(label=label, central=central, deeper=low, shallower=high, note="", basis="", url="", bn=None))
    summary = dict(kind=c.get("kind", "estimate"), coverage="bottom", year=c["year"], currency=c["currency"], unit="households",
                   poorest=share(estimate[1]) if estimate else None, poorest_mean=estimate[1] if estimate else None,
                   poorest_range=[share(x) for x in estimate] if estimate and average else None,
                   fifth_mean=fifth["estimate"][1] if fifth else c["fifth"][1] if c["fifth"] else None, bottom_half=None, top10=None)
    detail = dict(means=None, shares=None, ranges=None, steps=steps, how_kind="steps", history=[], parts=None,
                  about=c["survey"], source=c["survey"], url=f"{GITHUB}/{c['slug']}/{'README.md' if (ROOT / c['slug'] / 'README.md').exists() else 'method.md'}", licence="", caveats=[], definitions={},
                  groups=c["groups"], fifth=c["fifth"], fifth_from_tenths=c["fifth_from_tenths"], survey_fifth=c["survey_fifth"],
                  source_word=c["source_word"], note=c["note"], grade=c["grade"], poorest_range_money=estimate,
                  average=c["average"], average_basis=c["average_basis"])
    return summary, detail


def build(countries, europe, fifths, wid_rows):
    """(the explorer's list, {slug: that country's page data})."""
    wid = {r["country"]: number(r["wid_poorest_tenth_share_pct_2025"]) for r in wid_rows}
    made = {slug: (c["name"], *full_country(slug, c, wid)) for slug, c in countries.items()}
    made.update({c["slug"]: (c["name"], *bottom_country(c, fifths)) for c in europe if c["slug"] not in made})
    missing = sorted(set(made) - set(PLACES))
    if missing:
        raise SystemExit(f"inequality: add {', '.join(missing)} to PLACES in scripts/inequality_pages.py")
    index, details = [], {}
    for slug, (name, summary, detail) in sorted(made.items(), key=lambda kv: kv[1][0]):
        iso, region, col, row = PLACES[slug]
        entry = dict(slug=slug, name=name, iso=iso, region=region, col=col, row=row, wid_poorest=wid.get(slug), wid_top10=wid_top(slug), **summary)
        index.append(entry)
        details[slug] = dict(entry, **detail, sources=sources(slug), files=files(slug))
    return index, details


def country_csv(detail):
    """One country's figures as rows, for its download button."""
    if detail["means"]:
        one = "adult" if detail.get("unit") == "adults" else "household"
        rows = [["country", "year", "currency", "tenth", f"net_wealth_per_{one}", "share_pct", "deepest", "shallowest"]]
        for i, mean in enumerate(detail["means"]):
            r = detail["ranges"][i]
            rows.append([detail["name"], detail["year"], detail["currency"], i + 1, mean, detail["shares"][i], r[0] if r else "", r[2] if r else ""])
        return rows
    rows = [["country", "year", "currency", "group", "step", "deepest", "central", "shallowest"]]
    for g in detail["groups"]:
        for step in g["steps"] + [["Our estimate", *g["estimate"]]]:
            rows.append([detail["name"], detail["year"], detail["currency"], g["label"], *step])
    return rows
