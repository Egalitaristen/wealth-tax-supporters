# Slovenia: how our figures follow from the sources

**Published figures** are the household survey with interviews from September 2023 to May 2024 (Banka Slovenije, as the European Central
Bank tabulates it). It publishes fifths: the poorest averages **+EUR 8,200**, and 1.7% of households are below zero. **Grade C**: the figures
count pensions and valuables, which our standard leaves out.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | 2,000 | **4,000** | 6,300 |
| Poorest tenth, modelled | -28,400 | **-11,900** | 3,700 |
| Second tenth, modelled | 4,600 | **19,900** | 34,200 |

**The missed debt is not spread evenly over the two tenths.** In the deep case the poorest takes 81% of their debt, in the shallow case half,
and at the centre halfway between: what the countries that publish debt by tenth show (`../tenth_debt.md`).

**The ECB's accounts agree on the sign of the poorest tenth.** They give the poorest tenth debts of 132% of its assets in 2024, and the
second tenth 36%. They leave cars and valuables out and raise debts to the national accounts' total, so only the sign and the order compare
with ours.

Euros per household, 2023. The fifth is the survey's own group, **grade C**. The tenths are modelled, **grade D**.

## Who the poorest fifth are

Mostly not homeowners: 9% of them own their home, against 76% of all households. Financial assets are 29% of what they own, and the median
holding is EUR 1,000.

## The tenths

Nothing finer than fifths is published. The percentiles (P10 EUR 5,600, P20 EUR 35,000) and the fifth's average limit the poorest tenth to
between -EUR 18,600 and +EUR 5,600. We take the middle, -EUR 6,500; the second tenth is then +EUR 22,900.

**The central tenth is probably too deep.** The same rule tried where the tenth is known (`../portugal/split_check.csv`) put Italy, whose
percentiles look like these, EUR 2,400 too low. And only 1.7% of households are below zero. We keep the one rule used for every country.

## Pensions and valuables out

1% of households hold a voluntary pension or whole life insurance, and valuables are 0.3% of real assets. EUR 100 is taken out, the same in
all three cases.

## Debt the survey misses

| Loans other than mortgages, per household | EUR |
|---|---|
| National accounts as the ECB shares them out, poorest half, first quarter of 2024 | 5,200 |
| The survey, all households | 2,900 |
| Left unexplained | 2,300 |

**Shallow:** the rest spread evenly over the poorest half (EUR 2,300). **Deep:** all of it on the poorest fifth (EUR 5,800). **Central:** the
middle (EUR 4,000). The survey publishes no figure for its own poorest half. The accounts may include car leases, which our standard leaves
out; no figure was looked for.

**Mortgages are not adjusted.** The accounts put the poorest half's mortgages at EUR 10,100 a household; the survey's average for all
households is EUR 5,200. Our figures are therefore probably on the high side.

**Sole traders' loans, shallow end only** (`../sole_traders.md`). The accounts count a sole trader's business loan as household debt; the survey has already taken it off the value of the business. Sole traders have 9% of banks' consumer and other loans to households here. The shallow case takes that share of the accounts' EUR 5,200 back out, EUR 500 a household, which puts the shallow end of the poorest fifth at EUR 6,300. Deep and central are unchanged.

## Unpaid tax and social contributions

Individuals, sole traders and farmers included, owed the Financial Administration EUR 409 million at the end of 2024. Of all tax debt, 47% is
only conditionally collectible: the debtor is insolvent, has moved or died, or has nothing to seize. That share is taken off, as for the other
countries. It leaves about EUR 250 a household. Deep: EUR 300. Central: EUR 100. Shallow: nothing.

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households.

## Not done

- No records: the tenths stay modelled until the survey's household records are obtained from the ECB on application.
- The fifths are not re-ranked. No rich list is added.
