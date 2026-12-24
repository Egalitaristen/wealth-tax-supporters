# Austria: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | Survey 2023 | WID 2023 |
|---|---|---|
| Poorest tenth, average | -EUR 4,800 per household | -EUR 51,800 per adult |
| Poorest tenth, share of net wealth | -0.1% (2021: -0.2%) | -1.9% |
| Second tenth, average | +EUR 8,300 | +EUR 4,600 |
| Bottom half, share | 3.8% | 3.1% |
| Richest tenth, share | 51% | 62% |

## 1. WID's poorest tenth is about ten times the survey's: its scaling creates most of the depth

**Confirmed:** WID builds Austria from the household surveys of 2010, 2014 and 2017, split among household members and carried forward. For
countries with only a survey it multiplies each component by one factor until the totals match the national accounts, and calls this an
"unconstrained calibration" (Blanchet and Martinez-Toledano, the section on calibration and appendix A.11). Debt is such a component: WID's
debt total is 3.1 times the survey's.

**Confirmed:** the Austrian National Bank says this step leaves some households with high negative net wealth, and caps it: where a household's
debt would rise more than its assets, the debt side is held to the asset adjustment, repeated until such values are gone. It calls the effect
substantial where much is missing (OeNB Report 2024/3, section 3.3).

**Confirmed:** WID's own totals are 5.0 times the survey's financial assets and 3.1 times its debt, against 1.0 times everything else (2023,
1.75 adults per household). So a home whose mortgage is more than a third of its value goes below zero on the home alone.

**Likely:** this is what makes WID's bottom so deep. It matches the tenth's average, but not yet its shape (below). We do not have the survey's records, so we drew households that match its published figures and
applied the factors (`wid_scaling.csv`, `../../scripts/wid_scaling_austria.py`). **The households are simulated.** We did this on the 2023
survey and on the 2017 survey, the one WID carries forward.

| Average per adult, poorest tenth | 2023 | 2017 |
|---|---|---|
| Simulated households as the survey records them | -EUR 4,000 | -EUR 7,000 |
| The same, scaled as WID does | -EUR 59,300 | -EUR 51,400 |
| Range over variants | -60,200 to -39,300 | -51,400 to -38,700 |
| The same, with the central bank's cap (our reading of it) | -EUR 1,800 | -EUR 5,500 |
| WID | -EUR 51,800 | -EUR 49,200 |

In 2017 WID's totals are 5.5 times the survey's financial assets and 3.2 times its debt, against 1.3 times everything else.

In the main 2023 case the scaled poorest tenth holds 42% of all debt (WID's figure needs at least 16%), and 18% of its households have a
mortgage. It was under 3% of them before scaling.

**How far the simulation can be trusted.** For 2023 it reproduces the survey's lower five tenths closely (-7,100, +11,400, +20,600, +37,700
and +95,800 per household against -4,800, +8,300, +18,000, +36,700 and +84,400), after we set renters' savings at 30% of the average to get
there. Mortgages come out at a median of EUR 60,000 (survey 68,600) and a mean of 121,000 (104,000). It puts 1.5% of mortgaged households
below zero (survey 0.7%) and 1.8% of all households (survey 3.9%). Its second tenth after scaling is higher than WID's (12,800 against 4,600
per adult). For 2017 renters' savings are set at 20%.

**Percentile by percentile the match is weak.** An earlier version of this file compared only the tenth's average.

| Percentile of adults, 2017, EUR thousand | WID | One factor on everything non-financial | Homes at 0.69, as Portugal |
|---|---|---|---|
| 0-1 | -328 | -368 | -535 |
| 1-2 | -81 | -97 | -152 |
| 2-3 | -39 | -43 | -71 |
| 3-4 | -22 | -18 | -32 |
| 4-5 | -13 | -5 | -13 |
| 5-6 | -6 | 1 | -3 |
| 6-7 | -2 | 2 | 1 |
| 7-8 | 0 | 3 | 2 |
| 8-9 | 0 | 4 | 3 |
| 9-10 | 0 | 5 | 4 |
| **Poorest tenth, EUR** | **-49,196** | **-51,500** | **-79,700** |

Both runs of ours use WID's debt factor. "One factor" also puts 3 adults in households with a mortgage (assumed); the 0.69 run has equal
household sizes. WID has more people a little below zero and a less extreme lowest percentile. Scaling homes to buildings without land, which
reproduces Portugal (`../portugal/differences.md`), puts more people below zero as WID does, but makes the second to fourth percentiles and
the average far too deep here. WID publishes no dwellings total for Austria, so **the factor on homes is unknown**. That debts are raised far
more than homes is what both runs share.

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

**Prices.** WID's euro figures appear to be in 2025 prices (its data page labels them 2025). Rows that use WID's totals are in those prices, as
WID's own figures are; rows "as the survey records" are in the survey year's money. Direct comparisons between the two are off by the
inflation since the survey year, most for 2017.
