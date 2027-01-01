"""Argentina per adult, with its top, from inequality/argentina/figures.csv (the model rows written by scripts/eph_tenths.py from INDEC's
records, the central bank's figures and the wealth-tax statistics).

The household survey behind the model barely reaches the very rich and the model counts no business of one's own, so scripts/modelled_top.py
replaces the richest 1% with a tail that ends in the people of the Forbes Argentina list.

Run: python scripts/argentina_tenths.py     rewrites inequality/argentina/estimate.csv and top.csv and Argentina's rows of inequality/adjustments.csv
"""
from modelled_top import ESTIMATE_FIELDS, TOP_FIELDS, FittedTop

BCRA = "https://www.bcra.gob.ar/"
INCLUSION = f"{BCRA}publicaciones/informe-de-inclusion-financiera-primer-semestre-2026/"
AMNESTY = "https://dtortarolo.github.io/WebPage/LondonoTortarolo_ArgentinaAmnesty_v6.pdf"
TAX = "https://contenidos.afip.gob.ar/institucional/estudios/archivos/estadisticasTributarias/Estadisticas-Tributarias-2024.zip"
LIST_URL = "https://www.forbesargentina.com/rankings/50-mas-ricos-argentina"
# range item -> (the model cases behind it, whether it rests on a source or an assumption, links, note)
RANGES = (
    ("Homes and vehicles valued higher or lower", ("homes and vehicles worth more", "homes and vehicles worth less"), "assumption",
     "https://reporte24.com.ar/2026/10/09/comprar-una-vivienda-en-argentina-cuanto-cuesta-y-que-lugar-ocupa-el-credito-hipotecario/|"
     "https://mercado.com.ar/ladrillos-y-proyectos/zonaprop-los-alquileres-en-el-gba-subieron-mas-de-10-en-2026-y-la-venta-acumulo-alzas-de-hasta-15",
     "A home is its number of rooms turned into square metres, times the local asking price less a tenth; the ends move every home and vehicle "
     "up or down a quarter"),
    ("Debts shared out differently", ("borrowing answers ignored", "debt sizes more even", "debt sizes more uneven"), "assumption",
     "https://www.elobservador.com/argentina/economia/la-mora-se-duplico-menos-dos-anos-casi-6-millones-argentinos-tienen-deudas-impagas-n6055143|"
     + INCLUSION,
     "Borrowers are drawn at the central bank's share for their kind of income, more often in households that say they borrow, with debts as "
     "uneven as the debtors' register shows. The ends ignore the answers or make sizes more even or more uneven"),
    ("Only banks' loans", ("banks' loans only",), "sources",
     f"{BCRA}archivos/Pdfs/PublicacionesEstadisticas/informes/informe-proveedores-no-financieros-credito-junio-2026.pdf",
     "The central figure adds the ARS 13.9tn lent by fintech, card issuers and shops to the ARS 70.3tn owed to banks. The other end leaves it out"),
    ("Savings shared by income, not by deposit sizes", ("savings shared by income",), "assumption",
     f"{BCRA}archivos/Pdfs/PublicacionesEstadisticas/traser_val.xlsm|{INCLUSION}",
     "ARS 115.6tn of savings is spread as individuals' bank deposits are by size, assuming each adult holds at most one account of each kind, "
     "the largest together. The other end shares it by household income squared, which is far less concentrated"),
    ("Holdings abroad halved, spread wider or as declared",
     ("half the holdings abroad", "holdings abroad spread wider", "holdings abroad as declared"), "assumption",
     f"https://www.indec.gob.ar/uploads/informesdeprensa/bal_12_2616B6832B36.pdf|{AMNESTY}|{TAX}",
     "About USD 390bn held outside local banks goes half to the richest 0.1% of households, a quarter to the next 0.9%, 18% to the next 9% and "
     "7% to the next 40%. The ends count half of it, give the richest 0.1% only a quarter, or share it as declared foreign assets are on "
     "wealth-tax returns (74% to the richest 0.1%)"))

TOP = FittedTop(
    country="argentina", year=2026, table="EPH-2026T2", list_table="Forbes-Argentina-2024", list_year=2024,
    list_from=420e6 * 1482,  # the smallest entry, at the model's rate
    evidence="household survey model",
    lines=(100e6, 200e6, 500e6, 1e9, 2e9, 5e9, 10e9, 50e9, 100e9, 500e9),
    ranges=RANGES, list_label="People on the Forbes list",
    list_note="The 50 people and families of the Forbes Argentina list of December 2024, almost USD 78bn valued in late October 2024, at June "
              "2026's rate; the model does not reach them",
    fitted_note="The richest 1% of adults replaced by a Pareto curve that starts where the model's does and has as many households above USD 420m "
                "as the list; it stands for the fortunes between the model and the list",
    list_url=LIST_URL)
results, adjustment_rows, read_figures = TOP.results, TOP.adjustment_rows, TOP.read_figures

if __name__ == "__main__":
    TOP.write()
