# Czechia: how our figures follow from the sources

**Published figures** are the household survey with interviews from February 2022 to February 2024 (Czech Statistical Office and Czech
National Bank, as the European Central Bank tabulates it). It publishes fifths: the poorest averages **+EUR 4,700** (CZK 111,600), and 1.9%
of households are below zero. **Grade C**: the figures count pensions and valuables, which our standard leaves out.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | -2,700 | **-400** | 1,900 |
| Poorest tenth, modelled | -19,800 | **-9,000** | 800 |
| Second tenth, modelled | -1,600 | **8,200** | 16,900 |

**The missed debt is not spread evenly over the two tenths.** In the deep case the poorest takes 81% of their debt, in the shallow case half,
and at the centre halfway between: what the countries that publish debt by tenth show (`../tenth_debt.md`).

Euros per household, 2023. The fifth is the survey's own group, **grade C**. The tenths are modelled, **grade D**.

## Who the poorest fifth are

Almost none own their home: 2%, against 73% of all households. Financial assets are 54% of what they own, and the median holding is
EUR 2,900.

## The tenths

Nothing finer than fifths is published. The percentiles (P10 EUR 3,600, P20 EUR 18,300) and the fifth's average limit the poorest tenth to
between -EUR 8,900 and +EUR 3,600. We take the middle, -EUR 2,700; the second tenth is then +EUR 12,100.

## Pensions and valuables out

64% of households hold a voluntary pension or whole life insurance (median EUR 5,000), and it is 23.5% of all financial assets. No table
gives the poorest fifth's holdings, so this is an assumption: EUR 1,200 taken out in the deep case, EUR 800 central, EUR 500 shallow.
Valuables are 0.7% of real assets.

## Debt the survey misses

The Statistical Office reports that the survey captures **31%** of the household liabilities in the national accounts. Czechia is not in the
ECB's wealth accounts, which share those out by wealth for other countries, so we build the step from bank loans.

| Loans other than for house purchase, per household | EUR |
|---|---|
| Bank loans to households, consumer and other, June 2023 | 4,600 |
| The poorest half's part: 0.74 of the average, the median of 13 countries' accounts | 3,400 |
| The survey, all households | 1,100 |
| Left unexplained | 2,300 |

**Shallow:** the rest spread evenly over the poorest half (EUR 2,300). **Deep:** all of it on the poorest fifth (EUR 5,700). **Central:** the
middle (EUR 4,000). The share of 0.74 is borrowed: across the 13 countries it runs from 0.26 to 1.02. Loans from lenders that are not banks
are not counted. "Other loans" include some to sole traders, which the survey would count inside their businesses.
No sole-trader series was found for Czechia, so nothing is taken back out (`../sole_traders.md`).

**Mortgages are not adjusted.** Banks' house loans come to EUR 16,000 a household; the survey's households report EUR 6,600. Our figures are
therefore probably on the high side.

## Unpaid tax and social contributions

At the end of 2023:

| | CZK bn | Taken as people's |
|---|---|---|
| Social insurance owed by the self-employed | 27.9 | all |
| Tax, Financial and Customs Administration, all debtors | 48.9 | 38% |
| Health insurance premiums past due, all payers | 20.9 | 38% |

Debts written off as irrecoverable are already off these books. That comes to EUR 500 a household in the deep case, EUR 300 central and
nothing shallow.

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households.

## Not done

- No records: the tenths stay modelled until the survey's household records are obtained from the ECB on application.
- The fifths are not re-ranked. No rich list is added.
