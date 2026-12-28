# Portugal: how our figures follow from the sources

**Published figures** are the household survey of 2024 (Statistics Portugal with Banco de Portugal), as corrected on 5 August 2026 after an
error in the survey weights. It publishes fifths: the poorest averages **+EUR 2,200**. **Grade C**: debt is probably under-reported, and the
figures count voluntary pension plans and valuables, which our standard leaves out.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | -7,600 | **-4,400** | -800 |
| Poorest tenth, modelled | -26,400 | **-13,600** | -1,700 |
| Second tenth, modelled | -6,700 | **+4,700** | +14,800 |

**The missed debt is not spread evenly over the two tenths.** In the deep case the poorest takes 81% of their debt, in the shallow case half,
and at the centre halfway between: what the countries that publish debt by tenth show (`../tenth_debt.md`).

Euros per household, 2024. The fifth is the survey's own group, **grade C**. The tenths are modelled, **grade D**.

## The tenths

Nothing finer than fifths is published. The percentiles (P10 EUR 1,300, P20 EUR 16,000) and the fifth's average limit the poorest tenth to
between -EUR 11,600 and +EUR 1,300 (`../tenth_limits.csv`). We take the middle, -EUR 5,200; the second tenth is then +EUR 9,600.

The same rule tried where the poorest tenth is known (`split_check.csv`) misses by EUR 400 (Finland), 800 (Austria), 1,500 (Spain) and
2,400 (Italy). Only Austria's is the same survey. The simulation in `differences.md`, built another way, gives -EUR 6,300.

## Pensions and valuables out

From Portugal's own tables: 3.0% of the poorest fifth hold a voluntary pension plan (median EUR 1,700) and 3.4% hold valuables (EUR 1,500).
That takes out EUR 100 to 200 a household.

## Debt the survey misses

Non-mortgage debt per household:

- Survey, all households: EUR 2,500 (average debt, times the share with debt, times the non-mortgage share of debt). Not published for the
  poorest half.
- ECB distributional accounts, poorest half, second quarter of 2024: EUR 5,700.

The gap is EUR 3,200 per household of the poorest half. **Shallow:** evenly over the poorest half. **Deep:** all of it on the poorest fifth
(EUR 8,100). **Central:** the midpoint (EUR 5,700). The two tenths split it (above).

**This differs from Austria's file,** whose deep case puts the whole gap on the poorest tenth. Here that would take the tenth to about
-EUR 28,000. The accounts put this tenth's debts at 138% of its assets, so a figure that low needs about EUR 70,000 of assets, and only 3.4%
of the fifth own a home.

**Cross-check.** The accounts give debts of 138% of assets for the poorest tenth and 83% for the second: the first below zero, the second a
little above. Our central cases agree in sign. No amounts are published for single tenths.

**Mortgages are not adjusted.** The accounts put the poorest half's mortgages at EUR 22,900 per household; the survey publishes no average to
set against it.

**Sole traders' loans, shallow end only** (`../sole_traders.md`). The accounts count a sole trader's business loan as household debt; the survey has already taken it off the value of the business. Sole traders have 6% of banks' consumer and other loans to households here. The shallow case takes that share of the accounts' EUR 5,700 back out, EUR 300 a household, which puts the shallow end of the poorest fifth at -EUR 800. Deep and central are unchanged.

## Unpaid tax

All debtors owed the tax authority EUR 27.9bn at the end of 2025, of which 36% is classed as uncollectable (a press report of the
authority's figures). We take individuals to owe 38% of the rest, their share in Italy and Greece: EUR 1,500 per household. Added: deep
-EUR 1,500, central -800. Social security arrears were not found.

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households, since nothing published says who owes it. Deep: all of it. Shallow: nothing. Central: the middle.

## Not done

- No records: the tenths stay modelled until the survey's household records are obtained from the ECB on application.
- The fifths are not re-ranked. No rich list is added.
- Leasing is not recorded here.
