# Austria: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | Survey 2023 | WID 2023 |
|---|---|---|
| Poorest tenth, average | -EUR 4,800 per household | -EUR 51,800 per adult |
| Poorest tenth, share of net wealth | -0.1% (2021: -0.2%) | -1.9% |
| Second tenth, average | +EUR 8,300 | +EUR 4,600 |
| Bottom half, share | 3.8% | 3.1% |
| Richest tenth, share | 51% | 62% |

## 1. WID's poorest tenth is about ten times the survey's: traced to its recipe

**Confirmed**

- WID's Austrian series is still Blanchet and Martinez-Toledano's, from the surveys of 2010, 2014 and 2017 (Bajard et al. 2026, section A and
  table A1).
- The recipe: each part of the survey is multiplied to match a national total; housing, business and financial assets less debts are counted,
  **cars and valuables are not**; wealth is split among household members (the paper; Technical Note 2021/16, section B.11).
- WID then rescales every percentile to today's average (`homogenize-all-distributions.do`), so only shares can be compared.
- WID's public code loads the distribution from a file on the team's own drive (`add-wealth-distribution.do`), so the computation itself
  cannot be read ([the code](https://github.com/world-inequality-database/wid-world)).
- The Austrian National Bank says multiplying each part by one factor leaves some households with high negative wealth, and holds the debt
  side back where that happens (OeNB Report 2024/3, section 3.3). The paper has no such limit.
- For 2017, WID's totals make debts 2.5 times the survey's and financial assets 4.3 times.

**Traced, in simulated households** (`wid_trace.csv`, `../../scripts/wid_trace.py`). The one number we do not have is the paper's national
figure for homes. With homes at 1.11 times the survey's values, the poorest tenth has WID's share, and the percentiles follow closely:

| Percentile of adults, as a multiple of the average adult | WID 2017 | Homes x1.11 (fitted) | Homes x1.00 | Homes x1.25 |
|---|---|---|---|---|
| 0-1 | -1.29 | -1.36 | -1.50 | -1.21 |
| 1-2 | -0.32 | -0.34 | -0.41 | -0.28 |
| 2-3 | -0.15 | -0.15 | -0.19 | -0.12 |
| 3-4 | -0.09 | -0.07 | -0.09 | -0.05 |
| 4-5 | -0.05 | -0.03 | -0.04 | -0.01 |
| 5-6 | -0.03 | -0.01 | -0.01 | 0.00 |
| 6-7 | -0.01 | 0.00 | 0.00 | 0.00 |
| 7-8 | 0.00 | 0.00 | 0.00 | 0.00 |
| 8-9 | 0.00 | 0.01 | 0.01 | 0.01 |
| 9-10 | 0.00 | 0.01 | 0.01 | 0.01 |
| **Poorest tenth** | **-0.194** | **-0.194** | **-0.223** | **-0.165** |

- The fitted value is 1.07 to 1.16 depending on how much prices rose from 2017 to WID's price year (assumed 28%).
- So debts are raised about 2.2 times as much as home values. Counting cars would make the tenth shallower (-0.172).
- Households with a mortgage are given 3 adults (assumed). That shapes the percentiles, not the tenth's average.
- With a cap on debt like the central bank's, the depth disappears (`wid_scaling.csv`, on 2023 figures).
- The 2017 households reproduce the survey's poorest fifth (-3,000 per household against -2,900), its second (18,000 against 19,400), P10
  (3,800 against 2,000) and P20 (9,100 against 8,400).

**Likely:** this is what makes WID's bottom. **Unknown:** the paper's figure for homes, and whether the file follows the paper exactly.

**Earlier versions of this file** compared euro averages, and counted cars and scaled them with homes. That matched the average but not the
shape; leaving cars out, as the paper does, removes the mismatch.

**Likely:** WID's figure is too deep. It rests on the missing debt belonging to the households that reported debt, each in proportion. The
ECB's accounts, scaled to much the same totals, put 53% of all debt on the richest tenth, against about 26% in the survey. On Austrian data,
giving the added rich households 75% or only 1% of the missing debt moves the bottom half from +1.0% to -2.4% of net wealth (Kennickell,
Lindner and Schuerz 2021, table 2).

## 2. The early years are one ratio carried back

WID's poorest tenth is -EUR 29,000 per adult in 1980, when there was no Austrian wealth survey, and from 1980 to 2010 stays near -36% of the
average. From 2014 it shrinks to about -19%. **Confirmed** that WID shows this; **likely** that the earlier years repeat the first survey's
pattern. WID marks the quality of these values 0.

## 3. The top

The survey has no extra sample of rich households. Adding them moves the top 1% share of 2017 from 24% to between 31% and 51% (same article,
table 2). WID's richest tenth, 62%, sits above the survey's 51% as expected.

## To check

1. The household records of 2017, to repeat WID's scaling on them instead of on simulated households.
2. The Chamber of Labour's 2020 study of the missing top (not read).

**Prices.** WID's euro figures are in prices of a recent year, not of the survey year, so the euro comparisons in this file are off by the
inflation in between. The trace compares shares, which prices do not move.
