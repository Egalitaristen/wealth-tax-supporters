"""Mexico per adult, with its top, from inequality/mexico/figures.csv (filled by scripts/dossier_mexico.py from INEGI's records).

Added to the records, each our own step:
1. The billionaires on the Forbes list, whom no household survey reaches: each family as two adults, at the list's value.
2. The fortunes between the survey and the list, which no source counts: a Pareto tail, fitted so that it starts where the survey's richest 1%
   starts and has as many adults above a billion dollars as the list, takes the place of the survey's richest 1%. This is our figure. The survey
   alone and the survey with only the billionaires added are kept beside it.
3. Debt the survey misses, balances far above the amount lent, and unpaid tax, for the two poorest tenths.

The list, the tail and the rows of the files are worked out in scripts/survey_top.py, shared with Chile.

Run: python scripts/mexico_tenths.py     rewrites inequality/mexico/estimate.csv and top.csv and Mexico's rows of inequality/adjustments.csv
"""
from survey_top import ESTIMATE_FIELDS, TOP_FIELDS, UNITS, SurveyTop, tail  # noqa: F401  (tail is used by other scripts too)

LINES = (500_000, 1_000_000, 5_000_000, 10_000_000, 50_000_000, 100_000_000, 500_000_000, 1_000_000_000, 5_000_000_000)
LIST_ONLY = 500_000_000  # from this line up the survey has too few records, so the billionaires alone are shown, as a floor
SLIPS, DEBT, TAX = "Loan balances far above the amount lent", "Debt the survey misses", "Unpaid tax"


def survey(v, year, breakdown, group, item, measure):
    return v.get((f"ENFIH-{year}", year, breakdown, group, item, measure))


def the_list(v, year, unit):
    """(units, pesos) of the billionaires: a family counts as two adults."""
    families = v["Forbes-list", year, "list", "all", "families", "number"]
    pesos = v["Forbes-list", year, "list", "all", "net worth", "USD"] * v["FRED", year, "all", "all", "pesos per US dollar, over the fieldwork", "peso"]
    return families * (2 if unit == "adults" else 1), pesos


def billion(v, year, unit):
    return 1e9 * v["FRED", year, "all", "all", "pesos per US dollar, over the fieldwork", "peso"] / (2 if unit == "adults" else 1)


def adjustments(v, year, unit="adults"):
    """What the estimate takes off the two poorest tenths, as rows of adjustments.csv in MXN billion."""
    one = UNITS[unit]
    each = survey(v, year, "all", "all", f"{unit}", "number") / 10
    quarter = "30 September" if year == 2019 else "31 March"
    lenders = v["BIS-TC", year, "all", "all", f"credit to households and NPISHs, {quarter}", "million peso"]
    gap = (lenders - survey(v, year, "all", "all", f"{unit}, debts to lenders", "million peso")) / 1000
    records = f"https://www.inegi.org.mx/programas/enfih/{year}/"
    bis = "https://data.bis.org/topics/TOTAL_CREDIT/BIS,WS_TC,2.0/Q.MX.H.A.M.XDC.A"
    out = []
    for t in (1, 2):
        group = f"tenth {t}"
        share = round(survey(v, year, f"{one} tenth", group, "share of debts to lenders", "percent") / 100, 4)
        slip = round((survey(v, year, f"{one} tenth", group, "net worth", "peso")
                      - survey(v, year, f"{one} tenth, loans as reported", group, "net worth", "peso")) * each / 1e9, 2)
        if slip >= 0.1:
            out.append(["mexico", year, SLIPS, t, 0, 0, slip, 1, 1, 1, "assumption", records,
                        "Where a balance is more than ten times what was lent we take it for a slip and use the amount lent; the deepest case "
                        "keeps the balances as reported"])
        out.append(["mexico", year, DEBT, t, 0, round(gap / 2, 2), round(gap, 2), share, share, share, "sources", f"{records}|{bis}",
                    f"Lenders had MXN {lenders / 1e6:.1f}tn of household credit out (BIS, {quarter} {year}); the survey's households report "
                    f"{(lenders / 1000 - gap) / 1000:.1f}tn owed to lenders. The {'poorest' if t == 1 else 'second'} tenth of {unit} holds "
                    f"{share:.1%} of that, and we give it the same part of the gap: none, half or all of it"])
        if year == 2023:
            part = v["SAT-debtors", year, "all", "all", "of which owed by individuals, end 2023", "million peso"] / v[
                "SAT-debtors", year, "all", "all", "unpaid tax on record, end 2023", "million peso"]
            owed = v["SAT-portfolio", year, "all", "all", "unpaid tax classed collectible, March 2023", "million peso"] * part / 1000
            out.append(["mexico", year, TAX, t, 0, round(owed / 2, 2), round(owed, 2), 0.1, 0.1, 0.1, "sources",
                        "https://vanguardia.com.mx/dinero/deudas-al-sat-alcanzan-un-record-casi-dos-billones-de-pesos-YF7766526|"
                        "https://expansion.mx/economia/2024/03/23/contribuyentes-deben-2-3-bdp-al-sat",
                        "Unpaid tax the tax office classes as collectible (March 2023), of which individuals' part (end 2023); every "
                        f"{one} gets the average"])
    return out


TOP = SurveyTop(country="mexico", prefix="ENFIH", lines=LINES, list_only=LIST_ONLY, items=(SLIPS, DEBT, TAX), the_list=the_list,
                billion=billion, adjustments=adjustments)
results, adjustment_rows, read_figures, fitted = TOP.results, TOP.adjustment_rows, TOP.read_figures, TOP.fitted

if __name__ == "__main__":
    TOP.write()
