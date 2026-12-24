# Italy: our figures and WID's

WID ranks adults with a couple's wealth split equally; we rank households.

| Share of net wealth, 2022 | Survey, our standard | Our estimate | Accounts (ECB) | WID |
|---|---|---|---|---|
| Poorest tenth | 0.00% | about -0.2% | not published | -2.64% |
| Bottom half | 10% | about 9% | 7.8% | 2.5% |
| Richest tenth | 52% | | 58% | 56% |

## 1. WID's poorest tenth is far deeper in debt. Likely cause: how it fills in missing debt

WID's Italian series follows Acciari, Alvaredo and Morelli (Journal of the European Economic Association, 2024), built on inheritance tax
returns. **Likely**, not confirmed: the paper's top ten rises from 44% to 56% as WID's ends at 56%, but its bottom half ends at 3.5% against
WID's 2.5%, so the versions differ.

The paper says (section 3.3):

- tax returns report debts poorly, especially for estates that owe no tax;
- the debts in the national balance sheet that are missing are "imputed proportionally to the population according to the distribution of
  liabilities reconstructed from the tax data", with the survey used for people who filed no return.

So debts are multiplied up where they already are, while the homes and savings beside them are those reported or filled in separately.

**Our test** (`figures.csv`, "debts x..."): multiply every surveyed household's debts and rank again. Assets are left alone.

| Share of all net wealth, adults or households | Poorest 1% | Poorest 5% | Poorest 10% | Poorest half |
|---|---|---|---|---|
| Survey as answered | -0.04% | -0.04% | 0.00% | 10.1% |
| Debts x2.24 (to the ECB accounts' total) | -0.8% | -1.2% | -1.2% | 7.4% |
| Debts x3.33 (30% coverage, the paper's figure for the survey) | -2.0% | -3.8% | -4.0% | 3.7% |
| WID | -2.1% | -2.6% | -2.6% | 2.5% |

A factor near 3 reproduces WID, including the shape: almost all of the negative wealth in the poorest 1% to 5%. This shows the method can
produce the figure. It does not show what the authors' tax data did.

## 2. Is WID's figure right? Unknown

- For it: debts are certainly missing from the survey (it holds under half of the national total), and if they belong to those who already
  report debt, a small group owes far more than it says.
- Against it: the poorest tenth of adults would have net debts of about a third of all household debt, about EUR 52,000 each, after counting
  what they own. In the survey that tenth holds 2% of all debt. Proportional scaling assumes that whoever reports the most debt also hides
  the most.

Our estimate spreads the missing debt over more households and reaches -0.2%. **Its range does not include the proportional case**, which
would put the poorest tenth at -EUR 33,000 (factor 2.24) instead of -EUR 5,500.

## 3. WID stops moving from 2016

The poorest tenth is -2.64% every year from 2016 to 2025. The paper's data end in 2016, so it is carried forward: **confirmed** that the series
is flat, **likely** why. Before that it fell from -1.0% (1995) to -1.5% (2005) and -2.9% (2010), years in which the paper says the survey's
coverage of debts was falling.

## 4. The top

WID's richest tenth (56%) lies between the survey (52%) and the ECB accounts (58%).

## To check

1. The paper's online appendix (liability coverage, and its alternative ways of filling gaps).
2. Registers that count each household's debts (Banca d'Italia's Central Credit Register), which would settle where the missing debt sits.
