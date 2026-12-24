# Ireland: how our figures follow from the sources

**Published tenths** are the Central Statistics Office's household survey, interviews July 2023 to January 2024. Ireland is the first euro-area
country here where both poorest tenths come from the office's own figures, with debts taken from the Central Credit Register.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -26,900 | **-17,100** | -13,900 |
| Second tenth | -6,700 | **+5,700** | +11,400 |

Euros per household, 2023. **Grade B** for the published figures. The poorest fifth, the average of the two, is -EUR 5,700.

## The tenths

The office prints net wealth as a curve: the share of all net wealth held by the poorest 1%, 2% and so on, to one decimal. The poorest tenth
holds **-0.3%** and the poorest two tenths -0.1% (table HFC2057). With average net wealth of EUR 485,700, that is -EUR 14,600 for the poorest
tenth and +9,700 for the second. Rounding allows -17,000 to -12,100 and 4,900 to 14,600.

The ECB's table of the same survey puts the poorest fifth at +EUR 300, against -2,400 from the office's curve. If the ECB's figure were used,
the poorest tenth would be about -EUR 9,000.

The poorest tenth owns EUR 17,900 gross on average, so it owes about EUR 32,500. 95.6% of it rents.

## Pensions and valuables out

- **Valuables** (jewellery, electronics, art): 10.3% of the poorest tenth's gross wealth and 25.3% of the second's (table HFC2059).
- **Voluntary pensions and life insurance:** 29.5% of all households' financial assets. No split by tenth is published for them. **Assumption:**
  deep takes that share of each tenth's financial assets, central half of it, shallow none.

Vehicles stay in, as our standard counts them.

## Debt the survey misses

The office takes debts from the credit register, so nothing is added to the central or shallow case. The ECB's accounts still show more
non-mortgage debt for the poorest half (EUR 10,400 per household) than the survey's all-household average (EUR 7,700). **Deep:** that gap,
all of it on the poorest fifth (EUR 6,700).

## Unpaid tax

Revenue was owed EUR 2.3bn by all taxpayers at the end of 2025. By the rule used for every country (`../arrears.md`): deep -EUR 400, central
-200.

## Not done

- No household records: the figures inside a tenth are not ours to break down.
- Debts outside the credit register (utility bills, rent arrears, buy now pay later) are not counted.
- No rich list is added.
- Leasing is not recorded here.
