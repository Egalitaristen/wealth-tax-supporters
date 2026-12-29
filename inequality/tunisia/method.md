# Tunisia: how our figures follow from the sources

**The shape is borrowed, grade D.** We found no Tunisian survey of household wealth. The 2024 census says who owns a home and a car, and
the central bank says how much households owe banks; nothing we read says what their property is worth.
`scripts/tunisia_borrowed.py` rebuilds our figures; `check.py` verifies them.

| Percent of an average household's wealth, 2024 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -24.9 | **-10.9** | -2.1 |
| Second tenth | -6.2 | **+1.0** | +21.8 |

As a share of all net wealth the poorest tenth holds **-1.09%** (-2.49% to -0.21%).

## The steps

1. **What Tunisia says.**
   - Homes: 75% of households own theirs (69% urban, 92% rural), 18% rent and 7% are housed free (2024 census). Most owners built their
     home (74%) or inherited it (17%).
   - Cars: 29% of households have one (33% urban, 19% rural).
   - Debt: individuals owed banks TND 30.0bn at the end of 2024, 45% of it home loans; over the 3.47 million households that is about
     TND 8,700 each.
   - How many borrow: a 2018 survey by the National Consumer Institute, as reported, found 39% of households repaying debts.
2. **Whom we borrow from.** Every country here whose files record between a third and a half of households with debt: Latvia 36%,
   Germany 39%, Slovakia 40%, Poland 41%, Portugal 42%, Thailand 42%, Cyprus 44%, South Africa 47%, Belgium 49% and Chile 49%.
3. **The centre is the median of their central shares; the ends are the lowest and highest of those.** One country's own range is too wide
   to carry over (Thailand's runs from -12% to +5%).
4. **No money.** Nothing read values Tunisians' property, so figures are shown against an average household's wealth.

**Assumption:** where about as many households owe money, the poorest tenth holds a similar share. No Tunisian data tests it.

## Why it could be wrong

- The choice of countries matters. Every country between 30% and 55% (16 of them) would put the centre at -0.54%; leaving out Chile and
  South Africa, whose rates are means of their tenths, would put it at -0.77%. Both are inside our range.
- The rate of borrowing comes from press reports of a 2018 survey; the institute's own page was not read.
- Home ownership is high in Tunisia. Where many households rent, more can owe more than they own, so ours may be too low.
- Debts to family, shops and microfinance lenders are not in the bank figure. Unpaid tax has not been read.

## Not done

- No household records used.
- The top is not estimated.
