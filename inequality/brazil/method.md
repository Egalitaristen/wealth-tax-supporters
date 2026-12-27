# Brazil: how our figures follow from the sources

No Brazilian survey records what households own and owe. We build a balance sheet for each of the 77,000 households in the statistics
office's household budget survey (IBGE, POF 2024-2025), standing for 79.6 million, and rank them by it (`scripts/pof_tenths.py`). **This is a
model, not a measurement, and grade D, our lowest.** Source: IBGE and Banco Central do Brasil. The model is ours, not theirs.

| BRL per household, 2025 | Deepest | Central | Shallowest |
|---|---|---|---|
| Poorest tenth | -67,300 | -52,900 | -44,100 |
| Second tenth | -25,400 | -5,300 | -600 |

18.7% of households owe more than they own. The poorest tenth owns about BRL 37,000 (a home for one household in eight, vehicles, some
savings) and owes about 90,000: 83,000 to banks, most on payroll-deducted and personal loans and cards, and 7,000 overdue. These are not the
households with the lowest incomes: in the central case they take in about BRL 83,000 a year, more than tenths 2 to 7, and 88% do not own a
home.

## What each household owns

1. **Home.** For every household that is not a tenant, twelve months of its own estimate of the rent, divided by a rental yield of 5.9%. The
   released records do not say who owns and who lives in a lent home, so 88% of non-tenants are drawn as owners (IBGE's national survey:
   67% of homes owned, 9% lent). A household repaying a home loan is an owner.
2. **Other property.** Rent received in the year, divided by the same yield.
3. **Vehicles.** Vehicle tax paid in the year, divided by 3%. BRL 10,000 where a household buys fuel and pays no such tax.
4. **Savings.** Individuals' investments at June 2025 less private pensions (BRL 6.45tn, ANBIMA), shared among the 19% of households that paid
   into or drew on an investment, in proportion to the sums moved.
5. **Left out.** Pensions, severance fund accounts (FGTS), household goods, and businesses of one's own.

## What each household owes

6. **Bank debt being repaid, BRL 3.35tn.** The central bank publishes individuals' loans by the borrower's income band and the kind of loan.
   Each band's total for each kind goes to the households in that band that record paying it (or buying on a card), in proportion to what they
   paid. A year's payments count up to half a year's income. A home loan is at most 80% of the home's value, a vehicle loan at most the
   vehicle's; the rest moves to others who pay and have room. Farm, export and working-capital loans (BRL 0.7tn) are left out.
7. **Overdue debts, BRL 465bn.** The credit bureau Serasa had 77 million people on its records in May 2025. We draw that many adults and give
   each the average, BRL 6,000. Every draw is repeated 40 times and the tenths averaged.
8. **Unpaid tax.** Not counted: no total for individuals was found.

## The range

Each of these is tried alone, and the ends add up what each does to a tenth: a rental yield of 5% or 8% and vehicle tax of 2.5% or 4%; bank
debt spread over everyone in an income band by income, as Palomo and others do; only the BRL 164bn overdue that banks report; tenants twice as
likely as owners to be in default.

The two limits we set on loans matter less than these: loosening or tightening them moves the poorest tenth between about -51,000 and -62,000.

Run `python inequality/brazil/check.py`.
