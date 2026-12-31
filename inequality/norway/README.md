# Norway: who owns what

Net wealth from Statistics Norway's registers, which cover every household. All figures are for **adults**: everyone aged 20 and over, each
with an equal share of their household's wealth and debts. The office publishes households; the split into adults is **our own conversion**.

## Our figures beside WID's

<!-- begin:headline -->
| Share of all net wealth | Ours, 2024 | Ours, 2022 | WID, 2022 |
|---|---|---|---|
| Poorest tenth | −2.7% | −2.6% | 0.01% |
| Second tenth | −0.07% (−0.08% to −0.06%) | −0.03% | 0.01% |
| Poorest half | 4.7% | 5.2% | 1.9% |
| Richest tenth | 51.1% | 50.9% | 74.2% |
| Richest 1% | 21.2% | 21.7% | 39.1% |

WID counts adults with a couple's wealth split equally. Ours splits a household's wealth among all its adults. Ranges are deep to shallow.
<!-- end:headline -->

### All ten tenths

<!-- begin:tenths -->
| Tenth of adults | NOK per adult | Range | Share of all net wealth |
|---|---|---|---|
| 1 | −627,595 | −629,341 to −625,848 | −2.7% |
| 2 | −16,001 | −17,747 to −14,254 | −0.07% |
| 3 | 181,546 |  | 0.78% |
| 4 | 566,478 |  | 2.4% |
| 5 | 985,599 |  | 4.2% |
| 6 | 1,460,124 |  | 6.2% |
| 7 | 2,039,406 |  | 8.7% |
| 8 | 2,805,435 |  | 12.0% |
| 9 | 4,043,615 |  | 17.3% |
| 10 | 11,952,269 |  | 51.1% |
<!-- end:tenths -->

### The very top

<!-- begin:top -->
| Group of adults | Share of all net wealth | Begins at, NOK per adult | Adults | How we know |
|---|---|---|---|---|
| Richest 10% | 51.1% | 5,016,998 | 435,155 | modelled |
| Richest 5% | 38.4% | 7,166,151 | 217,578 | modelled |
| Richest 1% | 21.2% | 17,446,000 | 43,516 | modelled |
| Richest 0.1% | 10.0% | 76,325,052 | 4,352 | modelled |
| Richest 0.01% | 4.7% | 364,728,032 | 435 | extrapolated along the top's curve |

| Group of households | Share of all net wealth | Begins at, NOK per household | Households | How we know |
|---|---|---|---|---|
| Richest 10% | 51.9% | 8,454,200 | 261,683 | published |
| Richest 5% | 39.1% | 12,140,200 | 130,841 | published |
| Richest 1% | 21.7% | 28,250,400 | 26,168 | published |
| Richest 0.1% | 10.3% | 133,425,400 | 2,617 | published |

| Adults above, NOK | Adults | Wealth in excess of it, trillion | How we know |
|---|---|---|---|
| 1,000,000 | 2,375,933 | 7.5 | modelled |
| 1,700,000 | 1,762,322 | 6.1 | modelled |
| 5,000,000 | 437,820 | 3.0 | modelled |
| 10,000,000 | 113,595 | 1.9 | modelled |
| 20,000,000 | 34,607 | 1.3 | modelled |
| 50,000,000 | 7,503 | 0.8 | modelled |
| 100,000,000 | 2,838 | 0.6 | extrapolated along the top's curve |
| 500,000,000 | 272 | 0.3 | extrapolated along the top's curve |

| People above, NOK of taxable value (2025) | People | Wealth in excess of it, trillion | How we know |
|---|---|---|---|
| 1,000,000 | 1,118,273 | 4.2 | published |
| 5,000,000 | 201,282 | 2.3 | published |
| 10,000,000 | 69,646 | 1.7 | published |
| 50,000,000 | 7,382 | 0.9 | published |
| 100,000,000 | 2,960 | 0.6 | published |

Adults and households are at estimated market values. The last table is what the tax sees: people aged 17 and over, one by one, at taxable value, where a home counts at a quarter of its market value (70% of the part above NOK 10 million) and shares at 80% (2024 rules). The amounts include the two lines of the 2024 wealth tax, NOK 1.7 million and NOK 20 million.
<!-- end:top -->

