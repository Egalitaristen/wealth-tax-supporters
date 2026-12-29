# Algeria: how our figures follow from the sources

**The shape is borrowed, grade D.** We found no Algerian survey of household wealth. Official surveys say who owns a home, a car,
farmland and a bank account, and the central bank counts borrowers; none of what we read says what any of it is worth.
`scripts/algeria_borrowed.py` rebuilds our figures; `check.py` verifies them.

| Percent of an average household's wealth, 2024 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -16.1 | **-5.7** | +11.2 |
| Second tenth | -7.2 | **+4.5** | +24.5 |

As a share of all net wealth the poorest tenth holds **-0.57%** (-1.61% to +1.12%).

## The steps

1. **What Algeria says.**
   - Homes: 67.6% of households owned or co-owned theirs in 2011 and 3.2% were buying (statistics office, 12,150 households). In 2019
     74.8% had a member who owned the dwelling (MICS, 29,919 households).
   - Cars: 41.4% of households had a car or truck in 2019. In 2011 it was 11.3% of the lowest-spending fifth and 49.5% of the highest.
   - Also in 2019: 8.7% owned farmland, and 78.7% had a member with a bank account.
   - Debt: at the end of 2024, 1,095,791 households had a bank loan (the central bank's credit register). Even against the 6.27 million
     households of 2011, that is at most 17.5%.
2. **Whom we borrow from.** Debt decides how far below zero the poorest go. We take every country here whose files record a survey
   finding fewer than one household in four with debt: Lithuania 16.5%, Greece 19.3%, Russia 20.4% (the mean of its ten tenths) and
   Czechia 22%.
3. **The centre is the median of their shares; the ends are their lowest and highest.**
4. **No money.** Nothing read values Algerians' property, so figures are shown against an average household's wealth.

**Assumption:** where about as few households owe money, the poorest tenth holds a similar share. No Algerian data tests it.

## Why it could be wrong

- Debt outside banks (instalments on rent-to-own homes, loans from family, credit from shops) is not counted. Much of it would put the
  bottom lower.
- With so few borrowers, the poorest tenth could hold about nothing, which is above the centre here.
- The four countries are European: their homes, prices and savings differ. Their figures include unpaid tax, large in Greece's case;
  Algeria's unpaid tax has not been read.
- The ownership figures are from 2011 and 2019.

## Not done

- No household records used. Those of the 2019 MICS survey would show how many households own no home, car or land, though not values.
- The top is not estimated.
