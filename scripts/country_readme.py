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


def year_label(year):
    return f"{int(year) - 1}-{str(year)[2:]}"


def blocks(folder):
    """{block name: markdown} for one country."""
    country = json.load(open(folder / "country.json", encoding="utf-8"))
    cur = country["currency"]
    estimate, top, sources = read(folder / "estimate.csv"), read(folder / "top.csv"), read(folder / "sources.csv")
    wid = {(r["group"], r["year"]): float(r["share_pct"]) for r in read(ROOT / "wid.csv") if r["country"] == folder.name}
    year = max(r["year"] for r in estimate)
    ours = {(r["unit"], r["group"], r["measure"]): r for r in estimate if r["year"] == year and r["step"] == "Our estimate"}
    share = lambda group, unit="adults": float(ours[unit, group, "percent of all net wealth"]["central"])
    mean = lambda group, unit="adults", case="central": float(ours[unit, group, "rupees"][case])
    tenths = [f"tenth {t}" for t in range(1, 11)]
    group = {r["name"]: r for r in top if r["year"] == year and r["kind"] == "group"}

    def shares(name):
        r = ours["adults", name, "percent of all net wealth"]
        return f"{percent(r['central'])} ({percent(r['deepest'])} to {percent(r['shallowest'])})"

    headline = table(["Share of all net wealth", f"Ours, {year_label(year)}", "WID, 2025"], [
        ["Poorest tenth", shares("tenth 1"), percent(wid["p0p10", "2025"])],
        ["Second tenth", shares("tenth 2"), percent(wid["p10p20", "2025"])],
        ["Poorest half", percent(sum(share(g) for g in tenths[:5])), percent(wid["p0p50", "2025"])],
        ["Richest tenth", percent(share("tenth 10")), percent(wid["p90p100", "2025"])],
        ["Richest 1%", percent(group["top 1%"]["share_pct"]), percent(wid["p99p100", "2025"])]])
    headline += "\n\nWID counts adults with a couple's wealth split equally. Ours splits a household's wealth among all its adults. Ranges are deep to shallow."

    ten = table(["Tenth of adults", f"{cur} per adult", "Range", "Share of all net wealth"],
                [[g.split()[1], number(mean(g)), f"{number(mean(g, case='deepest'))} to {number(mean(g, case='shallowest'))}", percent(share(g))]
                 for g in tenths])

    named = {"top 10%": "Richest 10%", "top 1%": "Richest 1%", "top 0.1%": "Richest 0.1%", "top 0.01%": "Richest 0.01%"}
    groups = table(["Group of adults", "Share of all net wealth", f"Begins at, {cur} per adult", "Survey records"],
                   [[named[k], percent(r["share_pct"]) if r["share_pct"] else "not measured",
                     number(r["begins_at_rupees"]) if r["begins_at_rupees"] else "not measured", number(r["records"])] for k, r in group.items()])
    lines = {(r["name"], r["case"]): r for r in top if r["year"] == year and r["kind"] == "amount" and r["unit"] == "households"}
    amounts = table([f"Households above, {cur}", "Households", "Wealth in excess of it, trillion", "Low case: households", "Survey records"],
                    [[number(name), number(r["units_above"]), number(float(r["excess_rupees"]) / 1e12, 1),
                      number(lines[name, "low"]["units_above"]) if (name, "low") in lines else "", number(r["records"])]
                     for (name, case), r in lines.items() if case == "central"])
    declared = [r for r in top if r["case"] == "declared"]
    above = ("\n\nAmounts are counted by household, the survey's own unit; a tax would set its own. The low case leaves out homes the records give no "
             "value for. An amount with fewer than 30 records above it is left out.")
    if declared:
        d = declared[0]
        above += (f"\n\n**Tax returns show far less.** {number(d['units_above'])} individuals declared more than {cur} "
                  f"{number(float(d['name']) / 1e9)} billion ({d['evidence']}, January 2025).")

    unit_rows = []
    for label, unit in (("Households", "households"), ("Adults, household split among all", "adults"),
                        ("Adults, split between head and spouse only", "adults, couples only")):
        unit_rows.append([label, percent(share("tenth 1", unit)), percent(sum(share(g, unit) for g in tenths[:5])), percent(share("tenth 10", unit))])
    unit_rows.append(["WID", percent(wid["p0p10", "2025"]), percent(wid["p0p50", "2025"]), percent(wid["p90p100", "2025"])])
    units = table(["Share of all net wealth", "Poorest tenth", "Poorest half", "Richest tenth"], unit_rows)

    steps = [r for r in estimate if r["year"] == year and r["unit"] == "adults" and r["measure"] == "rupees" and r["group"] in tenths[:2]]
    names = [s for s in dict.fromkeys(r["step"] for r in steps)]
    by = {(r["step"], r["group"]): r for r in steps}
    signed = lambda s, v: ("+" if s not in ("Records as counted", "Our estimate") and float(v) > 0 else "") + number(v)
    steps_table = table([f"{cur} per adult", "Poorest tenth: deep", "central", "shallow", "Second tenth: deep", "central", "shallow"],
                        [[s] + [signed(s, by[s, g][c]) for g in tenths[:2] for c in ("deepest", "central", "shallowest")] for s in names])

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
    return {"headline": headline, "tenths": ten, "top": groups + "\n\n" + amounts + above, "units": units, "steps": steps_table, "grade": grade,
            "counted": counted, "gaps": gaps, "sources": used + "\n\n" + under}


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
