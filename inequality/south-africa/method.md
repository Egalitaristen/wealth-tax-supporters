# South Africa: how our figures follow from the sources

**Source:** the household records of the National Income Dynamics Study, wave 5 (interviews in 2017), tabulated by us with
`scripts/nids_tenths.py`. The survey works out each household's net worth from what it says it owns and owes. **Grade B.**

| Rand per household, 2017 | Poorest tenth | Second tenth |
|---|---|---|
| As the survey counts it | -16,000 | 10,100 |
| To our standard | -36,400 | 100 |
| Our estimate, deep | -145,900 | -600 |
| Our estimate, central | **-91,100** | **-200** |
| Our estimate, shallow | -36,400 | 100 |

For scale, the average household's net worth to our standard is ZAR 524,000. 8.9% of households owe more than they own to our standard,
2.5% as the survey counts it.

The rebuild matches the published percentiles (Daniels and Khan, table 2): p10 5,700 against 5,608, median 91,000 against 90,850.

## To our standard

Pensions, retirement annuities and household goods are in the records household by household, so each is taken out of that household's
net worth and **the households are ranked again**. Cars stay, and so do their loans. Nothing here is an assumption.

475 of the 10,839 households gave no itemised assets or debts. Their net worth is the survey's own figure, from a single question about
what would be left after selling everything and paying all debts, and nothing can be taken out of it.

## The poorest tenth, to our standard

| Rand per household | |
|---|---|
| Property | 43,800 |
| Cars, financial assets, business and livestock | 13,800 |
| Home loans | -47,100 |
| Other debts | -45,700 |

The lines average the itemised records; the total, -36,400, includes the few households known only from the single question. 88% of the
tenth has debt.

## Debt the survey misses

| ZAR billion, 2017 | Home loans | Other debts |
|---|---|---|
| Central bank (as Daniels and Khan report it) | 983 | 1,054 |
| Households report to the survey | 653 | 367 |
| Missing | 330 | 687 |
| Poorest tenth's part of what is reported | 13.5% | 23.3% |

Each kind of gap is shared out as that kind of debt is in the survey: **deep** all of it, **central** half, **shallow** none. In the central
case this adds ZAR 54,700 of debt a household to the poorest tenth, and it is the largest step.

## Not done

- Unpaid tax beyond what households report: the tax service's debt book is much larger and was not read at its source.
- No rich list is added. The survey finds about 4% of the bonds and shares in the accounts (Chatterjee et al., table S4.2), so the top is
  understated.
- The deepest case treats all of the gap as missing loans; lenders and households may also count different things.
