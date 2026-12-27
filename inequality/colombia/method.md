# Colombia: how our figures follow from the sources

No Colombian survey records what households own and owe. DANE's quality-of-life survey (ECV 2025) comes closer than most: it asks owners the
lowest price they would sell their home for, and records cars, motorcycles, second homes, rents and incomes, countryside included. We build a
balance sheet for each of its 87,000 households, standing for 19.0 million, and rank them by it (`scripts/colombia_tenths.py`). **This is a
model, not a measurement, and grade D, our lowest.** Source: DANE, www.dane.gov.co. The model is ours.

| COP per household, 2025 | Deepest | Central | Shallowest |
|---|---|---|---|
| Poorest tenth | -36 million | -23 million | -10 million |
| Second tenth | -12 million | -4.5 million | 2 million |

22.7% of households owe more than they own. The poorest tenth owns about COP 8 million (savings, a vehicle, now and then a home) and owes
about 31 million. These are not the households with the lowest incomes: they take in about COP 37 million a year, against 44 million for the
average household, and fewer than 3% own their home.

## What each household owns

1. **Home.** For owners, the lowest price they say they would sell for. One in six does not know or names under COP 5 million; for them,
   the home's estimated rent times the usual ratio of price to rent in their region. A home held without title counts half; one in
   usufruct or collective property not at all.
2. **Second home.** 8% have a recreation house, flat or farm: 0.6 of their own home, or of the typical home nearby.
3. **Homes let or lent.** Homes that others rent or live in for free are someone's wealth: COP 1,490tn, worked out from rents. The 4.5% of
   households that report receiving rent hold what that rent is worth. It is about a fifth of what tenants say they pay, so the rest is drawn
   among a tenth of other households, richer ones far more often.
4. **Vehicles.** 15% have a car and 33% a motorcycle. COP 45 million for a car and 5 million for a motorcycle, from 0.6 to 1.4 of that for
   cars, poorest to richest.
5. **Savings.** Individuals' savings accounts (COP 111tn) shared by income with a wide random spread, half as much to households drawn as
   borrowers; their term deposits (135tn) drawn among 2 million households, richer ones far more often.
6. **Left out.** Businesses of one's own, land farmed by its owner, shares and funds, pensions and household goods.

## What each household owes

7. **All household credit, COP 459tn** at September 2025 (Bank for International Settlements).
8. **Home loans, 148tn.** To the households that say they pay one, by the size of the payment, at most 80% of the home's value. Their homes
   cannot hold it all; the rest goes to 400,000 owners who call their home paid off.
9. **Other debt, 311tn.** 52% of adults have a formal credit. We draw them, richer and urban ones more often, with debts that follow income
   and, less strongly, what the household owns, and are very uneven. The median borrower owes COP 3.7 million. A household's loans are at most
   one year of its income.

Every draw is repeated 40 times and the tenths averaged.

## The range

Each of these is tried alone, and the ends add up what each does to a tenth: homes a fifth dearer or cheaper; vehicles half as much again or
a third less; debts sized by income alone, the same chance of credit for all, or debt sizes more even or uneven; only the 83% of debt owed to
supervised lenders; savings spread more or less evenly; rented homes all with those who report rent, or spread over a quarter of households.

For the poorest tenth, the debt assumptions matter most. Home values hardly touch it.

Run `python inequality/colombia/check.py`.
