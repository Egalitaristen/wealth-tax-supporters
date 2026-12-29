# Lebanon: how our figures follow from the sources

**The shape is borrowed, grade D.** We found no Lebanese survey of household wealth. What we read says how many households owe money
and how many own a home and a vehicle; nothing says what their property is worth. `scripts/lebanon_borrowed.py` rebuilds our figures;
`check.py` verifies them.

| Percent of an average household's wealth, 2024 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -11.6 | **-5.9** | -2.5 |
| Second tenth | -0.2 | **+1.2** | +5.9 |

As a share of all net wealth the poorest tenth holds **-0.59%** (-1.16% to -0.25%).

## The steps

1. **What Lebanon says.**
   - Debt, 2024: 63% of Lebanese households, 55% of migrant households and 88% of Syrian refugee households were in debt (two assessments,
     as Oxfam reports them).
   - Very little of it is owed to banks: 28 of 1,010 adults interviewed had borrowed from a bank or other institution in the past year,
     and 306 from family or friends (World Bank Global Findex 2024; counts, not weighted).
   - Homes and vehicles, 2018-19, before the crisis: 69.5% of homes were occupied by their owners, and 70.2% of households had a car,
     motorcycle or other vehicle (statistics office and ILO).
2. **Whom we borrow from.** Every country here whose files record between a half and three quarters of households with debt: Estonia
   52%, Mexico 53%, Turkiye 54%, China 57% and Ireland 66%.
3. **The centre is the median of their central shares; the ends are the lowest and highest of those.**
4. **No money.** Nothing read values Lebanese property, so figures are shown against an average household's wealth.

**Assumption:** where about as many households owe money, the poorest tenth holds a similar share. No Lebanese data tests it.

## Why it could be wrong

- Judged by bank borrowing alone, Lebanon would sit with the countries where under a quarter of households owe, at -0.57%. That is inside
  our range and close to the centre.
- Refugee households, nearly all in debt and owning little, may make up much of the poorest tenth. None of the countries borrowed from
  has anything like that.
- The crisis since 2019 changed who owns and owes what; the ownership figures are from before it.
- Unpaid tax has not been read.

## Not done

- No household records used. The top is not estimated.
