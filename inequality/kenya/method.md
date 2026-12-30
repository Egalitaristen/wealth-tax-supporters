# Kenya: how our figures follow from the sources

**The shape is borrowed, grade D.** We found no Kenyan survey of household wealth. `scripts/kenya_borrowed.py` rebuilds our figures;
`check.py` verifies them.

| Percent of an average household's wealth, 2024 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -11.6 | **-5.9** | -2.5 |
| Second tenth | -0.2 | **+1.2** | +5.9 |

As a share of all net wealth the poorest tenth holds **-0.59%** (-1.16% to -0.25%).

## The steps

1. **What Kenya's survey says.** In 2024, 64.0% of adults used credit (60.8% in 2021): 46.3% borrowed from formal providers and 38.1% had
   informal loans, from family, friends, savings groups, shops or employers (FinAccess Household Survey, 20,871 households, one person
   aged 16 or over in each).
2. **Whom we borrow from.** If 64% of adults borrow, at least about that many households have a borrower. We take the five countries
   Lebanon's file borrows from, where more than half of households have debt.
3. **The centre is the median of their shares; the ends are the lowest and highest of their central figures.**
4. **No money.** Nothing read values Kenyan property, so figures are shown against an average household's wealth.

**Assumption:** where more than half of households owe money, the poorest tenth holds a similar share. No Kenyan net wealth tests it.

## Why it could be wrong

- Much Kenyan borrowing is small and short, through mobile phones, shops and savings groups; the five countries' debts are larger and
  longer. That could leave the true bottom shallower or deeper than theirs.
- The count is of adults, so the share of households may be well above 64%, past the range of the countries borrowed from.
- Unpaid tax has not been read.

## Not done

- The survey's public records are not tabulated: they could count households with debt directly, though not value their property.
- The top is not estimated.
