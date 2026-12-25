# Sole traders' business loans in the debt the survey misses

One rule for every European estimate where it applies (`scripts/sole_trader_step.py`, bank figures in `sole_traders.csv`).

## The problem

The debt step adds what the ECB's distributional wealth accounts hold above the household survey. The accounts count a sole trader's business
loan as household debt. The survey has already taken it off the value of the business (ECB, note on how the accounts are compiled, January
2024). Adding the whole gap can count such a loan twice.

## The rule

- **Sole traders' share:** their part of banks' consumer and other loans to households at the end of the quarter the debt step uses (ECB balance
  sheet series `BSI.M.<country>.N.A.A21.A.1.U2.2250.Z01.E` for consumer loans, and `A23` with sector 2250 for all households and 2253 for sole
  proprietors). Loans from lenders that are not banks have no such split.
- **Shallow end only:** that share of the accounts' figure is taken back out, never more than the debt step added.
- **Deep and central are unchanged.**

## Why only the shallow end

Taking the share out of every case would assume the poorest half's debt holds as many business loans as bank lending as a whole. Where this can
be tested it does not: the accounts raise the poorest half's debt above the survey's much less than everyone's.

| Debt other than mortgages, accounts over survey | Poorest half | All households |
|---|---|---|
| Austria | 1.7 times | 7.8 times |
| Germany | 2.2 times | 3.5 times |
| Croatia | 1.8 times | 3.3 times |

In Austria, taking 48% out of the poorest half's EUR 3,700 would leave EUR 1,900, less than the EUR 2,200 those households themselves reported.
So the full share is about the most that can be there, and it sets the shallow end of each range.

## By country

Euros per household.

| Country | Sole traders' share | Taken back out | Shallow end, poorest fifth |
|---|---|---|---|
| Austria | 48% | 1,500 | -6,700 to -5,200 (poorest tenth) |
| Belgium | 28% | 1,300 | 3,000 to 4,300 |
| Croatia | 6% | 300 | 14,500 to 14,800 |
| Cyprus | 14% | 2,000 | -21,900 to -19,900 |
| Estonia | 1% | 100 | 4,500 to 4,600 |
| Germany | 41% | 3,600 | -16,600 to -13,000 |
| Greece | 30% | 700 | 2,500 to 3,200 |
| Lithuania | 9% | 100 | 14,100 to 14,200 |
| Luxembourg | 6% | 1,700 | -6,600 to -4,900 |
| Malta | 18% | 600 | 19,200 to 19,800 |
| Portugal | 6% | 300 | -1,100 to -800 |
| Slovakia | 3% | 200 | 19,800 to 20,000 |
| Slovenia | 9% | 500 | 5,800 to 6,300 |

## Where nothing is taken out

- **Spain and Italy:** their shallow cases already leave business loans out (Spain adds nothing; Italy adds consumer credit only).
- **France:** its accounts already put much of this debt on the self-employed, EUR 38,400 a household against 10,700 for employees.
- **Ireland:** its shallow case takes nothing from the accounts.
- **Latvia and Hungary:** no missed debt is added.
- **Czechia:** no sole-trader series was found, so its step may hold some such loans.

## Limits

The bank share is not the poorest half's share, which nobody publishes. Luxembourg is the roughest: its bank figures include loans to
households abroad.
