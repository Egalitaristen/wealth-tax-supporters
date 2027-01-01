# Paraguay: how our figures follow from the sources

**The shape is borrowed, grade D.** We found no Paraguayan survey of household wealth. What we read says how widely people borrow and how
many live in their own home; nothing says what households own net. `scripts/paraguay_borrowed.py` rebuilds our figures; `check.py`
verifies them.

| Percent of an average household's wealth, 2024 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -24.3 | **-12.9** | -3.3 |
| Second tenth | -3.3 | **+0.1** | +2.7 |

As a share of all net wealth the poorest tenth holds **-1.29%** (-2.43% to -0.33%).

## The steps

1. **What Paraguay says.**
   - 2.2 million people had loans in 2025, more than a third of the population (an IMF figure, as an economics observatory reports it).
     Households owed banks and cooperatives PYG 67 trillion, 16.8% of GDP.
   - In 2024, 126 of 1,000 adults interviewed had borrowed from a bank or other institution in the past year, 227 from family or friends,
     and 542 from any source (World Bank Global Findex; counts, not weighted).
   - In 2022, 82% of people lived in a home their household owns, 76% in towns and 86% in the country (household survey, as reported).
2. **Whom we borrow from.** As for Bolivia, the eight Latin American countries here with estimates of their own: Argentina, Brazil, Chile,
   Colombia, Ecuador, Mexico, Peru and Uruguay.
3. **The centre is the median of their central shares; the ends are the lowest and highest of those.**
4. **No money.** Nothing read values Paraguayan property, so figures are shown against an average household's wealth.

**Assumption:** that the poorest Paraguayans' debts and belongings stand in the same relation to all wealth as their neighbours'. No
Paraguayan data tests it.

## Why it could be wrong

- The neighbours' figures differ more than sevenfold, and most are models themselves.
- Choosing countries by how many households owe, as for Algeria and Lebanon, would give about -0.5%, inside our range. The share of
  Paraguayan households with debt is not known; with 2.2 million borrowers it is likely high.
- Unpaid tax has not been read.

## Not done

- Vehicle ownership and the census home figures were not read: the statistics institute's site did not resolve.
- No household records used. The top is not estimated.
