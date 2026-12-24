# Italy: our figures and WID's

WID ranks adults with a couple's wealth split equally; we rank households.

| Share of net wealth, 2022 | Survey, our standard | Our estimate | Accounts (ECB) | WID |
|---|---|---|---|---|
| Poorest tenth | 0.00% | about -0.2% | not published | -2.64% |
| Bottom half | 10% | about 9% | 7.8% | 2.5% |
| Richest tenth | 52% | | 58% | 56% |

## 1. WID's poorest tenth is far deeper in debt. Probable cause: missing debt put on known debtors

**Which source WID uses is not settled.** Its Italian figures move like those of Acciari, Alvaredo and Morelli (2021 working paper; JEEA 2024),
built on inheritance tax returns: top ten 44% to 56%, bottom half falling from about 12% to 3%, data ending in 2016 where WID goes flat. WID's
own technical note 2025/01 instead lists Italy under Blanchet and Martinez-Toledano (2023), which we have not read. **Likely**, no more.

The tax-return paper says tax returns report debts poorly, and the missing national-balance-sheet debt is "imputed proportionally to the
population according to the distribution of liabilities reconstructed from the tax data".

**Our test** (`figures.csv`): multiply the surveyed debts up and rank again.

| Share of all net wealth | Poorest 1% | Poorest 5% | Poorest 10% | Poorest half |
|---|---|---|---|---|
| Survey as answered | -0.04% | -0.04% | 0.00% | 10.1% |
| Debts x2.24, to the accounts' total | -0.8% | -1.2% | -1.2% | 7.4% |
| Debts x3.33 (30% coverage, the paper's figure for the survey) | -2.0% | -3.8% | -4.0% | 3.7% |
| Debts and financial assets, each to the accounts | -0.7% | -0.8% | -0.8% | 7.4% |
| WID | -2.1% | -2.6% | -2.6% | 2.5% |

Stacking a threefold debt on known debtors gives figures like WID's. Raising savings as well softens it.

## 2. The evidence is against that placing

- **Banca d'Italia matched its 2020 survey to credit registers** (di Salvatore and Moscatelli, Occasional Paper 839, read in the authors'
  SUERF brief 927). Households with consumer credit rise from 14.3% to 31.7%, with mortgages from 15.2% to 20.3%. So much of the missing debt
  belongs to households that **reported none**, not extra debt of those who did. **Confirmed** for these registers.
- Unreported mortgages are more likely in the **wealthiest** fifths (same source), so they do not belong at the bottom. The authors warn that
  small consumer loans may follow another pattern.
- **The distributional accounts** (ECB and Banca d'Italia) also allocate the last gap in proportion (Occasional Paper 836), after using
  register-linked data. They have the poorest tenth's debts at 97% of its assets at the end of 2022: about zero net wealth, not deeply
  negative. Their wealth leaves out cars, which would raise it.

So our estimate (-EUR 5,500, -0.2%) keeps the debt spread. The proportional case (-EUR 33,000) is shown here and not put in the range.
**Unknown** still: who holds the consumer credit that neither the survey nor the registers attribute.

## 3. WID stops moving from 2016

The poorest tenth is -2.64% every year from 2016 to 2025. **Confirmed** that the series is flat; **likely** carried forward.

## 4. The top

WID's richest tenth (56%) lies between the survey (52%) and the accounts (58%).

## To check

1. Blanchet and Martinez-Toledano (2023), for what WID actually uses for Italy.
2. Occasional Paper 839 itself: the adjusted debt by wealth group.
