"""Write the tables in a country folder's README from its data files.

A converted country folder (one with country.json) has a README.md with marked blocks, `<!-- begin:NAME -->` to `<!-- end:NAME -->`. This
rewrites what is between them; the text around them is written by hand. Run: python scripts/country_readme.py [country ...]
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "inequality"
GRADES = {"A": "computed to the standard from registers or household-level files",
          "B": "a published register or survey table within the standard, or adjusted to it, with every deviation listed",
          "C": "a published figure with known deviations we cannot remove",
          "D": "a block wider than a tenth, another database's summary, or our own model where no source measures wealth"}


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def table(head, rows):
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows])


def number(value, digits=0):
    value = float(value)
    return ("\u2212" if value < 0 else "") + f"{abs(value):,.{digits}f}"


def percent(value, digits=1):
    value = float(value)
    return number(value, 2 if value and abs(value) < 1 else digits) + "%"


UNITS = {"households": "Households", "adults": "Adults, household split among all", "adults, couples only": "Adults, split between head and spouse only",
         "taxpayers": "Taxpayers, a married couple once",
         "families": "Families and people on their own"}
ONE = {"families": "family", "families, pensions included": "family"}  # units whose singular is not the plural less its s
# how the counts above set amounts are headed: unit -> (first column, count column)
ABOVE = {"households": ("Households above, {cur}", "Households"), "adults": ("Adults above, {cur}", "Adults"),
         "taxpayers": ("Taxpayers above, {cur}", "Taxpayers"), "families": ("Families above, {cur}", "Families"),
         "families, pensions included": ("Families above, {cur}, pensions included (the PBO's own figures)", "Families"), "individuals, taxable values": ("People above, {cur} of taxable value", "People"),
         "rich-list entries": ("Rich-list entries above, {cur}", "Entries"),
         "individuals, declared to the 2016 levy": ("People above, {cur} declared for the levy on wealth", "People"),
         "individuals, investable wealth only": ("People above, {cur} of investable wealth", "People"),
         "individuals, survey and rich list": ("People above, {cur}, pensions included (Wealth Tax Commission)", "People"),
         "households, rich lists": ("Households above, {cur} (Tippet and Zucman, from rich lists)", "Households"),
         "individuals, estate-tax estimate": ("People above, {cur} (IRS, from estate tax returns)", "People")}
NAMED = {"top 10%": "Richest 10%", "top 5%": "Richest 5%", "top 1%": "Richest 1%", "top 0.1%": "Richest 0.1%", "top 0.01%": "Richest 0.01%",
         "top 100 people": "Richest 100 people"}


def top_block(country, top, year, label):
    """The richest groups and the counts above set amounts, each in the unit its figures come in."""
    cur, out = country.get("top_currency", country["currency"]), []
    share_head = country.get("top_share_head", "Share of all net wealth")
    when = f" ({country['top_groups_label']})" if "top_groups_label" in country else ""
    for unit in ("adults", "households", "taxpayers", "families", "families, pensions included"):
        groups = [r for r in top if r["year"] == country.get("top_groups_year", year) and r["kind"] == "group" and r["unit"] == unit]
        rows = [r for r in groups if r["case"] not in ("low", "list")]
        low, listed = ({r["name"]: r for r in groups if r["case"] == case} for case in ("low", "list"))
        if not rows:
            continue
        counted = any(r["records"] for r in rows)
        last = ("Survey records" if counted else unit.capitalize(), "How we know")
        head = [f"Group of {unit}{when}", share_head] + ([country.get("low_head", "Low case")] if low else [])
        head += [country.get("list_head", "With the rich list")] if listed else []
        head += [f"Begins at, {cur} per {ONE.get(unit, unit[:-1])}", last[0]] + ([] if counted else [last[1]])
        shown = lambda cases, name: percent(cases[name]["share_pct"]) if name in cases else "not measured"
        out.append(table(head, [
            [NAMED[r["name"]], percent(r["share_pct"]) if r["share_pct"] else "not measured"]
            + ([shown(low, r["name"])] if low else []) + ([shown(listed, r["name"])] if listed else [])
            + [number(r["begins_at"]) if r["begins_at"] else "not measured", number(r["records"] if counted else r["units_above"])]
            + ([] if counted else [r["evidence"]]) for r in rows]))
    amounts = [r for r in top if r["kind"] == "amount" and r["case"] != "declared"]
    for unit in dict.fromkeys(r["unit"] for r in amounts):
        latest = max(r["year"] for r in amounts if r["unit"] == unit)
        rows = [r for r in amounts if r["unit"] == unit and r["year"] == latest]
        central = [r for r in rows if r["case"] == "central"]
        low, listed = ({r["name"]: r for r in rows if r["case"] == case} for case in ("low", "list"))
        counted = any(r["records"] for r in central)
        first, count = ABOVE[unit]
        word = country.get("top_excess", "trillion")
        per = {"trillion": 1e12, "billion": 1e9}[word]
        excess = lambda r: number(float(r["excess"]) / per, 1)
        also = country.get("top_low_excess")  # where the cases are far apart, the low one's wealth is shown too
        head = [first.format(cur=cur) + (f" ({label(latest)})" if latest != year else ""), count, f"Wealth in excess of it, {word}"]
        low_head, list_head = country.get("low_head", "Low case"), country.get("list_head", "With the rich list")
        head += ([f"{low_head}: {count.lower()}"] if low else []) + ([f"{low_head}: excess, {word}"] if low and also else [])
        head += ([f"{list_head}: {count.lower()}", f"{list_head}: excess, {word}"] if listed else [])
        head += ["Survey records"] if counted else ["How we know"]
        of = lambda cases, name, what: (number(cases[name]["units_above"]) if what == "units" else excess(cases[name])) if name in cases else ""
        out.append(table(head, [
            [number(r["name"]), number(r["units_above"]), excess(r)]
            + ([of(low, r["name"], "units")] if low else []) + ([of(low, r["name"], "excess")] if low and also else [])
            + ([of(listed, r["name"], "units"), of(listed, r["name"], "excess")] if listed else [])
            + [number(r["records"]) if counted else r["evidence"]] for r in central]))
    out.append(country["top_note"])
    for d in (r for r in top if r["case"] == "declared"):
        out.append(f"**Tax returns show far less.** {number(d['units_above'])} individuals declared more than {cur} "
                   f"{number(float(d['name']) / 1e9)} billion ({d['evidence']}, {country['declared_when']}).")
    return "\n\n".join(out)


def common(folder, country, top, sources, year, label):
    """The blocks every converted country has: the top, the grade, what the source counts, the gaps and the sources."""
    grade = f"**Grade {country['grade']}:** {GRADES[country['grade']]}."
    counted = table(["Part", "Our standard", "The source", "Where they differ", "Effect"], country["mapping"])
    gaps = table(["Missing", "Why it matters", "Who holds it"], country["gaps"])

    link = lambda r: f"[{r['title']}]({r['url']})" if r["url"].startswith("http") else r["title"]
    used = table(["Source", "Years", "Status", "Used for", "Why"],
                 [[f"{link(r)}, {r['publisher']}", r["years"], r["status"], r["used_for"], r["why"]] for r in sources])
    wanted = [i for r in sources for i in (r["dataset_id"], *r["rests_on"].split(";")) if i]
    datasets = {r["id"]: r for r in read(ROOT / "datasets.csv")}
    under = table(["Dataset underneath", "What it measures", "Years", "What it misses", "Access", "Ask"],
                  [[f"[{d['name']}]({d['url']}), {d['holder']}", d["measures"], d["frequency"], d["misses"], d["access"], d["contact"]]
                   for d in (datasets[i] for i in dict.fromkeys(wanted) if i in datasets)])
    return {"top": top_block(country, top, year, label), "grade": grade, "counted": counted, "gaps": gaps,
            "sources": used + "\n\n" + under}


def bottom(country, estimate, wid, year, wid_year, label):
    """The blocks of a country where only the two poorest tenths are estimated, against an average household's wealth."""
    ours = {(r["group"], r["measure"], r["step"]): r for r in estimate if r["year"] == year}
    names = ("tenth 1", "tenth 2")
    span = lambda r, unit: f"{unit(r['deepest'])} to {unit(r['shallowest'])}"
    of_all = {g: ours[g, "percent of all net wealth", "Our estimate"] for g in names}
    of_average = {g: ours[g, "percent of average wealth", "Our estimate"] for g in names}
    shown = [f"{percent(of_all[g]['central'])} ({span(of_all[g], percent)})" for g in names] + ["not estimated"] * 3
    rows = ["Poorest tenth", "Second tenth", "Poorest half", "Richest tenth", "Richest 1%"]
    headline = table(["Share of all net wealth", f"Ours, {label(year)}", f"WID, {wid_year}"],
                     [[name, mine, percent(wid[group, wid_year])]
                      for name, mine, group in zip(rows, shown, ("p0p10", "p10p20", "p0p50", "p90p100", "p99p100"))])
    one = lambda v: number(v, 1)
    ten = table(["Tenth of households", "Percent of an average household's wealth", "Range", "Share of all net wealth"],
                [[g.split()[1], one(of_average[g]["central"]), span(of_average[g], one), percent(of_all[g]["central"])] for g in names])
    steps = list(dict.fromkeys(step for g, measure, step in ours if measure == "percent of average wealth"))
    steps_table = table(["Percent of an average household's wealth", "Poorest tenth: deep", "central", "shallow", "Second tenth: deep",
                         "central", "shallow"],
                        [[s] + [one(ours[g, "percent of average wealth", s][c]) for g in names for c in ("deepest", "central", "shallowest")]
                         for s in steps])
    return {"headline": headline + "\n\n" + country["unit_note"], "tenths": ten, "steps": steps_table}


