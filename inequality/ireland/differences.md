# Ireland: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | Survey 2023 | Our central estimate | WID 2023 |
|---|---|---|---|
| Poorest tenth, average | -EUR 14,600 per household | -EUR 17,100 per household | -EUR 191,100 per adult |
| Second tenth, average | +EUR 9,700 | +EUR 5,700 | -EUR 9,000 |
| Richest tenth, share of all wealth | 50% | not estimated | 66% |

The survey's figures are the Central Statistics Office's, and its **debts come from the Central Bank's Central Credit Register**: they are not
what people said they owed.

## 1. WID's figure cannot be right

**Confirmed.** WID puts even the tenth-poorest adult (percentile 9-10) at -EUR 49,700 in 2023, and the poorest tenth at -EUR 191,100 on
average, -EUR 244,800 in 2025. In the survey, with registered debts, 5.5% of households are below zero and the tenth percentile is **above**
zero (+EUR 2,440). Only 4.4% of the poorest tenth own their home.

## 2. Traced: homes appear to be valued without their land

**Likely.**

- WID's Irish series is Blanchet and Martinez-Toledano's: the household survey (2013 and 2018), each part multiplied to match a national
  total; housing, business and financial assets less debts; wealth split among household members.
- The official stock of Irish dwellings **leaves land out**: EUR 257bn in 2018 (Central Statistics Office). The survey's homes, which include
  the land they stand on, come to about EUR 537bn. **0.48 of the value.**
- Their paper takes Ireland's wealth totals from a working paper by Daly and Morgan (2021), **which we have not read**. (An earlier version
  of this file said the totals came from the statistics office; that is the paper's source for investment flows, not for totals.)
- Mortgages are counted in full. A household whose home is worth what it owes appears to own half a home and owe all of it.

**Traced, in simulated households** (`wid_trace.csv`, `../../scripts/wid_trace.py`), with homes scaled to that published total, nothing
fitted:

| Percentile of adults, as a multiple of the average adult | WID 2018 | Homes without land (x0.48) | Homes x0.50 (fitted) | Homes at market value |
|---|---|---|---|---|
| 0-1 | -2.27 | -2.12 | -2.01 | -0.75 |
| 1-2 | -0.86 | -1.05 | -0.98 | -0.27 |
| 2-3 | -0.62 | -0.78 | -0.72 | -0.16 |
| 3-4 | -0.55 | -0.61 | -0.56 | -0.11 |
| 4-5 | -0.46 | -0.50 | -0.46 | -0.07 |
| 5-6 | -0.38 | -0.42 | -0.38 | -0.05 |
| 6-7 | -0.30 | -0.35 | -0.31 | -0.04 |
| 7-8 | -0.25 | -0.29 | -0.26 | -0.03 |
| 8-9 | -0.21 | -0.25 | -0.22 | -0.02 |
| 9-10 | -0.16 | -0.21 | -0.18 | -0.01 |
| **Poorest tenth** | **-0.607** | **-0.657** | **-0.607** | **-0.152** |

With the loan-to-value spread exactly as the survey prints it, homes without land give **-0.59** and homes at market value **-0.13**, which
is the survey's own figure for 2018.

- Debts need almost no scaling here (x1.11), so they are not the cause, unlike in Greece.
- The simulated households match the 2018 survey closely (`wid_scaling.csv`): poorest tenth -EUR 41,300 (published -43,500), poorest fifth
  -EUR 18,200 (-15,600), 10th percentile EUR 700 (400), 9.2% below zero (7.9%). To get there the loan-to-value spread is set a little wider
  than printed.

**Unknown:** whether the file WID loads follows the paper exactly; its public code reads it from the team's own drive.

## 3. After 2018 it is the same shape, stretched

**Confirmed.** WID's data-quality column for Ireland is 3 for 2013-2018 and 0 after. The poorest tenth's share stays between -6.1% and -6.2%.
From 2018 to 2025 its figure grew 57% deeper (-EUR 155,600 to -244,800) as average wealth rose, while household loans in the ECB's accounts
fell (EUR 156bn at the end of 2018, 134bn at the end of 2023).

## Other countries

The same test across the other survey countries (`../wid_homes.md`) finds homes cut like this in Poland and perhaps Estonia, not elsewhere.

## To check

- Daly and Morgan (2021): what their dwellings figure counts.
