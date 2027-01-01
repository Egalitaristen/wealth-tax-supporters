# Denmark: who owns what

Net wealth from Statistics Denmark's registers, which hold every adult's own assets and debts. Statistics Denmark's site does not answer from the
machine this is built on, so the figures are taken from the government's answers to parliament, which use the same registers. Money is in kroner
of the year shown. Our figures are per **adult** (everyone aged 18 and over, each with their own wealth), **without pensions**, for 2022, the
latest year whose pensions are published tenth by tenth.

## Our figures beside WID's

<!-- begin:headline -->
| Share of all net wealth | Ours, 2022 | WID, 2022 |
|---|---|---|
| Poorest tenth | −4.4% (−4.5% to −4.4%) | 0.06% |
| Second tenth | −0.02% | 0.21% |
| Poorest half | −1.8% | 4.0% |
| Richest tenth | 71.8% | 51.5% |
| Richest 1% | 42.3% | 22.2% |

WID's Danish series ends in 2012 and splits a married couple's wealth; its later figures repeat 2012's mix of assets. It counts pensions, which we take out. Ranges are two answers’ measures of each tenth’s pensions.
<!-- end:headline -->

### All ten tenths

<!-- begin:tenths -->
| Tenth of adults | DKK per adult | Range | Share of all net wealth |
|---|---|---|---|
| 1 | −562,000 | −570,000 to −562,000 | −4.4% |
| 2 | −3,000 |  | −0.02% |
| 3 | 30,000 | 30,000 to 31,000 | 0.24% |
| 4 | 89,000 | 89,000 to 91,000 | 0.70% |
| 5 | 214,000 | 214,000 to 216,000 | 1.7% |
| 6 | 401,000 | 401,000 to 406,000 | 3.2% |
| 7 | 663,000 | 663,000 to 670,000 | 5.2% |
| 8 | 1,048,000 | 1,048,000 to 1,060,000 | 8.2% |
| 9 | 1,699,000 | 1,699,000 to 1,724,000 | 13.4% |
| 10 | 9,130,000 | 9,083,000 to 9,130,000 | 71.8% |
<!-- end:tenths -->

### The very top

<!-- begin:top -->
| Group of adults | Share of all net wealth | Pensions counted | Begins at, DKK per adult | Adults | How we know |
|---|---|---|---|---|---|
| Richest 10% | 71.8% | 59.8% | 2,046,241 | 477,700 | published group averages |
| Richest 5% | 60.9% | 47.8% | 3,600,260 | 238,850 | published group averages |
| Richest 1% | 42.3% | 30.2% | 11,542,224 | 47,770 | published group averages |
| Richest 0.1% | 22.8% | 15.5% | 121,352,527 | 4,777 | published group averages |
| Richest 0.01% | 8.9% | 6.0% | 376,151,167 | 478 | fitted between published group averages |
| Richest 100 people | 6.1% | 4.1% | not measured | 100 | published average of the 100 richest |

| Adults above, DKK | Adults | Wealth in excess of it, billion | Pensions counted: adults | Pensions counted: excess, billion | How we know |
|---|---|---|---|---|---|
| 1,000,000 | 1,226,495 | 4,251.2 | 2,013,506 | 6,507.4 | curve through published group averages |
| 5,000,000 | 148,087 | 2,572.6 | 298,563 | 3,162.1 | curve through published group averages |
| 10,000,000 | 60,907 | 2,094.9 | 95,540 | 2,359.8 | curve through published group averages |
| 15,000,000 | 39,649 | 1,859.8 | 47,531 | 2,026.5 | curve through published group averages |
| 25,000,000 | 21,735 | 1,569.1 | 25,557 | 1,672.3 | curve through published group averages |
| 35,000,000 | 14,809 | 1,390.2 | 16,720 | 1,465.4 | curve through published group averages |
| 50,000,000 | 9,793 | 1,213.5 | 10,509 | 1,266.7 | curve through published group averages |
| 100,000,000 | 4,777 | 904.4 | 5,016 | 933.9 | curve through published group averages |

