# Lithuania: how our figures follow from the sources

**Published figures** are the household survey with interviews from September 2024 to March 2025 (Lietuvos bankas, as the European Central
Bank tabulates it). Debts are read from registers rather than asked. It publishes fifths: the poorest averages **+EUR 14,900**, and 0.4% of
households are below zero, against 3.6% in the euro area. **Grade C**: the figures count pensions and valuables, which our standard leaves
out.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | 12,500 | **13,300** | 14,200 |
| Poorest tenth, modelled | -4,700 | **4,800** | 14,100 |
| Second tenth, modelled | 12,600 | **21,800** | 30,800 |

**The missed debt is not spread evenly over the two tenths.** In the deep case the poorest takes 81% of their debt, in the shallow case half,
and at the centre halfway between: what the countries that publish debt by tenth show (`../tenth_debt.md`).

**The ECB's accounts point the other way, so treat the sign as unsettled.** They give the poorest tenth debts of 122% of its assets in 2024,
and the second tenth 39%. They leave cars and valuables out and raise debts to the national accounts' total, so only the sign and the order
compare with ours. They put the tenth below zero, where our central case is above. Leaving cars out could explain it; we cannot tell from
what is published.

Euros per household. The fifth is the survey's own group, **grade C**. The tenths are modelled, **grade D**.

## Why the poorest are so far above zero

92% of households own their home, and 64% of the poorest fifth do. 81% own it without a mortgage. Only 16.5% of households owe anything.

## The tenths

Nothing finer than fifths is published. The percentiles (P10 EUR 14,800, P20 EUR 31,200) and the fifth's average limit the poorest tenth to
between -EUR 1,400 and +EUR 14,800. We take the middle, +EUR 6,700; the second tenth is then +EUR 23,100. The same rule is tried against
countries where the tenth is known in `../portugal/split_check.csv`: it misses by EUR 400 to 2,400.

## Pensions and valuables out

Voluntary pensions and whole life insurance are 12% of households' financial assets and are held by 13% of households. No table gives the
poorest fifth's. Its financial assets are 8.9% of its assets, so between EUR 1,300 and EUR 1,900 a household (the higher figure if it owes as
much as the average household). **Deep:** all but bank deposits is pensions (EUR 700 with valuables). **Shallow:** pensions are the same
part of it as among all households (EUR 200). **Central:** the middle (EUR 500).

## Debt the survey misses

| Loans other than mortgages, per household | EUR |
|---|---|
| National accounts as the ECB shares them out, poorest half, last quarter of 2024 | 1,060 |
| The survey, all households | 470 |
| Left unexplained | 590 |

**Shallow:** the rest spread evenly over the poorest half (EUR 600). **Deep:** all of it on the poorest fifth (EUR 1,500). **Central:** the
middle (EUR 1,000). The accounts' figure may include car leases, which our standard leaves out; no figure for households' leases was
reachable, so this step may be too large.

**Mortgages are not adjusted.** The accounts put the poorest half's mortgages at EUR 10,800 a household; the survey's average for all
households is EUR 5,900. The accounts give the poorest half EUR 16,500 a household net, where the survey's two poorest fifths average EUR
30,000, partly because the accounts leave out cars. Our figures are therefore probably on the high side.

**Sole traders' loans, shallow end only** (`../sole_traders.md`). The accounts count a sole trader's business loan as household debt; the survey has already taken it off the value of the business. Sole traders have 9% of banks' consumer and other loans to households here. The shallow case takes that share of the accounts' EUR 1,100 back out, EUR 100 a household, which puts the shallow end of the poorest fifth at EUR 14,200. Deep and central are unchanged.

## Unpaid contributions

217,017 people owed Sodra EUR 288 million in health insurance contributions at the end of March 2026: about EUR 170 a household. Part is owed
by people who have moved abroad and is cancelled when they show it. No share written off is published. Deep: EUR 200. Central: EUR 100.
Shallow: nothing.

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households.

## Not done

- No records: the tenths stay modelled until the survey's household records are obtained from the ECB on application.
- Lietuvos bankas published a paper on household wealth in December 2026. Its site refuses automated fetches, so it has not been read.
- No unpaid tax or social insurance contributions are counted: no total was found.
- The fifths are not re-ranked. No rich list is added.
