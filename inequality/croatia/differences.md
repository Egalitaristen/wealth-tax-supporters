# Croatia: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | Survey 2023 | WID 2025 | WID 2017 |
|---|---|---|---|
| Poorest tenth, average | -EUR 1,700 per household, modelled (limits -9,700 to +15,100) | -EUR 9,300 per adult | -EUR 13,800 |
| Second tenth, average | +EUR 26,700, modelled | +EUR 1,900 | +EUR 4,600 |
| Richest tenth, share | 39% | 59% | 51% |

## 1. Except for 2017, WID's Croatia matches what it gives countries with no survey

**Confirmed** (the figures):

| Share of net wealth, % | Poorest tenth | Bottom half | Richest tenth | Richest 1% |
|---|---|---|---|---|
| Croatia 2017, the one year WID marks as data | -2.13 | 8.08 | 51.17 | 19.20 |
| Croatia 2025 | -0.91 | 4.18 | 59.01 | 24.24 |
| Bulgaria 2025 | -0.90 | 4.03 | 60.43 | |
| Romania 2025 | -0.91 | 4.18 | 59.00 | |
| Lithuania 2025 | -0.91 | 4.20 | 58.82 | |

- WID marks 2017 with quality 3 and every other year of Croatia with quality 0.
- The poorest tenth and bottom half match Bulgaria's and Romania's to within 0.2 of a point. Neither country is among those the source paper
  builds from the household survey.
- Lithuania does the same around its one data year (`../lithuania/differences.md`). The two are the only countries for which the source paper
  lists a single survey year.

**Likely:** what WID shows for Croatia in every year but 2017 is a fill-in, not Croatian data.

**What it means:** a reader looking up Croatia's latest figures is told the richest tenth holds 59% and the bottom half 4%. The one measured
year has 51% and 8%, and the 2023 survey has 39% for the richest tenth.

## 2. Traced: 2017's negative tenth comes from raising debts

**Confirmed** (the recipe):

- WID's series is Blanchet and Martinez-Toledano's, built by multiplying each part of the survey to a national total.
- Cars are left out, and wealth is split among household members (the paper's appendix A.11).

**Traced, in simulated households** (`wid_trace.csv`, `../../scripts/wid_trace.py`). Debts are raised 3.2 times to reach the national total:

| Percentile of adults, as a multiple of the average adult | WID 2017 | Homes x1.04 (fitted) | x0.55 (dwellings with land) | x0.41 (dwellings alone) |
|---|---|---|---|---|
| 0-1 | -1.36 | -1.44 | -2.91 | -3.72 |
| 1-2 | -0.42 | -0.35 | -0.92 | -1.27 |
| 2-3 | -0.21 | -0.17 | -0.52 | -0.75 |
| 3-4 | -0.10 | -0.09 | -0.33 | -0.50 |
| 4-5 | -0.03 | -0.05 | -0.23 | -0.36 |
| 5-6 | -0.01 | -0.03 | -0.15 | -0.26 |
| 6-7 | 0.00 | -0.01 | -0.10 | -0.19 |
| 7-8 | 0.00 | 0.00 | -0.07 | -0.13 |
| 8-9 | 0.00 | 0.00 | -0.04 | -0.09 |
| 9-10 | 0.00 | 0.00 | -0.02 | -0.06 |
| **Poorest tenth** | **-0.21** | **-0.21** | **-0.53** | **-0.73** |

- With homes at the survey's own value the recipe follows WID's ten percentiles closely. The national accounts' homes are not used.

**Likely:** WID's 2017 tenth is below zero because debts are multiplied while homes stay at the survey's value, and cars, a real asset of many
poor households, are left out.

## To check

1. The household records of 2017, to repeat WID's steps on households that exist.

**Prices.** WID's euro figures are in 2025 prices. The trace compares shares, which prices do not move.
