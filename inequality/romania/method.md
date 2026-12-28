# Romania: how our figures follow from the sources

**This is the weakest method in the database, grade D.** No survey records Romanian household wealth in a form we may use, so the shape of the
bottom is borrowed from neighbouring countries. `scripts/romania_borrowed.py` rebuilds it; `check.py` verifies it.

| Lei per household, 2025 | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -25,600 | **-6,500** | +9,200 |
| Second tenth | +10,800 | **+21,000** | +52,800 |

## The steps

1. **What the neighbours' tenths hold.** For Croatia, Czechia, Estonia, Hungary, Latvia, Lithuania, Poland, Slovakia and Slovenia we take our
   own estimate of each tenth as a share of all net wealth. The poorest tenth runs from -1.06% (Poland) to +0.38% (Lithuania), median -0.27%;
   the second from 0.45% to 2.18%, median 0.87%.
2. **Romania's own size.** The central bank puts households' financial assets at about 1,370bn lei at the end of 2025, buildings and other
   fixed assets at 980bn and debts at 336bn (read from a chart). Pension funds, 15% of financial assets, are taken out: 1,808bn lei, or
   about 242,000 a household over 7.47 million households.
3. **Each tenth** is the median, lowest and highest of the neighbours' shares applied to that total.

**Assumption:** that the bottom of Romania's distribution looks like its neighbours'. Nothing Romanian tests it.

## Why it could be wrong

- The central bank notes that a high share of households own their dwelling and that much property is bought without a bank loan (new housing
  loans equal 42% of property transactions, April 2025 to March 2026). That would put the poorest tenth higher than the centre here.
- The average leaves out land and cars, so money per household is too low. The share does not depend on it.
- The neighbours' own tenths are mostly modelled from their surveys' limits, not measured.

## Not done

- No Romanian distribution of anything owned or owed was used. Deposits are very uneven (0.6% of depositors hold 29% of them), which says
  something about the top, not the bottom.
- The top is not estimated.
