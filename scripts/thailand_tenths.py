"""Thailand per adult, with its top, from inequality/thailand/figures.csv (the model rows written by scripts/ses_tenths.py from published results,
lenders' totals, the credit bureau's borrowers and the deposit insurer's table).

The model rests on a survey that barely reaches the very rich, so scripts/modelled_top.py replaces the richest 1% with a tail that ends in the
people of Forbes' list of Thailand's 50 richest.

Run: python scripts/thailand_tenths.py     rewrites inequality/thailand/estimate.csv and top.csv and Thailand's rows of inequality/adjustments.csv
"""
from modelled_top import ESTIMATE_FIELDS, TOP_FIELDS, FittedTop

NSO = "https://www.nso.go.th/nsoweb/storage/survey_detail/2026/20260505141117_55523.pdf"
BOT = "https://isranews.org/article/isranews-news/146210-bot-Household-debt-Q4-68-news-2.html"
ADR = "https://www.adb.org/sites/default/files/publication/575101/adr-vol37no1-3-debt-delinquency-life-cycle.pdf"
BOT38 = "https://www.kaohooninternational.com/economics/563971"
DPA = "https://www.dpa.or.th/protected-deposits-report/deposit-protection-report-december2024"
KJSS = "https://so04.tci-thaijo.org/index.php/kjss/article/view/269488"
LIST_URL = "https://www.nationthailand.com/business/economy/40052094"
# range item -> (the model cases behind it, whether it rests on a source or an assumption, links, note)
RANGES = (
    ("Homes and property worth more or less", ("homes and property worth more", "homes and property worth less"), "assumption", NSO,
     "Values are what owners told the survey; the ends move every home, business property and plot a quarter up or down"),
    ("Vehicles and gold", ("vehicles worth more", "vehicles worth less", "gold, jewellery and money lent counted"), "assumption", NSO,
     "The ends count vehicles two fifths more or three tenths less, or add the gold, jewellery and money lent the survey records as one figure"),
    ("Lenders' debt the survey misses", ("survey debts only", "business loans left out"), "sources", BOT,
     "Lenders count THB 16.4tn of household debt, households report under a quarter of it. The ends count only what households report, or "
     "leave out loans for business"),
    ("Who borrows", ("fewer borrowers", "more borrowers", "debts only with households that report them",
                     "as many households report debt as in 2021"), "assumption", BOT38,
     "38% of the population has a formal loan. The ends take 30% or 45%, or give the missing debt only to the 42% of households that report "
     "any, or start from the share that did in 2021"),
    ("How unevenly debts fall", ("debt less concentrated", "debt more concentrated", "alike borrowers owe more alike",
                                 "alike borrowers owe more unalike", "all missing debt follows what households own"), "assumption", ADR,
     "The tenth of borrowers owing most owed 62% of formal debt in 2016, and debts follow what a household owns. The ends take 52% or 72%, "
     "let borrowers with the same holdings owe more or less alike, or let personal loans follow holdings as property loans do"),
    ("Deposits and firms' share of them", ("people hold less of deposits", "people hold more of deposits", "firms hold the largest deposits",
                                            "firms hold deposits of every size", "deposits topped up by the survey's figures"),
     "assumption", DPA,
     "People are taken to hold half of all deposits, spread as depositors are by size. The ends give them 35% or 65%, let firms hold the "
     "largest balances or some of every size, or add what the survey lacks by what households report"),
    ("Adults in each household, and the asset shares", ("the same adults in every household", "asset shares of 2019"), "assumption", KJSS,
     "Households by tenth of assets had the 2021 survey's number of people. The ends give every household the same number of adults, or take "
     "the assets' spread of 2019"))

TOP = FittedTop(
    country="thailand", year=2025, table="SES-model", list_table="Forbes-2025", list_year=2025,
    list_from=420e6 * 32.4,  # the smallest of the 50, in baht at the list's rate
    evidence="model from published results",
    lines=(1e6, 2e6, 5e6, 10e6, 20e6, 50e6, 100e6, 500e6, 1e9, 5e9),
    ranges=RANGES, list_label="Thailand's 50 richest on the Forbes list",
    list_note="The 50 on Forbes' 2025 list, USD 170.5bn, at THB 32.4 a dollar; the survey does not reach them",
    fitted_note="The richest 1% of adults replaced by a Pareto curve that starts where the model's does and has as many households above the "
                "smallest of the 50 as the list; it stands for the fortunes between the model and the list",
    list_url=LIST_URL)
results, adjustment_rows, read_figures = TOP.results, TOP.adjustment_rows, TOP.read_figures

if __name__ == "__main__":
    TOP.write()
