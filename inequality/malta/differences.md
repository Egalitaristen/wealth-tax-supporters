# Malta: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | |
|---|---|
| WID's poorest tenth, share of all net wealth, 2017 and 2023 | -0.34% |
| Survey 2017: households below zero | 0.3% |
| Survey 2023: households below zero | under 0.1% |
| Our central estimate of the poorest tenth's share, 2023 | +0.07% |

## 1. WID's poorest tenth is below zero where the survey finds almost nobody is

**Confirmed** (arithmetic): -0.34% of all wealth is about -EUR 13,600 a household across the tenth. With 0.3% of households below zero in 2017,
those households would each have had to owe at least EUR 390,000 more than they owned.

## 2. Traced: debts raised, cars left out

**Traced, in simulated households** (`wid_trace.csv`, `../../scripts/wid_trace.py`), following Blanchet and Martinez-Toledano: debts raised 1.4
times and financial assets 2.7 times to national totals, cars left out. The recipe gives WID's figure with homes at 0.92 of the survey's values.
The simulation is weak at the bottom here: 1.6% of its households are below zero, against the survey's 0.3%.

**Likely:** the negative tenth is made by the steps, not found in the households.

## 3. Old data carried forward

**Confirmed:** WID marks 2010 to 2017 as data. Its figures for later years repeat 2017's.

## To check

1. The household records of 2017, to repeat WID's steps on households that exist.

**Prices.** WID's euro figures are in 2025 prices.
