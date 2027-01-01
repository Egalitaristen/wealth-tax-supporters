# Bolivia: how our figures follow from the sources

**This is a borrowed model, grade D.** No Bolivian source gives household wealth net of debts. Fundación ARU and Oxfam's study (2022, on the
2016 family budget survey of the statistics institute) ranks households by assets and counts no debts. `scripts/bolivia_borrowed.py`
rebuilds our figures; `check.py` verifies them.

| Bolivianos per household, 2016 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -32,500 | **-17,200** | +2,100 |
| Second tenth | -4,400 | **+200** | +3,500 |

As a share of all net wealth the poorest tenth holds **-1.29%** (-2.43% to +0.16%).

## The steps

1. **The shape, borrowed.** For Argentina, Brazil, Chile, Colombia, Ecuador, Mexico, Peru and Uruguay we take our own estimate of each tenth
   as a share of all net wealth. The poorest tenth runs from -2.43% (Chile) to -0.33% (Argentina), median -1.29%.
2. **A ceiling from Bolivia.** The study's poorest tenth has assets of about BOB 3,600 an adult, three quarters of them household goods, which
   our standard leaves out. What is left, about BOB 900, is the most its net wealth can be: +0.16% of all wealth. That is the shallow end.
3. **The average household.** The study's mean assets are BOB 71,400 an adult; taking out household goods (19% of the total) and counting 2.3
   adults a household gives BOB 133,600.
4. **Each tenth** is the neighbours' median and lowest share of that average. The second tenth's shallow end is the highest neighbour.

**Assumption:** that the poorest Bolivians' debts stand in the same relation to all wealth as their neighbours'. Nothing Bolivian tests it.

## Why it could be wrong

- **The money figures are probably too large.** The average counts assets before debts, so net wealth, and with it each tenth, is smaller.
- The neighbours' own tenths are mostly models, and they differ more than sevenfold.
- Vehicles are grouped with household goods in the study and left out with them.
- The study's charts are read to within about BOB 3,000 a percentile, and its figures do not all agree with each other (its chart gives a mean
  about a quarter above its table).
- The study itself calls its values preliminary: homes, businesses and savings are modelled from rents, prices and income.

## Not done

- No Bolivian debt data is used. The family budget survey records loan repayments, and the supervisor publishes lending; neither is opened.
- The top is not estimated.
