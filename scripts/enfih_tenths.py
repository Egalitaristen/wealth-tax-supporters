"""Mexico's household balance sheets from INEGI's public records of its household finance survey (ENFIH), 2019 and 2023, on our standard.
scripts/dossier_mexico.py tabulates them.

The records are not in this repository. Download "enfih_2023_bdi_csv.zip" and "enfih_2019_bdi_csv.zip" from INEGI's ENFIH pages and unpack them
into folders named 2023 and 2019. Source: INEGI, ENFIH 2019 and 2023. The tabulation and everything built on it are ours, not INEGI's. Needs pandas.

Net worth is what INEGI's household summary holds, on our standard: the main home, other property, businesses, farm and work equipment and
animals, vehicles, and money in accounts, funds and informal savings; less every debt. Retirement accounts (Afore), savings life insurance and
household goods are left out (kept as columns of their own). INEGI has already filled in missing answers.

One correction: where a loan's balance is more than SLIP times the amount that was lent, we take it for a slip of the pen and use the amount
lent. Net worth with those balances as reported is kept too, for the deep end of the range.
"""
import site
import sys
from pathlib import Path

sys.path.append(site.getusersitepackages())
import pandas as pd  # noqa: E402

ASSETS = {"main home": ("VAL_VPAL",), "other property": ("VAL_VSEC",), "businesses": ("VAL_NGCIO",),
          "work equipment and animals": ("VAL_BPROD",), "vehicles": ("VAL_VEHIC",),
          "savings": ("V_CTACHQS", "V_NOMPEN", "V_CTAGOB", "V_PRVINVR", "V_OTROAF", "V_AHINTER")}
DEBTS = {"main home loans": ("MNTO_VPAL",), "other property loans": ("MNTO_VSEC",), "card debt": ("MTO_TCRD",),
         "payroll and personal loans": ("MTO_NMPE",), "vehicle loans": ("MTO_AUMO",), "other debts": ("MTO_REST",)}
LEFT_OUT = {"retirement accounts": ("V_AFORE",), "savings life insurance": ("V_SEGVID",), "household goods": ("VAL_MENAJE",)}
NOT_ASKED = {2019: ("V_AHINTER",)}  # internet accounts came with the 2023 questionnaire
SLIP = 10  # a balance this many times the amount lent cannot be right
# (table, balance, amount lent, debt column): every loan for which the survey asks both
LOANS = [("TVIVIENDA", "P4_33", "P4_19", "main home loans"), ("TVIVIENDA", "P4_42", "P4_39", "main home loans"),
         ("TVIVIENDA", "P4_54", "P4_52", "other debts"), *(("TVIVIENDA", f"P4_46_{i}", f"P4_44_{i}", "other debts") for i in range(1, 5)),
         ("TPROPIEDAD", "P5_16", "P5_14", "other property loans"), ("TAUTO", "P7_12", "P7_8", "vehicle loans"),
         ("TMOTO", "P7_21", "P7_17", "vehicle loans"), ("TUNICO", "P6_17", "P6_14", "other debts"),
         ("TCOMPARTE", "P6_7B", "P6_7A", "other debts"), *(("TMODULO", f"P8_4_{i}", f"P8_3_{i}", "other debts") for i in range(1, 6))]
UNKNOWN = {999888, 999999, 9999888, 9999999, 99999888, 99999999, 999999888, 999999999}  # "no answer" and "don't know"


def read(folder, name):
    path = folder / f"{name}.csv"
    with open(path, "rb") as f:
        marked = f.read(3) == b"\xef\xbb\xbf"  # the 2019 files start with a byte-order mark
    return pd.read_csv(path, dtype=str, encoding="utf-8-sig" if marked else "latin-1", encoding_errors="replace")


def number(frame, column):
    return pd.to_numeric(frame[column], errors="coerce").fillna(0)


def amounts(frame, columns):
    """The sum of some answers, leaving out the codes for no answer."""
    total = pd.Series(0.0, index=frame.index)
    for column in columns:
        if column in frame:
            value = number(frame, column)
            total += value.where(~value.isin(UNKNOWN), 0)
    return total


