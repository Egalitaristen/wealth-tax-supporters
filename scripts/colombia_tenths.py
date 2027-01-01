"""Colombia per adult, with its top, from inequality/colombia/figures.csv (the model rows written by scripts/ecv_tenths.py from DANE's records,
the financial supervisor's deposit brackets and the tax agency's statistics).

The household survey behind the model barely reaches the very rich and the model counts no business of one's own, so scripts/modelled_top.py
replaces the richest 1% with a tail that ends in the people of the Forbes list. The wealth tax's own counts are kept beside it, as measured.

Run: python scripts/colombia_tenths.py     rewrites inequality/colombia/estimate.csv and top.csv and Colombia's rows of inequality/adjustments.csv
"""
from modelled_top import ESTIMATE_FIELDS, LIST, TOP_FIELDS, FittedTop

ECV = "https://microdatos.dane.gov.co/index.php/catalog/905"
CREDIT = "https://data.bis.org/topics/TOTAL_CREDIT/BIS,WS_TC,2.0/Q.CO.H.A.M.XDC.A"
DEPOSITS = "https://www.superfinanciera.gov.co/10115682"
LIST_URL = "https://forbes.co/2025/04/11/editors-picks/los-mas-ricos-de-colombia-2025-por-primera-vez-hay-un-empate-en-el-primer-lugar/"
# range item -> (the model cases behind it, whether it rests on a source or an assumption, links, note)
RANGES = (
    ("Homes valued higher or lower", ("homes worth more", "homes worth less"), "assumption", ECV,
     "A home is what its owner says they would sell it for at the least; the ends move every home a fifth up or down"),
    ("Cars and motorcycles valued higher or lower", ("vehicles worth more", "vehicles worth less"), "assumption", ECV,
     "The survey says who has them, not what they are worth. We take COP 45 million for a car and 5 million for a motorcycle, more for richer "
     "households; the ends are half as much again and a third less"),
    ("Debts shared out differently",
     ("credit reaches all alike", "debt sizes more even", "debt sizes more uneven", "debts follow income alone"), "assumption",
     f"https://www.bancadelasoportunidades.gov.co/publicaciones/reporte-de-inclusion-financiera-2025|{CREDIT}",
     "Borrowers are drawn at the national share of adults, richer and urban ones more often; debts follow income and what the household owns, "
     "very unevenly. The ends size them by income alone, give everyone the same chance, or make sizes more even or more uneven"),
    ("Only lenders under supervision", ("supervised lenders only",), "sources",
     "https://www.banrep.gov.co/es/publicaciones-investigaciones/reporte-estabilidad-financiera/recuadro-2-primer-semestre-2026",
     "The central figure counts all household credit, COP 459tn. The other end takes the 83% owed to lenders the financial supervisor watches"),
    ("Deposits placed by income, or firms' share placed differently",
     ("savings shared by income", "firms hold the largest deposits", "firms hold deposits in every bracket"), "assumption", DEPOSITS,
     "COP 246tn of individuals' savings and term deposits is spread as deposits are by size, each adult holding at most one of each kind. The "
     "brackets mix people and firms; we take the midpoint of two ways of placing the firms' money. The ends take each way alone, or share the "
     "total by income"),
    ("Rented homes held by fewer or more", ("rented homes all with those who report rent", "rented homes spread wider"), "assumption", ECV,
     "Rented and lent homes are someone's wealth. Those who report rent hold what it implies; the rest, most of it, goes to a tenth of other "
     "households. The ends give it all to those reporting rent, or spread it over a quarter"))
UVT, UVT_LINES = 49_799, (72_000, 122_000, 239_000)  # the wealth tax's brackets, in tax units of 2025


def measured(v):
    """The wealth tax's own counts of people above its brackets, as rows of top.csv: net wealth at tax values on 1 January 2025."""
    rows = []
    for units in UVT_LINES:
        line = units * UVT
        people, held = (v["DIAN-wealth-tax-2025", 2025, "", f"above {line}", item] for item in ("returns", "net wealth declared"))
        rows.append(dict(year=2025, unit="individuals, taxable values", kind="amount", name=str(line), case="central", units_above=round(people),
                         excess=round(held * 1e9 - line * people), share_pct="", begins_at="", records="", evidence="wealth-tax returns"))
    return rows


TOP = FittedTop(
    country="colombia", year=2025, table="ECV-2025", list_table="Forbes-2025", list_year=2025,
    list_from=1e9 * 3901.29,  # the list is of billionaires in dollars, at the model's rate
    evidence="household survey model",
    lines=(100e6, 200e6, 500e6, 1e9, 2e9, 5e9, 10e9, 50e9, 100e9, 500e9),
    ranges=RANGES, list_label=LIST,
    list_note="The six Colombians on Forbes' 2025 list, USD 38.1bn valued on 7 March 2025, at September 2025's rate; the survey does not reach "
              "them",
    fitted_note="The richest 1% of adults replaced by a Pareto curve that starts where the model's does and has as many households above USD "
                "1bn as the list; it stands for the fortunes between the survey and the list",
    list_url=LIST_URL, measured=measured, measured_tables=("DIAN-wealth-tax-2025",))
results, adjustment_rows, read_figures = TOP.results, TOP.adjustment_rows, TOP.read_figures

if __name__ == "__main__":
    TOP.write()
