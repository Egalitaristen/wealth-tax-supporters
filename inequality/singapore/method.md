# Singapore: how our figures follow from the sources

**Published** figures are the finance ministry's, from the Department of Statistics' household wealth estimates for June 2023: the Household
Expenditure Survey 2023 filled in from registers (homes, CPF accounts, securities, insurance policies). They cover resident households, those
headed by a citizen or permanent resident, ranked by net wealth with pensions in. Only fifths are published. **Grade C** for the fifth, **D**
for the modelled tenths.

| Singapore dollars per household | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth, our estimate (modelled) | -100 | **+56,900** | +71,600 |
| Second tenth, our estimate (modelled) | +264,500 | **+287,500** | +358,000 |
| Poorest fifth, our estimate | +165,300 | **+172,200** | +179,000 |

As published the poorest fifth averages **SGD 293,000**: property 221,000, CPF balances 114,000 and other financial assets 29,000, less
mortgages of 64,000 and other debts of 8,000 (table B1).

## To our standard

- **CPF out:** SGD 114,000 a household in the poorest fifth. The Central Provident Fund is compulsory saving for retirement, health and
  housing, and the ministry calls it a defined contribution pension system. Pensions are left out in every country here. The paper gives one
  figure, so the health savings inside CPF go too.
- **Savings life insurance and private pensions out.** The paper keeps them in other financial assets. At June 2023 the national balance sheet
  had SGD 261.0 billion of life insurance and 16.5 billion of pension funds in 1,180.9 billion of financial assets other than CPF: 23.5%.
  **Assumption:** every fifth's other financial assets hold that share, SGD 6,800 in the poorest. Deep: twice that. Shallow: none.
- **Cars** are not in the official figures and are not added (`gaps.md`).

## The tenths

The paper gives no tenths and no limits between groups, so the split is borrowed. In four countries in this database the poorest tenth and the
poorest fifth are both above zero, and the tenth's average is this much of the fifth's: Malta 0.15, the United Kingdom 0.30, Lithuania 0.36,
the Philippines 0.40.

- **Central:** the middle, 0.33. **Shallow:** the highest, 0.40. **Deep:** 0, a poorest tenth that owns nothing.
- Every part of the fifth is split in the same ratio, and the second tenth is what is left.

## Debt the survey misses

None added.

| SGD billion, June 2023 | National balance sheet | Survey (average times households) |
|---|---|---|
| Mortgage loans | 264.9 | 208 |
| Other debts | 94.9 | 11 |
| CPF balances, for comparison | 556.5 | 551 |

The balance sheet counts foreigners living in Singapore; the survey does not. Nothing read says how much of the difference the poorest owe, so
nothing is put on them. The CPF totals agree, which checks the household count (1.42 million) and the survey's scale.

## Unpaid tax

SGD 363 million of income tax, goods and services tax and property tax was in arrears in 2022/23, companies included. Individuals are taken to
owe 38% of it, as the rule in `../arrears.md` has it: SGD 100 a household in the deep case, nothing otherwise.

## Not done

- The fifth keeps the official ranking, with CPF in. Households that are poor on our standard but hold CPF savings sit higher up, so the true
  poorest fifth holds **at most** what is shown, before the insurance assumption.
- The very rich are likely missing: the ministry says so.

**The share of all wealth** sets a group's average against an average household's net wealth of SGD 1,273,800 on our standard: the official
1,755,000 less CPF of 387,000 and life insurance and private pensions of 94,200. The poorest fifth holds 2.7% of all wealth and, by the same
steps, the richest fifth about 65%.
