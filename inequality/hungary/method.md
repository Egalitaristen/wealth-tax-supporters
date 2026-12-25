# Hungary: how our figures follow from the sources

**Published figures** are the central bank's (Magyar Nemzeti Bank). It matches the 2023 household survey to the national financial accounts,
adds very rich households from a rich list, and publishes a balance sheet for every net-wealth tenth at the end of 2023. The poorest tenth's
net wealth is **-HUF 287 billion**, about -EUR 1,900 a household. **Grade B**: a published survey table adjusted to the standard, with every
deviation listed. No tenth is modelled and no debt is added.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | 3,700 | **3,800** | 6,500 |
| Poorest tenth | -4,700 | **-4,600** | -2,000 |
| Second tenth | 12,000 | **12,100** | 14,900 |

Euros per household at 382.80 forint per euro (29 December 2023).

## What the poorest tenth own and owe

| HUF billion, end of 2023 | Poorest tenth | All households |
|---|---|---|
| Homes, cars and other physical assets | 946 | 166,386 |
| Financial assets | 885 | 98,243 |
| of which receivables on paper | 366 | 6,000 |
| of which insurance and pension reserves | 13 | 5,783 |
| Loans owed | 1,962 | 13,117 |
| Other liabilities | 157 | 2,572 |
| **Net wealth** | **-287** | **248,940** |

**Confirmed** (the figures): the poorest tenth owe 15% of all household loans, more than any other tenth but the richest.

## The steps

- **Pensions, life insurance and valuables out.** The reserves as published; valuables as 0.4% of physical assets, the survey's share for all
  households.
- **Receivables on paper out** (deep and central). "Other receivables" are accrued income and the claim left on households' books when the state
  took over private pension funds in 2011. The survey does not observe them; the bank shares them out by income. They are not in our standard.
  The shallow case keeps them.
- **Unpaid tax.** At the end of 2023 living individuals owed the Tax and Customs Administration HUF 492 billion, about EUR 300 a household.
  Deep: EUR 300. Central: EUR 200. Shallow: nothing. A little of it may already be in "other liabilities".

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households.

## Not done

- WID's newer figures were not read: its site returned a server error.
- No records: the bank's tenths cannot be rebuilt from below.
