# Indonesia: how our figures follow from the sources

The Indonesian Family Life Survey records what households own and owe, but its records need a registration with RAND that we have not made.
We build from two published studies of its 2014-15 round and add the debts it misses (`scripts/indonesia_tenths.py`, every input a row of
`figures.csv`). **This is a model, not a measurement, and grade D, our lowest.**

| IDR per household, 2014 | Deepest | Central | Shallowest |
|---|---|---|---|
| Poorest tenth | -35.7 million | -4.3 million | 6.3 million |
| Second tenth | -19.3 million | 4.0 million | 19.6 million |

About one household in ten owes more than it owns. The average household has net wealth of 134 million.

## How it is built

1. **Net wealth.** Soseco and co-authors fitted a curve to the survey's households: farm and other family businesses, homes, land,
   vehicles, savings and household goods, less debts. We rebuild it from their four figures and check that it gives their median and
   average. Its unit of money is not stated, so we use only its shape and give the average household IDR 170 million. Below about 163
   million the curve's tenths would hold less than the household assets alone, which an article on the same round puts at 137 million net.
2. **Household goods and jewellery are taken out,** as everywhere in this database. An article by Soseco gives what owners hold on average
   (appliances 4.4 million, furniture 4.5, jewellery 7.0) and how unequally. We take all households to own the first two and half to own
   jewellery, and no household gives up more than it owns.
3. **Debts the survey misses.** Households report 10.4 million each. Lenders' household credit, IDR 2,161 trillion at the end of 2014 over
   64 million households, is 33.7 million each. The difference is shared over tenths as the survey's own debts are: 2% to the poorest
   tenth by total wealth, 35% to the richest.

Households are then ranked by net wealth.

## The range

Each of these is tried alone, and the ends add up what each does to a tenth: the average household at 150 or 200 million; household goods
left in, or as much taken from a poor household as from any other; the survey's debts only; the missing debt on borrowers only, in varying
amounts, or following what households own or its square root; and WID's tenths of the same survey in place of the published curve.

The poorest tenth is below zero in every one of these but two: if the survey's debts are all there is, or if the missing debt follows what
households own.

Run `python inequality/indonesia/check.py`.
