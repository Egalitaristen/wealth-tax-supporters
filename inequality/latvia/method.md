# Latvia: how our figures follow from the sources

**Published figures** are the household survey with interviews from July to December 2023 (Latvijas Banka with the Central Statistical
Bureau). Debts and property are checked against registers. It publishes fifths: the poorest averages **+EUR 2,300**, and 2.0% of households
are below zero. **Grade C**: the figures count pensions and valuables, which our standard leaves out.

**Our estimate** (`estimate.csv`):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest fifth | 2,000 | **2,000** | 2,100 |
| Poorest tenth, modelled | -7,000 | **-2,900** | 1,300 |
| Second tenth, modelled | 2,800 | **6,900** | 11,100 |

**The ECB's accounts agree on the sign of the poorest tenth.** They give the poorest tenth debts of 159% of its assets in 2023, and the
second tenth 29%. They leave cars and valuables out and raise debts to the national accounts' total, so only the sign and the order compare
with ours.

Euros per household, 2023. The fifth is the survey's own group, **grade C**. The tenths are modelled, **grade D**.

## What the poorest fifth has and owes

An average household of the fifth, from Latvijas Banka's tables (our arithmetic). The survey's sampling error on the net figure is EUR 600.

| Owns | EUR | Owes | EUR |
|---|---|---|---|
| Home | 1,700 | Home loan | 800 |
| Cars | 1,100 | Other debt | 1,800 |
| Bank deposits | 1,100 | | |
| Other property | 500 | | |
| Business and other goods | 200 | | |
| Voluntary pensions and life insurance | 200 | | |
| Other financial assets | 100 | | |
| **All** | **4,900** | **All** | **2,600** |

A third of these households owe something; 2% have a home loan.

## The tenths

Nothing finer than fifths is published. The percentiles (P10 EUR 1,500, P20 EUR 11,300) and the fifth's average limit the poorest tenth to
between -EUR 6,700 and +EUR 1,500. We take the middle, -EUR 2,600; the second tenth is then +EUR 7,200. The same rule is tried against
countries where the tenth is known in `../portugal/split_check.csv`: it misses by EUR 400 to 2,400.

## Pensions and valuables out

Measured, not bounded: voluntary pensions and life insurance are 3.9% of the fifth's assets (sampling error 1.3 points), about EUR 200.
Valuables are 0.2% of all households' real assets: a few euros.

## Debt the survey misses: none found

| Loans other than mortgages, per household of the poorest half | EUR |
|---|---|
| National accounts as the ECB shares them out, third quarter of 2023 | 1,000 |
| The survey, from its fifths | 1,400 |

The survey holds more than the accounts, so nothing is added. The other country files compare the accounts with the survey's average
household (here EUR 2,000), and that adds nothing either. Overall the two agree fairly well: the poorest half is worth EUR 17,300 a
household in the accounts and EUR 19,500 in the survey.

**Mortgages are not adjusted.** The accounts put the poorest half's mortgages at EUR 2,500 a household, the survey at EUR 1,700.

## Unpaid tax and social contributions

Individuals owed the State Revenue Service EUR 256 million (TV3, 2026). The service's table of all debtors on 1 December 2026 classes 38% of
debt as realistically uncollectable, and another 24% is suspended because the debtor is insolvent. Both are taken off, as for Greece and
Portugal. That leaves about EUR 100 a household. Deep and central: EUR 100. Shallow: nothing. With nothing taken off the deep figure would be
EUR 300.

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households.

## Not done

- No records: the tenths stay modelled until the survey's household records are obtained from the ECB on application.
- The fifths are not re-ranked. No rich list is added.