Amounts are in kroner of 2022, per adult; a couple's wealth is not added together. The main figures leave pensions out. The other columns count them, net of tax, which is what the government's own wealth-tax estimates do. The groups are ranked with pensions counted in both. Group shares come from published averages of percentiles and per-milles; counts above an amount and the lower limit of each group come from a curve drawn through those averages.
<!-- end:top -->

All groups and amounts are in [`top.csv`](top.csv).

### Beside the government's own wealth-tax estimates

The tax ministry estimates wealth taxes on the same registers, pensions counted. It counts **people who would pay**, and lets a married couple
share an unused allowance, so it finds fewer than there are adults above a floor.

| Above, DKK | Our adults, 2022 | Ministry: payers, 2022 registers carried to 2024 | Ministry: payers, 2024 registers carried to 2026 |
|---|---|---|---|
| 5 million | 298,563 | 245,000 | |
| 10 million | 95,540 | 70,000 | 93,000 |
| 15 million | 47,531 | 35,000 | 47,000 |
| 25 million | 25,557 | | 22,000 |
| 35 million | 16,720 | | 14,000 |

The wealth above a floor, which is what a tax would be charged on, is in the same range: above DKK 25 million we have 1,672 billion in 2022, and
the ministry's revenue estimate for 2027 implies about 1,860 billion (it also adds back the cap and carries values to 2026).

### Beside the rich list

The registers' 100 richest people held DKK 370 billion in 2022 without pensions, and 437 billion in 2024 with them. Økonomisk Ugebrev's 100 richest
**families** come to DKK 1,293 billion (2026/27 edition). The two are not the same thing: a family is several people, some live abroad, the list
leaves out foundations and does not deduct private debts, and it values unlisted companies at what comparable listed ones fetch. It does suggest
that the registers put the very top well below market value.

### Over time

The registers with pensions counted, as the government publishes them, beside WID's figures.

<!-- begin:wid-years -->
| Year | Poorest tenth: registers | WID | Poorest half: registers | WID | Richest tenth: registers | WID | Richest 1%: registers | WID |
|---|---|---|---|---|---|---|---|---|
| 2020 | −2.4% | 0.06% | 3.0% | 4.0% | 57.3% | 50.4% | 26.4% | 21.0% |
| 2021 | −2.1% | 0.06% | 3.0% | 4.0% | 60.1% | 51.3% | 30.9% | 22.1% |
| 2022 | −2.3% | 0.06% | 2.7% | 4.0% | 59.9% | 51.5% | 30.3% | 22.2% |
| 2023 | −2.0% | 0.06% | 3.0% | 4.1% | 59.8% | 50.3% | 29.8% | 20.7% |
| 2024 | −1.8% | 0.06% | 3.1% | 4.0% | 59.8% | 50.8% | 29.8% | 21.3% |
<!-- end:wid-years -->

### By unit

<!-- begin:units -->
| Share of all net wealth | Poorest tenth | Poorest half | Richest tenth |
|---|---|---|---|
| Adults, each their own wealth | −4.4% | −1.8% | 71.8% |
| WID, 2022 | 0.06% | 4.0% | 51.5% |
<!-- end:units -->

## What the figures rest on

<!-- begin:grade -->
**Grade B:** a published register or survey table within the standard, or adjusted to it, with every deviation listed.
<!-- end:grade -->

## How we got there

1. **The tables.** Average net wealth by tenth for 2020-2024, of the top 1% and of the 100 richest people; and for 2022 every tenth, each
   percentile of the top tenth and each per-mille of the top 1%, split into homes, shares, other savings, pensions and cars.
2. **Pensions out.** The pensions each tenth holds are taken out of it. The tenths keep the source's ranking, which counts pensions, because no
   answer ranks them without: our poorest tenth is a ceiling. The other end of the range uses a finance ministry answer that gives the same kind of
   groups with and without pensions (unlisted shares left out); it puts the poorest tenth's pensions at 134,000 against 126,000.
3. **The cap.** Statistics Denmark writes down the largest fortunes. The government's answers add the money back, DKK 198 billion in 2022, and we
   put it in the top per-mille.
4. **The curve.** A spread is drawn through the group averages (a Pareto tail for the 100 richest). Its group averages come within 1% of the
   published ones; where one group ends and the next begins is our assumption.
