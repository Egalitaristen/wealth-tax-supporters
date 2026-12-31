# Egypt: how our figures follow from the sources

**The shape is borrowed, grade D.** We found no Egyptian survey of household wealth, and nothing we read counts how many households owe
money. `scripts/egypt_borrowed.py` rebuilds our figures; `check.py` verifies them.

| Percent of an average household's wealth, 2023 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -12.2 | **-5.0** | -2.8 |
| Second tenth | +0.1 | **+1.4** | +5.6 |

As a share of all net wealth the poorest tenth holds **-0.50%** (-1.22% to -0.29%).

## The steps

1. **What Egypt says.** In the 2023 labour panel survey about half of households had had a shock in the past year. Of those, 18% borrowed
   or bought on credit to cope: 27% in the poorest fifth by a housing and appliance index, 7% in the richest. In 2018 it was 43% of a
   much smaller group (Economic Research Forum, working paper 1767).
2. **Whom we borrow from.** Those figures cover only households with a shock, so they do not say how many owe money. We take all 42
   countries here whose figures come from their own wealth surveys or registers, as for Morocco.
3. **The centre is their median; the ends are their quartiles** (the middle half of countries).
4. **No money.** Nothing read values Egyptian property, so figures are shown against an average household's wealth.

**Assumption:** that the poorest Egyptians stand like the poorest in a typical country with data. No Egyptian data tests it.

## Why it could be wrong

- The 42 countries are mostly richer than Egypt.
- Choosing by how many households owe would need that count. The sets used for other countries give -0.6% (under a quarter or over half
  in debt) to -1.1% (a third to a half), all inside our range.
- Unpaid tax has not been read.

## Not done

- The labour panel's records, which ask about savings and borrowing, need a registration with the Economic Research Forum and were not
  requested.
- The top is not estimated.