def series(folder, country, top, label):
    """Every year we have, on one basis: the source's tenths, before any debt added to the newest year. Where our estimate covers every year
    (country.json's series_from), it is shown instead."""
    if country.get("series_from") == "estimate":
        return estimated_series(folder, country, top, label)
    tenth = {}
    for r in read(ROOT / "tenths.csv"):
        if r["country"] == folder.name and not r["basis"]:
            tenth.setdefault(r["year"], {})[int(r["tenth"])] = r
    one = country.get("series_top_case")  # where only the latest year's top is fitted, the series keeps to one basis
    richest = {r["year"]: percent(r["share_pct"]) for r in top
               if r["kind"] == "group" and r["unit"] == "adults" and r["name"] == "top 1%"
               and (r["case"] == one if one else r["case"] not in ("low", "list"))}
    rows = [[label(y), number(t[1]["mean"]), percent(t[1]["share_pct"]), percent(sum(float(t[i]["share_pct"]) for i in range(1, 6))),
             percent(t[10]["share_pct"]), richest.get(y, "not measured")] for y, t in sorted(tenth.items())]
    return table(["Year", f"Poorest tenth, {country['currency']} per adult", "its share", "Poorest half", "Richest tenth", "Richest 1%"], rows)


def estimated_series(folder, country, top, label):
    """Our estimate for adults, year by year."""
    ours = {}
    for r in read(folder / "estimate.csv"):
        if r["unit"] == "adults" and r["step"] == "Our estimate":
            ours.setdefault(r["year"], {})[r["measure"], r["group"]] = float(r["central"])
    richest = {r["year"]: percent(r["share_pct"]) for r in top if r["kind"] == "group" and r["unit"] == "adults" and r["name"] == "top 1%"}
    share = "percent of all net wealth"
    rows = [[label(y), number(v["amount", "tenth 1"]), percent(v[share, "tenth 1"]),
             percent(sum(v[share, f"tenth {t}"] for t in range(1, 6))), percent(v[share, "tenth 10"]), richest.get(y, "not measured")]
            for y, v in sorted(ours.items())]
    return table(["Year", f"Poorest tenth, {country['currency']} per adult", "its share", "Poorest half", "Richest tenth", "Richest 1%"], rows)


