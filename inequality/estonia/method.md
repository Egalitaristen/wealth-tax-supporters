# Estonia: how our figures follow from the sources

**Published figures** are the household survey of 2024 (Statistics Estonia with Eesti Pank). Debts and most savings are read from banks' and
public registers rather than asked. It publishes fifths: the poorest averages **+EUR 6,100**. **Grade C**: the figures count pensions and
valuables, which our standard leaves out.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | 2,800 | **3,600** | 4,600 |
| Poorest tenth, modelled | -14,900 | **-5,200** | 4,500 |
| Second tenth, modelled | 2,900 | **12,400** | 21,800 |

**The missed debt is not spread evenly over the two tenths.** In the deep case the poorest takes 81% of their debt, in the shallow case half,
and at the centre halfway between: what the countries that publish debt by tenth show (`../tenth_debt.md`).

Euros per household, 2024. The fifth is the survey's own group, **grade C**. The tenths are modelled, **grade D**.

## What the poorest fifth has and owes

From Eesti Pank's tables of each fifth's share of the total (our arithmetic): assets of EUR 12,500 and debts of EUR 6,600 a household, of which
EUR 3,900 is mortgages and EUR 2,700 other debt. Financial assets are EUR 4,000, of which EUR 1,800 is in bank accounts. 28% own their home.
Assets less debts come to EUR 5,900, against the published EUR 6,100.

## The tenths

Nothing finer than fifths is published. The percentiles (P10 EUR 6,000, P20 EUR 23,100) and the fifth's average limit the poorest tenth to
between -EUR 10,900 and +EUR 6,000. We take the middle, -EUR 2,500; the second tenth is then +EUR 14,700. The same rule is tried against
countries where the tenth is known in `../portugal/split_check.csv`: it misses by EUR 400 to 2,400.

## Pensions and valuables out

The 2024 survey counts second-pillar pensions for the first time; earlier Estonian surveys did not. No table gives the poorest fifth's
pensions. We know its financial assets (EUR 4,000) and its bank deposits (EUR 1,800), so everything else is at most EUR 2,200.
**Deep:** all of that is pensions. **Shallow:** pensions are the same part of it as among all households (49%), EUR 1,100. **Central:** the
middle. About EUR 50 for valuables is added to each. Both tenths take the fifth's adjustment.

## Debt the survey misses

| Loans other than mortgages, all households | EUR billion |
|---|---|
| National accounts as the ECB shares them out, second quarter of 2024 | 2.50 |
| Car leases held by private persons (Finantsinspektsioon; the middle of end-2023 and end-2024) | 0.96 |
| The survey | 1.40 |
| Left unexplained | 0.14 |

The survey does not collect car leases, and our standard keeps a leased car and what is owed on it out of the headline. With them taken off,
the accounts exceed the survey by about EUR 140 million. The supervisor's own total for consumer and card loans at the end of 2024, EUR 1.4
billion, matches the survey. **Shallow:** the rest spread evenly over the poorest half (EUR 500). **Deep:** all of it on the poorest fifth
(EUR 1,100). **Central:** the middle (EUR 800).

This sets totals against totals. The other country files set the accounts' poorest half against the survey's average household, which needs no
lease figure; with leases taken off, that would give nothing here.

**Mortgages are not adjusted.** The accounts hold EUR 11.4 billion of mortgages and the survey EUR 9.3 billion.

**Sole traders' loans, shallow end only** (`../sole_traders.md`). The accounts count a sole trader's business loan as household debt; the survey has already taken it off the value of the business. Sole traders have 1% of banks' consumer and other loans to households here. The shallow case takes that share of the accounts' EUR 2.5bn for all households back out, EUR 100 a household of the poorest half, which puts the shallow end of the poorest fifth at EUR 4,600. Deep and central are unchanged.

## Unpaid tax

Individuals owed the Tax and Customs Board EUR 25 million at the end of 2025. That is about EUR 40 a household, which rounds to nothing.

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households.

## Not done

- No records: the tenths stay modelled until the survey's household records are obtained from the ECB on application.
- The fifths are not re-ranked. No rich list is added.
- How many households lease a car, and what they pay, is not recorded here.
