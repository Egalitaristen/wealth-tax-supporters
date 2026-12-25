# Latvia: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | Survey 2023 | WID 2025 | WID 2017 |
|---|---|---|---|
| Poorest tenth, average | -EUR 2,900 per household, modelled (limits -6,700 to +1,500) | -EUR 5,000 per adult | -EUR 3,400 |
| Second tenth, average | +EUR 6,900, modelled | +EUR 1,300 | +EUR 900 |
| Richest tenth, share | 58% | 61% | 61% |

## 1. Closer than in most countries

**Confirmed** (the figures): both have the poorest tenth a few thousand euros below zero and the richest tenth holding about 60%. Whether
WID's figure fits inside the survey's limits depends on how many adults the poorest households have, which is not published.

WID marks 2014 to 2017 as data, and carries 2017 forward after that, as the source paper says it does. Latvia does not have Lithuania's
fill-in.

## 2. Traced: homes raised about as much as debts

**Confirmed** (the recipe):

- WID's series is Blanchet and Martinez-Toledano's, built by multiplying each part of the survey to a national total.
- Cars are left out, and wealth is split among household members (the paper's appendix A.11).

**Traced, in simulated households** (`wid_trace.csv`, `../../scripts/wid_trace.py`):

| Percentile of adults, as a multiple of the average adult | WID 2017 | Homes x2.04 (fitted) | x1.0 (as surveyed) | x0.52 (dwellings, national accounts) |
|---|---|---|---|---|
| 0-1 | -0.52 | -0.48 | -1.31 | -2.57 |
| 1-2 | -0.07 | -0.11 | -0.43 | -1.03 |
| 2-3 | -0.04 | -0.05 | -0.26 | -0.70 |
| 3-4 | -0.02 | -0.02 | -0.16 | -0.51 |
| 4-5 | -0.01 | -0.01 | -0.10 | -0.39 |
| 5-6 | 0.00 | 0.00 | -0.07 | -0.30 |
| 6-7 | 0.00 | 0.00 | -0.04 | -0.23 |
| 7-8 | 0.00 | 0.00 | -0.02 | -0.18 |
| 8-9 | 0.00 | 0.00 | -0.01 | -0.14 |
| 9-10 | 0.00 | 0.00 | 0.00 | -0.10 |
| **Poorest tenth** | **-0.07** | **-0.07** | **-0.24** | **-0.62** |

- With homes raised 2.04 times and debts 2.14 times, the recipe follows WID's ten percentiles closely.
- With homes as the survey records them, WID's tenth would be more than three times as deep.

**Unknown:** why homes would be raised this much. The national accounts' dwellings, without land, are half the survey's, which points the other way, and
WID's own total net wealth for Latvia implies homes near the survey's value. Its total and its distribution seem not to use the same houses.

## 3. A large move between two surveys

WID's poorest tenth is -2.14% of all wealth in 2014 and -0.66% in 2017; its bottom half goes from 2.8% to 5.9%. Those are the two survey
years. **Unknown:** whether households changed that much or the steps did.

## To check

1. The survey's own tables for 2014 against 2017.
2. The household records of 2017, to repeat WID's steps on households that exist.

**Prices.** WID's euro figures are in 2025 prices. The trace compares shares, which prices do not move.
