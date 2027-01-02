# Malaysia: how our figures follow from the sources

**The shape is borrowed, grade D.** The one Malaysian wealth study read (Muhammed Abdul Khalid, 2011, on the 2007 household income survey)
counts homes, land and financial assets and **no debts**. `scripts/malaysia_borrowed.py` rebuilds our figures; `check.py` verifies them.

| Percent of an average household's wealth, 2007 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -34.6 | **-8.9** | 0.0 |
| Second tenth | -9.8 | **+1.0** | +1.0 |

As a share of all net wealth the poorest tenth holds **-0.89%** (-3.46% to 0.00%).

## The steps

1. **What Malaysia says.** The poorest tenth has 0.0% of property and financial assets, the second 0.1%, and 14.3% of households have none.
2. **The shape, borrowed.** Thailand, Indonesia and the Philippines: the median of their central shares, and the lowest of them as the deep end.
3. **The shallow end is Malaysia's own:** what the study says the tenth owns, with no debts at all.
4. **No money.** The study gives gross wealth per person only, so figures are shown against an average household's wealth.

**Assumption:** that the poorest Malaysians' debts, against all wealth, are like their neighbours'. Nothing Malaysian tests it.

## Why it could be wrong

- Malaysian households borrow heavily by regional standards, which would put the bottom lower than the centre here.
- Vehicles and small businesses are not in the study. They would raise the ceiling.
- The study values homes and savings from the income they yield, with assumed rates.
- The data are from 2007.

## Not done

- No Malaysian debt data is used: the central bank publishes household debt, but its site refuses automated fetches.
- The top is not estimated. The study gives the richest tenth 35% of gross wealth.
