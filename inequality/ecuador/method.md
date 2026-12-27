# Ecuador: how our figures follow from the sources

No Ecuadorian survey records what households own and owe. INEC's income and expenditure survey (ENIGHUR 2024-2025) records homes and the
rent they would fetch, other homes, premises and land, vehicles, accounts and cards, and a year of loans taken, repaid and saved. We build a
balance sheet for each of its 35,400 households, standing for 5.46 million, and rank them by it (`scripts/ecuador_tenths.py`). **This is a
model, not a measurement, and grade D, our lowest.** Source: Instituto Nacional de Estadística y Censos (CC BY 4.0). The model is ours.

| USD per household, 2025 | Deepest | Central | Shallowest |
|---|---|---|---|
| Poorest tenth | -21,900 | -9,000 | -800 |
| Second tenth | -800 | 300 | 1,400 |

9% of households owe more than they own, and nine in ten of the poorest tenth do. That tenth owns about USD 10,000 (a home for one
household in nine, savings, a vehicle) and owes about 19,000, mostly consumer and social security loans. It takes in about USD 14,000 a year,
against 13,600 for the average household.

## What each household owns

1. **Home.** For owners, the monthly rent they say they would pay, twelve months of it times 17.4. That ratio is the survey's own: the middle
   price paid for a house or flat over a year of the buyer's rent, from 48 households that bought one and live in their own home. The median
   owner's home comes to USD 31,000.
2. **Further homes and premises.** Those a household reports owning, at the typical home value in its province, or what its rent received
   implies if more: USD 31bn. Homes that others rent or live in for free are worth USD 64bn on their rents; the part nobody reports is drawn
   among a tenth of other households, richer ones more often.
3. **Land.** Each plot (4.6% of households own a building plot, 9.7% farm land) at USD 12,000, the middle price paid for a plot in the survey's 139
   purchases.
4. **Vehicles.** Cars (22% of households), motorcycles (17%) and business vehicles: the middle price paid for the kind (USD 11,000 for a car,
   1,000 for a motorcycle), less a tenth for each year reported.
5. **Savings.** Cooperatives' deposits, USD 26bn, and half of the 56bn at banks, shared among the adults with an account, very unevenly;
   households that saved, drew savings or got interest hold twice as much. In our model adults with more than USD 50,000 hold 40% of deposits;
   in cooperative accounts that large hold 39.5%.
6. **Left out.** Shares and funds, businesses of one's own with their livestock and equipment, pensions, severance funds and household goods.

## What each household owes

7. **Consumer and social security loans, USD 36bn:** consumer credit at banks and cooperatives (30bn) and the social security bank's personal
   and pawn loans (6bn). Shared among households that repaid or took a loan in the year or hold a card (2.4 million households), by what
   they repaid and took, at most two years of income.
8. **Home loans, USD 11bn:** banks and cooperatives (4.5bn) and the social security bank (6.7bn). To households paying off their home (3.6%)
   and further owners with large repayments, 300,000 in all. A home with a loan is valued at no less than the loan divided by 0.8.

Every draw is repeated 40 times and the tenths averaged.

## The range

Each of these is tried alone, and the ends add up what each does to a tenth: homes a quarter dearer or cheaper; land at the lower or upper
quarter price, or farm land left out; vehicles two fifths more or three tenths less; debts sized by income, more or less even, more
borrowers, a limit of one or four years of income, or home loans only where the household says so; microcredit counted, or the social
security bank's personal loans left out; savings more evenly or unequally spread; people holding 35% or 65% of bank deposits; unreported
rented homes left out, given to those who report property, or spread over a quarter of households.

The range is wide. For the poorest tenth, counting microcredit, sharing debts differently and placing the rented homes move it most.

Run `python inequality/ecuador/check.py`.
