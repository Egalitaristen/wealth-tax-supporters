# Malta: how our figures follow from the sources

**Published figures** are the household survey with interviews from November 2023 to February 2024 (Central Bank of Malta, as the European
Central Bank tabulates it). It publishes fifths: the poorest averages **+EUR 21,500**, and fewer than 0.1% of households are below zero.
**Grade C**: the figures count pensions and valuables, which our standard leaves out.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | 14,900 | **17,100** | 19,800 |
| Poorest tenth, modelled | -9,300 | **2,600** | 14,300 |
| Second tenth, modelled | 20,400 | **31,600** | 42,000 |

**The missed debt is not spread evenly over the two tenths.** In the deep case the poorest takes 81% of their debt, in the shallow case half,
and at the centre halfway between: what the countries that publish debt by tenth show (`../tenth_debt.md`).

**The ECB's accounts agree on the sign of the poorest tenth.** They give the poorest tenth debts of 29% of its assets in 2023, and the
second tenth 32%. They leave cars and valuables out and raise debts to the national accounts' total, so only the sign and the order compare
with ours.

Euros per household, 2023. The fifth is the survey's own group, **grade C**. The tenths are modelled, **grade D**.

## The tenths, and one difference from other countries

The percentiles (P10 EUR 16,000, P20 EUR 77,900) and the fifth's average put the poorest tenth between -EUR 34,900 and +EUR 16,000. Elsewhere we
take the middle. Here it would be -EUR 9,500, which cannot be right: fewer than 0.1% of households are below zero, and to pull a tenth's average
below zero they would each have to owe hundreds of thousands of euros. **We set the lower limit at zero** and take the middle, +EUR 8,000; the
second tenth is then +EUR 35,000.

## Pensions and valuables out

18% of households hold a voluntary pension or whole life insurance, and it is 8% of all financial assets. No table gives the poorest fifth's, so
this is an assumption: EUR 1,500 taken out in the deep case, EUR 1,000 central, EUR 500 shallow.

## Debt the survey misses

| Loans other than mortgages, per household | EUR |
|---|---|
| National accounts as the ECB shares them out, poorest half, fourth quarter of 2023 | 3,300 |
| The survey, all households | 1,500 |
| Left unexplained | 1,800 |

**Shallow:** the rest spread evenly over the poorest half (EUR 1,800). **Deep:** all of it on the poorest fifth (EUR 4,400). **Central:** the
middle (EUR 3,100). **Mortgages are not adjusted:** the accounts put the average household's at EUR 40,400, the survey at EUR 26,500, so our
figures are probably on the high side.

**Sole traders' loans, shallow end only** (`../sole_traders.md`). The accounts count a sole trader's business loan as household debt; the survey has already taken it off the value of the business. Sole traders have 18% of banks' consumer and other loans to households here. The shallow case takes that share of the accounts' EUR 3,300 back out, EUR 600 a household, which puts the shallow end of the poorest fifth at EUR 19,800. Deep and central are unchanged.

## Unpaid tax

The National Audit Office found EUR 772 million of arrears owed by the self-employed, EUR 621 million of it uncollectable (as reported in January
2023; the year of the figures is not given). The EUR 151 million left is about EUR 700 a household. Deep: EUR 700. Central: EUR 300. Shallow:
nothing. Social contributions and other people's arrears are not counted. At the end of 2023 all arrears, companies included, were reported at
EUR 6.8 billion, mostly on estimated assessments.

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households.

## Not done

- The central bank's paper and the audit office's report were not read: both sites refuse automated fetches.
- No records: the tenths stay modelled. No rich list is added.
