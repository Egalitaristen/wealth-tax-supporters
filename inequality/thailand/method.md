# Thailand: how our figures follow from the sources

Thailand's Socio-Economic Survey measures household wealth, but the National Statistical Office releases its records only on a signed
official letter, and no published table sets debts against assets by tenth. We rebuild the households from what has been published
(`scripts/thailand_tenths.py`, every input a row of `figures.csv`). **This is a model, not a measurement, and grade D, our lowest.**

| THB per household, 2025 | Deepest | Central | Shallowest |
|---|---|---|---|
| Poorest tenth | -1,198,000 | -268,000 | 576,000 |
| Second tenth | -492,000 | -67,000 | 488,000 |

A quarter of households owe more than they own. The poorest tenth owns about THB 1.24 million (homes, property and land used for business,
vehicles, savings) and owes 1.51 million. The average household has net wealth of 1.08 million.

## How it is built

1. **Assets.** The survey's totals for 2025: homes THB 19.4 trillion, business property and land 9.7, vehicles 5.9, financial assets 3.4.
   Households are spread so that each tenth holds the share of gross assets a UN report gives from the survey for 2021: 0.2% for the
   poorest, 47.9% for the richest. The mix of the four kinds in each fifth follows a 2017 tabulation.
2. **Debts the survey records.** 42.1% of 24.8 million households owe, 3.8 trillion in all. No household owes much over 30% of its assets,
   and amounts are set so that the fifths of net wealth hold the shares of debt the 2017 tabulation shows.
3. **The check.** Before anything is added, the model's fifths of net wealth hold 1.2, 4.9, 10.4, 18.2 and 65.3%; the 2017 tabulation,
   which the model was not given for net wealth, shows 0.4, 4.3, 10.0, 19.1 and 66.0.
4. **Debts the survey misses, THB 12.6 trillion.** The Bank of Thailand counts 16.4 trillion at the end of 2025. The difference goes to
   households that report debt: loans for property, vehicles and business in proportion to what they own, personal and other loans in
   proportion to the square root of it, which stands in for income.
5. **Deposits the survey misses, THB 4.8 trillion.** People are taken to hold half of the 16.3 trillion deposited; what the survey lacks goes
   in proportion to the financial assets it records.

Households are then ranked by net wealth, and ten runs averaged.

## The range

Each of these is tried alone, and the ends add up what each does to a tenth: homes and property a quarter dearer or cheaper; vehicles up or
down, gold counted; the survey's debts only, or business loans left out; all missing debt following assets, the same personal loan for every
borrower, or uneven ones; as many borrowers as in 2021, or debts more or less even; people holding 35% or 65% of deposits; the asset shares
of 2019.

The range is wide because households report under a quarter of the debt lenders count. Every single change that keeps the lenders' debt
leaves the poorest tenth below zero.

Run `python inequality/thailand/check.py`.
