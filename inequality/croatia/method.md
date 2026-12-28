# Croatia: how our figures follow from the sources

**Published figures** are the household survey with interviews from September 2023 to March 2024 (Croatian National Bank). It publishes
fifths: the poorest averages **+EUR 16,900**, and 0.9% of households are below zero. **Grade C**: the figures count pensions and valuables,
which our standard leaves out.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | 10,400 | **12,500** | 14,800 |
| Poorest tenth, modelled | -19,400 | **-2,800** | 13,000 |
| Second tenth, modelled | 12,200 | **27,800** | 42,500 |

**The missed debt is not spread evenly over the two tenths.** In the deep case the poorest takes 81% of their debt, in the shallow case half,
and at the centre halfway between: what the countries that publish debt by tenth show (`../tenth_debt.md`).

**The ECB's accounts agree on the sign of the poorest tenth.** They give the poorest tenth debts of 136% of its assets in 2023, and the
second tenth 57%. They leave cars and valuables out and raise debts to the national accounts' total, so only the sign and the order compare
with ours.

Euros per household, 2023. The fifth is the survey's own group, **grade C**. The tenths are modelled, **grade D**.

## What the poorest fifth has and owes

An average household of the fifth, from the central bank's tables (our arithmetic). The tables' means are over the households that hold the
item; multiplied by the share that do, they add up to the published net wealth.

| Owns | EUR | Owes | EUR |
|---|---|---|---|
| Home | 13,100 | Home loan | 2,700 |
| Bank deposits | 3,400 | Other debt | 2,500 |
| Cars | 3,300 | | |
| Other property | 1,600 | | |
| Other financial assets, pensions included | 500 | | |
| Other goods | 200 | | |
| **All** | **22,100** | **All** | **5,200** |

47% of these households own their home, 5% have a mortgage and 32% owe something.

## The tenths

Nothing finer than fifths is published. The percentiles (P10 EUR 15,100, P20 EUR 43,500) and the fifth's average limit the poorest tenth to
between -EUR 9,700 and +EUR 15,100. We take the middle, +EUR 2,700; the second tenth is then +EUR 31,100. The same rule is tried against
countries where the tenth is known in `../portugal/split_check.csv`: it misses by EUR 400 to 2,400. The limits here are unusually wide.

## Pensions and valuables out

5% of the fifth's households hold a voluntary pension or life insurance; the amount is not published. All its financial assets but deposits
come to EUR 500. **Deep:** all of that is pensions, with valuables (EUR 500). **Shallow:** pensions are the same part of its financial
assets as among all households (EUR 300 with valuables). **Central:** the middle (EUR 400).

## Debt the survey misses

| Loans other than mortgages, per household of the poorest half | EUR |
|---|---|
| National accounts as the ECB shares them out, last quarter of 2023 | 4,600 |
| The survey, from its fifths | 2,500 |
| Left unexplained | 2,100 |

**Shallow:** the rest spread evenly over the poorest half (EUR 2,100). **Deep:** all of it on the poorest fifth (EUR 5,200). **Central:** the
middle (EUR 3,600). The accounts may include car leases, which our standard leaves out; no figure was looked for.

**Mortgages are not adjusted.** The accounts put the poorest half's mortgages at EUR 6,200 a household, the survey at about EUR 3,900. The
accounts give the poorest half EUR 19,300 a household net, the survey about EUR 57,000. Our figures are therefore probably on the high side.

**Sole traders' loans, shallow end only** (`../sole_traders.md`). The accounts count a sole trader's business loan as household debt; the survey has already taken it off the value of the business. Sole traders have 6% of banks' consumer and other loans to households here. The shallow case takes that share of the accounts' EUR 4,600 back out, EUR 300 a household, which puts the shallow end of the poorest fifth at EUR 14,800. Deep and central are unchanged.

## Unpaid tax and social contributions

The Tax Administration's list of 31 October 2026 has 26,210 citizens owing EUR 980 million and 4,017 sole traders owing EUR 231 million, about
EUR 800 a household in all. It leaves out debts below EUR 1,990.84 (citizens) or EUR 13,272.28 (sole traders) and debts being paid in
instalments, and no written-off share applies to it. Deep: EUR 800. Central: EUR 400. Shallow: nothing.

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households.

## Not done

- **Blocked accounts are not counted** (`gaps.md`). 194,584 citizens had accounts blocked for unpaid debts at the end of November 2026.
- No records: the tenths stay modelled until the survey's household records are obtained from the ECB on application.
- The fifths are not re-ranked. No rich list is added.