def household_table(folder, year):
    c = read(folder, "TCONCENTRADORA")
    keys = [k for k in ("UPM", "FOLIO", "VIV_SEL", "HOGAR") if k in c]
    key = lambda frame, names: list(zip(*(frame[n].str.strip().str.lstrip("0") for n in names)))
    home = key(c, keys)
    out = pd.DataFrame({"weight": number(c, "FAC_HOG").astype(float)})
    for name, columns in {**ASSETS, **DEBTS, **LEFT_OUT}.items():
        for column in columns:
            if column not in c and column not in NOT_ASKED.get(year, ()):
                raise SystemExit(f"{year}: {column} is missing")
        out[name] = sum((number(c, col) for col in columns if col in c), pd.Series(0.0, index=c.index))
    out["inegi"] = number(c, "RIQ_NET")
    # already inside savings; kept apart because INEGI's own total of financial assets does not hold them
    out["internet accounts"] = number(c, "V_AHINTER") if "V_AHINTER" in c else 0.0
    out["any debt"] = number(c, "SIN_DEUDA") == 0  # these two as INEGI publishes them, debts without an amount included
    out["any asset"] = (number(c, "CACVO_FIN") == 1) | (number(c, "CACVO_NOFN") == 1)

    checks = {"all debts": out[list(DEBTS)].sum(axis=1) - number(c, "MTO_CTOT"),
              "non-financial assets": out[[*ASSETS][:5] + ["household goods"]].sum(axis=1) - number(c, "VAL_NOFIN")}
    for name, gap in checks.items():
        if (gap.abs() > 1.5).any():
            raise SystemExit(f"{year}: {name} do not add up to INEGI's own column")

    tables = {}

    def per_household(name, held):
        """Sum an amount on a table's rows to households, and check that no row is lost on the way."""
        frame = tables[name]
        level = keys[:-1] if name == "TVIVIENDA" else keys
        by_key = held[held > 0].groupby(pd.Series(key(frame, level), index=frame.index)[held > 0]).sum()
        if level == keys:
            matched = pd.Series(home, index=c.index).map(by_key).fillna(0)
        else:  # a dwelling's loans belong to the household that holds the dwelling
            owner = number(c, "H_PPAL") == 1
            matched = pd.Series([k[:-1] for k in home], index=c.index).map(by_key).fillna(0).where(owner, 0)
        weight = number(frame, "FACTOR" if "FACTOR" in frame else "FAC_VIV")
        found, expected = float((matched * out.weight).sum()), float((held * weight).sum())
        if abs(found - expected) > 0.005 * max(expected, 1):
            raise SystemExit(f"{year}: {name} amounts matched to households come to {found:,.0f}, the records hold {expected:,.0f}")
        return matched

    # Balances that cannot be right
    out["balances set aside"] = 0.0
    private = pd.Series(0.0, index=c.index)
    excess = {}
    for name, balance, lent, debt in LOANS:
        if name not in tables:
            tables[name] = read(folder, name)
        frame = tables[name]
        if balance not in frame or lent not in frame:
            continue
        owed, given = amounts(frame, [balance]), amounts(frame, [lent])
        over = (owed - given).where((given > 0) & (owed > SLIP * given), 0)
        if (over > 0).any():
            excess[name, balance] = per_household(name, over)
            out[debt] -= excess[name, balance]
            out["balances set aside"] += excess[name, balance]
    if (out[list(DEBTS)] < -1.5).any().any():
        raise SystemExit(f"{year}: more was set aside than the household owes")
    out["net"] = out[list(ASSETS)].sum(axis=1) - out[list(DEBTS)].sum(axis=1)
    out["net as reported"] = out.net - out["balances set aside"]

    # Owed to people and suppliers rather than to lenders, so not in any lender's books
    for name, columns in (("TMODULO", [f"P8_4_{i}" for i in range(1, 6)]),
                          ("TUNICO", ["P6_25"] if year == 2023 else []),  # supplier credit, a balance only in 2023
                          ("TVIVIENDA", [f"P4_46_{i}" for i in range(1, 5)])):
        if columns:
            private += per_household(name, amounts(tables[name], columns))
            private -= sum((v for (table, column), v in excess.items() if table == name and column in columns), pd.Series(0.0, index=c.index))
    out["debt to people and suppliers"] = private
    if (private - out[list(DEBTS)].sum(axis=1) > 1.5).any():
        raise SystemExit(f"{year}: a household owes people more than it owes in all")
    return out
