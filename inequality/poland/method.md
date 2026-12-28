# Poland: how our figures follow from the sources

**Published figures** are the household survey of late 2016 (National Bank of Poland and Statistics Poland, as the European Central Bank
tabulates it), Poland's last. It publishes fifths: the poorest averages **+EUR 3,800**, and 2.6% of households are below zero. **Grade C**:
the figures count voluntary pensions and valuables, which our standard leaves out, and are ten years old.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | -3,000 | **-900** | 1,000 |
| Poorest tenth, modelled | -20,600 | **-10,100** | -1,000 |
| Second tenth, modelled | -1,000 | **8,300** | 16,200 |

**The missed debt is not spread evenly over the two tenths.** In the deep case the poorest takes 81% of their debt, in the shallow case half,
and at the centre halfway between: what the countries that publish debt by tenth show (`../tenth_debt.md`).

Euros per household, 2016. The fifth is the survey's own group, **grade C**. The tenths are modelled, **grade D**.

## The tenths

Nothing finer than fifths is in the tables read. The percentiles (P10 EUR 1,800, P20 EUR 17,300) and the fifth's average limit the poorest
tenth to between -9,700 and +1,800. We take the middle, -4,000.

## Pensions and valuables out

39% of households hold a voluntary pension or whole life insurance (median EUR 1,400), 8.9% of all financial assets. No table gives the
poorest fifth's holdings, so this is an assumption: EUR 200 taken out in the deep case, 100 central and shallow.

## Debt the survey misses

| Loans other than for house purchase, per household, late 2016 | EUR |
|---|---|
| Bank loans to households, consumer and other | 4,500 |
| The poorest half's part: 0.74 of the average, the median of 13 countries' accounts | 3,300 |
| The survey, all households | 700 |
| Left unexplained | 2,700 |

**Shallow:** the rest spread evenly over the poorest half. **Deep:** all of it on the poorest fifth. **Central:** the middle. The share of 0.74
is borrowed. "Other loans" to households include loans to sole traders and farmers, which the survey counts inside their businesses; no
series for that part was found, so nothing is taken back out (`../sole_traders.md`) and the deeper figures may be too deep.

**Mortgages are not adjusted:** banks' house loans come to EUR 6,400 a household, the survey's households report about 5,300.

## Not done

- No unpaid tax: no total could be read at its source.
- No records and no tenths from the source. No rich list is added.

**The share of all wealth** sets the poorest tenth's average against an average household's net wealth of EUR 95,500, the survey's
average, which counts voluntary pensions and valuables.