def wid_trace(folder, country, ours, top, wid, year):
    """How a country's figures become WID's: WID's recipe rebuilt step by step on our records (figures.csv, table WID-recipe), and the parts
    of it beside what WID's own authors publish (the table country.json names)."""
    year = str(country.get("wid_trace_year", year))  # a year for which WID's own figures are not carried forward
    figures = read(folder / "figures.csv")
    rebuilt = [r for r in figures if r["table"] == "WID-recipe" and r["item"] == "share of all net wealth"]
    steps = list(dict.fromkeys(r["breakdown"] for r in rebuilt))
    value = {(r["year"], r["breakdown"], r["group"]): float(r["value"]) for r in rebuilt}
    columns = (("poorest tenth", "Poorest tenth", "p0p10"), ("bottom half", "Poorest half", "p0p50"), ("top 10%", "Richest tenth", "p90p100"),
               ("top 1%", "Richest 1%", "p99p100"), ("top 0.1%", "Richest 0.1%", "p99.9p100"))
    columns = tuple(c for c in columns if (c[2], year) in wid)
    top_share = {r["name"]: r["share_pct"] for r in top
                 if r["kind"] == "group" and r["unit"] == "adults" and r["year"] == year and r["case"] not in ("low", "list")}
    mine = lambda g: float(ours[year, "adults", g, "percent of all net wealth"]["central"])
    headline = {"poorest tenth": mine("tenth 1"), "bottom half": sum(mine(f"tenth {t}") for t in range(1, 6)), "top 10%": mine("tenth 10"),
                "top 1%": top_share["top 1%"], "top 0.1%": top_share["top 0.1%"]}
    rows = [["Our figure"] + [percent(headline[g]) for g, _, _ in columns]]
    chain, extra = (steps[:-1], steps[-1]) if country.get("wid_extra_step", True) else (steps, None)  # the last step can stand apart
    shown = lambda y, step, g: percent(value[y, step, g]) if (y, step, g) in value else "not measured"
    rows += [[step[0].upper() + step[1:]] + [shown(year, step, g) for g, _, _ in columns] for step in chain]
    rows.append([f"**WID, {year}**"] + [f"**{percent(wid[code, year])}**" for _, _, code in columns])
    if extra:
        rows.append([f"The rebuilt figure {extra}"] + [shown(year, extra, g) for g, _, _ in columns])
    by_step = table([f"Share of all net wealth, {year}", *(name for _, name, _ in columns)], rows)

    if country.get("wid_years") is False:  # where the last step is a bound, a year by year table would mislead
        return {"wid-steps": by_step}
    years = sorted({r["year"] for r in rebuilt})
    last = chain[-1]
    picks = [(g, name, code) for g, name, code in columns
             if g in country.get("wid_year_groups", ("poorest tenth", "top 10%", "top 0.1%"))]
    mine_head = country.get("wid_rebuilt_head", "rebuilt")
    by_year = table(["Year", *(head for _, name, _ in picks for head in (f"{name}: {mine_head}", "WID"))],
                    [[y] + [cell for g, _, code in picks for cell in (shown(y, last, g), percent(wid[code, y]))] for y in years])

    theirs = [r for r in figures if r["table"] == country["wid_trace"]]
    if not any(r["breakdown"] == "parts" for r in theirs):
        return {"wid-steps": by_step, "wid-years": by_year}
    parts_year = next(r["year"] for r in theirs if r["breakdown"] == "parts")
    part = lambda name, group, item: float(next(r["value"] for r in figures if r["table"] == name and r["year"] == parts_year
                                                  and r["breakdown"] == "parts" and r["group"] == group and r["item"] == item))
    items = list(dict.fromkeys(r["item"] for r in theirs if r["breakdown"] == "parts"))
    groups = ("bottom half", "top 0.1%")
    parts = [[i[0].upper() + i[1:]] + [percent(part(n, g, i), 2) for g in groups for n in ("WID-recipe", country["wid_trace"])] for i in items]
    codes = {"bottom half": "p0p50", "top 0.1%": "p99.9p100"}
    parts.append(["All"] + [percent(sum(part(n, g, i) for i in items), 2) for g in groups for n in ("WID-recipe", country["wid_trace"])])
    by_part = table([f"Share of all net wealth, {parts_year}", "Poorest half: rebuilt", "Authors' tables", "Richest 0.1%: rebuilt",
                     "Authors' tables"], parts)
    by_part += (f"\n\nWID's current figures for {parts_year} are {percent(wid['p0p50', parts_year], 2)} for the poorest half and "
                f"{percent(wid[codes['top 0.1%'], parts_year], 2)} for the richest 0.1%.")
    return {"wid-steps": by_step, "wid-years": by_year, "wid-parts": by_part}


