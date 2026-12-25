# Estonia: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | Survey 2024 | WID 2024 |
|---|---|---|
| Poorest tenth, average | -EUR 2,500 per household, modelled (limits -10,900 to +6,000) | -EUR 34,000 per adult |
| Second tenth, average | +EUR 14,700, modelled | -EUR 100 |
| Bottom half, share | 9.3% | 1.3% |
| Richest tenth, share | 52% | 67% |

## 1. WID's poorest tenth is far below anything the survey allows

**Confirmed**

- WID has the tenth at -EUR 29,000 per adult in 2013 and -EUR 38,500 in 2025.
- For 2024 that is about -EUR 3.5 billion in all. Every household below zero is in the survey's poorest fifth, and that fifth owes about
  EUR 0.8 billion in all. No group of households in the survey can be further below zero than that.
- The ECB's own distributional accounts, which raise the survey to national totals, put the poorest tenth's debts at 154% of its assets. To be
  EUR 3.5 billion below zero at that ratio it would have to owe about EUR 10 billion: more than twice what the whole poorest half owes.

## 2. Traced: homes counted without the land under them

**Confirmed**

- WID's Estonian series is Blanchet and Martinez-Toledano's, built from the household surveys of 2013 and 2017 by multiplying each part of
  wealth to a national total.
- For Estonia the paper lists, as its source for non-financial assets, Statistics Estonia's dwellings and its own estimate of farm land. No
  land under homes is listed. In national accounts "dwellings" are the buildings alone.
- Cars are left out, and wealth is split among household members (the paper's appendix A.11).
- Since 2018 WID's Estonian shares have been carried forward almost unchanged (its own quality flag is 0), so the figure for 2025 is the 2017
  distribution at today's average.

**Traced, in simulated households** (`wid_trace.csv`, `../../scripts/wid_trace.py`). The recipe gives WID's poorest tenth when homes are
worth 0.51 times what the survey records. Statistics Estonia's dwellings are 0.46 times:

| Percentile of adults, as a multiple of the average adult | WID 2017 | Homes x0.51 (fitted) | x0.46 (dwellings alone) | x0.68 (with land) | x1.00 (as surveyed) |
|---|---|---|---|---|---|
| 0-1 | -1.35 | -1.57 | -1.71 | -1.19 | -0.72 |
| 1-2 | -0.70 | -0.67 | -0.74 | -0.46 | -0.22 |
| 2-3 | -0.47 | -0.43 | -0.49 | -0.28 | -0.11 |
| 3-4 | -0.36 | -0.31 | -0.35 | -0.19 | -0.06 |
| 4-5 | -0.27 | -0.23 | -0.27 | -0.13 | -0.04 |
| 5-6 | -0.20 | -0.17 | -0.20 | -0.09 | -0.02 |
| 6-7 | -0.15 | -0.13 | -0.16 | -0.06 | -0.01 |
| 7-8 | -0.10 | -0.10 | -0.12 | -0.04 | -0.01 |
| 8-9 | -0.07 | -0.07 | -0.09 | -0.03 | 0.00 |
| 9-10 | -0.05 | -0.05 | -0.07 | -0.02 | 0.00 |
| **Poorest tenth** | **-0.37** | **-0.37** | **-0.42** | **-0.25** | **-0.12** |

- One number is fitted, and nine of the ten percentiles then come within 0.05 of WID's. The lowest comes out 0.22 too deep.
- Meanwhile debts are raised 1.8 times and financial assets 3.3 times.

**Likely:** WID's figure is this deep because mortgaged homes are counted at the value of the building while the whole loan stays.
**Unknown:** the figures in the file WID loads, which is not public.

## 3. The top

WID's richest tenth holds 67% against the survey's 52%. The survey has no list of the very rich. WID raises financial assets several times over.

**Likely:** leaving out the land under homes, which is spread more evenly than shares and businesses, raises the top's share too.

## To check

1. The household records of 2017, to repeat WID's steps on households that exist.
2. The paper names "dwellings" for Poland, Hungary and Lithuania too. In `../wid_homes.md` that fits Poland roughly, and Hungary and Lithuania
   not. So the wording is weak support, and the case for Estonia rests on the simulation.

**Prices.** WID's euro figures are in 2025 prices. The trace compares shares, which prices do not move.
