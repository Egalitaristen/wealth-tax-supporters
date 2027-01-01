# Wealth Inequality Database (preliminary)

Net wealth by tenth of households, with negative wealth left in. Page: `/wealth-inequality`.

| File | What |
|---|---|
| `tenths.csv` | One row per country, year, tenth and basis (the households column counts the country's units: households, families or adults): published figures, and for the US our tabulation of the Survey of Consumer Finances (`basis=narrow` leaves out cars and retirement accounts). Written by `python scripts/fetch_inequality.py`; do not edit by hand. |
| `standard_basis.csv` | What to take out of each tenth to match the standard (pensions, life insurance, collectibles), where the source gives it by tenth. Written by `python scripts/standard_basis.py`. |
| `tenth_limits.csv` | What each survey country's poorest tenth can average, from the fifth's mean and the 10th and 20th percentiles. Written by `fetch_hfcs.py`. |
| `fifths.csv` | The euro-area survey by country in fifths (ECB HFCS), written by `python scripts/fetch_hfcs.py` (needs pymupdf). |
| `tops.csv`, `lines.csv` | The top groups and wealth above set sums, written by `python scripts/fetch_tops.py`; the US has the Forbes 400 added. |
| `countries.json` | What each source is and counts, for the countries not yet in the new layout. |
| `<country>/country.json`, `README.md`, `estimate.csv`, `top.csv`, `sources.csv`, `figures.csv` | The new folder layout (see `PLAN.md`), so far Canada, Kenya, Norway, Pakistan and Switzerland. `scripts/country_readme.py` writes the README's tables; `scripts/check_inequality.py` checks the folder. |
| `datasets.csv` | Every primary dataset a converted country rests on: what it measures and misses, years, access and terms. |
| `wid.csv` | WID's figures for converted countries. |
| `wid_homes.md`, `wid_homes.csv`, `wid_homes_inputs.csv` | Whether WID's recipe needs home values cut, country by country (`scripts/wid_homes.py`). |
| `arrears.csv`, `arrears.md` | Unpaid tax and social security by country, and what counting it would do. Every European estimate and the US one count it by one rule (`scripts/arrears_step.py`). |
| `sole_traders.csv`, `sole_traders.md` | Sole traders' business loans inside the debt the survey misses, taken out at the shallow end of each range (`scripts/sole_trader_step.py`). |
| `wid_bottom.csv` | For each country here, how much of its distribution WID takes from data (its technical note 2026/14) and the share it gives the poorest tenth. Shown on the page. |
| `europe.json` | The countries without all ten tenths whose estimate of the bottom groups is shown from their own file (`<country>/estimate.csv`): European ones in euros, others in their own currency. A converted one has its entry in its own `country.json` (`"coverage": "bottom"`). |
| `adjustments.csv` | Debts a source does not record, by tenth: a low, central and high total and share. `basis` says whether it is sourced or an assumption. |

## Rules

1. Negative wealth is never netted away or set to zero.
2. Only the detail that exists is drawn: ten published figures are ten bars.
3. A published figure is shown as published. Our estimate is a separate figure with its steps listed.
4. Each step names its sources and says how the figure follows from them, with a low, central and high case. A figure with no source is marked as an assumption.

## Estimate

`estimate = published total for the tenth - sum(total of a missing debt x share owed by the tenth)`, divided by the tenth's households. A missing
asset (cars) is a row with a negative total.
The tenths are not re-sorted after the debts are added. Corrections go both ways: assets a source leaves out (cars in the Netherlands)
belong here too once there is something to base them on.

## Sources and terms

The published figures belong to the statistics offices named in `countries.json` and carry their terms. Statistics Iceland's terms have not been checked yet.
