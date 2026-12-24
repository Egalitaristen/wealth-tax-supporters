# United States: how our figures follow from the sources

**Tenths and percentiles** are our own tabulation of the Survey of Consumer Finances 2025 public file (`scripts/dossier_us.py`), ranked on
each basis. **Standard basis** leaves out account-type retirement savings; defined-benefit pensions are not in the file. Cars and car loans
are counted, at the survey's market values. Leasing is recorded and not counted.

**Grade B.** Computed to the standard from household-level records, with one step still missing: debts the survey does not catch.

**The top.** The survey leaves out the Forbes 400. They are added in `../tops.csv`, not in the tenths.

**How fine it can go.** Percentiles are in `figures.csv`. Each rests on about 44 interviews, so read them as rough.

## Debt the survey misses (our estimate on the page, for the two poorest tenths)

- The survey's consumer debt (installment, card, credit line and other) is USD 3.47tn. Total consumer credit recorded by lenders was
  USD 5.06tn in July 2025 (Federal Reserve G.19), a gap of USD 1.58tn.
- The poorest tenth holds 22% of the consumer debt the survey does record.
- If the gap were spread the same way, the poorest tenth's average would move from USD -33,100 (none of the gap is real debt) through
  USD -46,200 (half of it) to USD -59,300 (all of it), on our standard basis.
- Part of the gap is not missing debt: lenders' totals include card balances that are paid off each month, which the survey leaves out.
  So the last figure is the outer bound.

## Unpaid federal tax

The IRS had USD 212bn of assessed tax, penalties and interest unpaid in September 2025, businesses included. We take individuals to owe 38%
of it, their share in Italy and Greece: at most USD 600 a household, and 300 in the central case, spread evenly because nothing published
says who owes it (`../arrears.md`). With it the poorest tenth runs from USD -33,100 through **-46,500** to -59,900, and the central second
tenth is USD +1,300.
