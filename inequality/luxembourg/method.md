# Luxembourg: how our figures follow from the sources

**Published figures** are the household survey with interviews from October to December 2023 (Banque centrale du Luxembourg and LISER, as the
European Central Bank tabulates it). It publishes fifths: the poorest averages **+EUR 5,100**, and 3.2% of households are below zero.
**Grade C**: the figures count pensions and valuables, which our standard leaves out. Cross-border workers live abroad and are not in it.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | -25,600 | **-16,100** | -4,900 |
| Poorest tenth, modelled | -111,000 | **-62,300** | -16,000 |
| Second tenth, modelled | -14,500 | **30,100** | 71,200 |

**The missed debt is not spread evenly over the two tenths.** In the deep case the poorest takes 81% of their debt, in the shallow case half,
and at the centre halfway between: what the countries that publish debt by tenth show (`../tenth_debt.md`).

**The ECB's accounts agree on the sign of the poorest tenth.** They give the poorest tenth debts of 131% of its assets in 2023, and the
second tenth 70%. They leave cars and valuables out and raise debts to the national accounts' total, so only the sign and the order compare
with ours.

Euros per household, 2023. The fifth is the survey's own group, **grade C**. The tenths are modelled, **grade D**.

## Who the poorest fifth are

Few own their home: 8%. 45% have debts, on average EUR 169,000 among those who do. The 8% with a mortgage owe EUR 567,000 on average.

## The poorest tenth are below zero in the survey itself

**Confirmed** (arithmetic on the published figures): the percentiles (P10 EUR 16,200, P20 EUR 76,800) and the fifth's average put the poorest
tenth between -EUR 66,600 and -EUR 6,000, although only 3.2% of households are below zero. Those households owe at least **EUR 18,000** more
than they own, on average. We take the middle, -EUR 36,300; the second tenth is then +EUR 46,500.

## Pensions and valuables out

60% of households hold a voluntary pension or whole life insurance, and it is 20% of all financial assets. The poorest fifth hold EUR 22,900 of
financial assets on average. No table gives their pensions, so this is an assumption: the same 20%, about EUR 4,600, plus EUR 600 of
valuables (1% of physical assets). Deep: EUR 7,500. Central: EUR 5,200. Shallow: EUR 2,900.

## Debt the survey misses

| Loans other than mortgages, per household | EUR |
|---|---|
| National accounts as the ECB shares them out, poorest half, fourth quarter of 2023 | 29,500 |
| The survey's own poorest half (central bank paper, tables B34 and B36) | 20,700 |
| Left unexplained | 8,800 |

**Shallow:** the rest spread evenly over the poorest half (EUR 8,800). **Deep:** all of it on the poorest fifth (EUR 22,000). **Central:** the
middle (EUR 15,400). The survey's averages among borrowers are noisy. **Mortgages are not adjusted.**

**Sole traders' loans, shallow end only** (`../sole_traders.md`). The accounts count a sole trader's business loan as household debt; the survey has already taken it off the value of the business. Sole traders have 6% of banks' consumer and other loans to households here. The shallow case takes that share of the accounts' EUR 29,500 back out, EUR 1,700 a household, which puts the shallow end of the poorest fifth at -EUR 4,900. Deep and central are unchanged.

## Unpaid tax and social contributions

Individuals owed EUR 276 million of overdue income tax on 30 September 2023 (not counting tax not yet due). Unpaid social contributions were
EUR 210 million, EUR 80 million of it owed by companies in bankruptcy; people are taken to owe 38% of the rest, as for every country with only
a total. That is about EUR 1,200 a household in the deep case, EUR 600 central and nothing shallow. Some of the income tax is owed by people
who work in Luxembourg and live abroad, so dividing by resident households overstates it.

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households.

## Not done

- No records: the tenths stay modelled until the survey's household records are obtained from the ECB on application.
- No rich list is added.