def wid_imputation(folder, country, wid):
    """Where WID has no data of the country's own: its figure rebuilt from the countries it averages (figures.csv, table WID-imputation)."""
    rows = [r for r in read(folder / "figures.csv") if r["table"] == "WID-imputation"]
    value = {(r["year"], r["breakdown"], r["group"], r["item"]): float(r["value"]) for r in rows}
    groups = (("poorest tenth", "Poorest tenth", "p0p10"), ("bottom half", "Poorest half", "p0p50"), ("top 10%", "Richest tenth", "p90p100"),
              ("top 1%", "Richest 1%", "p99p100"))
    names = {"ZA": "South Africa", "IN": "India", "RU": "Russia", "US": "United States", "ID": "Indonesia", "CN": "China",
             "UY": "Uruguay", "GB": "United Kingdom", "ES": "Spain"}
    out = []
    for year in sorted({r["year"] for r in rows if r["breakdown"] == "weighted average"}):
        line = lambda name: [percent(value[year, name, g, "share of all net wealth"], 2) for g, _, _ in groups]
        steps = table([f"Share of all net wealth, {year}", *(head for _, head, _ in groups)], [
            [f"The weighted average of {number(value[year, 'countries', 'all', 'observed'])} countries"] + line("weighted average"),
            ["With the billionaire correction"] + line("with the billionaire correction"),
            [f"**WID, {year}**"] + [f"**{percent(wid[code, year], 2)}**" for _, _, code in groups],
            ["The same average without South Africa"] + line("without South Africa"),
            ["Without South Africa or India"] + line("without South Africa or India")])
        countries = [r["group"] for r in rows if r["year"] == year and r["breakdown"] == "weight"]
        weights = table([f"Largest weights, {year}", "Weight", *(head for _, head, _ in groups)], [
            [names.get(c, c), percent(value[year, "weight", c, "weight"])]
            + [percent(value[year, "country", c, g], 2) for g, _, _ in groups] for c in countries])
        out += [steps, weights]
    return "\n\n".join(out)


