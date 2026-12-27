# Mexico: how our figures follow from the sources

INEGI, the statistics office, publishes the records of its National Survey of Household Finances (ENFIH, run with Banco de México). We
tabulate the ten tenths ourselves (`scripts/enfih_tenths.py`): 25,000 households in 2023 and 17,500 in 2019. Source: INEGI. The analysis is
ours, not INEGI's.

| MXN per household | Lowest | Central | Highest |
|---|---|---|---|
| Poorest tenth, 2023 | -102,500 | -52,500 | -22,700 |
| Second tenth, 2023 | -6,100 | -1,600 | 2,900 |
| Poorest tenth, 2019 | -87,000 | -57,200 | -27,800 |
| Second tenth, 2019 | -3,300 | -1,000 | 1,400 |

In the poorest tenth in 2023, 7 households in 10 owe more than they own and 1 in 20 owns its home.

1. **Net worth.** The main home, other houses, land, shops and ranches at what the household says they would sell for; vehicles, businesses,
   farm and work equipment and animals the same way; bank accounts, funds and informal savings; less every debt.
2. **Left out.** Retirement accounts (Afore), life insurance with savings, and household goods. INEGI counts all three.
3. **Gaps in the answers.** INEGI has already filled them in.
4. **Impossible balances.** Where a loan's balance is more than ten times the amount lent, we use the amount lent: MXN 91bn in 2023, most of
   it on three records whose balances together are 80 times what was lent. The deep end keeps the balances as reported.
5. **Tenths.** Households are ranked by the net worth above and cut into ten equal weighted groups.
6. **Debt the survey misses.** Lenders had MXN 4.8tn of household credit out in March 2023 (BIS); the survey's households report 2.2tn owed to
   lenders. Each tenth is given its share of what is reported (the poorest tenth, 8.6%) times the difference: none, half or all of it. This is
   the largest step. 2019 is done the same way (4.0tn against 1.9tn).
7. **Unpaid tax, 2023.** The collectible part of unpaid tax that individuals owe, about MXN 76bn, spread over all households: about 1,000 a
   household in the central figure.
8. **Not done.** The very rich are not added.

Run `python inequality/mexico/check.py`.
