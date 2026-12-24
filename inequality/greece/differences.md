# Greece: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | Survey 2025 | Our central estimate | WID 2025 |
|---|---|---|---|
| Poorest tenth, average | -EUR 1,400 per household, modelled | -EUR 11,600 per household | -EUR 120,900 per adult |
| Second tenth, average | +EUR 11,200, modelled | +EUR 1,000 | +EUR 1,300 |
| Richest tenth, share of all wealth | 42% | not estimated | 62% |

## 1. WID's figure needs most of all the debt in Greece

**Confirmed, from WID's own series.** In 2025 the poorest tenth of adults averages -EUR 120,917, so together they owe at least EUR 12,092
for every adult in the country. All household debt in the same database is EUR 13,801 per adult. **The poorest tenth alone would need 88% of
all Greek household debt**, before counting anything they own. In 2018 it was 53%.

The ECB's distributional accounts, built on the same survey and reconciled to the same kind of national totals, put 23% of household loans on
the whole poorest half and 51% on the richest tenth. For the poorest tenth they give debts of 108% of assets: just below zero.

## 2. Traced: the paper's recipe gives WID's figure

**Confirmed**

- WID's Greek series is Blanchet and Martinez-Toledano's: the household survey (interviews to 2018), each part multiplied to match a national
  total; housing, business and financial assets less debts, **cars and valuables not counted**; wealth split among household members.
- WID then rescales every percentile to today's average (`homogenize-all-distributions.do`), so only shares can be compared.
- For 2018, WID's totals make **debts 4.0 times the survey's** and financial assets 9.5 times. The survey records EUR 7,400 of debt per
  household; WID's total implies about EUR 30,000.
- Every indebted household's debt is multiplied by the same 4.0. A home loan of 57% of the home's value (the survey's median) becomes 227%.

**Traced, in simulated households** (`wid_trace.csv`, `../../scripts/wid_trace.py`). The one number we do not have is the paper's national
figure for homes. With homes at 1.07 times the survey's own values, the poorest tenth has WID's share, and the percentiles inside it follow:

| Percentile of adults, as a multiple of the average adult | WID 2018 | Homes x1.07 (fitted) | Homes x1.00 | Homes x1.25 |
|---|---|---|---|---|
| 0-1 | -4.97 | -4.71 | -4.98 | -4.10 |
| 1-2 | -1.50 | -1.82 | -1.95 | -1.53 |
| 2-3 | -1.07 | -1.14 | -1.24 | -0.94 |
| 3-4 | -0.79 | -0.77 | -0.84 | -0.61 |
| 4-5 | -0.56 | -0.52 | -0.58 | -0.40 |
| 5-6 | -0.39 | -0.35 | -0.40 | -0.24 |
| 6-7 | -0.23 | -0.21 | -0.25 | -0.13 |
| 7-8 | -0.11 | -0.11 | -0.14 | -0.05 |
| 8-9 | -0.03 | -0.03 | -0.05 | 0.00 |
| 9-10 | 0.00 | 0.00 | 0.00 | 0.00 |
| **Poorest tenth** | **-0.966** | **-0.966** | **-1.044** | **-0.800** |

The simulated households match the 2018 survey closely (`wid_scaling.csv`): poorest fifth -EUR 3,200 (published -3,900), 10th percentile
EUR 1,200 (1,000), 2.7% below zero (3.1%).

**So the depth comes from multiplying debts.** The debt the survey does not see need not be owed by the households that reported some.
The household sector in the national accounts includes sole traders, and the missing loans can also be loans in arrears that people do not
report, or the debts of richer households. Multiplying each reported loan by four puts all the missing money on those who answered that
they had one, in proportion to what they said.

**Likely:** this is how WID gets its figure. **Unknown:** the paper's figure for homes, and whether the file follows the paper exactly
(WID's public code loads the distribution from a file on the team's own drive).

## 3. After 2018 it is the same shape, stretched

**Confirmed.** WID's data-quality column for Greece is 3 up to 2018 and 0 after. The poorest tenth's share stays between -9.4% and -9.8% from
2018 to 2025. Over those years, in WID's own series:

- household debt per adult fell 19% (EUR 16,964 to 13,801);
- average wealth rose 39% (EUR 92,349 to 128,028);
- the poorest tenth's figure grew 35% **deeper** (-EUR 89,245 to -120,917).

The figure follows average wealth, not what anyone owes.

## 4. What the recipe cannot see

Greece's unpaid tax and social security (about EUR 69bn owed by individuals and the self-employed, `method.md`) is not asked about in the
survey. However WID's debt total treats it, nothing places it with the households that owe it. The bottom of Greece's distribution is
probably well below zero, and WID's figure does not measure how far.

## 5. The top

WID's richest tenth holds 62% against the survey's 42%. The survey has no list of the very rich, and WID raises financial assets many times
over. Where its billionaires fall short of Forbes', WID also adds the difference at the top and takes the same amount proportionally from
everyone else (Bajard et al. 2026, B.3).

## To check

- Obtain the paper's Greek figure for homes (Eurostat dwellings, by its Table 1) and rerun the trace with it.
- With the survey's records: how much of the loans in arrears respondents report.
