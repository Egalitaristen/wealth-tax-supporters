# Sri Lanka: how our figures follow from the sources

**The shape is borrowed, grade D.** We found no Sri Lankan survey of household wealth. `scripts/sri_lanka_borrowed.py` rebuilds our
figures; `check.py` verifies them.

| Percent of an average household's wealth, 2023 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -11.6 | **-5.9** | -2.5 |
| Second tenth | -0.2 | **+1.2** | +5.9 |

As a share of all net wealth the poorest tenth holds **-0.59%** (-1.16% to -0.25%).

## The steps

1. **What Sri Lanka's survey says.** In 2023, 54.9% of households were in debt (Department of Census and Statistics). Of the indebted
   households' borrowing, 31.0% is listed as "mortgage matters", 21.9% as banks and 9.7% as money lenders. 22.3% borrowed to meet daily
   food needs.
2. **Whom we borrow from.** We take the five countries Lebanon's file borrows from, where more than half of households have debt.
3. **The centre is the median of their shares; the ends are the lowest and highest of their central figures.**
4. **No money.** Nothing read values Sri Lankan property, so figures are shown against an average household's wealth.

**Assumption:** where more than half of households owe money, the poorest tenth holds a similar share. No Sri Lankan net wealth tests it.

## Why it could be wrong

- "Mortgage matters" may mean pawned gold. If so, the loan counts as debt while the gold, as jewellery, does not count as wealth, which
  would put the bottom lower here than in the countries borrowed from.
- The survey was taken in an economic crisis, and the five countries' figures are from calmer years.
- Unpaid tax has not been read.

## Not done

- No household records used. The top is not estimated.
