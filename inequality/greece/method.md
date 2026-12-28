# Greece: how our figures follow from the sources

**Published figures** are the household survey with interviews in 2025 (Bank of Greece, as the European Central Bank tabulates it). It
publishes fifths: the poorest averages **+EUR 4,900**, and 0.6% of households are below zero. **Grade C**: the survey records a small part
of the debt that exists, and no unpaid tax or social security at all.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | -12,900 | **-5,300** | +3,200 |
| Poorest tenth, modelled | -27,400 | **-12,500** | +2,600 |
| Second tenth, modelled | -12,300 | **+1,900** | +15,700 |

**The missed debt is not spread evenly over the two tenths.** In the deep case the poorest takes 81% of their debt, in the shallow case half,
and at the centre halfway between: what the countries that publish debt by tenth show (`../tenth_debt.md`).

Euros per household, 2025. The range is wide because nobody publishes which households owe Greece's unpaid tax. The fifth is **grade C**,
the tenths **grade D**.

## The tenths

Nothing finer than fifths is published. The percentiles (P10 EUR 4,300, P20 EUR 16,800) and the fifth's average limit the poorest tenth to
between -EUR 7,000 and +EUR 4,300 (`../tenth_limits.csv`). We take the middle, -EUR 1,400; the second tenth is then +EUR 11,200.

The same rule tried where the poorest tenth is known (`split_check.csv`) misses by EUR 400 to 2,400. A simulation built another way
(`wid_scaling.csv`) gives +EUR 300 for the tenth.

## Pensions and valuables out

Voluntary pension plans are held by almost no Greek household, and valuables are 0.5% of real assets. Together that takes out EUR 100 at
most.

## Bank and card debt the survey misses

Non-mortgage debt per household:

- Survey, all households: EUR 620 (mean debt of the indebted, EUR 26,400, times the 19.3% with debt, times the non-mortgage share, 12.2%).
  Not published for the poorest half.
- ECB distributional accounts, poorest half, second quarter of 2025: EUR 2,250.

The gap is EUR 1,630 per household of the poorest half. **Shallow:** evenly over the poorest half. **Deep:** all of it on the poorest fifth
(EUR 4,100). **Central:** the midpoint (EUR 2,900). The two tenths split it (above).

**Mortgages are not adjusted.** The accounts put the poorest half's mortgages at EUR 7,200 per household; the survey's all-household average
is EUR 4,500, and nothing is published for the poorest half. This probably leaves our figures too high.

**Sole traders' loans, shallow end only** (`../sole_traders.md`). The accounts count a sole trader's business loan as household debt; the survey has already taken it off the value of the business. Sole traders have 30% of banks' consumer and other loans to households here. The shallow case takes that share of the accounts' EUR 2,250 back out, EUR 700 a household, which puts the shallow end of the poorest fifth at +EUR 3,200. Deep and central are unchanged.

## Unpaid tax and social security

These are debts, and in Greece they are very large. The survey does not ask about them and the accounts' loans do not include them.

| Owed by | Billion EUR | Source |
|---|---|---|
| Individuals, overdue to the tax office, October 2026 | 44.1 | Parliamentary Budget Office, from the tax office (AADE) |
| Self-employed and farmers, overdue social security, October 2026 | 24.7 | Collection centre (KEAO), report for the third quarter |
| For scale: all household loans, second quarter of 2025 | 93.4 | ECB accounts |

**Nothing published says which households owe them**, so every household takes the same average (4.56 million households, the accounts'
count). This is an assumption, not a measurement.

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households, since nothing published says who owes it. Deep: all of it. Shallow: only individuals' tax debts below EUR 10,000. Central: the middle.

- **Written off:** 15% of overdue tax is owed by insolvent debtors (EUR 8bn of 53bn) and is taken off what individuals owe the tax office.
  No such share is published for social security.
- **Shallow:** individuals' tax debts below EUR 10,000 (EUR 3.6bn, owed by 3.1 million people): **EUR 800** a household.
- **Deep:** all that is not written off: **EUR 13,600**.
- **Central:** the midpoint: **EUR 7,200**.

What could make it too deep: much of the debt is old and will never be collected (the tax office gets 92% of what it collects from EUR 26bn
of the debts, companies' included); some belongs to the dead; a sole trader may already have subtracted it from the value of the business.
What could make it too shallow: the people who cannot pay are likely to be poorer than average.

## Cross-check

The ECB's accounts give debts of 108% of assets for the poorest tenth and 43% for the second: the first just below zero on loans alone, the
second above. Our central cases agree in sign. No amounts are published for single tenths.

## Not done

- No records: the tenths stay modelled until the survey's household records are obtained from the ECB on application.
- The fifths are not re-ranked. No rich list is added.
- Leasing is not recorded here.
