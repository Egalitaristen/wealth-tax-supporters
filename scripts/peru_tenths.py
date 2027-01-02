"""Peru per adult, with its top, from inequality/peru/figures.csv (the model rows written by scripts/enaho_tenths.py from INEI's records and the
banking supervisor's deposit table).

The household survey behind the model barely reaches the very rich and the model counts no business of one's own, so scripts/modelled_top.py
replaces the richest 1% with a tail that ends in the Forbes list.

Run: python scripts/peru_tenths.py     rewrites inequality/peru/estimate.csv and top.csv and Peru's rows of inequality/adjustments.csv
"""
from modelled_top import ESTIMATE_FIELDS, LIST, TOP_FIELDS, FittedTop

SBS = "https://www.sbs.gob.pe/app/stats_net/stats/EstadisticaSistemaFinancieroResultados.aspx?c="
ENAHO = "https://proyectos.inei.gob.pe/microdatos/"
LIST_URL = "https://forbes.pe/editors-pick/2025-04-01/listado-forbes-eduardo-hochschild-es-el-peruano-mas-rico-del-mundo-en-2025"
# range item -> (the model cases behind it, whether it rests on a source or an assumption, links, note)
RANGES = (
    ("Homes valued higher or lower", ("homes worth more", "homes worth less"), "assumption",
     "https://www.bcrp.gob.pe/docs/Publicaciones/Notas-Estudios/2025/nota-de-estudios-88-2025.pdf",
     "A home is the rent its owner says it would fetch, times 16.7; the ends move every home a quarter up or down"),
    ("Vehicles and animals valued higher or lower", ("vehicles and animals worth more", "vehicles and animals worth less"), "assumption", ENAHO,
     "A vehicle is what was paid for it less a tenth a year, an animal the typical sale price; the ends are two fifths more and three tenths less"),
    ("Debts shared out differently",
     ("debts follow income alone", "debt sizes more even", "debt sizes more uneven", "only those who say they borrow"), "assumption",
     f"{SBS}B-230803",
     "Borrowers are the adults who report a loan or card and others up to the number banks count; debts follow income and what the household "
     "owns, very unevenly. The ends size them by income alone, make sizes more even or uneven, or keep to those who say they borrow"),
    ("Savings shared by account answers, not deposit sizes", ("savings shared by account answers",), "assumption", f"{SBS}B-2321",
     "Individuals' deposits are spread as commercial banks' individual accounts are by size, each adult holding at most one of each kind, "
     "those who report an account first. The other end shares them among reporters by income with a wide random spread"),
    ("Commercial banks' deposits only", ("commercial banks' deposits only",), "sources",
     "https://larepublica.pe/economia/2025/11/07/cajas-municipales-piden-al-congreso-aprobar-ley-que-refuerza-su-autonomia-y-preserve-la-competencia-con-los-bancos-hnews-459263",
     "The central figure adds the PEN 33bn at municipal savings banks to commercial banks' individual deposits. The other end leaves it out"),
    ("Rented homes held by fewer or more", ("rented homes all with those who receive rent", "rented homes spread wider"), "assumption", ENAHO,
     "Rented and lent homes are someone's wealth. Those who receive rent hold what it implies; the rest goes to a tenth of other households. "
     "The ends give it all to those receiving rent, or spread it over a quarter"))

TOP = FittedTop(
    country="peru", year=2025, table="ENAHO-2025", list_table="Forbes-2025", list_year=2025,
    list_from=1e9 * 3.47,  # the list is of billionaires in dollars, at the model's rate
    evidence="household survey model",
    lines=(100e3, 200e3, 500e3, 1e6, 2e6, 5e6, 10e6, 50e6, 100e6),
    ranges=RANGES, list_label=LIST,
    list_note="The one Peruvian on Forbes' 2025 list, USD 2.4bn, at September 2025's rate; the survey does not reach them",
    fitted_note="The richest 1% of adults replaced by a Pareto curve that starts where the model's does and has as many households above USD "
                "1bn as the list; it stands for the fortunes between the survey and the list",
    list_url=LIST_URL)
results, adjustment_rows, read_figures = TOP.results, TOP.adjustment_rows, TOP.read_figures

if __name__ == "__main__":
    TOP.write()
