# Cyprus: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | Survey 2023 | WID 2023 | WID 2017 |
|---|---|---|---|
| Poorest tenth, average | -EUR 56,000 per household, modelled (limits -48,900 to -27,700) | -EUR 7,300 per adult | -EUR 5,300 |
| Second tenth, average | -EUR 4,200, modelled | +EUR 1,200 | +EUR 900 |
| Richest tenth, share | 43% | 67% | 67% |

## 1. WID counts more adults than there are people

**Confirmed** (the figures): WID divides Cyprus's totals by 1,062,600 adults in 2023. The government-controlled area had 966,400 people of all
ages at the end of 2023. WID's population, 1.35 million, is the whole island's, the north included.

**Likely:** the money it divides is the Republic's alone: national income of EUR 28 billion (GDP 34 billion, 2025 prices) and wealth of
EUR 98 billion, against 112 billion in the ECB's accounts for the Republic. Every WID figure per adult for Cyprus would then be too low, by
about 28% if adults and people are in the same proportion across the island. Shares are not affected.

## 2. WID's poorest tenth is shallower than the survey allows

**Confirmed** (the figures): in totals, which the headcount does not distort, WID's poorest tenth is EUR 0.8 billion below zero. The survey's
numbers allow no less than EUR 1.0 billion, and our central estimate is EUR 2.1 billion.

## 3. The recipe does not give it

**Traced, in simulated households** (`wid_trace.csv`, `../../scripts/wid_trace.py`), following Blanchet and Martinez-Toledano: the household
survey, each part of wealth multiplied to a national total, cars left out, wealth split among household members.

| Homes valued at | Poorest tenth, as a multiple of the average adult |
|---|---|
| Dwellings without land (0.27 of the survey) | -1.16 |
| Dwellings with land (0.58) | -0.52 |
| As surveyed (1.0) | -0.21 |
| 1.6 times the survey (fitted) | -0.08 |
| **WID 2017** | **-0.08** |

**Unknown:** WID's figure comes out only if homes are worth 1.6 times what their owners told the survey, which is far above the national
accounts' value. Elsewhere the recipe needs homes at or below the survey's values.

## 4. The top

WID's richest tenth holds 67% against the survey's 43%. WID's richest 1% holds 21% in 2013 and 33% in 2017. **Unknown:** whether households
changed that much or the steps did.

## To check

1. Which population WID uses for other divided countries.
2. The household records of 2017, to repeat WID's steps on households that exist.

**Prices.** WID's euro figures are in 2025 prices. The trace compares shares, which prices do not move.
