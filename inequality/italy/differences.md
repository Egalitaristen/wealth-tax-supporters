# Italy: our figures and WID's

WID ranks adults with a couple's wealth split equally; we rank households.

| Share of net wealth, 2022 | Survey, our standard | Our estimate | Accounts (ECB) | WID |
|---|---|---|---|---|
| Poorest tenth | 0.00% | about -0.4% | not published | -2.64% |
| Bottom half | 10% | about 9% | 7.8% | 2.5% |
| Richest tenth | 52% | | 58% | 56% |

## 1. WID gives 30% of all household debt to people with no assets. Very likely wrong

**Where WID's series comes from: confirmed.** WID's technical note 2025/01 names Blanchet and Martinez-Toledano (2023) for Europe. Their online
appendix (A.5) takes Italy from Acciari, Alvaredo and Morelli's inheritance-tax series, turns individuals into adults with couples split
equally (an adjustment near zero in the poorest tenth), and carries it forward from 2016.

**How that series places debt: confirmed** (Acciari et al. 2021, figures H.4 and H.5):

- The national balance sheet has about EUR 900 billion of household debt. The tax returns, filled out for those who did not file and for
  exempt assets, have about EUR 220 billion. The survey has about EUR 260 billion.
- The rest is handed out in the proportions seen in the tax data. In those, **people below zero hold 30% of all debt and about 0% of housing,
  financial and business assets.**
- 30% of EUR 900 billion with nothing against it is about EUR 270 billion, around 3% of all net wealth. That is WID's -2.6%.

**Why we do not believe it:**

- In the survey, households below zero hold 1.6% of all debt, not 30%.
- Most household debt is mortgages. In the 2022 accounts, loans other than for house purchase are 38% of all debt, so a group with no homes
  holding 30% would need most of those loans, or mortgages on homes they do not own.
- Register matching says much unreported debt belongs to households that report none, and unreported mortgages lean to the wealthiest (section 2).
- The paper itself says tax returns report debts poorly, especially for estates that owe no tax.

**Unknown:** why the tax data put so much debt below zero. Homes are declared at cadastral values, below market values, which may matter.

## 2. Other evidence against it

- **Banca d'Italia matched its 2020 survey to credit registers** (di Salvatore and Moscatelli, Occasional Paper 839, read in the authors'
  SUERF brief 927). Households with consumer credit rise from 14.3% to 31.7%, with mortgages from 15.2% to 20.3%. So much of the missing debt
  belongs to households that **reported none**. Unreported mortgages are more likely in the **wealthiest** fifths.
- **The distributional accounts** (ECB and Banca d'Italia) allocate their last gap in proportion too (Occasional Paper 836), after using
  register-linked data. They have the poorest tenth's debts at 97% of its assets at the end of 2022: about zero net wealth. Their wealth
  leaves out cars, which would raise it.

Our own test (`figures.csv`) multiplies the survey's debts up where they are. A factor near 3 gives figures like WID's, and about EUR 33,000 of
net debt in the poorest tenth at the accounts' total. Our estimate (-EUR 5,500 before unpaid tax) keeps the debt spread; the proportional case is not in its
range.

## 3. WID stops moving from 2016

The poorest tenth is -2.64% every year from 2016 to 2025, after the tax data end. **Confirmed**: the series is carried forward.

## 4. The top

WID's richest tenth (56%) lies between the survey (52%) and the accounts (58%).

## To check

1. Occasional Paper 839 itself: the adjusted debt by wealth group.
2. Acciari et al.'s treatment of property values when a range is below zero.