5. **Nothing else added.** The registers count cars, and debt to the state including debt under collection.

<!-- begin:steps -->
| DKK per adult | Poorest tenth: deep | central | shallow | Second tenth: deep | central | shallow |
|---|---|---|---|---|---|---|
| Registers, pensions counted | −436,000 | −436,000 | −436,000 | 24,000 | 24,000 | 24,000 |
| Pensions taken out | −134,000 | −126,000 | −126,000 | −27,000 | −27,000 | −27,000 |
| Our estimate | −570,000 | −562,000 | −562,000 | −3,000 | −3,000 | −3,000 |
<!-- end:steps -->

### Why it could be wrong

- The groups are ranked with pensions counted. Ranked without, the bottom would be lower and the top higher.
- Each adult is counted alone, so one partner's debts and the other's savings show up at opposite ends.
- Unlisted shares are estimated from company equity, and they are most of what the very top owns.
- Mortgages are counted at the market value of the bonds behind them, which fell in 2022 when rates rose.
- Cash and private loans are not registered.
- Counts above an amount, and the richest 0.01%, rest on the curve.
- It is one year. With pensions counted, the poorest tenth was between DKK 400,000 and 436,000 below zero in 2021-2024.

## What the source counts

<!-- begin:counted -->
| Part | Our standard | The source | Where they differ | Effect |
|---|---|---|---|---|
| Homes | Counted at market value | Estimated market value, cooperative and holiday homes included | From 2024 homes are valued from new public valuations, a break in the series |  |
| Cars | Counted at market value | Counted at estimated value | None known |  |
| Deposits and securities | Counted | Counted | None known |  |
| Cash | Counted | Not registered, left out | Missing | Small |
| Unlisted shares | Counted at market value | Estimated from company equity | Uncertain, as the ministry says | Mostly the top |
| Mortgages | Deducted in full | Deducted at the market value of the bonds behind them | Not the amount borrowed | Lowers the debt when rates rise, as in 2022 |
| Debt to the state | Deducted | Deducted, debt under collection included | None |  |
| Private loans | Deducted | Not reported by a third party, left out | Missing | Bottom less negative than it is |
| Pension savings | Left out | Counted net of 40% tax | We take them out, tenth by tenth | The poorest tenth falls from -436,000 to -562,000 |
| Household goods and jewellery | Left out | Left out | None |  |
| Unit | Adults, each with an equal share of their household | Each adult's own | Not shared within households | Debts and savings under one roof are not netted |
| The very rich | Included | All residents are in the registers | Largest fortunes capped, added back in the top per-mille | Richest 1% 42% without pensions (2022) |
<!-- end:counted -->

## Where we differ from WID

WID takes Denmark from a study of the same registers (Jakobsen, Jakobsen, Kleven and Zucman, 1980-2012), which counts adults aged 20 and over with
a married couple's wealth split, raises each kind of asset to the national accounts' total, includes pensions, and estimates unlisted shares from
dividends. WID's method paper says it uses that series unchanged.

<!-- begin:wid-steps -->
| Share of all net wealth, 2022 | Poorest tenth | Poorest half | Richest tenth | Richest 1% | Richest 0.1% |
|---|---|---|---|---|---|
| Our figure | −4.4% | −1.8% | 71.8% | 42.3% | 22.8% |
| The registers: each adult's own wealth, pensions counted | −2.3% | 2.7% | 59.9% | 30.3% | 15.6% |
| **WID, 2022** | **0.06%** | **4.0%** | **51.5%** | **22.2%** | **11.9%** |
<!-- end:wid-steps -->

### The poorest tenth

WID's figure does not behave like a measurement:

| Year | WID: poorest half | WID: poorest tenth |
|---|---|---|
| 1987 | 0.65% | 0.01% |
| 1988 | 0.09% | 0.00% |
| 1989 | −0.16% | −1.58% |
| 1990 | −1.06% | −1.75% |
| 1991 | −0.44% | −1.57% |
| 1992 | −0.84% | −1.60% |
| 1993 | 0.75% | 0.02% |
| 2012 | 4.13% | 0.06% |

