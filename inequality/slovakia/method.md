# Slovakia: how our figures follow from the sources

**Published figures** are the household survey with interviews from October 2023 to February 2024 (National Bank of Slovakia, 2,128
households), as the European Central Bank tabulates it. It publishes fifths: the poorest averages **+EUR 24,100**, and 0.9% of households are
below zero. **Grade C**: the figures count pensions and valuables, which our standard leaves out.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | 12,700 | **16,300** | 20,000 |
| Poorest tenth, modelled | -28,900 | **-4,100** | 18,900 |
| Second tenth, modelled | 13,800 | **36,700** | 57,700 |

**The missed debt is not spread evenly over the two tenths.** In the deep case the poorest takes 81% of their debt, in the shallow case half,
and at the centre halfway between: what the countries that publish debt by tenth show (`../tenth_debt.md`).

**The ECB's accounts point the other way, so treat the sign as unsettled.** They give the poorest tenth debts of 80% of its assets in 2023,
and the second tenth 58%. They leave cars and valuables out and raise debts to the national accounts' total, so only the sign and the order
compare with ours. They put the tenth above zero, where our central case is below. The accounts spread missed debt in proportion to what
households report; we put more of it on the poorest (tested below).

Euros per household, 2023. The fifth is the survey's own group, **grade C**. The tenths are modelled, **grade D**: the percentiles (P10
EUR 23,000, P20 EUR 59,400) and the fifth's average put the poorest tenth between -EUR 11,200 and +EUR 23,000, and we take the middle.

## Pensions and valuables out

6% of the poorest fifth's households hold a voluntary pension or whole life insurance (median EUR 3,000 among them), and it is 8.5% of the
fifth's financial assets. Valuables are 0.5% of all households' real assets. No table gives the fifth's average amount, so this is an
assumption: EUR 800 taken out in the deep case, EUR 500 central, EUR 300 shallow.

## Debt the survey misses

| Loans other than mortgages, per household | EUR |
|---|---|
| National accounts as the ECB shares them out, poorest half, fourth quarter of 2023 | 5,400 |
| The survey, all households | 1,400 |
| Left unexplained | 4,000 |

**Shallow:** the rest spread evenly over the poorest half (EUR 4,000). **Deep:** all of it on the poorest fifth (EUR 10,100). **Central:** the
middle (EUR 7,100). **This is the largest step here. It was tested** (below). **Mortgages are not adjusted:** the accounts put the average household's at
EUR 22,500, the survey at EUR 16,300.

**Sole traders' loans, shallow end only** (`../sole_traders.md`). The accounts count a sole trader's business loan as household debt; the survey has already taken it off the value of the business. Sole traders have 3% of banks' consumer and other loans to households here. The shallow case takes that share of the accounts' EUR 5,400 back out, EUR 200 a household, which puts the shallow end of the poorest fifth at EUR 20,000. Deep and central are unchanged.

**Is the added debt too large?** Tested on 28 December 2026; no estimate changed.

- **The total is not.** The accounts hold about EUR 30,200 of loans per household, the survey about EUR 17,700. We add EUR 4,000 to each
  household of the poorest half. That half then averages roughly EUR 60,000 (from the survey's fifths), still above the accounts' own
  EUR 55,500, which leave cars out.
- **The spread is in line with measured countries.** Our central case puts 70% of the half's missed debt on the poorest fifth and 46% on the
  poorest tenth; where debt is recorded by tenth the medians are about 68% and 60% (`../tenth_debt.md`). The deep case (all on the fifth,
  81% on the tenth) goes beyond the most concentrated of them.
- **The sign stays unsettled for another reason:** the survey allows the poorest tenth to average anything from -EUR 11,200 to +EUR 23,000
  before any debt is added.

## Unpaid tax and social contributions

| On record | Owed by | EUR | Counted as individuals' |
|---|---|---|---|
| Tax arrears, end of 2020 (Supreme Audit Office) | Individuals | 199m | 199m |
| Social insurance, end of 2023, less hospitals (416m) and claims on other EU states (48m) | All payers | 511m | 38%: 194m |
| Health premiums at Dovera, May 2023 (press) | Self-payers and self-employed | 222m | 222m |
| Health premiums at VsZP and Union, overdue, end of 2023 | All payers | 444m | 38%: 169m |

EUR 784m over 1.72 million households is EUR 500 a household, rounded. Deep: EUR 500. Central: EUR 200. Shallow: nothing. All four are what
the collectors still carry, so written-off debts are already out.

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households.

## Not done

- The Financial Administration's annual report for 2023 was not read (its site did not load), so the tax figure is from 2020.
- Tax and social debts passed to the state collection agency (Slovenska konsolidacna) are not counted.
- No records: the tenths stay modelled. No rich list is added.
