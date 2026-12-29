# Pakistan: how our figures follow from the sources

**Source:** the public household records of the Pakistan Bureau of Statistics' Household Integrated Economic Survey (HIES): 30,123
households interviewed from October 2024 to June 2025, and 24,809 in 2018-19. We tabulate them with `scripts/pakistan_tenths.py`.
**Grade B.**

| Rupees per household, 2024-25 | Poorest tenth | Second tenth |
|---|---|---|
| Records as answered | -95,400 | 37,100 |
| Our estimate, deep | -213,400 | 11,100 |
| Our estimate, central | **-75,400** | **264,700** |
| Our estimate, shallow | -75,400 | 264,700 |

The average household's net wealth is PKR 6.56 million. 2.6% of households owe more than they own and 7.4% have nothing or less. The
poorest tenth holds -0.11% of all net wealth, the poorest half 7.1%, the richest tenth 57.4% and the richest 1% 21.9%.

## What is counted

| Part | How it is valued |
|---|---|
| Homes, commercial buildings, land | What the household expects a sale to bring |
| Farmland reported by area only | The middle price per acre in the same province, town or country (PKR 35.4 trillion of 96.3 trillion) |
| Farm animals | Their expected value |
| Own businesses | Premises and equipment at expected sale value, and unsold goods; the household's share |
| Vehicles | The middle price households got for one that year: motorcycle PKR 45,000, car 825,000, tractor 1.4 million |
| Savings and securities | As reported |
| Less: loans | All loans currently owed |

Left out: gold and jewellery (PKR 7.3 trillion reported; counted, the poorest tenth would be PKR -65,600), household goods, pensions and
provident funds, and money lent out, which is asked only for the past year.

## The poorest tenth

| Rupees per household | |
|---|---|
| Home | 24,100 |
| Other buildings and land | 8,800 |
| Vehicles | 12,800 |
| Animals and business | 6,200 |
| Savings and securities | 700 |
| Loans | -127,900 |

29% of the tenth have loans and 26% owe more than they own.

## One repair: owners' homes

Some households say they own the home they live in, and then that nobody in them owns a house. In 2018-19 that was 1.5% of owners. In
2024-25 it is 18%, falling from 39% of owners interviewed in October 2024 to about 10% in May and June 2025, and in 107 places no owner
has a home value at all. Their houses have as many rooms as other owners' and the same materials. We read it as a fault in collecting
the answers. **Assumption:** the central and shallow cases count each such home at the middle value that owners in the same province,
town or country, with as many rooms, put on theirs. The deep case takes the records as answered.

## Debt the survey may miss

Households report PKR 2.0 trillion of loans, from lenders and relatives alike. Banks' consumer loans were about PKR 0.9 trillion in
June 2025 and farm loans another PKR 0.9 trillion in February 2025 (some to larger farm businesses). That leaves little room in the
households' total for what they borrow from relatives and shopkeepers, so it is probably short, but the gap cannot be sized. The central and shallow cases add nothing; the deep case adds the lenders' PKR 1.85 trillion
on top, spread as reported loans are, which is PKR 118,000 more for each household in the poorest tenth.

## Checks

- **Against a published reading of the same survey.** Joubert and Kanth (IZA DP 17876) built household net worth from HIES 2001-2018.
  Counting as they do (gold in, homes as answered, each part cut off at its 99th in 100), our 2018-19 round gives homes 55% and land 36%
  of net wealth; their table 3 has 51% and 40% for 2018. They average household by household and leave out public employees.
- **Against the earlier round.** The poorest tenth held -0.17% in 2018-19 and -0.11% in 2024-25; the richest tenth 54.4% and 57.4%.

## Not done

- No rich list is added, so the very top is understated.
- No unpaid tax: no total has been read. Unpaid electricity and gas bills are not counted.
- Savings are not raised to the banks' totals.
