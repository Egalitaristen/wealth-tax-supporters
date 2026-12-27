# Peru: how our figures follow from the sources

No Peruvian survey records what households own and owe. INEI's national household survey (ENAHO 2025) records homes and the rent they would
fetch, vehicles with what was paid for them, animals, and which adults have an account, a card or a loan. We build a balance sheet for each
of its 33,700 households, standing for 10.7 million, and rank them by it (`scripts/peru_tenths.py`). **This is a model, not a measurement,
and grade D, our lowest.** Source: Instituto Nacional de Estadística e Informática. The model is ours.

| PEN per household, 2025 | Deepest | Central | Shallowest |
|---|---|---|---|
| Poorest tenth | -15,900 | -7,400 | -2,800 |
| Second tenth | -800 | 2,500 | 6,300 |

5.4% of households owe more than they own. The poorest tenth owns about PEN 9,300 (a home for one household in seven, savings, a vehicle) and
owes about 16,700, mostly consumer credit. It takes in about PEN 33,900 a year, against 41,300 for the average household.

## What each household owns

1. **Home.** For owners, the monthly rent they say the home would fetch, twelve months of it times 16.7, the central bank's ratio of price to
   yearly rent for flats in Lima. A home held by invasion counts half. The median owner's home comes to PEN 44,000: most homes are modest,
   and rural ones are worth very little on their rents.
2. **Homes let or lent.** Homes that others rent or live in for free, worked out from rents: PEN 232bn. Households that receive house or farm
   rent (5.5%) hold what that rent is worth, about half the total; the rest is drawn among a tenth of other households, richer ones more often.
3. **Vehicles.** Cars (12% of households), motorcycles (12%), mototaxis (7%), tricycles and trucks: what was paid, less a tenth for each
   year since; where no price is recorded, the typical one.
4. **Animals.** 22% of households keep animals: the number times the typical price got for one.
5. **Savings.** Individuals' deposits at September 2025: PEN 173bn at commercial banks, without severance accounts (CTS), and 33bn at
   municipal savings banks. Shared among adults who report a savings, term or current account, very unevenly; term deposits also go to other
   account holders, richer ones far more often, up to the 947,000 people banks count. In our model 276,000 adults have more than PEN 118,300
   and hold 56% of deposits; at commercial banks, accounts that large hold 50%.
6. **Left out.** Severance accounts, pensions, shares and funds, businesses of one's own, land farmed by its owner and household goods.

## What each household owes

7. **Consumer credit, PEN 91bn.** To the adults who report a loan or card (about 12%) and other account holders, up to the 4.98 million
   people banks count. Debts follow income and, less strongly, what the household owns, and are very uneven. A household's consumer debt is at
   most one year of its income.
8. **Home loans, 72bn.** To households that say they pay instalments (0.6%), by the size of the payment, and to other owners, richer ones more
   often, up to 300,000 households. Homes with loans that large are not the typical home, so a home with a loan is valued at no less than the
   loan divided by 0.8.

Every draw is repeated 40 times and the tenths averaged.

## The range

Each of these is tried alone, and the ends add up what each does to a tenth: homes a quarter dearer or cheaper; vehicles and animals two
fifths more or three tenths less; debts sized by income alone, sizes more even or uneven, or only those who say they borrow; savings more
evenly or unequally spread; commercial banks' deposits only; rented homes all with those who receive rent, or spread over a quarter of
households.

Run `python inequality/peru/check.py`.
