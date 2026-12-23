# Wealth Inequality Database (preliminary)

Net wealth by tenth of households, with negative wealth left in. Page: `/wealth-inequality`.

| File | What |
|---|---|
| `tenths.csv` | Published figures: one row per country, year and tenth. Written by `python scripts/fetch_inequality.py`; do not edit by hand. |
| `countries.json` | What each source is and counts. |
| `adjustments.csv` | Debts a source does not record, by tenth: a low, central and high total and share. `basis` says whether it is sourced or an assumption. |

## Rules

1. Negative wealth is never netted away or set to zero.
2. Only the detail that exists is drawn: ten published figures are ten bars.
3. A published figure is shown as published. Our estimate is a separate figure with its steps listed.
4. An assumption is marked as one, with a low and a high case. Replacing assumptions with evidence is the main work ahead.

## Estimate

`estimate = published total for the tenth - sum(total of a missing debt x share owed by the tenth)`, divided by the tenth's households.
The tenths are not re-sorted after the debts are added. Corrections go both ways: assets a source leaves out (cars in the Netherlands)
belong here too once there is something to base them on.

## Sources and terms

The published figures belong to the statistics offices named in `countries.json` and carry their terms. Statistics Iceland's terms have not been checked yet.
