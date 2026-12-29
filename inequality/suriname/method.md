# Suriname: how our figures follow from the sources

**The shape is borrowed, grade D.** We found no survey of what Surinamese households own and owe. The 2022 Suriname Survey of Living
Conditions, whose records the Inter-American Development Bank publishes, says who owns their home, who has a car and who is repaying a
loan, and puts no value on any of it. `scripts/suriname_borrowed.py` rebuilds our figures; `check.py` verifies them.

| Percent of an average household's wealth, 2022 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -16.1 | **-5.7** | +11.2 |
| Second tenth | -7.2 | **+4.5** | +24.5 |

As a share of all net wealth the poorest tenth holds **-0.57%** (-1.61% to +1.12%).

## The steps

1. **What the records say** (2,502 households, standing for 164,894).
   - Homes: 60.7% own theirs (6.6% with a mortgage), 17.5% live in an inherited family estate, 10.6% rent and 11.1% live rent-free,
     squat or have another arrangement.
   - Cars: 63.2% have one. Savings accounts: 56.8% of households have someone with one.
   - Debt: 19.4% are repaying a personal loan or mortgage from a formal lender. The middle one first borrowed SRD 20,000.
2. **Where the bottom is.** 4.1% of households repay a loan and have no home of their own or their family's; another 8.1% have no such
   home, no car and no loan. The poorest tenth is likely drawn from these two groups. No value is recorded, so no sum can be made.
3. **Whom we borrow from.** Debt decides how far below zero the poorest go. We take every country here whose files record a survey
   finding fewer than one household in four with debt: Lithuania 16.5%, Greece 19.3%, Russia 20.4% (the mean of its ten tenths) and
   Czechia 22%. Algeria's file borrows from the same four.
4. **The centre is the median of their shares; the ends are their lowest and highest.**

**Assumption:** where about as few households owe money, the poorest tenth holds a similar share. No Surinamese value tests it.

## Why it could be wrong

- The loan question is asked only about formal lenders, after asking whether a loan was ever approved. Loans from family and credit from
  shops are not counted. If they lift the share of households in debt past a quarter, other countries would be borrowed from: those with
  a third to a half in debt give -1.09%.
- The four countries are European: their homes, prices and savings differ.
- Their figures include unpaid tax; Suriname's has not been read.

## Not done

- No home or car prices are used, so no money level.
- The 2016-2017 round's records are not tabulated.
- The top is not estimated.
