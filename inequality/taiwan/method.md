# Taiwan: how our figures follow from the sources

**Published figures** are the statistics office's distribution of household wealth at the end of 2021 (released 29 April 2024). It links about
16,000 households of the family income survey to tax files for land, houses, cars and shares and to loan records, and scales them to the
national balance sheet. The poorest fifth averages **+NT$767,000** and holds 0.94% of net worth. **Grade C.**

| NT$ per household, end of 2021 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth, modelled | -4,296,000 | **-1,546,000** | 104,000 |
| Poorest fifth | -1,063,000 | **-638,000** | 89,000 |

The tenth is **grade D**. `check.py` rebuilds `estimate.csv` from `figures.csv`.

## Life insurance and pension reserves

These are the largest step. The office's table by fifth has them inside "other financial assets": NT$1,470,000 in the poorest fifth, more than
its cash, deposits, shares and funds (NT$750,000). The same release gives the household sector's two parts of that line per person: life
insurance and pension reserves NT$1,490,000, other domestic financial assets NT$300,000. The fifths' lines average to the sector's lines, so
the match is exact. We take out:

- **deep** the whole line;
- **central** 83% of it, the sector's share: NT$1,224,000;
- **shallow** what is left after giving the fifth an average household's share of the other assets: NT$678,000.

The office itself prints household net worth without these reserves for the sector, but not for the fifths.

## Household goods

The office's "household equipment" holds cars and motorcycles as well as other goods (NT$360,000 in the poorest fifth). At the end of 2022 the
sector's equipment was NT$2.66 trillion of cars and motorcycles and NT$2.68 trillion of other goods. We take out half the line (central), all
of it (deep) or none (shallow).

## The poorest tenth

The office publishes the 10th percentile (NT$1,430,000) and the 25th (NT$4,000,000). The second tenth lies between them, and the two tenths
average to the fifth, so the poorest tenth is between -NT$2,466,000 and +NT$104,000. For the middle we read the 20th percentile off a straight
line (NT$3,143,000), which gives -NT$753,000. **So on the office's own definition the poorest tenth is already below zero in the central
case.** We give the tenth half of the fifth's insurance, on the assumption that the poorer half holds less of it, and the same goods.

## Debt

Nothing is added: the office scales the debts to the national balance sheet.

## Not done

- The households keep the office's order. Ranked again without insurance, other households would be at the bottom and the figure lower.
- Foreign financial assets are left out of the office's distribution (NT$480,000 of NT$6,690,000 per person). Most are probably at the top.
- Buildings are valued at what they cost to build, and farm land at its assessed value.
- Unpaid tax: no total for individuals has been read.

**The share of all wealth** sets the poorest tenth's average against an average household's net wealth of TWD 12,158,000: the
fifths' average on our standard, without insurance and pension reserves and household goods.
