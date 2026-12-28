# France: how our figures follow from the sources

**Published fifths** are INSEE's 2023-2024 wealth survey (interviews June 2023 to January 2024) as the European Central Bank tabulates it
by fifths of net wealth. **Grade C**: debt is under-reported and some valuables are counted.

**INSEE's own tables** rank households by gross wealth, before debt. They show what the bottom holds and owes, but a household deep in debt
can sit anywhere in that ranking, so they are not shown as net wealth tenths. For recent years INSEE's one net figure by tenth is the threshold:
a tenth of households have less than EUR 4,600. Its 2018 yearbook gives more, once: assets and debts for each tenth of net wealth in the
2015 survey (used below).

**Our estimate** (`estimate.csv`) for the two poorest fifths and tenths. **Grade C**; the tenths are modelled (below).

## Step 1: retirement savings and life insurance out

The standard leaves out pensions; savings-type life insurance goes with them, because most sources cannot keep the two apart. INSEE gives both
as shares of gross wealth by gross tenth: about EUR 300 per household in the two poorest tenths and EUR 4,300 in the next two. **Our
judgement:** we apply the gross-tenth amounts to the net fifths.

## Step 2: jewellery and other valuables out

They count at the household's own estimate. From the ECB's tables, valuables average about EUR 13,500 per French household, far more than
elsewhere. **Assumption:** each fifth holds the same multiple of that average as the matching quarter in Spain (12% and 29%): about EUR 1,600
in the poorest fifth, EUR 4,000 in the second.

## Step 3: debt the survey misses

- Loans other than for house purchase, poorest half, from the ECB's distributional wealth accounts, average of the second quarter of 2023
  to the first of 2024: about EUR 6,000 per household.
- Consumer debt in INSEE's tables for the poorest five tenths of gross wealth: about EUR 1,900.
- Missing: about EUR 4,100 per household.

Two cases and their midpoint: the same for every household, or in proportion to the consumer debt each fifth reports (which puts less in the
poorest fifth and more in the second).

**Our judgements:** that the gap is consumer debt (the accounts' line also holds sole traders' and other non-housing loans, so the step may be
too large), and that debt by gross tenth stands for debt by net fifth.
Nothing is taken back out for sole traders here (`../sole_traders.md`).

## What this gives

The poorest fifth goes from +EUR 3,100 to about -EUR 2,200 (-2,900 to -1,500).

The accounts point the same way: in the poorest tenth, debts are about 139% of assets. INSEE's 2015 survey had 126%.

## The poorest two tenths

**Modelled, grade D.** The survey's limits put the poorest tenth's average between -EUR 7,400 and +EUR 1,600 as published (below). We
start from the middle, -2,900, and give the second tenth what is left of the fifth, +9,100.

INSEE's 2015 survey is the check. It found the poorest tenth of net wealth at **-EUR 3,200** on average, with assets of 12,500 and debts of
15,700, and the second tenth at +6,000 (jewellery, household goods and life insurance counted). Between 2015 and 2024 the line under which
the second tenth falls rose from EUR 10,100 to 13,200.

| EUR per household | Deepest | Central | Shallowest |
|---|---|---|---|
| Poorest tenth | -13,500 | **-9,000** | -4,400 |
| Second tenth | -1,400 | **+4,600** | +10,500 |

The same steps as for the fifth, with one difference. **The debt the survey misses need not be spread evenly over the fifth.** In 2015 the
poorest tenth owed about EUR 4,100 per household for vehicles, refinancing and other consumption, the second 1,100: 78% of the two tenths'
consumer debt was in the poorest. Each tenth takes the larger and the smaller of two cases, the same amount for every household (4,100), or
the fifth's share in proportion to debt split 78 to 22 (4,200 and 1,200), and the centre is halfway.

Most of the poorest tenth's debt in 2015 was for property (64%: the main home, other property or land, major works), loans larger than
what the household holds. Our step adds consumer debt only.

## Not done

- The fifths and tenths are not re-ranked. No top estimate is added beyond the sources' own: the survey's richest tenth holds 51%, the ECB accounts 54-55%.

## The poorest tenth, limits

In the European tables (2023 wave) a tenth of households have less than +EUR 4,600 and a fifth less than +EUR 13,600. With the fifth's
average, the poorest tenth averages between **-EUR 7,400 and +EUR 1,600** (`../tenth_limits.csv`). These are limits on the
survey as published: pensions and valuables counted, missed debt not added. Sampling error is not in them. The limits cross zero. INSEE's
2015 figure for the poorest tenth, -EUR 3,200, is inside them.
