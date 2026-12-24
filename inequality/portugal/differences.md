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

## 2. That scaling explains about a third of the depth

**Likely** for the part. We drew households that match the survey's published figures and applied WID's factors (`wid_scaling.csv`,
`../../scripts/wid_scaling_portugal.py`). **The households are simulated.** We did this on the 2024 survey and on the 2017 survey, the one WID
carries forward.

| Average per adult, poorest tenth | 2024 | 2017 |
|---|---|---|
| Simulated households as the survey records them | -EUR 3,100 | -EUR 3,100 |
| The same, scaled as WID does | -EUR 9,200 | -EUR 9,000 |
| Range over variants | -10,300 to -8,200 | -9,800 to -7,300 |
| The same, with a cap on debt like the Austrian central bank's | -EUR 2,700 | -EUR 2,300 |
| WID | -EUR 33,000 | -EUR 28,400 |

WID's totals against the survey's, 2.05 adults per household:

| | 2024 | 2017 |
|---|---|---|
| Financial assets | 4.2 times | 5.7 times |
| Debt | 1.8 | 2.0 |
| Everything else | 1.06 | 1.5 |

Debt is raised much less against homes than in Austria, so fewer owners are pushed below zero.

**How well the households fit.** Per household, the survey's figure in brackets:

| | 2024 | 2017 |
|---|---|---|
| Poorest fifth | -1,300 (+2,200) | -1,500 (+800) |
| Second fifth | 53,500 (59,400) | 36,400 (33,000) |
| P10 | 1,400 (1,300) | 1,200 (900) |
| P20 | 6,500 (16,000) | 6,400 (11,100) |
| Below zero, percent | 4.1 (3.4) | 4.0 (3.1) |

The 2017 households also come close to debt ratios that were not used to build them: among the indebted a median debt of 27% of assets (survey
31.5%), a 90th percentile of 89% (88.6%), and 13% above 75% (16%). The fit is rougher than Austria's.

**Unknown:** the other two thirds. An earlier version of this file guessed it came from the larger mortgages of 2017. **That guess is not
borne out.** Median loan-to-value was 46.8% in 2017 against 30.3% in 2024, but WID's totals raise non-mortgage assets more in that year too.
Even stretching loan-to-value past what the survey published, which puts 5.6% of households below zero instead of 3.1%, gives -EUR 23,100.

## 3. The top

WID's richest tenth holds 60% against the survey's 50%. The survey has no list of the very rich, and WID raises financial assets 4.2 times.

## To check

1. The household records of 2017, to repeat WID's steps on households that exist.
2. What WID's Portuguese aggregate for homes is made of (Menghini 2019, per the paper), and how WID splits households into adults.

**Prices.** WID's euro figures appear to be in 2025 prices (its data page labels them 2025). Rows that use WID's totals are in those prices, as
WID's own figures are; rows "as the survey records" are in the survey year's money. Direct comparisons between the two are off by the
inflation since the survey year, most for 2017.
