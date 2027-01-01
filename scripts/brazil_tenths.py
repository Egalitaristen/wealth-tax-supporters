"""Brazil per adult, with its top, from inequality/brazil/figures.csv (the model rows written by scripts/pof_tenths.py from IBGE's records and the
central bank's loan file).

The household budget survey behind the model barely reaches the very rich and counts no business of one's own, so scripts/modelled_top.py
replaces the richest 1% with a tail that ends in the people of the Forbes Brasil list.

Run: python scripts/brazil_tenths.py     rewrites inequality/brazil/estimate.csv and top.csv and Brazil's rows of inequality/adjustments.csv
"""
from modelled_top import ESTIMATE_FIELDS, LIST, TOP_FIELDS, FittedTop

# range item -> (the model cases behind it, whether it rests on a source or an assumption, links, note)
IBGE = "https://ftp.ibge.gov.br/Orcamentos_Familiares/Pesquisa_de_Orcamentos_Familiares_2024_2025/Microdados/"
RANGES = (
    ("Homes and vehicles valued higher or lower", ("homes and vehicles worth more", "homes and vehicles worth less"), "assumption",
     f"{IBGE}|https://www.moneytimes.com.br/aluguel-residencial-desacelera-mas-ainda-acumula-alta-acima-da-inflacao-aponta-fipezap-igdl/",
     "A home is worth twelve months of its estimated rent divided by a rental yield of 5.9% (8% and 5% at the ends); a vehicle, the yearly tax "
     "paid on it divided by 3% (4% and 2.5%)"),
    ("Bank debt shared out by income instead", ("bank debt shared by income",), "assumption",
     "https://www.bcb.gov.br/pda/desig/scrdata_2025.zip|https://gabriel-zucman.eu/files/PalomoEtal2025.pdf",
     "We give each income band's bank debt to the households in it that record repaying. Palomo and others spread it over everyone in the band "
     "by income; that is the other end. It barely moves the poorest tenth and puts far more debt on the second"),
    ("Only the overdue debts banks report", ("only overdue debts banks report",), "sources",
     "https://www.contabeis.com.br/noticias/73656/brasil-registra-77-milhoes-de-inadimplentes-maior-numero-da-historia/|"
     "https://www.correiobraziliense.com.br/economia/2025/06/7176674-inadimplencia-atinge-77-milhoes-de-brasileiros-segundo-serasa.html",
     "The central figure counts everything on the credit bureau Serasa's records, BRL 465bn owed by 77 million people in May 2025 (press "
     "reports). The other end counts only the BRL 164bn that banks class as in default"),
    ("Tenants twice as often in default", ("tenants twice as often in default",), "assumption", "",
     "We draw the people in default evenly among adults. The other end makes tenants and people in lent homes twice as likely as owners, with "
     "the same number in default"))
TOP = FittedTop(
    country="brazil", year=2025, table="POF-2025", list_table="Forbes-Brasil-2025", list_year=2025, list_from=1e9,
    evidence="budget survey model",
    lines=(500_000, 1_000_000, 2_000_000, 5_000_000, 10_000_000, 50_000_000, 100_000_000, 500_000_000, 1_000_000_000),
    ranges=RANGES, list_label=LIST,
    list_note="The 300 people and families of the August 2025 Forbes Brasil list, BRL 2.0tn at 30 June 2025; the budget survey does not reach them",
    fitted_note="The richest 1% of adults replaced by a Pareto curve that starts where the model's does and has as many households above BRL 1bn "
                "as the list; it stands for the fortunes between the survey and the list",
    list_url="https://timesbrasil.com.br/brasil/forbes-ranking-lista-os-dez-maiores-bilionarios-do-brasil-em-2025-veja-quem-sao/")
results, adjustment_rows, read_figures = TOP.results, TOP.adjustment_rows, TOP.read_figures

if __name__ == "__main__":
    TOP.write()
