# Bangladesh: how our figures follow from the sources

**The shape is borrowed, grade D.** We could use no record of Bangladeshi households' net wealth. The statistics bureau's 2022
household survey asks about loans and assets, but publishes no net wealth, and a government white paper drawing on it says the asset
values are hugely under-reported. `scripts/bangladesh_borrowed.py` rebuilds our figures; `check.py` verifies them.

| Percent of an average household's wealth, 2022 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -24.9 | **-10.9** | -2.1 |
| Second tenth | -6.2 | **+1.0** | +21.8 |

As a share of all net wealth the poorest tenth holds **-1.09%** (-2.49% to -0.21%).

## The steps

1. **What Bangladesh's survey says.** 37.03% of households took a loan in the twelve months before the 2022 survey, from a lender, a
   friend, a moneylender or anyone else: 39.35% in the country and 32.11% in towns.
2. **Whom we borrow from.** Debt decides how far below zero the poorest go. We take the ten countries Tunisia's file borrows from, where
   a third to a half of households have debt.
3. **The centre is the median of their shares; the ends are the lowest and highest of their central figures.**
4. **No money.** No asset values read are fit to set a level, so figures are shown against an average household's wealth.

**Assumption:** where about as many households owe money, the poorest tenth holds a similar share. No Bangladeshi net wealth tests it.

## Why it could be wrong

- The 37% counts loans taken in one year. Households still paying older loans would add to it; past a half, other countries would be
  borrowed from (those with a half to three quarters in debt give -0.59%).
- Borrowing is mostly from microfinance lenders: of the survey's borrowers, ASA had 20.6%, BRAC 13.9%, Grameen Bank 12.3% and other
  voluntary organisations 20.6%. The countries borrowed from are mostly European, where home loans are a large part of debt.
- The asset values a government white paper draws from the survey cannot check the result: they are gross, ranked by income or
  spending, and too low.

## Not done

- The research institute IFPRI publishes records of a rural survey (BIHS 2018-19) with land, assets, savings and loans. They are
  released after a form asking for a name and email, and have not been downloaded. They could give measured rural tenths.
- The top is not estimated.
