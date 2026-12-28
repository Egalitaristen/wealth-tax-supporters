# Nigeria: how our figures follow from the sources

**This is the weakest estimate in the database, grade D: nothing Nigerian is in the figures.** No source read gives Nigerian households' net
wealth by group, or what they owe. `scripts/nigeria_borrowed.py` rebuilds our figures; `check.py` verifies them.

| Percent of an average household's wealth | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -27.2 | **-3.7** | +4.7 |
| Second tenth | -14.6 | **+3.0** | +14.4 |

As a share of all net wealth the poorest tenth holds **-0.37%** (-2.72% to +0.47%).

## The steps

1. **The comparators.** India (2018), Indonesia (2014) and the Philippines (2022): lower-income countries where most households own their home
   and much lending is informal, as in Nigeria (70.4% of households own theirs).
2. **Central:** the median of the three central figures. **Deep and shallow:** the lowest and highest ends of their three ranges.
3. **No money.** Turning a share into naira needs the level of Nigerian household wealth. The only one found is the World Inequality Database's,
   which is itself filled in, so none is used.

**Assumption:** that Nigeria's bottom looks like these three. Nothing Nigerian tests it.

## Why it could be wrong

- The three countries' own figures are all models, two with wide ranges.
- Their years run from 2014 to 2022, before and after Nigeria's recent inflation.

## Not done

- The household survey's records (loans, and the sale value of goods and animals) are not used: they need a registration and allow research
  use only.
- The top is not estimated.
