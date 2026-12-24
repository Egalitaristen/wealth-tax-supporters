# Portugal: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | Survey 2024 | WID 2024 |
|---|---|---|
| Poorest tenth, average | -EUR 5,200 per household, modelled (limits -11,600 to +1,300) | -EUR 33,000 per adult |
| Second tenth, average | +EUR 9,600, modelled | +EUR 800 |
| Bottom half, share | 8.8% | 3.6% |
| Richest tenth, share | 50% | 60% |

## 1. WID's poorest tenth is far below anything the survey allows

**Confirmed:** WID shows it, and has had the tenth between -EUR 27,000 and -35,300 per adult in every year since 2010. It builds Portugal from
the household surveys of 2010, 2013 and 2017, multiplying each component by one factor until the totals match the national accounts (Blanchet
and Martinez-Toledano, the section on calibration and appendix A.11).

## 2. Traced: the paper's recipe gives WID's figure

**Confirmed**

- WID's Portuguese series is still Blanchet and Martinez-Toledano's (Bajard et al. 2026, section A and table A1: Portugal 2010-2017).
- The recipe: each part of the survey is multiplied to match a national total; housing, business and financial assets less debts are counted,
  **cars and valuables are not**; wealth is split among household members (the paper; Technical Note 2021/16, section B.11).
- WID then rescales every percentile to today's average (`homogenize-all-distributions.do`), so only shares can be compared.
- WID's public code loads the distribution from a file on the team's own drive (`add-wealth-distribution.do`), so the computation itself
  cannot be read ([the code](https://github.com/world-inequality-database/wid-world)).
- For 2017, WID's totals make debts 1.6 times the survey's and financial assets 4.6 times.

**Traced, in simulated households** (`wid_trace.csv`, `../../scripts/wid_trace.py`). The one number we do not have is the paper's national
figure for homes (it takes Portugal's from Menghini 2019, which we have not read). With homes at 0.85 times the survey's values, the
poorest tenth has WID's share:

| Percentile of adults, as a multiple of the average adult | WID 2017 | Homes x0.85 (fitted) | Homes x0.70 | Homes x1.00 |
|---|---|---|---|---|
| 0-1 | -0.67 | -0.86 | -1.09 | -0.68 |
| 1-2 | -0.34 | -0.36 | -0.50 | -0.25 |
| 2-3 | -0.25 | -0.22 | -0.33 | -0.14 |
| 3-4 | -0.17 | -0.14 | -0.23 | -0.08 |
| 4-5 | -0.13 | -0.09 | -0.17 | -0.04 |
| 5-6 | -0.09 | -0.06 | -0.13 | -0.02 |
| 6-7 | -0.06 | -0.03 | -0.09 | -0.01 |
| 7-8 | -0.04 | -0.01 | -0.06 | 0.00 |
| 8-9 | -0.02 | 0.00 | -0.04 | 0.00 |
| 9-10 | -0.01 | 0.00 | -0.02 | 0.00 |
| **Poorest tenth** | **-0.178** | **-0.178** | **-0.266** | **-0.120** |

- The shape follows closely; the lowest percentile comes out too deep and the fifth to ninth a little shallow.
- The fitted value is 0.81 to 0.89 depending on how much prices rose from 2017 to WID's price year (assumed 23%).
- So debts are raised about 1.9 times as much as home values, and that is where the depth comes from. Counting cars would make the
  tenth shallower (-0.155).
- Households with a mortgage are given 2.5 adults (assumed). That shapes the percentiles, not the tenth's average.

**Likely:** this is how WID gets its figure. **Unknown:** the paper's figure for homes, and whether the file follows the paper exactly.

**An earlier version of this file was wrong.** It explained the depth by scaling homes to WID's published dwellings total, which leaves out
land, and it counted cars, which the paper leaves out. That total belongs to newer national figures: in this recipe it would put homes near
0.55 times the survey's and give -0.392, more than twice WID's depth.

**How well the households fit.** Per household, the survey's figure in brackets:

| | 2024 | 2017 |
|---|---|---|
| Poorest fifth | -1,300 (+2,200) | -1,500 (+800) |
| Second fifth | 53,500 (59,400) | 36,400 (33,000) |
| P10 | 1,400 (1,300) | 1,200 (900) |
| P20 | 6,500 (16,000) | 6,400 (11,100) |
| Below zero, percent | 4.1 (3.4) | 4.0 (3.1) |

The 2017 households also come close to debt ratios that were not used to build them: among the indebted a median debt of 27% of assets (survey
31.5%), a 90th percentile of 89% (88.6%), and 13% above 75% (16%).

## 3. The top

WID's richest tenth holds 60% against the survey's 50%. The survey has no list of the very rich, and WID raises financial assets several times
over. Where its billionaires fall short of Forbes', WID also adds the difference at the top and takes the same amount proportionally from
everyone else (Bajard et al. 2026, B.3), which makes the bottom very slightly shallower.

## To check

1. The household records of 2017, to repeat WID's steps on households that exist.
2. Menghini (2019), for the paper's figure for Portuguese homes.
3. Whether the same recipe gives WID's figures for the countries with the deepest bottoms.

**Prices.** WID's euro figures are in prices of a recent year, not of the survey year, so the euro comparisons in this file are off by the
inflation in between. The trace compares shares, which prices do not move.
