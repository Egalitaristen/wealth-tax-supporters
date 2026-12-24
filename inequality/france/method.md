# France: how our figures follow from the sources

**Published fifths** are INSEE's 2023-2024 wealth survey (interviews June 2023 to January 2024) as the European Central Bank tabulates it
by fifths of net wealth. **Grade C**: debt is under-reported and some valuables are counted.

**INSEE's own tables** rank households by gross wealth, before debt. They show what the bottom holds and owes, but a household deep in debt
can sit anywhere in that ranking, so they are not shown as net wealth tenths. INSEE's one net figure by tenth is the threshold: a tenth of
households have less than EUR 4,600.

**Our estimate** (`estimate.csv`) for the two poorest fifths. **Grade C**.

## Step 1: retirement savings out

The standard leaves out pensions. INSEE gives their share of gross wealth by gross tenth; in the two poorest tenths they average about
EUR 50, and about EUR 500 in the next two. **Our judgement:** we apply the gross-tenth amounts to the net fifths. Life insurance stays.

## Step 2: debt the survey misses

- Loans other than for house purchase, poorest half, from the ECB's distributional wealth accounts, average of the second quarter of 2023
  to the first of 2024: about EUR 6,000 per household.
- Consumer debt in INSEE's tables for the poorest five tenths of gross wealth: about EUR 1,900.
- Missing: about EUR 4,100 per household.

Two cases and their midpoint: the same for every household, or in proportion to the consumer debt each fifth reports (which puts less in the
poorest fifth and more in the second).

**Our judgements:** that the gap is consumer debt (the accounts' line also holds sole traders' and other non-housing loans, so the step may be
too large), and that debt by gross tenth stands for debt by net fifth.

## What this gives

The poorest fifth goes from +EUR 3,100 to about -EUR 300. The range, -EUR 1,100 to +EUR 400, crosses zero.

The accounts point the same way: in the poorest tenth, debts are about 139% of assets.

## Not done

- Household goods and valuables are not removed: the split is published by gross tenth only, and the ECB's fifths already leave out part of
  them. Removing them would lower the poorest fifth further.
- The fifths are not re-ranked. No top estimate is added beyond the sources' own: the survey's richest tenth holds 51%, the ECB accounts 54-55%.