It sits at or just above zero in every year from 1980 to 2025 except 1989-1992, when the poorest half as a whole is below zero, and it drops by
1.6 points in one year while the poorest half moves by 0.25. The study itself publishes the poorest half, the middle and the top, not the tenths.

### What explains the difference

| Difference | How sure | Why |
|---|---|---|
| WID's figures for 2013-2025 barely move | Confirmed | The study ends in 2012; WID marks later years with its lowest quality grade |
| WID's poorest tenth is above zero; the registers have it well below | Likely | It is filled in between the study's few groups, at zero or just above unless the whole poorest half is below zero |
| WID's poorest half (3.98% in 2022) is above the registers' 2.68% | Likely | It splits couples' wealth and scales to the national accounts |
| WID's richest 1% (22%) is well below the registers' 30% | Likely | The study estimated unlisted shares from dividends to 2012; the registers now value them. Without them the registers' richest 1% falls from 25% to 15% (AE, 2024) |
| Our richest 1% (42%) is far above both | Confirmed | We leave pensions out, and they are a third of all wealth, spread far more evenly |

### What we think WID has wrong

- **The poorest tenth.** The registers have it below zero in every year from 2020 to 2024, by 1.8% to 2.4% of all wealth with pensions counted.
  WID shows +0.06% for each of those years.
- **Years after 2012 are not measurements**, though the registers run to 2024.

## What is missing

<!-- begin:gaps -->
| Missing | Why it matters | Who holds it |
|---|---|---|
| Tenths and top groups ranked without pensions | Our poorest tenth is a ceiling and our richest tenth a floor | Statistics Denmark, the ministries |
| Wealth shared by household | Our unit; the bottom would be less negative | Statistics Denmark (family tables; its site does not answer from here) |
| Pensions by tenth after 2022 | To show 2024 without pensions | Statistics Denmark, the ministries |
| Market value of unlisted shares | The largest part of the very richest people's wealth | No one publishes it |
| Art, jewellery, yachts, cash, crypto, foundations, wealth hidden abroad | Missing at the top | Not recorded |
| Mortgages at the amount owed | Market value lowers debt when rates rise | Mortgage banks, Statistics Denmark |
| Finer groups than per-milles | For revenue estimates at high thresholds | Statistics Denmark microdata (approved researchers) |
| Reuse terms | We publish these figures | Folketinget, the ministries |
<!-- end:gaps -->

## Sources

