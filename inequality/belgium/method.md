# Belgium: how our figures follow from the sources

**Published fifths** are the household survey of 2023 as the European Central Bank tabulates it. **Grade C**: debt is under-reported, and it
counts valuables and voluntary pensions, which our standard leaves out. Belgium's poorest fifth is +EUR 5,300, and 1.9% of households are below zero.

**Our estimate** (`estimate.csv`) for the two poorest fifths and tenths. **Grade C**; the tenths are modelled (below).

## Pensions and valuables out

Belgium's totals, per household: voluntary pensions and whole life insurance about EUR 13,100; jewellery, art and other valuables about
EUR 2,800, at the households' own estimate of what they would sell for. Neither is published by wealth group.

**Assumption:** each fifth holds the same multiple of the average as the matching group does elsewhere: for pensions 4% to 5% in the poorest
fifth and 16% to 23% in the second (Germany, Spain); for valuables 12% and 29% (Spain). That takes out about EUR 600 and EUR 300 from the
poorest fifth, EUR 2,500 and EUR 800 from the second.

## Debt the survey misses

- Non-mortgage debt in the survey, all households: 48.8% have debt, on average EUR 107,800, of which 5.9% is not mortgage: about EUR 3,100
  per household.
- Loans other than for house purchase in the ECB's distributional accounts, 2023: about EUR 6,200 per household, and EUR 4,600 in the poorest
  half.

The survey does not publish this debt by wealth group. Two cases and their midpoint: the whole national gap spread evenly (EUR 3,100), or the
poorest half's accounts figure less the average the survey records (EUR 1,500). **Our judgement:** both cases, and applying them to fifths.

In the surveys of 2010, 2014 and 2017 the poorest half owed 63%, 47% and 62% of non-mortgage debt (Kuypers and Marx). Above half means it
already reports more than the average, so the EUR 1,500 case may be high; the shallow end, after sole traders' loans come out, is about
EUR 200.

**Sole traders' loans, shallow end only** (`../sole_traders.md`). The accounts count a sole trader's business loan as household debt; the survey has already taken it off the value of the business. Sole traders have 28% of banks' consumer and other loans to households here. The shallow case takes that share of the accounts' EUR 4,600 back out, EUR 1,300 a household, which puts the shallow end of the poorest fifth at +EUR 4,300. Deep and central are unchanged.

## What this gives

The poorest fifth: about +EUR 2,100 (+1,200 to +4,300). It stays above zero. The poorest tenth is probably much lower: the accounts put its
debts at about 125% of its assets, on a definition that leaves cars out.

## The poorest two tenths

**Modelled, grade D.** The survey's limits put the poorest tenth's average between -EUR 14,100 and +EUR 4,600 as published (below). We
start from the middle, -4,800, and give the second tenth what is left of the fifth, +15,400.

Kuypers and Marx (University of Antwerp) are the check. In the surveys of 2010, 2014 and 2017 the poorest tenth's share of net wealth was
**below zero** (-0.1%, -0.2%, -0.1%): roughly -EUR 4,000 a household in 2017 (the share is given to one decimal), counting pensions and
valuables. In 2017, 3.5% of households owed more than they owned and a tenth had less than EUR 2,000.

| EUR per household | Deepest | Central | Shallowest |
|---|---|---|---|
| Poorest tenth | -20,100 | **-8,700** | +3,600 |
| Second tenth | +1,900 | **+12,900** | +23,800 |

The same steps as for the fifth, except the debt. No Belgian source splits it by tenth. **Borrowed assumption:** the poorest tenth has 81%
of the two tenths' debt, the median of the countries that publish it (`../tenth_debt.md`). Each size of the missed debt is taken either
evenly or split that way; the deepest and shallowest cases take whichever goes further, and the centre is halfway.

**The range crosses zero.** The centre is below it.

## Not done

- No measured current tenths: they need the survey's household records, obtained from the ECB on application.
- Mortgages are not adjusted. The fifths and tenths are not re-ranked. No rich list is added.
- Leasing is not recorded here.

## The poorest tenth, limits

In the European tables (2023 wave) a tenth of households have less than +EUR 4,600 and a fifth less than +EUR 24,700. With the fifth's
average, the poorest tenth averages between **-EUR 14,100 and +EUR 4,600** (`../tenth_limits.csv`). These are limits on the
survey as published: pensions and valuables counted, missed debt not added. Sampling error is not in them. The limits cross zero.
