"""Chile per adult, with its top, from inequality/chile/figures.csv (filled by scripts/efh_tenths.py from the central bank's survey records).

Added to the records, each our own step:
1. The two poorest tenths: half of their fixed-income savings is taken out as voluntary pension savings (none to all), and half of each kind of
   debt the survey misses is added (none to all).
2. The billionaires on the Forbes list, whom no household survey reaches, and the fortunes between the survey and the list, as a fitted curve
   that takes the place of the survey's richest 1%. The survey alone and the survey with only the billionaires added are kept beside it.
The list, the curve and the rows of the files are worked out in scripts/survey_top.py, shared with Mexico.

Run: python scripts/chile_tenths.py     rewrites inequality/chile/estimate.csv and top.csv and Chile's rows of inequality/adjustments.csv
"""
from survey_top import ESTIMATE_FIELDS, TOP_FIELDS, UNITS, SurveyTop  # noqa: F401

LINES = (100_000_000, 200_000_000, 500_000_000, 1_000_000_000, 2_000_000_000, 5_000_000_000, 10_000_000_000, 50_000_000_000, 100_000_000_000)
LIST_ONLY = 5_000_000_000  # from this line up the survey may have too few records, so the billionaires alone are shown, as a floor
PENSION, HOME, OTHER = "Voluntary pension savings and savings insurance", "Home loans the survey misses", "Other debt the survey misses"
SURVEY = "https://www.bcentral.cl/areas/encuestas-economicas/encuesta-financiera-de-hogares"
BIS = "https://data.bis.org/topics/TOTAL_CREDIT/BIS,WS_TC,2.0/Q.CL.H.A.M.XDC.A"
BANKS = "https://si3.bcentral.cl/Siete/ES/Siete/Cuadro/CAP_DYB/MN_ESTAD_MON55/EM_CDEU_BI_A"


def value(v, year, breakdown, group, item, measure):
    return v.get((f"EFH-{year}", year, breakdown, group, item, measure))


def dollar(v, year):
    return v["SII-dollar", year, "all", "all", "pesos per US dollar, annual average", "peso"]


def the_list(v, year, unit):
    """(units, pesos) of the billionaires: each entry on the list counts as two adults."""
    entries = v["Forbes-list", year, "list", "all", "families", "number"]
    return entries * (2 if unit == "adults" else 1), v["Forbes-list", year, "list", "all", "net worth", "USD"] * dollar(v, year)


def billion(v, year, unit):
    return 1e9 * dollar(v, year) / (2 if unit == "adults" else 1)


def adjustments(v, year, unit="adults"):
    """What the estimate takes off the two poorest tenths, as rows of adjustments.csv in CLP billion."""
    one = UNITS[unit]
    each = value(v, year, "all", "all", unit, "number") / 10
    lent = v["BIS-TC", year, "all", "all", "credit to households and NPISHs, 30 September", "million peso"]
    banks = v["BCCh-loans", year, "all", "all", "bank home loans, September", "million peso"]
    reported = {item: value(v, year, "all", "all", f"{unit}, {item}", "million peso") for item in ("home loans", "other debts")}
    gaps = {HOME: (banks, "home loans"), OTHER: (lent - banks, "other debts")}
    out = []
    for t in (1, 2):
        group = f"tenth {t}"
        fixed = round(value(v, year, f"{one} tenth", group, "fixed-income savings", "peso") * each / 1e9, 2)
        out.append(["chile", year, PENSION, t, 0, round(fixed / 2, 2), fixed, 1, 1, 1, "assumption", SURVEY,
                    "Voluntary pension savings and insurance with savings sit inside fixed-income savings, with deposits and bonds, and are not "
                    "published apart. Our assumption: none, half or all of the tenth's fixed-income savings"])
        for label, (theirs, kind) in gaps.items():
            share = round(value(v, year, f"{one} tenth", group, f"share of {kind}", "percent") / 100, 4)
            gap = round(max(0.0, theirs - reported[kind]) / 1000, 2)
            what = "Banks' home loans" if label == HOME else "All household credit less banks' home loans"
            missing = "none is missing" if not gap else f"we give the tenth the same part of the gap as it holds of what is reported, {share:.1%}: none, half or all of it"
            out.append(["chile", year, label, t, 0, round(gap / 2, 2), gap, share, share, share, "sources", f"{SURVEY}|{BIS}|{BANKS}",
                        f"{what} stood at CLP {theirs / 1e6:.1f}tn in September {year}; the survey's households report "
                        f"{reported[kind] / 1e6:.1f}tn. So {missing}"])
    return out


TOP = SurveyTop(country="chile", prefix="EFH", lines=LINES, list_only=LIST_ONLY, items=(PENSION, HOME, OTHER), the_list=the_list, billion=billion,
                adjustments=adjustments)
results, adjustment_rows, read_figures, fitted = TOP.results, TOP.adjustment_rows, TOP.read_figures, TOP.fitted

if __name__ == "__main__":
    TOP.write()
