# China: how our figures follow from the sources

No official body publishes net wealth by tenth for the whole of China. We start from researchers' tabulations of a university survey, the China
Family Panel Studies (CFPS). Its household records bar AI tools, so we have not read them (see `gaps.md`).

| CNY per household | Lowest | Central | Highest |
|---|---|---|---|
| Poorest tenth | -272,200 | -79,400 | -7,500 |
| Second tenth | -20,000 | 29,700 | 62,900 |
| Poorest fifth | -146,000 | -24,900 | 27,700 |

1. **Tenths.** Zhang and others (2024) give each tenth's share of all net wealth, ranking people by their household's wealth per person. A
   tenth's average per household is its share x 10 x the average household's wealth, CNY 683,705 in 2018 (Hu and Gao, 2023, same survey). No
   household average for a later year was read, so money is at 2018's level.
2. **Range.** The poorest tenth's share moves a lot between survey waves. The central case takes the latest, 2020 (-0.56%); the lowest takes
   2016 (-2.33%), the highest 2018 (-0.11%).
3. **Household goods.** The survey counts durable goods, cars among them: 6.11% of net wealth in 2018, CNY 41,800 for the average household.
   Nothing is published by tenth. We take a quarter of that from each bottom tenth, half at the low end, nothing at the high end.
4. **Debt the survey misses.** Lenders report CNY 47.3 trillion of household credit at the end of 2018 (BIS), which is CNY 114,600 for each
   surveyed household of 3.40 people. Households in the survey report 53,300. The poorest tenth's part of the difference is not published. We
   give it a tenth of all debt and add half of what is missed (CNY 30,700 a household); 15% and all of it at the low end; nothing at the high
   end. The second tenth gets half those shares. The assumed tenth is close to what the poorest tenth holds of home loans in Chile's survey.
5. **Left as it is.** Pension insurance and the value of farmland, neither published by tenth. Unpaid tax of individuals was not read. The very
   rich are not added.

**Why not the central bank's survey.** The People's Bank of China surveyed 31,100 households in 2019 and gives the poorest fifth 2.3% of net
wealth, about CNY 332,000 a household. It covers towns and cities only, publishes no tenths, and finds debts above assets in 0.4% of
households, where the university survey finds net wealth below zero in 4.3%.

**The share of all wealth** sets the poorest tenth's average against an average household's net wealth of CNY 683,705, the same
survey's average for 2018.

Run `python inequality/china/check.py --show`.
