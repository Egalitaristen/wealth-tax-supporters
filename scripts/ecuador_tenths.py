"""Ecuador per adult, with its top, from inequality/ecuador/figures.csv (the model rows written by scripts/enighur_tenths.py from INEC's records,
the banking totals and the cooperative supervisor's deposit table).

No Ecuadorian is on Forbes' list, but the 2016 levy on wealth left a register of who declared how much. The household survey behind the model
barely reaches the very rich and the model counts no business of one's own, so scripts/modelled_top.py replaces the richest 1% with a tail that
ends in the register's fortunes over USD 10 million. The register's own counts are kept beside it, as declared.

Run: python scripts/ecuador_tenths.py     rewrites inequality/ecuador/estimate.csv and top.csv and Ecuador's rows of inequality/adjustments.csv
"""
from modelled_top import ESTIMATE_FIELDS, TOP_FIELDS, FittedTop

ENIGHUR = "https://www.ecuadorencifras.gob.ec/encuesta-nacional-de-ingresos-y-gastos-de-los-hogares-urbanos-y-rurales/"
BCE = "https://contenido.bce.fin.ec/documentos/PublicacionesNotas/Presentacion_Dic25.pdf"
SEPS = "https://www.seps.gob.ec/wp-content/uploads/Estudio-de-caracterizacio%CC%81n-socios-SFPS.pdf"
LIST_URL = "https://periodismodeinvestigacion.com/?p=8633"
# range item -> (the model cases behind it, whether it rests on a source or an assumption, links, note)
RANGES = (
    ("Homes valued higher or lower", ("homes worth more", "homes worth less"), "assumption", ENIGHUR,
     "A home is a year of the rent its owner says they would pay, times 17.4; the ends move every home and further property a quarter up or down"),
    ("Land priced higher or lower, or farm land left out", ("land dearer", "land cheaper", "farm land left out"), "assumption", ENIGHUR,
     "Each plot counts at the middle price paid, USD 12,000; the ends take the lower and upper quarter prices, or drop farm land"),
    ("Vehicles valued higher or lower", ("vehicles worth more", "vehicles worth less"), "assumption", ENIGHUR,
     "A vehicle is the middle price paid for its kind less a tenth a year; the ends are two fifths more and three tenths less"),
    ("Debts shared out differently",
     ("debts follow income alone", "debt sizes follow repayments closely", "debt sizes more uneven", "more people borrow",
      "debts limited to one year of income", "debts limited to four years of income", "home loans only where the household says so"),
     "assumption", BCE,
     "National loan totals follow the repayments and loans households report, up to two years of income. The ends size them by income, make "
     "sizes more even or uneven, add borrowers, move the limit, or give home loans only to those who say they pay one"),
    ("Which loans count", ("microcredit counted", "social security personal loans left out"), "assumption", BCE,
     "Microcredit is left out with the businesses it funds, and the social security bank's personal loans are in. The ends count microcredit, or "
     "drop those loans, which are secured on severance funds we do not count"),
    ("Savings shared by account answers, not deposit sizes", ("savings shared by account answers",), "assumption", SEPS,
     "Individuals' deposits are spread as cooperative deposit accounts are by size, each adult with an account holding at most one. The other end "
     "shares them among those adults by income with a wide random spread"),
    ("People's share of bank deposits", ("people hold less of bank deposits", "people hold more of bank deposits"), "assumption", BCE,
     "No split of bank deposits into people's and firms' was found. The central figure gives people half; the ends give them 35% and 65%"),
    ("Rented homes held by fewer or more",
     ("rented homes only as reported", "rented homes all with those who report property", "rented homes spread wider"), "assumption", ENIGHUR,
     "Rented and lent homes are someone's wealth, and households report only about half of them. The rest goes to a tenth of other households. "
     "The ends add none, give all to those reporting property, or spread it over a quarter"))
REGISTER_LINES = (1_000_000, 10_000_000, 20_000_000, 40_000_000, 100_000_000)


def measured(v):
    """The 2016 levy's register of who declared how much, as rows of top.csv: net wealth held in Ecuador on 1 January 2016, as declared."""
    rows = []
    for line in REGISTER_LINES:
        people, held = (v["Register-2016", 2016, "", f"above {line}", item] for item in ("people", "net wealth declared"))
        rows.append(dict(year=2016, unit="individuals, declared to the 2016 levy", kind="amount", name=str(line), case="central",
                         units_above=round(people), excess=round(held * 1e6 - line * people), share_pct="", begins_at="", records="",
                         evidence="register of the levy's returns"))
    return rows


TOP = FittedTop(
    country="ecuador", year=2025, table="ENIGHUR-2025", list_table="Register-2016", list_year=2016,
    list_from=10e6,  # the register's people above this are the list
    per_entry=1,  # the register counts people, not families
    evidence="household survey model",
    lines=(50_000, 100_000, 200_000, 500_000, 1_000_000, 2_000_000, 5_000_000, 10_000_000),
    ranges=RANGES, list_label="Declared fortunes over USD 10 million", list_name="2016 levy register",
    list_note="The 185 people who declared more than USD 10m held in Ecuador for the 2016 levy on wealth, USD 5.0bn; nine years old and at tax "
              "values; the survey does not reach them",
    fitted_note="The richest 1% of adults replaced by a Pareto curve that starts where the model's does and has as many adults above USD 10m "
                "as the register; it stands for the fortunes between the survey and those",
    list_url=LIST_URL, measured=measured, measured_tables=("Register-2016",))
results, adjustment_rows, read_figures = TOP.results, TOP.adjustment_rows, TOP.read_figures

if __name__ == "__main__":
    TOP.write()
