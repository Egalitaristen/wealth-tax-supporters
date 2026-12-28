# Uruguay: how our figures follow from the sources

**Published figures** are the household finance survey of 2013-2014 (EFHU-2, University of the Republic): net worth by fifth. The poorest
fifth averages **-USD 3,700** and the household at the 10th percentile has USD 68. **Grade C.**

| US dollars per household, 2013-2014 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth, modelled | -17,600 | **-12,100** | -8,000 |
| Second tenth, modelled | -5,000 | **-700** | 2,000 |
| Poorest fifth | -8,800 | **-6,400** | -4,200 |

**The missed debt is not spread evenly over the two tenths.** In the deep case the poorest takes 81% of their debt, in the shallow case half,
and at the centre halfway between: what the countries that publish debt by tenth show (`../tenth_debt.md`).

The tenths are **grade D**. `check.py` rebuilds `estimate.csv` from `figures.csv`.

## The tenths

The second tenth lies between the 10th percentile (USD 68) and the 20th, which is not published but cannot exceed the 25th (USD 2,487).
The two tenths average to the fifth, so the poorest is between -9,900 and -7,500. We take the middle.

## Household goods and art

The survey counts household equipment and jewellery and art. In the poorest fifth, equipment is 21% of assets, 98.7% of households have some
and their median is USD 500; art and jewellery are too rare there to be published. We take out 500 (shallow), 600 (central) or 1,000 (deep)
a household; the last two are assumptions.

## Debt the survey misses

| USD billion, 2013-2014 | Lenders (IMF) | Survey |
|---|---|---|
| Consumer credit | 5.1 | 1.9 |
| Mortgages | 2.3 | 3.2 |

Households report **more** mortgage debt than banks and cooperatives lend, so nothing is added there. Consumer credit is short by USD 3.2
billion. The poorest fifth holds 29.5% of the consumer, card and vehicle debt households report (holding rates times holders' medians) and
gets that part of the gap: **deep** all of it, **central** half, **shallow** none. That is USD 2,100 a household in the central case.

The survey's total debt is worked out from its net worth and its statement that debt is 5% of assets; the number of households, 1.13
million, is from the weights of the 2012 survey.

## Not done

- No tenths from the records: the 2013-2014 and 2017 records are released on request only. The 2012 records are public but hold no home
  loan balances, so they cannot give net worth.
- Pension accounts are not among the survey's assets.
- Debts to public bodies are counted as reported; tax office arrears have not been read.
- Each tenth of the fifth is given the same goods; the debt is split as measured elsewhere (`../tenth_debt.md`).

**The share of all wealth** sets the poorest tenth's average against an average household's net wealth of USD 89,658, the survey's
average, which counts household goods.
