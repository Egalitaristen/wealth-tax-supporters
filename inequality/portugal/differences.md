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

## 2. Traced: homes are scaled down while debts are doubled

**Confirmed**

- WID's public code does not compute this distribution. `add-wealth-distribution.do` loads a finished file from the team's own drive, so the
  last step cannot be read ([the code](https://github.com/world-inequality-database/wid-world/blob/master/stata-do/add-wealth-distribution.do)).
- The method behind it multiplies each part of the survey until it matches a national total (Blanchet and Martinez-Toledano).
- WID publishes Portugal's household **dwellings**: EUR 339 billion for 2017. In national accounts a dwelling is the building; the land under
  it is a separate item. The survey's home values include the land, and the ECB's accounts match them to buildings **and** land (OeNB Report
  2024/3, table 1).
- Against that total the 2017 survey's homes are multiplied by 0.67, and its debts by 1.99. A home then goes below zero once the mortgage
  passes a third of its value. The median mortgage was 46.8% of the home's value.

**Likely:** this is how WID gets its figure. We scaled simulated households this way (`wid_scaling.csv`,
`../../scripts/wid_scaling_portugal.py`), and they follow WID percentile by percentile. **The households are simulated.**

| Percentile of adults, 2017, EUR thousand | WID | Homes scaled to WID's dwellings | One factor on everything non-financial |
|---|---|---|---|
| 0-1 | -107 | -128 | -68 |
| 1-2 | -55 | -59 | -18 |
| 2-3 | -40 | -39 | -7 |
| 3-4 | -28 | -27 | -2 |
| 4-5 | -20 | -20 | 0 |
| 5-6 | -14 | -14 | 0 |
| 6-7 | -9 | -10 | 1 |
| 7-8 | -6 | -6 | 1 |
| 8-9 | -3 | -3 | 2 |
| 9-10 | -2 | -1 | 2 |
| **Poorest tenth, EUR** | **-28,382** | **-30,800** | **-8,900** |

- Across our variants the traced method gives -40,000 to -21,800 for the poorest tenth; one factor on everything gives
  -11,500 to -5,900.
- The table has 2.5 adults in households with a mortgage and fewer in the others. That is **assumed**. It does not change the tenth's average,
  only how it spreads across percentiles.
- With a cap on debt like the Austrian central bank's, the depth disappears (-4,600 to -2,000).

**Unknown:** whether WID's file does exactly this. The paper takes Portugal's housing from Menghini (2019), which we have not read.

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

WID's richest tenth holds 60% against the survey's 50%. The survey has no list of the very rich, and WID raises financial assets 4.2 times.

## To check

1. The household records of 2017, to repeat WID's steps on households that exist.
2. WID's own description of the file, or the file itself.
3. Whether other countries with very deep bottoms on WID are also scaled to buildings without land.

**Prices.** WID's euro figures appear to be in 2025 prices (its data page labels them 2025). Rows that use WID's totals are in those prices, as
WID's own figures are; rows "as the survey records" are in the survey year's money. Direct comparisons between the two are off by the
inflation since the survey year, most for 2017.
