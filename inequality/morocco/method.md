# Morocco: how our figures follow from the sources

**The shape is borrowed, grade D.** We found no Moroccan survey of household wealth. What we read says who owns a home and how much
households owe and hold in banks; nothing says how wealth or debt is spread among them. `scripts/morocco_borrowed.py` rebuilds our
figures; `check.py` verifies them.

| Percent of an average household's wealth, 2024 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -12.2 | **-5.0** | -2.8 |
| Second tenth | +0.3 | **+1.4** | +5.6 |

As a share of all net wealth the poorest tenth holds **-0.50%** (-1.22% to -0.29%).

## The steps

1. **What Morocco says.**
   - 69.4% of households own their home (2024 census, statistics office).
   - Households owed MAD 456bn at the end of 2025, 27% of GDP, three fifths of it home loans, and had MAD 935bn in banks (central
     bank).
   - In 2024, 15 of 1,014 adults interviewed had borrowed from a bank in the past year, 306 from family or friends, and 578 from any
     source (World Bank Global Findex; counts, not weighted).
2. **Whom we borrow from.** Nothing read counts how many households owe money, so no narrower set rests on a Moroccan fact. We take all
   42 countries here whose figures come from their own wealth surveys or registers.
3. **The centre is their median; the ends are their quartiles** (the middle half of countries).
4. **No money.** Nothing read values Moroccan property, so figures are shown against an average household's wealth.

**Assumption:** that the poorest Moroccans stand like the poorest in a typical country with data. No Moroccan data tests it.

## Why it could be wrong

- The 42 countries are mostly richer than Morocco.
- Choosing by how many households owe, as for Algeria and Lebanon, would give about -0.6%, inside our range. Tunisia's group would give
  -1.1%, also inside it.
- Unpaid tax has not been read.

## Not done

- No household records used. The top is not estimated.
