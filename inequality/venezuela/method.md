# Venezuela: how our figures follow from the sources

**The shape is borrowed, grade D.** We found no Venezuelan survey of household wealth. What we read shows that few households owe banks
anything; nothing we read says what their property is worth. `scripts/venezuela_borrowed.py` rebuilds our figures; `check.py` verifies
them.

| Percent of an average household's wealth, 2024 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -16.1 | **-5.7** | +11.2 |
| Second tenth | -7.2 | **+4.5** | +24.5 |

As a share of all net wealth the poorest tenth holds **-0.57%** (-1.61% to +1.12%).

## The steps

1. **What Venezuela says.**
   - In 2021, 43 of 1,000 adults interviewed had borrowed from a bank or other institution in the past year, and 353 from family or
     friends (World Bank Global Findex; counts, not weighted).
   - Bank lending fell from almost USD 16bn in 2014 to USD 200m in 2021 and had come back to about USD 2bn by 2024, mostly to companies
     (Ecoanalitica, as reported).
2. **Whom we borrow from.** The same four countries as for Algeria, whose surveys find fewer than one household in four with debt:
   Lithuania, Greece, Russia and Czechia.
3. **The centre is the median of their shares; the ends are their lowest and highest.** Venezuela's figures are therefore Algeria's.
4. **No money.** Nothing read values Venezuelans' property, so figures are shown against an average household's wealth.

**Assumption:** where few households owe banks, the poorest tenth holds a similar share. No Venezuelan data tests it.

## Why it could be wrong

- Loans from family and instalment apps are common (over a fifth of people are estimated to have an app account). Counted as debt they
  would put Venezuela among countries where a third to half of households owe, at about -1.1%, which is inside our range.
- These debts are small and bank lending is close to nothing, so the poorest tenth may hold about zero, above the centre here.
- The four countries are European, with working credit markets. Their figures include unpaid tax; Venezuela's has not been read.

## Not done

- Home and car ownership were not obtained: the statistics institute's census site did not answer, and the ENCOVI 2025 presentation
  does not give them.
- No household records used. The top is not estimated.
