# Italy: how our figures follow from the sources

**Survey tenths** are our own tabulation of the Bank of Italy's 2022 household survey (SHIW, 9,641 households, weighted). To our standard:
dwellings and property + business equity + vehicles + financial assets - debts. The survey's own net wealth counts valuables and leaves
vehicles out; we swap the two. **Grade A** for the arithmetic; the answers themselves under-report debt and financial assets.

Check: the survey's own definition gives the richest tenth 52.4%, the Bank's published 52%.

**Our estimate** (`estimate.csv`) for the five poorest tenths. **Grade C**: the missing debt is inferred.

## Debt the survey misses

The ECB's distributional wealth accounts put loans other than for house purchase at EUR 302 billion at the end of 2022. The survey holds far
less. The accounts' line also holds sole traders' business loans, which matter in Italy. So there are three cases:

1. **Consumer credit, spread as the survey spreads it.** Consumer credit is taken as 43% of the line (Bank of Italy's split of non-mortgage
   debt, 2020). The survey holds about EUR 1,200 per household against EUR 5,200; each tenth gets its share of the missing part.
2. **Consumer credit, the same for every household**: EUR 3,950 each.
3. **The whole gap in the poorest half, the same for each**: EUR 6,400. This includes business loans, so it is the deepest case.

For each tenth the central figure is the middle of the three. **Our judgement:** the choice of cases.

## Unpaid tax and social security

Individuals owed the collection agency EUR 457bn in January 2025 (18.8 million people): tax, social security, fines and local charges. The
agency expects nothing back from 42% of all it holds; we take the same share off what individuals owe, which leaves EUR 264bn, EUR 10,500 per
household. Added: deep -EUR 10,500, central -5,300. The survey is of 2022, the debts of 2025.

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -16,900 | **-10,800** | -4,000 |
| Second tenth | -5,400 | **+2,300** | +8,900 |

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households, since nothing published says who owes it. Deep: all of it. Shallow: nothing. Central: the middle.

## Not done

- The tenths are not re-ranked after the debt step.
- No case multiplies each household's own debts up (about -EUR 33,000 for the poorest tenth). Register matching says much of the missing
  debt belongs to households that report none: see `differences.md`, which also shows where WID's figure comes from.
- Tenths 6 to 10 are not adjusted.
- Italy is not yet in `../tenths.csv`, so the site's page does not draw it.
- No rich list is added. The survey's richest tenth holds 52%, the ECB accounts 58%.

## Use of the survey

Banca d'Italia releases the records for research purposes. Cite: Banca d'Italia, Survey on Household Income and Wealth, 2022 annual archive.
Only totals by group are kept here. The Bank asks authors to send it the reference; not yet done.

## The poorest tenth, limits

In the European tables (2023 wave) a tenth of households have less than +EUR 5,200 and a fifth less than +EUR 26,400. With the fifth's
average, the poorest tenth averages between **-EUR 12,800 and +EUR 5,200** (`../tenth_limits.csv`). These are limits on the
survey as published: pensions and valuables counted, missed debt not added. Sampling error is not in them. Our own tabulation of the household records, above, gives the real tenth.
