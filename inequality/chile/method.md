# Chile: how our figures follow from the sources

**Source:** the public household records of the Banco Central's Household Finance Survey (EFH) 2024: 4,649 urban households, interviewed
from July 2024 to January 2025, wealthier households sampled more heavily. We tabulate them with `scripts/efh_tenths.py`. The survey fills
missing answers 30 times over; each figure is worked out in all 30 sets and averaged. **Grade B.**

| Million pesos per household, 2024 | Poorest tenth | Second tenth |
|---|---|---|
| As the survey counts it | -12.6 | -0.01 |
| Our estimate, deep | -29.8 | -0.07 |
| Our estimate, central | **-21.2** | **-0.04** |
| Our estimate, shallow | -12.6 | -0.01 |

For scale, the average household's net worth is CLP 87.9 million. 11.3% of households owe more than they own.

Our tabulation gives the bank's published figures: mean CLP 87,936,878 against 87,936,880, median and 75th percentile the same to within a
few pesos.

## The poorest tenth, as the survey counts it

| Million pesos per household | |
|---|---|
| Main home and other property | 6.5 |
| Cars and other vehicles | 2.3 |
| Savings, funds and money in accounts | 0.6 |
| Home loans | -12.2 |
| Other debts | -9.8 |

Every household in the tenth has debt.

## Voluntary pensions

Compulsory pension accounts are already outside the survey's net worth. Voluntary pension savings and insurance with savings sit inside
fixed-income savings, with deposits and bonds. **Assumption:** half of the tenth's fixed-income savings is taken out in the central case,
all in the deep, none in the shallow.

## Debt the survey misses

| CLP trillion, September 2024 | Home loans | Other debts |
|---|---|---|
| Lenders (banks' home loans; the rest of all household credit, BIS) | 83.8 | 52.9 |
| Households report to the survey | 79.3 | 20.0 |
| Missing | 4.5 | 32.9 |
| Poorest tenth's part of what is reported | 10.3% | 32.7% |

Each kind of gap is shared out as that kind of debt is in the survey: **deep** all of it, **central** half, **shallow** none. In the central
case this adds CLP 8.4 million of debt a household to the poorest tenth, and it is the largest step. Home loans from lenders other than banks
are inside "other debts" on the lenders' side, which overstates that gap somewhat.

## Not done

- Rural households are not surveyed.
- No unpaid tax: no total has been read.
- The households are ranked as the survey counts their wealth, before our two steps.
- No rich list is added, so the very top is understated.
