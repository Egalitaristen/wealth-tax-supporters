# Türkiye: how our figures follow from the sources

**The tenths are modelled, grade D.** The Central Bank of the Republic of Türkiye surveyed 12,302 households on the euro-area survey's model
(September 2019 to February 2020) but has not published wealth by tenth. Its researchers' article gives the wealth at each tenth's upper edge
and how much households owe. `scripts/turkiye_model.py` rebuilds our figures from it; `check.py` verifies them.

| Euros per household, 2019 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -3,300 | **-1,800** | +100 |
| Second tenth | -100 | **0** | +100 |

As a share of all net wealth the poorest tenth holds **-0.59%** (-1.09% to +0.03%).

## The steps

1. **The limits.** Net wealth at the 10th and 20th percentiles is printed as below EUR 100; the 20th is 0.6% of the median, about EUR 100.
   So the second tenth holds next to nothing, and the poorest tenth can hold no more.
2. **How far below zero.** 53.8% of households have debt, and the median debtor owes EUR 3,300.
   - Central: the poorest tenth's households are in debt as often as all households, each debtor owing that much beyond what they own.
   - Deep: every one of them does.
   - Shallow: none of them does.
3. **Debt the survey misses: none.** It holds 542bn lira of household debt, the banking regulator 493bn.
4. **The share** sets the tenth against the survey's average household net wealth, EUR 30,400.

**Assumption:** step 2. Nothing published says what the poorest households owe.

## A cross-check

The median share that nine neighbouring countries' poorest tenths hold (`../romania/`) would give about -0.27% here, -1.06% to +0.38%.
The survey's limit rules out the upper part of that range, and its own debt figures point lower than the middle.

## Why it could be wrong

- The median debt is the typical debtor's. The poorest may owe less; a few owe far more (the mean is EUR 11,200, mortgages included).
- **The article's average does not fit its percentiles.** With a mean of EUR 30,400 and 55.3% of wealth at the top tenth, too little is left
  for the other nine. We use the percentiles and debts, not the shares. With an average near EUR 38,000, which would fit, the poorest
  tenth's share would be about -0.47%.
- The survey is from 2019, before several years of very high inflation that reduced the real value of debts.

## Not done

- Valuables and voluntary pensions are in the survey's figures and not removed.
- No total of individuals' unpaid tax and social security has been read.
- The top is not estimated.
