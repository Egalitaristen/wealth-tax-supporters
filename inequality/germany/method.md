# Germany: how our figures follow from the sources

**Published fifths** are the Bundesbank's household survey (PHF 2023, interviews May 2023 to February 2024). **Grade C**: debt is
under-reported, private pensions are counted and valuables are mixed with vehicles.

**Our estimate** (`estimate.csv`) for the two poorest fifths and tenths. **Grade C**: the debt step rests on a modelled national-accounts figure.
The Bundesbank publishes no tenths, so the two poorest are modelled (below).

## Step 1: private pensions and life insurance out

The standard leaves out pensions of every kind. Subtracted: the share of the fifth holding them times the holders' average (annex table 9).
Poorest fifth: 12% x EUR 7,700.

## Step 2: jewellery and other valuables out

The survey lumps them with vehicles, at the household's own estimate. From the ECB's tables, valuables average about EUR 2,400 per German
household. **Assumption:** each fifth holds the same multiple of that average as the matching quarter in Spain (12% and 29%): about EUR 300 in
the poorest fifth, EUR 700 in the second.

## Step 3: debt the survey misses

The ECB's distributional wealth accounts scale the survey to the national accounts and publish the poorest half as one group.

- Loans other than for house purchase, poorest half, average of the second to fourth quarter of 2023: about EUR 8,600 per household.
- Unsecured debt in the survey for the same half (annex table 10): about EUR 3,900.
- Missing: about EUR 4,700 per household, or EUR 98 billion.

How the missing amount falls inside the half is not published, so there are two cases and their midpoint:

- the same for every household (EUR 4,700 in each fifth),
- in proportion to the unsecured debt each fifth reports (EUR 7,300 in the poorest, EUR 2,600 in the second).

**Our judgement:** that the gap is consumer debt. The accounts' line also holds sole traders' business loans and other loans not for house
purchase, so the step may be too large. Mortgages are not adjusted.

**Sole traders' loans, shallow end only** (`../sole_traders.md`). The accounts count a sole trader's business loan as household debt; the survey has already taken it off the value of the business. Sole traders have 41% of banks' consumer and other loans to households here. The shallow case takes that share of the accounts' EUR 8,600 back out, EUR 3,600 a household in the poorest fifth and EUR 2,000 in the second, which puts the shallow end of the poorest fifth at -EUR 13,000. Deep and central are unchanged.

## Step 4: unpaid health insurance contributions

People who pay their own contributions owed the statutory health insurers EUR 14.5bn in June 2025, about EUR 350 per household. About half
of it comes from people charged the maximum because they sent no income figures, so it is probably too high. **No figure for tax arrears was
found**, so none are counted. Added: deep -EUR 400, central -200. The poorest fifth becomes about **-EUR 18,100** (-19,600 to -13,000).

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households, since nothing published says who owes it. Deep: all of it. Shallow: nothing. Central: the middle.

## The poorest two tenths

**Modelled, grade D.** The survey's limits put the poorest tenth's average between -EUR 28,500 and -22,200 as published (`../tenth_limits.csv`):
a tenth of households have less than +EUR 800, a fifth less than +EUR 7,100, and the fifth averages -10,700. We start from the middle,
-25,400, and give the second tenth what is left of the fifth, +4,000.

| EUR per household, 2023 | Deepest | Central | Shallowest |
|---|---|---|---|
| Poorest tenth | -44,700 | **-36,500** | -24,500 |
| Second tenth | -5,500 | **+300** | +5,900 |

The same steps as for the fifth, with one difference. **The debt the survey misses is not spread evenly over the fifth.** The German household
panel shows each tenth: in 2017 the poorest owed about EUR 13,000 of consumer loans per adult and the second at most 1,400 (DIW Weekly Report
40/2019). So in the deep case all the fifth's share in proportion to debt falls on the poorest tenth (EUR 14,600 a household), in the shallow
case every household gets the same (4,700), and the centre is halfway (9,700). The two tenths average to the fifth at the centre.

## Not done

- The fifths and tenths are not re-ranked after the steps.
- The survey's sampling error is not in the limits.

## The top

The survey's richest tenth holds 54%. The Bundesbank's distributional accounts, which add the families the survey misses, have 60%. DIW's
survey with an extra sample of large shareholders (2017, individuals) has 64% for the top tenth and 29% for the top 1%.

## The poorest tenth, limits

In the European tables (2023 wave) a tenth of households have less than +EUR 800 and a fifth less than +EUR 7,100. With the fifth's
average, the poorest tenth averages between **-EUR 28,500 and -EUR 22,200** (`../tenth_limits.csv`). These are limits on the
survey as published: pensions and valuables counted, missed debt not added. Sampling error is not in them. Both limits are below zero.
