# Slovakia: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | |
|---|---|
| WID's poorest tenth, share of all net wealth, 2017 | -4.07% |
| The same, 2023 | -4.05% |
| The deepest the 2017 survey's limits allow for its poorest tenth | -0.7% |
| Survey 2017: households below zero | 2.4% |
| Survey 2023: households below zero | 0.9% |
| Our central estimate of the poorest tenth's share, 2023 | -0.11% |

## 1. WID's poorest tenth is far deeper than the survey it starts from

**Confirmed** (arithmetic): -4.07% of all wealth is about -EUR 42,000 a household across the tenth. With 2.4% of households below zero in 2017,
those households would each have had to owe at least EUR 170,000 more than they owned. The poorest fifth averaged +EUR 8,700 that year.

## 2. Traced: debts raised, homes cut, cars left out

**Traced, in simulated households**, following Blanchet and Martinez-Toledano. The same households, one step added at a time:

| Step | Poorest tenth's share |
|---|---|
| The survey as it is, cars counted | -0.6% |
| Cars left out | -0.9% |
| Financial assets raised 4.4 times to the national total | -0.5% |
| Debts raised 1.7 times to the national total | -2.3% |
| Homes at 0.74 of the survey's values | -4.1% |

The last row is WID's figure (`wid_trace.csv`, `../../scripts/wid_trace.py`). A home value of 0.74 lies between the national accounts'
dwellings without land (0.57) and with land (0.80). The simulation is close to the survey: 2.8% of its households are below zero against 2.4%,
and its poorest fifth averages EUR 8,900 against EUR 8,700.

**Likely:** most of WID's negative tenth is made by the steps, not found in the households. Debts and homes are each multiplied by one factor
for everyone, so a household with a mortgage can end far below zero although its home still covers the loan.

## 3. Old data carried forward

**Confirmed:** WID marks 2010 to 2017 as data. Its figures for later years repeat 2017's. In the survey the share of households below zero fell
from 2.4% to 0.9% between 2017 and 2023.

## To check

1. The household records of 2017, to repeat WID's steps on households that exist.

**Prices.** WID's euro figures are in 2025 prices.
