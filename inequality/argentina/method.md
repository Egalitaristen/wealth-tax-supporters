# Argentina: how our figures follow from the sources

No Argentine survey records what households own and owe. We build a balance sheet for each of the 11,900 households with an income weight in the
statistics office's permanent household survey (INDEC, EPH, 2nd quarter 2026), scaled to 15.9 million households, and rank them by it
(`scripts/argentina_tenths.py`). **This is a model, not a measurement, and grade D, our lowest.** Source: INDEC and Banco Central de la
República Argentina. The model is ours, not theirs.

| ARS per household, June 2026 | Deepest | Central | Shallowest |
|---|---|---|---|
| Poorest tenth | -5.9 million | -3.9 million | -0.9 million |
| Second tenth | 0.2 million | 2.5 million | 5.0 million |

7.4% of households owe more than they own. The poorest tenth owns about ARS 2.7 million (savings and vehicles; almost none own a home) and owes
about 6.6 million on loans and cards. Its yearly income is about ARS 16 million, against 24 million for the average household. ARS 1,482 made a
US dollar on 30 June 2026.

## What each household owns

1. **Home.** For owners, an area by the number of rooms (35 square metres for one, 70 for three) times the local asking price of a square metre
   in US dollars (TuLugar by province, Zonaprop for Greater Buenos Aires), from 0.65 of it for the poorest household to 1.35 for the richest,
   less a tenth for the gap to selling prices. A house outside the city of Buenos Aires counts a quarter less than a flat, a home without its
   land half, a home in an informal settlement three tenths.
2. **Other property.** Rent received, a year of it divided by 5%.
3. **Vehicles.** Each household draws the cars, pickups and motorcycles of a household like it in the 2017-18 spending survey (same region,
   tenure, income fifth and size), valued by their age then: a new car USD 22,000, keeping 91% a year.
4. **Savings.** Individuals' savings and investments at June 2026 (ARS 115.6tn, central bank), shared by income squared, a quarter as much to
   households that say they borrowed in the last three months.
5. **Dollars and securities outside local banks.** USD 262.6bn in cash and accounts and USD 129.7bn in foreign securities, from the national
   accounts. Half goes to the richest 0.1% of households, a quarter to the next 0.9%, 18% to the next 9% and 7% to the next 40%, following
   the tax amnesty's finding that disclosures were concentrated at the very top. None goes to the poorer half.
6. **Left out.** Pensions, household goods, and businesses of one's own.

## What each household owes

7. **Household loans, ARS 84.2tn.** Banks' loans to households at June 2026 (70.3tn) and other lenders' at February 2026 (13.9tn).
8. **Who borrows.** The central bank says what share of adults have credit, by kind of income: 84% of employees, 65% of the self-employed, 35%
   of the retired and 36% of others. We draw that many adults, more often in households that told the survey they borrow or buy on instalments,
   with each kind's share of the debt.
9. **How much.** Debts are very uneven. We draw them so that the median borrower owes about ARS 1 million and the most indebted 14.5% owe 70%;
   in the debtors' register, the most indebted 14.5% of those in default owe 73% of what is unpaid. A household's loans are at most one year of
   its income.
10. **Home and vehicle loans** (ARS 16.8tn and 3.5tn) go to owners and vehicle holders, at most 80% of the home's value and the vehicle's value.

Every draw is repeated 40 times and the tenths averaged.

## The range

Each of these is tried alone, and the ends add up what each does to a tenth: homes and vehicles a quarter dearer or cheaper; ignoring the
borrowing answers, or making debt sizes more even or more uneven; leaving out lenders other than banks; savings shared by income to the power
1.5 or 3; half the holdings abroad, or the richest 0.1% getting only a quarter of them.

For the poorest tenth the two that matter are how savings are shared and whether non-bank loans count. Home values hardly touch it.

Run `python inequality/argentina/check.py`.