For 2024, 719,007 people paid NOK 31.8 billion in wealth tax on NOK 4,346 billion of taxable net wealth.

### What the unit changes

<!-- begin:units -->
| Share of all net wealth | Poorest tenth | Poorest half | Richest tenth |
|---|---|---|---|
| Households | −2.7% | 3.5% | 52.0% |
| Adults, household split among all | −2.7% | 4.7% | 51.1% |
| WID, 2022 | 0.01% | 1.9% | 74.2% |
<!-- end:units -->

By adult the bottom half holds more than by household, mostly because the poorer households hold fewer adults (1.45 a household in the poorest
quarter, 1.91 in the richest), so half of all adults reaches further up the ranking. The richest tenth moves by under a point.

## What the figures rest on

<!-- begin:grade -->
**Grade B:** a published register or survey table within the standard, or adjusted to it, with every deviation listed.
<!-- end:grade -->

The headline source is table 10318: households ranked by estimated net wealth, with the mean and lowest value of each tenth and of the richest
5%, 1% and 0.1%. Table 14975 says how many households of each type (living alone, couple, with children and so on) stand in each quarter of
that ranking, and their median wealth.

## How we got there

**The conversion.** `scripts/per_adult.py` rebuilds the household distribution from the published tenths, places the household types on it
quarter by quarter, splits each household among its adults and ranks the adults. How many adults a type holds follows from its name, except
for households with grown children or several families, where the number is set so that all households together hold the adults in the
population (table 07459).

**How far off it can be.** `scripts/test_per_adult.py` boils household records down to the same kind of tables, converts them, and compares
with the true figure counted from the records. Share of all net wealth, per cent:

| Records | Poorest half: true | converted | Richest tenth: true | converted |
|---|---|---|---|---|
| Italy 2022 | 9.8 | 9.4 | 52.6 | 52.8 |
| Mexico 2023 | 9.9 | 9.5 | 49.4 | 49.6 |
| Mexico 2019 | 9.6 | 9.1 | 50.7 | 50.8 |

