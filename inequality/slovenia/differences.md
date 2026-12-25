# Slovenia: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | Survey 2023 | WID 2025 | WID 2017 |
|---|---|---|---|
| Poorest tenth, average | -EUR 10,700 per household, modelled (limits -18,600 to +5,600) | -EUR 39,800 per adult | -EUR 27,400 |
| Second tenth, average | +EUR 18,700, modelled | +EUR 5,600 | +EUR 3,900 |
| Richest tenth, share | 42% | 57% | 57% |

## 1. WID's poorest tenth is far below anything the survey allows

**Confirmed** (the figures): the survey's numbers allow no less than -EUR 18,600 a household, and our deepest case is -EUR 24,800. WID has
-EUR 39,800 for each adult.

**Likely** (it cannot be right): about 170,000 adults at -EUR 39,800 is -EUR 6.8 billion. The ECB's accounts, which raise the survey to
national totals, give the whole poorest half of households EUR 7.8 billion of debt at the end of 2025. WID's tenth would have to owe nearly
all of it and own nothing.

## 2. Traced: debts raised 2.3 times

**Confirmed** (the recipe):

- WID's series is Blanchet and Martinez-Toledano's, built from the household surveys by multiplying each part of wealth to a national total.
- Cars are left out, and wealth is split among household members (the paper's appendix A.11).
- WID marks 2010 to 2017 as data and carries 2017 forward.

**Traced, in simulated households** (`wid_trace.csv`, `../../scripts/wid_trace.py`):

| Percentile of adults, as a multiple of the average adult | WID 2017 | Homes x0.85 (fitted) | x1.0 (as surveyed) | x0.75 (dwellings with land) | x0.41 (dwellings alone) |
|---|---|---|---|---|---|
| 0-1 | -1.55 | -1.79 | -1.49 | -2.04 | -3.40 |
| 1-2 | -0.47 | -0.44 | -0.33 | -0.54 | -1.13 |
| 2-3 | -0.27 | -0.21 | -0.15 | -0.27 | -0.67 |
| 3-4 | -0.18 | -0.11 | -0.07 | -0.15 | -0.44 |
| 4-5 | -0.11 | -0.06 | -0.03 | -0.08 | -0.29 |
| 5-6 | -0.06 | -0.03 | -0.01 | -0.04 | -0.19 |
| 6-7 | -0.01 | -0.01 | 0.00 | -0.02 | -0.12 |
| 7-8 | 0.00 | 0.00 | 0.00 | -0.01 | -0.07 |
| 8-9 | 0.00 | 0.00 | 0.00 | 0.00 | -0.04 |
| 9-10 | 0.00 | 0.00 | 0.00 | 0.00 | -0.02 |
| **Poorest tenth** | **-0.27** | **-0.27** | **-0.21** | **-0.32** | **-0.64** |

- The recipe gives WID's tenth with homes near the national accounts' value with land. Percentile by percentile it fits less closely than in
  other countries: the lowest comes out 0.24 too deep, and the fourth to sixth 0.03 to 0.07 too shallow.

**Likely:** WID's figure is this deep because debts are multiplied while homes are not.

## 3. The top

WID's richest tenth holds 57% against the survey's 42%. WID's richest 1% holds 12% in 2010, 28% in 2014 and 23% in 2017. **Unknown:** whether
households changed that much between surveys or the steps did.

## To check

1. The household records of 2017, to repeat WID's steps on households that exist.

**Prices.** WID's euro figures are in 2025 prices. The trace compares shares, which prices do not move.
