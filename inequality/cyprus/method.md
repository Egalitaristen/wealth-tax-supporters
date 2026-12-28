# Cyprus: how our figures follow from the sources

**Published figures** are the household survey with interviews from April to December 2023 (Central Bank of Cyprus, as the European Central
Bank tabulates it). It publishes fifths: the poorest averages **-EUR 12,400**, and 3.5% of households are below zero. **Grade C**: the figures
count pensions and valuables, which our standard leaves out.

**Coverage: the government-controlled south only.** The survey, the ECB's accounts, the household count and the tax total all leave out the
north of the island, under the self-declared Turkish Republic of Northern Cyprus. Nothing here says anything about households there.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | -38,200 | **-30,100** | -19,900 |
| Poorest tenth, modelled | -89,400 | **-61,100** | -35,200 |
| Second tenth, modelled | -22,900 | **900** | 21,200 |

**The missed debt is not spread evenly over the two tenths.** In the deep case the poorest takes 81% of their debt, in the shallow case half,
and at the centre halfway between: what the countries that publish debt by tenth show (`../tenth_debt.md`).

**The ECB's accounts agree on the sign of the poorest tenth.** They give the poorest tenth debts of 185% of its assets in 2023, and the
second tenth 77%. They leave cars and valuables out and raise debts to the national accounts' total, so only the sign and the order compare
with ours.

Euros per household, 2023. The fifth is the survey's own group, **grade C**. The tenths are modelled, **grade D**.

## Who is below zero

**Confirmed** (arithmetic on the published figures): 3.5% of households, about one in 29, are below zero, and on average they owe at least
**EUR 79,000** more than they own. The poorest tenth cannot average more than -EUR 27,700, and the rest of that tenth is not below zero.

Few of the poorest fifth own their home: 11%, against 74% of all households. Financial assets are 8% of what they own, and the median holding
is EUR 600.

## The tenths

Nothing finer than fifths is published. The percentiles (P10 EUR 2,900, P20 EUR 24,100) and the fifth's average limit the poorest tenth to
between -EUR 48,900 and -EUR 27,700. We take the middle, -EUR 38,300; the second tenth is then +EUR 13,500.

## Pensions and valuables out

14% of households hold a voluntary pension or whole life insurance (median EUR 7,700), and valuables are 0.3% of real assets. The survey notes
that pensions were not collected from many households. No table gives the poorest fifth's holdings, so this is an assumption: EUR 500 taken
out in the deep case, EUR 300 central, EUR 100 shallow.

## Debt the survey misses

| Loans other than mortgages, per household | EUR |
|---|---|
| National accounts as the ECB shares them out, poorest half, third quarter of 2023 | 14,300 |
| The survey, all households | 4,900 |
| Left unexplained | 9,400 |

**Shallow:** the rest spread evenly over the poorest half (EUR 9,400). **Deep:** all of it on the poorest fifth (EUR 23,600). **Central:** the
middle (EUR 16,500). The survey publishes no figure for its own poorest half. This is the largest step, and most of the width of the range.
The accounts may include car leases, which our standard leaves out; no figure was looked for.

**Mortgages are not adjusted.** The accounts put the average household's mortgages at EUR 40,700; the survey at EUR 38,300.

**Sole traders' loans, shallow end only** (`../sole_traders.md`). The accounts count a sole trader's business loan as household debt; the survey has already taken it off the value of the business. Sole traders have 14% of banks' consumer and other loans to households here. The shallow case takes that share of the accounts' EUR 14,300 back out, EUR 2,000 a household, which puts the shallow end of the poorest fifth at -EUR 19,900. Deep and central are unchanged.

## Unpaid tax

The Audit Office found EUR 3.1 billion of overdue tax at the end of 2023, of which about EUR 1.4 billion was at risk of never being collected.
No split between people and companies was found, so people are taken to owe 38% of it, as for every country with only a total. That comes to
EUR 1,700 a household in the deep case, EUR 900 central and nothing shallow. Social insurance arrears are not counted: no total was found.

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households.

## Not done

- No records: the tenths stay modelled until the survey's household records are obtained from the ECB on application.
- The fifths are not re-ranked. No rich list is added.
