"""Spain's household wealth breakdowns into inequality/spain/figures.csv, and our estimate into estimate.csv.

Read: the Bank of Spain's published results of its household finance survey (EFF, every wave 2002-2024, CSV) and the ECB's
distributional wealth accounts for Spain (CSV). The survey file is exported from https://app.bde.es/efs_www/download with all rows
selected, so a folder holding it as `eff_data.csv` must be given; `dwa_es.csv` is read from the same folder if it is there.
"""
import csv
import io
import sys
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "inequality" / "spain"
DWA = "https://data-api.ecb.europa.eu/service/data/DWA/Q.ES........?startPeriod=2024-Q3&endPeriod=2024-Q4&format=csvdata"
FIELDS = ["table", "year", "group", "item", "measure", "value"]
NET_GROUPS, ALL = "PERCENTIL DE RIQUEZA NETA", "TODOS LOS HOGARES"
KEPT = ("RIQUEZA", "DEUDA", "POBLACION")


def eff(text):
    for r in csv.DictReader(io.StringIO(text)):
        wealth_groups = r["desglose"] == NET_GROUPS and r["ola"] == "2024" and r["concepto"] in KEPT
        history = r["desglose"] == ALL and r["elemento"] == "RIQUEZA NETA"
        current = r["desglose"] == ALL and r["ola"] == "2024" and r["concepto"] in KEPT
        if (wealth_groups or history or current) and r["valor"]:
            yield dict(table="EFF", year=int(r["ola"]), group=r["categoria"], item=r["elemento"],
                       measure=f'{r["estadistico"]} ({r["unidadMedida"].replace(" ()", "")})', value=round(float(r["valor"]), 4))


def accounts(text):
    for r in csv.DictReader(io.StringIO(text)):
        if r["OBS_VALUE"] and r["UNIT_MEASURE"] in ("EUR", "EUR_R_NH", "PT", "EUR_T"):
            yield dict(table="ECB DWA", year=r["TIME_PERIOD"], group=r["DWA_GRP"], item=f'{r["INSTR_ASSET"]} {r["ACCOUNT_ENTRY"]}',
                       measure=r["UNIT_MEASURE"], value=round(float(r["OBS_VALUE"]), 2))


def estimate(figures):
    f = {(r["group"], r["item"], r["measure"].split(" (")[0]): r["value"] for r in figures if r["table"] == "EFF" and r["year"] == 2024}
    mean = lambda group, item: f[(group, item, "MEDIA")] * 1000
    low = "Menor de 25"
    vehicles = mean(low, "AUTOMOVILES Y OTROS VEHICULOS")
    removed = mean(low, "JOYAS, OBRAS DE ARTE, ANTIGUEDADES") + mean(low, "PLANES DE PENSIONES Y SEGUROS DE VIDA DE INVERSION O MIXTOS")
    unsecured = ["CREDITO PERSONAL", "DEUDAS DE TARJETAS DE CREDITO", "OTRAS DEUDAS SIN GARANTIA REAL", "OTRAS DEUDAS CON GARANTIA REAL"]
    owed = {g: sum(mean(g, item) for item in unsecured) for g in (low, "Entre 25 y 50")}
    survey_half = sum(owed.values()) / 2
    loans = [-r["value"] * 1000 for r in figures
             if r["table"] == "ECB DWA" and r["year"] == "2024-Q4" and r["group"] == "B50" and r["item"] == "F4X L" and r["measure"] == "EUR_R_NH"]
    gap = loans[0] - survey_half
    proportional = gap * owed[low] / survey_half
    # the poorest tenth: the Bank publishes its share of all net wealth
    tenth = f[(ALL, "RIQUEZA NETA", "INDICE DE CONCENTRACION DEL BOTTOM 10%")] / 100 * mean(ALL, "RIQUEZA NETA") * 10
    groups = {"poorest tenth": (tenth, (0.4 * vehicles, 0.7 * vehicles, vehicles)),
              "poorest quarter": (mean(low, "RIQUEZA NETA"), (vehicles, vehicles, vehicles))}
    debt = (max(gap, proportional), min(gap, proportional), 0)  # deepest, central, shallowest
    for group, (published, cars) in groups.items():
        steps = [("Published by the Bank of Spain", (published,) * 3), ("Vehicles added", cars), ("Valuables and pensions removed", (-removed,) * 3),
                 ("Debt the survey misses", tuple(-d for d in debt))]
        steps.append(("Our estimate", tuple(sum(values[i] for _, values in steps) for i in range(3))))
        for step, (deep, central, shallow) in steps:
            yield dict(year=2024, group=group, step=step, deepest=round(deep, -2) or 0, central=round(central, -2) or 0,
                       shallowest=round(shallow, -2) or 0)
    print(f"accounts {loans[0]:.0f}, survey {survey_half:.0f}, gap {gap:.0f}, proportional {proportional:.0f} per household")


def write(name, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written to {OUT / name}")


def main():
    folder = Path(sys.argv[1])
    saved = folder / "dwa_es.csv"
    if saved.exists():
        dwa = saved.read_text(encoding="utf-8")
    else:
        with urllib.request.urlopen(urllib.request.Request(DWA, headers={"User-Agent": "household-wealth-fetch/1.0"}), timeout=180) as r:
            dwa = r.read().decode("utf-8")
    figures = list(eff((folder / "eff_data.csv").read_text(encoding="utf-8-sig"))) + list(accounts(dwa))
    OUT.mkdir(parents=True, exist_ok=True)
    write("figures.csv", [{k: r[k] for k in FIELDS} for r in figures])
    write("estimate.csv", list(estimate(figures)))


if __name__ == "__main__":
    main()
