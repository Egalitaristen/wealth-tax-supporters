# Lithuania: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | Survey 2024-25 | WID 2025 | WID 2018 |
|---|---|---|---|
| Poorest tenth, average | +EUR 5,100 per household, modelled (limits -1,400 to +14,800) | -EUR 8,000 per adult | -EUR 7,500 |
| Second tenth, average | +EUR 21,500, modelled | +EUR 1,700 | +EUR 8,500 |
| Richest tenth, share | 48% | 59% | 55% |

## 1. Except for 2018, WID's Lithuania matches what it gives countries with no survey

**Confirmed** (the figures):

| Share of net wealth, % | Poorest tenth | Bottom half | Richest tenth |
|---|---|---|---|
| Lithuania 2018, the one year WID marks as data | -1.19 | 10.18 | 55.45 |
| Lithuania 2025 | -0.91 | 4.20 | 58.82 |
| Bulgaria 2025 | -0.90 | 4.03 | 60.43 |
| Romania 2025 | -0.91 | 4.18 | 59.00 |
| Croatia 2025 | -0.91 | 4.18 | 59.01 |

- WID marks 2018 with quality 3 and every other year of Lithuania with quality 0. The values before 2018 and after it are nearly the same.
- The poorest tenth and bottom half match Bulgaria's and Romania's to within 0.2 of a point. Neither country is among those the source paper
  builds from the household survey.
- The source paper says it carries each series forward from the last survey year. In the other survey countries we read (Austria, Cyprus,
  Estonia, Hungary, Latvia, Malta, Portugal, Slovakia, Slovenia) the shares after the last data year stay at that year's or close to it.
  Lithuania's do not.
- Croatia does the same as Lithuania around its one data year, 2017.

**Likely:** what WID shows for Lithuania in every year but 2018 is a fill-in, not Lithuanian data. Lithuania and Croatia are the only two
countries for which the paper lists a single survey year, so a series with one year seems not to be carried forward.

**Unknown:** why, and how the fill-in is made. The paper dates Lithuania's survey 2016; the database marks 2018.

**What it means:** a reader looking up Lithuania's latest figure is told the bottom half holds 4.2% of wealth. The only measured year has
10.2%.

## 2. Traced: 2018's negative tenth comes from raising debts

**Confirmed** (the recipe):

- WID's series is Blanchet and Martinez-Toledano's, built by multiplying each part of the survey to a national total.
- Cars are left out, and wealth is split among household members (the paper's appendix A.11).

**Traced, in simulated households** (`wid_trace.csv`, `../../scripts/wid_trace.py`). Debts are raised 2.4 times and financial assets 6.9
times to reach the national totals:

| Percentile of adults, as a multiple of the average adult | WID 2018 | Homes x1.3 (fitted) | x1.0 (as surveyed) | x0.49 (dwellings with land) | x0.30 (dwellings alone) |
|---|---|---|---|---|---|
| 0-1 | -0.96 | -0.92 | -1.44 | -3.40 | -5.00 |
| 1-2 | -0.25 | -0.21 | -0.43 | -1.28 | -2.00 |
| 2-3 | -0.10 | -0.09 | -0.23 | -0.84 | -1.36 |
| 3-4 | -0.04 | -0.03 | -0.13 | -0.59 | -0.99 |
| 4-5 | -0.01 | 0.00 | -0.07 | -0.43 | -0.75 |
| 5-6 | 0.00 | 0.00 | -0.03 | -0.31 | -0.57 |
| 6-7 | 0.01 | 0.00 | 0.00 | -0.22 | -0.43 |
| 7-8 | 0.03 | 0.01 | 0.00 | -0.15 | -0.33 |
| 8-9 | 0.05 | 0.01 | 0.00 | -0.10 | -0.24 |
| 9-10 | 0.07 | 0.03 | 0.01 | -0.05 | -0.16 |
| **Poorest tenth** | **-0.12** | **-0.12** | **-0.23** | **-0.74** | **-1.18** |

- With homes near the survey's value the recipe follows WID's ten percentiles closely. The national accounts' homes are not used: they would
  put the tenth at -0.74 or lower.
- The paper lists "dwellings" for Lithuania too, without land, yet no cut shows. That wording alone does not show that homes were cut in
  another country.

**Likely:** WID's tenth is below zero because debts are multiplied while homes stay near the survey's value, and cars, a real asset of many
poor households, are left out.

## 3. The top

WID's richest tenth holds 59% in 2025 (55% in 2018) against the survey's 48%. The survey has no list of the very rich. WID raises financial
assets almost seven times over.

## To check

1. Croatia shows the same single-year gap (`../croatia/differences.md`).
2. The household records of the survey WID used, to repeat its steps on households that exist.

**Prices.** WID's euro figures are in 2025 prices. The trace compares shares, which prices do not move.