def blocks(folder):
    """{block name: markdown} for one country."""
    country = json.load(open(folder / "country.json", encoding="utf-8"))
    cur = country["currency"]
    estimate, top, sources = read(folder / "estimate.csv"), read(folder / "top.csv"), read(folder / "sources.csv")
    wid = {(r["group"], r["year"]): float(r["share_pct"]) for r in read(ROOT / "wid.csv") if r["country"] == folder.name}
    year = max(r["year"] for r in estimate)
    # the latest year WID's own figures are fit to compare; WID may also end before our figures do
    wid_year = str(country.get("wid_year", min(year, max((y for _, y in wid), default=year))))
    label = lambda y: f"{int(y) - 1}-{str(y)[2:]}" if country.get("fiscal_years") else str(y)
    if country.get("coverage") == "bottom":
        return {**bottom(country, estimate, wid, year, wid_year, label), **common(folder, country, top, sources, year, label)}
    ours = {(r["year"], r["unit"], r["group"], r["measure"]): r for r in estimate if r["step"] == "Our estimate"}
    share = lambda group, unit="adults", y=year: float(ours[y, unit, group, "percent of all net wealth"]["central"])
    mean = lambda group, unit="adults", case="central": float(ours[year, unit, group, "amount"][case])
    tenths = [f"tenth {t}" for t in range(1, 11)]

    def shown(name, y):
        r = ours[y, "adults", name, "percent of all net wealth"]
        low, high = percent(r["deepest"]), percent(r["shallowest"])
        span = f" ({low} to {high})" if low != high else ""
        return percent(r["central"]) + span

    years = [year] + ([wid_year] if wid_year != year and (wid_year, "adults", "tenth 1", "percent of all net wealth") in ours else [])
    richest_1 = {r["year"]: percent(r["share_pct"]) for r in top
                 if r["kind"] == "group" and r["unit"] == "adults" and r["name"] == "top 1%" and r["case"] not in ("low", "list")}
    headline = table(["Share of all net wealth", *(f"Ours, {label(y)}" for y in years), f"WID, {wid_year}"], [
        ["Poorest tenth", *(shown("tenth 1", y) for y in years), percent(wid["p0p10", wid_year])],
        ["Second tenth", *(shown("tenth 2", y) for y in years), percent(wid["p10p20", wid_year])],
        ["Poorest half", *(percent(sum(share(g, y=y) for g in tenths[:5])) for y in years), percent(wid["p0p50", wid_year])],
        ["Richest tenth", *(percent(share("tenth 10", y=y)) for y in years), percent(wid["p90p100", wid_year])],
        ["Richest 1%", *(richest_1[y] for y in years), percent(wid["p99p100", wid_year])]])
    headline += "\n\n" + country.get("unit_note", "WID counts adults with a couple's wealth split equally. Ours splits a household's wealth among all its "
                                        "adults. Ranges are deep to shallow.")

    span = lambda deep, shallow: f"{number(deep)} to {number(shallow)}" if deep != shallow else ""
    ten = table(["Tenth of adults", f"{cur} per adult", "Range", "Share of all net wealth"],
                [[g.split()[1], number(mean(g)), span(mean(g, case="deepest"), mean(g, case="shallowest")), percent(share(g))] for g in tenths])

    unit_rows = [[name, percent(share("tenth 1", unit)), percent(sum(share(g, unit) for g in tenths[:5])), percent(share("tenth 10", unit))]
                 for unit, name in {**UNITS, **country.get("unit_names", {})}.items() if (year, unit, "tenth 1", "percent of all net wealth") in ours]
    unit_rows.append([f"WID, {wid_year}", percent(wid["p0p10", wid_year]), percent(wid["p0p50", wid_year]), percent(wid["p90p100", wid_year])])
    units = table(["Share of all net wealth", "Poorest tenth", "Poorest half", "Richest tenth"], unit_rows)

    steps = [r for r in estimate if r["year"] == year and r["unit"] == "adults" and r["measure"] == "amount" and r["group"] in tenths[:2]]
    names = [s for s in dict.fromkeys(r["step"] for r in steps)]
    by = {(r["step"], r["group"]): r for r in steps}
    signed = lambda s, v: ("+" if s not in (names[0], "Our estimate") and float(v) > 0 else "") + number(v)
    steps_table = table([f"{cur} per adult", "Poorest tenth: deep", "central", "shallow", "Second tenth: deep", "central", "shallow"],
                        [[s] + [signed(s, by[s, g][c]) for g in tenths[:2] for c in ("deepest", "central", "shallowest")] for s in names])

    made = {"headline": headline, "tenths": ten, "units": units, "steps": steps_table, **common(folder, country, top, sources, year, label)}
    if country.get("series"):
        made["series"] = series(folder, country, top, label)
    if country.get("wid_trace"):
        made.update(wid_trace(folder, country, ours, top, wid, year))
    if country.get("wid_imputation"):
        made["wid-imputation"] = wid_imputation(folder, country, wid)
    return made


def render(folder, text):
    """The README with every marked block rewritten."""
    made = blocks(folder)
    for name, body in made.items():
        pattern = re.compile(rf"(<!-- begin:{name} -->\n).*?(<!-- end:{name} -->)", re.S)
        if not pattern.search(text):
            raise SystemExit(f"{folder.name}/README.md has no block named {name}")
        text = pattern.sub(lambda m: m.group(1) + body + "\n" + m.group(2), text)
    return text


def converted():
    return sorted(p.parent for p in ROOT.glob("*/country.json"))


def main(names):
    for folder in [ROOT / n for n in names] or converted():
        path = folder / "README.md"
        path.write_text(render(folder, path.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        print("wrote", path.relative_to(ROOT.parent))


if __name__ == "__main__":
    main(sys.argv[1:])