<!-- begin:sources -->
| Source | Years | Status | Used for | Why |
|---|---|---|---|---|
| [Answer to the Tax Committee, question 229 (20 February 2026)](https://www.ft.dk/samling/20251/almdel/sau/spm/229/svar/2203595/3137648/index.htm), Ministry of Economic Affairs (Denmark) | 2020-2024 | used | Average net wealth by tenth, of the top 1% and of the 100 richest people | Registers, pensions counted net of tax, the cap added back |
| [Answer to the Tax Committee, question 130 (18 December 2023)](https://www.ft.dk/samling/20231/almdel/sau/spm/130/svar/2009725/2801525/index.htm), Ministry of Economic Affairs (Denmark) | 2022 | used | Tenths, percentiles and per-milles by component | Shows pensions in each group, down to the top per-mille |
| [Answer to the Finance Committee, question 77 (21 December 2023)](https://www.ft.dk/samling/20231/almdel/fiu/spm/77/svar/2011066/2804487/index.htm), Ministry of Finance (Denmark) | 2022 | used | The other end of the range for each tenth's pensions | The same groups with and without pensions, ranked with them; unlisted shares left out |
| [Answer to the Tax Committee, question 243 (25 February 2026): a wealth tax at floors of DKK 10-35m](https://www.ft.dk/samling/20251/almdel/sau/spm/243/svar/2205371/3139552/index.htm), Ministry of Taxation (Denmark) | 2024-2030 | checked | A check on the counts and amounts above high thresholds | The government's own estimate, on the 2024 registers |
| [Answer to the Tax Committee, question 378 (8 April 2024): a wealth tax above DKK 5, 10 and 15m](https://www.ft.dk/samling/20231/almdel/sau/spm/378/svar/2037483/2847984/index.htm), Ministry of Taxation (Denmark) | 2022 | checked | A check on the counts above DKK 5m, 10m and 15m | Estimated on the 2022 registers |
| [Answer to the Tax Committee, question 706 (26 September 2024): listed and unlisted shares](https://www.ft.dk/samling/20231/almdel/sau/spm/706/svar/2071277/2911403/index.htm), Ministry of Taxation (Denmark) | 2020-2022 | checked | How concentrated unlisted shares are | Nearly all in the top 1% of holders |
| [Danmarks 100 Rigeste 2026/27](https://ugebrev.dk/wp-content/uploads/2026/11/De-100-rigeste-2026-5.pdf), Oekonomisk Ugebrev | 2025-2026 | checked | A check of the top against a rich list | Families valued from company accounts at market multiples; foundations and private debts left out |
| [Wealth Taxation and Wealth Accumulation: Theory and Evidence from Denmark (Quarterly Journal of Economics 135)](https://gabriel-zucman.eu/files/JJKZ2020.pdf), Jakobsen, Jakobsen, Kleven and Zucman | 1980-2012 | used | How WID's Danish series is made | The study WID takes its figures from |
| [Wealth inequality dynamics in Europe and the United States (working paper, online appendix A.1)](https://spiral.imperial.ac.uk/server/api/core/bitstreams/b99fe803-77e3-4424-b845-2ffdd6fb2457/content), Blanchet and Martinez-Toledano | 1980-2020 | used | What WID uses for Denmark | Names the study and the unit |
| [Global wealth inequality on WID.world: estimates and imputations (table A1)](https://wid.world/document/global-wealth-inequality-on-wid-world-estimates-and-imputations/), World Inequality Lab | 1980-2012 | used | Years WID takes from data |  |
| [Data page: net personal wealth shares, Denmark](https://wid.world/data/), World Inequality Database | 1980-2025 | used | WID's figures | Comparison, and the test of its poorest tenth |
| [The registers put as close to WID's definition as published tables allow (scripts/dossier_denmark.py)](https://github.com/Egalitaristen/wealth-tax-supporters/blob/main/scripts/dossier_denmark.py), This database | 2020-2024 | used | The comparison with WID | Each adult's own wealth, pensions counted |
| [Arbejdsmarkedspensionerne mindsker den ellers høje formueulighed (2 February 2026)](https://www.ae.dk/analyse/2026-02-arbejdsmarkedspensionerne-mindsker-den-ellers-hoeje-formueulighed), Economic Council of the Labour Movement (AE) | 2014-2024 | used | What the registers hold | States that cars and debt to the state, debt under collection included, are counted |
| [De rigestes formuer vokser kraftigt (27 February 2026)](https://www.ae.dk/analyse/2026-02-de-rigestes-formuer-vokser-kraftigt-steget-med-31-procent-siden-2020), Economic Council of the Labour Movement (AE) | 2020-2024 | checked | How much unlisted shares add at the top | Richest 1% 25.3% with them and 14.5% without (capped registers, pensions counted) |
| [StatBank (table FORMUE11 and others) and dst.dk](https://www.statbank.dk/), Statistics Denmark |  | unavailable | Its own tables | Connections time out from this machine, from the fetch service and from a browser |

| Dataset underneath | What it measures | Years | What it misses | Access | Ask |
|---|---|---|---|---|---|
| [Wealth statistics (registers)](https://www.statbank.dk/), Statistics Denmark | Assets and debts of every adult, by third-party report and estimate | yearly | Household goods, cash, private loans, some foreign assets; unlisted shares estimated | StatBank and API; microdata for approved researchers | Statistics Denmark |
| [Danmarks 100 Rigeste](https://ugebrev.dk/), Oekonomisk Ugebrev | Estimated wealth of the 100 richest families | yearly | Foundations, private debts, homes, cars and art | published magazine, open PDF | Oekonomisk Ugebrev |
| [Distributional series](https://wid.world/data/), World Inequality Database | Shares of income and wealth by percentile, equal-split adults | yearly | Where a country has no source, its series are imputed from others | open download and Stata/R packages | World Inequality Lab |
<!-- end:sources -->

## Rebuild

`python scripts/dossier_denmark.py` writes the figures, typed in from the answers and checked against each other; `python scripts/denmark_tenths.py`
writes the estimate.