**Unpaid tax** is the one thing our estimate takes off, from the two poorest tenths: the registers already hold the loans. Individuals owe
about NOK 15 billion (NOK 40 billion owed to the Tax Administration, 38% of it by individuals; a press figure of August 2026, later than the
registers' 2024). Deep takes it all, central half, shallow none.

<!-- begin:steps -->
| NOK per adult | Poorest tenth: deep | central | shallow | Second tenth: deep | central | shallow |
|---|---|---|---|---|---|---|
| Registers, split per adult | −625,848 | −625,848 | −625,848 | −14,254 | −14,254 | −14,254 |
| Unpaid tax of individuals | −3,493 | −1,747 | 0 | −3,493 | −1,747 | 0 |
| Our estimate | −629,341 | −627,595 | −625,848 | −17,747 | −16,001 | −14,254 |
<!-- end:steps -->

**Debt at the bottom.** By wealth quarter (table 14975), the poorest quarter of households owed NOK 273 billion more than it owned in 2024:
debts of NOK 869 billion against assets of NOK 596 billion. It held NOK 89 billion of the NOK 163 billion of unsecured debt and NOK 80 billion
of the NOK 223 billion of study debt.

**At the top.** The richest 1% and 0.1% of households follow the same curve (a Pareto tail), which the model continues to reach the richest
0.01% and the largest amounts. Those figures are extrapolated.

## What the source counts

<!-- begin:counted -->
| Part | Our standard | The source | Where they differ | Effect |
|---|---|---|---|---|
| Homes | Counted at market value | Primary and secondary dwellings at estimated market value | None |  |
| Other property | Counted at market value | Commercial property, forests and farms at market value; other real estate at tax value | Some real estate at tax value | Understates wealth, mostly higher up |
| Deposits | Counted | Counted | None |  |
| Securities and funds | Counted at market value | Tax values adjusted up to estimated market value | None found |  |
| Unlisted shares | Counted at market value | Not named on the statistics page | Not checked | Would understate the top if at book value |
| Cars | Counted at market value | Movable property at tax value, inside real capital | Tax value, and not separable | Direction and size not checked |
| Leased cars | Not an asset; commitment recorded separately | Not in the tables we read | Not recorded | None on the headline |
| Household goods | Left out | Movable property at tax value, inside real capital | Included and not separable | Lifts the bottom and middle slightly |
| Cash | Counted | Not mentioned | Not counted, as far as stated | Very small |
| Pensions | Left out | Not included | None |  |
| Debt | All debts | All liabilities in the tax return, study debt and unsecured debt shown separately | Informal debt only if reported | Small |
| Unpaid tax | Deducted | Not named in the definition of debt | We take it off | NOK 1,750 an adult, spread evenly |
| Unit | Adults, each with an equal share | Household | Converted by us, using household types by wealth quarter | The poorest half's share is 3.5% by household and 4.7% by adult (2024) |
<!-- end:counted -->

## Where we differ from WID

Compare the same year: WID's 2024 figures carry its lowest quality grade.

**WID takes no debt from the bottom. Confirmed: it is wrong about Norway's poorest.** WID's poorest tenth and second tenth are both +0.01% of
all net wealth in every year we hold, 2010 to 2023. Statistics Norway's tables count 15.5% of households below zero in 2022, owing NOK 260
billion more than they own, and Iacono and Palagi (LSE III working paper 78), from the tax records of every resident aged 20 and over, find
net wealth turning positive only around the 25th percentile.

**Where the zero comes from. Likely WID's own filling-in below the top tenth.** Its technical note 2026/14 takes only the top 10% from Aaberge
and others (Statistics Norway Discussion Paper 1028) and says the rest is imputed, without saying how. That paper sets negative wealth to zero
after 1994. The European study that wid.world's notes name keeps negative wealth as published. Japan and Canada, where WID also takes only a
top group, show the same sliver above zero.

**WID's top is far richer: 74% to our 51% for the richest tenth (2022), 39% to 22% for the richest 1%. Likely cause: tax values.** The paper's
main series is built on tax-assessed wealth (NOK 3,555 billion for 2019, against Statistics Norway's household total of NOK 7,296 billion at
market value), where homes, most of what the middle owns, count for a fraction. Its top 1% for 2019 is 37%, close to WID's 39%. Iacono and
Palagi, at market values, put the richest tenth at 50-55% and the richest 1% at 20-24%, as we do.

**The unit does not explain it. Confirmed.** WID ranks adults. Converting households to adults moves the richest tenth by about a point or less.

**Not shown:** that WID's choice is wrong for its own purpose. A series back to 1912 can only be built from tax values and cannot see debts in
the early years. The problem is using it as the picture of Norway today.

**What WID could do:** take the bottom from the registers, and use market values for recent years.

**Still to check:** how WID fills in below a top-only series, which of the paper's series it takes, and the paper's series with homes at market
value.

## What is missing

<!-- begin:gaps -->
| Missing | Why it matters | Who holds it |
|---|---|---|
| Exact figures per adult | The conversion is modelled | Statistics Norway (custom table, or approved researchers); the Luxembourg Wealth Study (registration) |
| Households by type inside each tenth, not quarter | Would tighten the conversion | Statistics Norway |
| The top 0.01% and amounts above about NOK 100 million at market value | Extrapolated | Statistics Norway's records |
| Assets and debts by tenth, not quarter | Debt types inside the poorest tenth | Statistics Norway |
| Cars separately, and how their tax value compares with market value | Cars count, and their value matters at the bottom | Statistics Norway, the Tax Administration |
| How many households lease, and what they owe on leases | To record leasing beside the headline | Not yet searched |
| Valuation of unlisted shares | Could raise the top's share | Statistics Norway |
| Unpaid tax of individuals, by year | A press figure of 2026 stands in | Tax Administration |
| GDP for the year | Needed to show revenue as a share of it | Statistics Norway; to be added with the revenue work |
<!-- end:gaps -->

## Sources

<!-- begin:sources -->
| Source | Years | Status | Used for | Why |
|---|---|---|---|---|
| [Net wealth by decile (table 10318)](https://www.ssb.no/en/statbank/table/10318), Statistics Norway | 2010-2024 | used | Headline tenths and top groups | Full-population registers at market value |
| [Income and property account by income and wealth group (table 14975)](https://www.ssb.no/en/statbank/table/14975), Statistics Norway | 2016-2024 | used | Households of each type in each wealth quarter, for the conversion to adults; debts by quarter | The only figures that link wealth to who is in the household |
| [Property account for households (table 10315)](https://www.ssb.no/en/statbank/table/10315), Statistics Norway | 2010-2024 | used | Totals; households below zero and their combined debt | Totals that the groups must add up to |
| [Property account by type of household (table 10316)](https://www.ssb.no/en/statbank/table/10316), Statistics Norway | 2010-2024 | used | Who is below zero; households of each type, 2010-2015 | Positive and negative net wealth split, and counts by type for every year |
| [Property account by age of main earner (table 10317)](https://www.ssb.no/en/statbank/table/10317), Statistics Norway | 2010-2024 | used | Who is below zero | Positive and negative net wealth split |
| [Net wealth by household income decile (table 10319)](https://www.ssb.no/en/statbank/table/10319), Statistics Norway | 2011-2024 | checked | Context | Ranked by income and not by wealth |
| [Households by size of net wealth (table 10320)](https://www.ssb.no/en/statbank/table/10320), Statistics Norway | 2011-2024 | rejected | Context | Every household below zero is inside the group "less than 250000 NOK" |
| [Taxable income and wealth by intervals in net wealth (table 05946)](https://www.ssb.no/en/statbank/table/05946), Statistics Norway | 2003-2025 | rejected | None | Taxable values, and classes that stop at NOK 1.5 million; table 08532 reaches further |
| [About the statistics: income and wealth for households](https://www.ssb.no/en/inntekt-og-forbruk/inntekt-og-formue/statistikk/inntekts-og-formuesstatistikk-for-husholdninger), Statistics Norway |  | used | Definitions and valuation |  |
| [Discussion Paper 1028: Measuring long-run wealth inequality in Norway 1912-2019](https://www.ssb.no/en/inntekt-og-forbruk/inntekt-og-formue/artikler/measuring-long-run-wealth-inequality-empirical-results-for-norway-1912-2019), Solbakken, Aaberge and Modalsli | 1912-2019 | checked | Understanding WID's series | Built to compare a century; tax-assessed values |
| [Net personal wealth shares for Norway](https://wid.world/data/), World Inequality Database | 2010-2024 | checked | Comparison only | The series we compare against |
| [Global wealth inequality on WID.world: estimates and imputations (December 2026)](https://wid.world/document/global-wealth-inequality-on-wid-world-estimates-and-imputations), World Inequality Database |  | checked | What WID's Norway series is based on |  |
| [Baksmellen kan koste deg bilen og boligen](https://e24.no/boers-og-finans/i/d4rAWz/baksmellen-kan-koste-deg-bilen-og-boligen), E24 | 2026 | used | What Norwegians owe the Tax Administration | Press report; does not say whether businesses are in |
| [A micro perspective on r > g (III working paper 78)](https://researchonline.lse.ac.uk/id/eprint/114442), Iacono and Palagi | 2010-2018 | checked | Checking WID's bottom and top | Tax records at estimated market values; keeps negative net wealth; no pension wealth |
| [Sources and notes on Norway's net personal wealth series](https://wid.world/country/norway/), World Inequality Database | 1820-2025 | checked | Which studies WID names | Names Iacono and Palagi, not DP 1028 |
| [Wealth inequality dynamics in Europe and the United States (working paper, online appendix A.7)](https://spiral.imperial.ac.uk/server/api/core/bitstreams/b99fe803-77e3-4424-b845-2ffdd6fb2457/content), Blanchet and Martinez-Toledano | 2010-2020 | checked | What the European study takes for Norway | Uses Iacono and Palagi with pension wealth added |
| [wid-world source code (stata-do/add-wealth-distribution.do)](https://github.com/world-inequality-database/wid-world), World Inequality Database |  | checked | Looking for how the bottom is filled in | Imports finished figures; no fill-in step found |
| [Population by age (table 07459)](https://www.ssb.no/en/statbank/table/07459), Statistics Norway | 1986-2026 | used | The number of adults aged 20 and over | Sets how many grown children and further adults the households hold |
| [Taxable gross and net wealth by size (table 08532)](https://www.ssb.no/en/statbank/table/08532), Statistics Norway | 2000-2025 | used | People above set amounts of taxable wealth | Reaches NOK 100 million and more, every year since 2000 |
| [Wealth tax and taxable net wealth of persons with wealth tax (table 10333)](https://www.ssb.no/en/statbank/table/10333), Statistics Norway | 2001-2025 | used | How many pay the wealth tax and how much | The check for any revenue estimate |
| [Wealth tax rates and valuation discounts](https://www.skatteetaten.no/satser/formuesskatt/?year=2024), Norwegian Tax Administration | 2024 | used | The tax's thresholds and how taxable values are set |  |
| [Survey on Household Income and Wealth 2022, public records](https://statistiche.bancaditalia.it/accedi-ai-dati/granular-data-research-data-center/shiw-survey-on-household-income-and-wealth), Banca d'Italia | 2022 | used | Testing the conversion to adults (no Norwegian figure comes from it) | The true figure per adult can be counted from records |
| [National household finance survey, public records](https://www.inegi.org.mx/programas/enfih/2023/), INEGI | 2019, 2023 | used | Testing the conversion to adults (no Norwegian figure comes from it) | The true figure per adult can be counted from records |
| [Luxembourg Wealth Study, Norway](https://www.lisdatacenter.org/our-data/lws-database/), LIS Cross-National Data Center | 2010, 2013, 2016, 2019-2022 | unavailable | Would give exact figures per adult | Registration needs an institutional email and a research or teaching purpose; its public tool is by household |
| [Register microdata for research (microdata.no)](https://www.ssb.no/en/data-til-forskning/utlan-av-data-til-forskere), Statistics Norway and Sikt |  | unavailable | Would give exact figures per adult, and the very top | Open to approved research institutions |

| Dataset underneath | What it measures | Years | What it misses | Access | Ask |
|---|---|---|---|---|---|
| [Income and wealth statistics for households (registers)](https://www.ssb.no/en/statbank/table/10318), Statistics Norway | Homes and other property at estimated market value, deposits, securities and all debts in the tax return | yearly | Pension rights; wealth not declared; goods are at tax value; how unlisted shares are valued is not checked | open API (PxWeb) | Statistics Norway takes orders for custom tables |
| [Tax statistics for persons: taxable wealth and wealth tax](https://www.ssb.no/en/statbank/table/08532), Statistics Norway | Taxable wealth, debt and wealth tax | yearly | Market values: homes, shares and business assets are discounted | open API (PxWeb) |  |
| [Population by age](https://www.ssb.no/en/statbank/table/07459), Statistics Norway | Residents by age on 1 January | yearly | Nothing for this use | open API (PxWeb) |  |
| [Luxembourg Wealth Study: Norway](https://www.lisdatacenter.org/our-data/lws-database/), LIS Cross-National Data Center | Wealth and debts from registers, harmonised across countries | every few years | As the statistics | registration with an institutional email; results only, no records | LIS: free for students and for researchers in member countries |
| [Register microdata for research](https://www.ssb.no/en/data-til-forskning/utlan-av-data-til-forskere), Statistics Norway and Sikt | The registers behind the statistics, person by person | yearly | As the statistics | approved research institutions | Statistics Norway: apply through an approved institution |
<!-- end:sources -->

## Rebuild

`scripts/dossier_norway.py` fetches the office's tables, `scripts/norway_tenths.py` converts them, `scripts/country_readme.py` rewrites the
tables here, and `scripts/check_inequality.py` checks that the files agree.
