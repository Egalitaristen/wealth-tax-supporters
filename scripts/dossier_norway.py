"""Every household wealth breakdown Statistics Norway publishes that we use, all years, into inequality/norway/figures.csv.

One row per published number, with the table it came from. The one sum made here is the number of people aged 20 and over (table 07459).
"""
import csv
import itertools
import json
import time
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "norway" / "figures.csv"
API = "https://data.ssb.no/api/v0/en/table/"
FIELDS = ["table", "year", "breakdown", "group", "item", "measure", "value"]

# table: (what it is broken down by, {variable code: values to keep by their English text, None for all})
TABLES = {
    "10318": ("wealth decile", {}),
    "14975": ("wealth quartile", {"Hushaldstype": ["All households"], "Inntektsgruppe": ["All"]}),
    "10315": ("all households", {}),
    "10316": ("household type", {}),
    "10317": ("age of main earner", {}),
    "10319": ("income decile", {}),
    "10320": ("net wealth size class", {"Region": ["The whole country"]}),
    "14975 types": ("household type", {"Inntektsgruppe": ["All"], "InntFormueKomp": ["Estimated net wealth"],
                                       "ContentsCode": ["Total number of households", "Median for all (NOK)", "Average for all (NOK)"]}),
    "08532": ("taxable wealth size class", {}),
    "10333": ("persons with wealth tax", {"Region": ["The whole country"]}),
    "07459": ("population", {"Region": ["The whole country"]}),
}
GROUPS = {"Desiler", "Formuesgruppe", "Hushaldstype", "AlderHovedinn", "DesilSamlaInntekt", "Nettoform", "BruttoFormue2"}
ITEMS = {"FormueHush", "InntFormueKomp"}


def get(url, query=None):
    request = urllib.request.Request(url, json.dumps(query).encode() if query else None, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=90) as r:
        answer = json.load(r)
    time.sleep(1)  # the office limits how fast a client may ask
    return answer


def read(name, breakdown, keep):
    table = name.split()[0]
    meta = get(API + table)
    query = []
    if table == "07459":  # people aged 20 and over, both sexes together
        keep = {**keep, "Alder": [t for v in meta["variables"] if v["code"] == "Alder"
                                  for code, t in zip(v["values"], v["valueTexts"]) if int(code[:3]) >= 20]}
    for v in meta["variables"]:
        wanted = keep.get(v["code"])
        values = [value for value, text in zip(v["values"], v["valueTexts"]) if wanted is None or text.strip() in wanted]
        assert values, (table, v["code"], wanted)
        query.append({"code": v["code"], "selection": {"filter": "item", "values": values}})
    data = get(API + table, {"query": query, "response": {"format": "json-stat2"}})
    labels = []
    for d in data["id"]:
        category = data["dimension"][d]["category"]
        labels.append([category["label"][k].strip() for k, _ in sorted(category["index"].items(), key=lambda x: x[1])])
    cells = [(dict(zip(data["id"], combo)), value) for combo, value in zip(itertools.product(*labels), data["value"]) if value is not None]
    if table == "07459":
        for year in dict.fromkeys(cell["Tid"] for cell, _ in cells):
            yield dict(table=table, year=year, breakdown=breakdown, group="aged 20 and over", item="Persons", measure="Persons on 1 January",
                       value=sum(value for cell, value in cells if cell["Tid"] == year))
        return
    for cell, value in cells:
        if name == "14975 types":
            yield dict(table=table, year=cell["Tid"], breakdown=f"household type, {cell['Formuesgruppe']}", group=cell["Hushaldstype"],
                       item="Estimated net wealth", measure=cell["ContentsCode"], value=value)
            continue
        own = "Formuesgruppe" if table == "14975" else next((d for d in cell if d in GROUPS), None)
        group = cell[own] if own else "All households"
        item = next((cell[d] for d in cell if d in ITEMS), "")
        measure = cell.get("ContentsCode", "")
        if table in ("08532", "10333"):
            item = "Taxable net wealth"
        if not item:  # tables 10316 and 10317 name the item in the measure: "Bank deposits (NOK)"
            item = "Estimated net wealth"
            if table in ("10316", "10317"):
                item, measure = measure.rsplit(" (", 1)[0], "(" + measure.rsplit(" (", 1)[1] if " (" in measure else "Number"
        yield dict(table=table, year=cell["Tid"], breakdown=breakdown, group=group, item=item, measure=measure, value=value)


def main():
    rows = [row for name, (breakdown, keep) in TABLES.items() for row in read(name, breakdown, keep)]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT}")


if __name__ == "__main__":
    main()
