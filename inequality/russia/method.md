# Russia: how our figures follow from the sources

The Bank of Russia publishes the anonymised answers to its household finance survey. We tabulate the ten tenths ourselves
(`scripts/rosfin_tenths.py`): about 6,100 households in 32 regions in each of 2022 and 2024.

| RUB per household | Lowest | Central | Highest |
|---|---|---|---|
| Poorest tenth, 2024 | -512,500 | -267,400 | -49,300 |
| Second tenth, 2024 | -48,700 | 187,300 | 398,300 |
| Poorest tenth, 2022 | -317,200 | -161,300 | -23,500 |
| Second tenth, 2022 | 228,100 | 332,000 | 421,600 |

1. **Net worth.** The home, other flats, houses, land and garages at what the household says they would sell for; vehicles the same way;
   savings, shares, funds, bonds, crypto, a business and money lent out; less every loan and debt reported. Private pension savings are left
   out. Household goods are not asked about, and are not wealth under our standard.
2. **Savings.** The larger of the members' accounts and the household's own figure for all its savings, which includes cash.
3. **Gaps in the answers.** A household that says it owns or owes something and gives no amount gets the middle amount of those who did: homes
   within the same size of town, vehicles within the same type. A home shared with people outside the household counts half.
4. **Future interest.** For home, other property and study loans the survey asks what is left to pay with interest. We take the interest out:
   for the home loan from its own rate, term and year, for the others by the typical ratio. The deep end keeps the loans as reported.
5. **Tenths.** Households are ranked by the net worth above and cut into ten equal weighted groups. The number of households is the population
   divided by the survey's people per household (2.16 in 2024).
6. **Debt the survey misses.** Lenders had RUB 42.0tn of household credit out in June 2024 (BIS); the survey's households report 7.2tn. Each
   tenth is given its share of the reported debt (the poorest tenth, 8.4%) times the difference: none, half or all of it. This is the largest
   step, and which households hold the missed debt is not known.
7. **Not done.** Unpaid tax was not read. The very rich are not added.

Run `python inequality/russia/check.py`.
