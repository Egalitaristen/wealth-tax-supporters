# Unpaid tax and social security, country by country

Debts to the state are debts. Household surveys do not ask about them, and the loans in the national accounts do not include them.

## The rule, the same for every country

**What individuals owe on record, less what the collector has written off, spread evenly over all households.** Deep: all of it. Shallow:
nothing, or the small debts where they are published (Greece). Central: the middle. Where only a total for everyone is published, individuals
are taken to owe 38% of it: their share is 36% in Italy and 40% in Greece. `scripts/arrears_step.py` applies it, from `arrears.csv`, and each
country's `check.py` verifies it.

Who owes these debts is not published anywhere we looked. Spreading them evenly is an assumption, and in Italy and Greece it is a large one.

## What is on record

| Country | What | Owed by | On record | Written off | Central, per household |
|---|---|---|---|---|---|
| Greece | Tax, and self-employed social security | Individuals | EUR 69bn (October 2026) | 15% of the tax | 7,200 |
| Italy | Tax, social security, fines, local charges | Individuals (18.8 million people) | EUR 457bn (January 2025) | 42% | 5,300 |
| Ireland | Tax | Everyone | EUR 2.3bn (end 2025) | Already left out | 200 |
| Portugal | Tax | Everyone | EUR 28bn (end 2025, press) | 36% | 800 |
| Spain | Tax | Everyone | EUR 49bn (end 2024, press) | Already left out | 500 |
| Austria | Tax | Everyone | EUR 8.7bn (end 2022) | Already left out | 400 |
| United States | Federal tax | Everyone | USD 212bn (September 2025) | Already left out | USD 300 |
| Estonia | Tax | Individuals | EUR 25m (end 2025) | Under EUR 2m lapsed | 0 |
| Lithuania | Health insurance contributions only | People paying their own | EUR 288m (March 2026, press) | None published | 100 |
| Latvia | Tax and social contributions | Individuals | EUR 256m (2026, press) | 63% uncollectable or insolvent | 100 |
| Croatia | Tax and contributions above a threshold | Citizens and sole traders | EUR 1.2bn (September 2026) | None published | 400 |
| Slovenia | Tax and contributions | Individuals and sole traders | EUR 409m (end 2024) | 47% only conditionally collectible | 100 |
| Cyprus | Tax | Everyone | EUR 3.1bn (end 2023, press) | 45% at risk | 900 |
| Czechia | Social insurance of the self-employed, tax, health premiums | Self-employed (insurance); everyone (the rest) | CZK 98bn (end 2023) | Already left out | 300 |
| Hungary | Tax and contributions | Living individuals | HUF 492bn (end 2023) | Outstanding only | 200 |
| Luxembourg | Income tax, social contributions | Individuals (tax); mostly companies (contributions, press) | EUR 276m and EUR 210m (2023) | Companies in bankruptcy taken off | 600 |
| Malta | Tax | Self-employed | EUR 772m (press, year not stated) | 80% uncollectable | 300 |
| Slovakia | Tax; social insurance; health premiums | Individuals (tax, one insurer); everyone (the rest) | EUR 199m (end 2020), EUR 511m and EUR 666m (2023) | Already left out | 200 |
| Germany | Health insurance contributions only | People paying their own | EUR 14.5bn (June 2025) | None published | 200 |
| United Kingdom | Tax; council tax in England and Wales | Everyone (tax); households (council tax) | GBP 57.5bn and GBP 4.6bn (March 2021) | Already left out (tax); none (council tax) | GBP 500 |
| New Zealand | Income tax; overpaid Working for Families tax credits | Individuals | NZD 2.3bn (June 2024) | Already left out | NZD 600 |
| Singapore | Income tax, goods and services tax, property tax | Everyone | SGD 363m (2022/23) | Outstanding only | SGD 0 (100 deep) |
| South Korea | National tax being collected; local tax | Everyone | KRW 22.5tn and KRW 11.1tn (end 2025, press) | Suspended national tax left out; not stated (local) | KRW 282,000 |
| Japan | National tax only | Everyone | JPY 971bn (March 2025, secondary report) | Outstanding only | JPY 3,500 |
| Norway | Claims of the Tax Administration | Everyone (press) | NOK 40bn (August 2026) | Not stated | NOK 2,900 |
| Finland | Income tax | Individuals | EUR 1.3bn (end 2023) | Outstanding only | EUR 200 |
| Canada | Tax | Everyone | CAD 68.9bn (2022-23, secondary report) | Collectible only | CAD 800 |
| Mexico (2023) | Tax | Individuals (their part of the collectible total, press) | MXN 76bn (March 2023) | Disputed and hardly collectible left out | MXN 1,000 |
| France, Belgium, Iceland | | | No total found | | not counted |

The Netherlands' registers already include tax debts.

"Already left out" means we took the total as it stands, on the understanding that these collectors drop written-off debts from it. That has
not been checked in their own rules.

## Why written-off debts are left out

- **Italy:** the collection agency expects nothing back from EUR 538bn of EUR 1,273bn: the dead, dissolved firms, people with nothing, debts too
  old to pursue. The same 42% is taken off individuals' debts; no split by debtor is published.
- **Greece:** EUR 8bn of EUR 53bn in overdue tax is owed by insolvent debtors. No such figure is published for social security.
- **Portugal:** 36% of the tax debt is classed as uncollectable.
- **Latvia:** 38% of all debtors' tax debt is classed as realistically uncollectable and 24% is owed by the insolvent.

## Not done

- India: nothing is added. The Union Budget publishes tax raised but not realised; it has not been read.
- South Africa: nothing is added beyond the unpaid tax households report to the survey (ZAR 0.5bn). The tax service's debt book is far larger
  and has not been read at its source.
- Chile: nothing is added. No total of individuals' unpaid tax has been read.
- Uruguay: nothing is added. The survey counts debts to public bodies as households report them; tax office arrears have not been read.
- Taiwan: nothing is added. No total of individuals' unpaid tax has been read; the office's debts are loan records.
- China: nothing is added. No total of individuals' unpaid tax has been read.
- Russia: nothing is added. No total of individuals' unpaid tax has been read.
- Poland: nothing is added. No total of unpaid tax for 2016 could be read at its source.
- Sweden: nothing is added. Its figures are for 2007 and no total of individuals' unpaid tax for that year was found.
- Denmark: nothing is added. The registers already hold debt to the state, debt under collection included.
- Switzerland: the rule is not applied. Nothing else there shows a bottom below zero, so its certificates of loss are placed on the poorest tenth
  instead (switzerland/method.md).
- No total was found for France or Belgium, or for tax in Germany. Their figures are too high by comparison.
- Social security arrears outside Greece, Italy and Germany were not found, apart from Lithuania's health contributions and Czechia's debts.
- No total of individuals' unpaid tax was found for Lithuania.
- Spain's, Portugal's and Cyprus's totals are from press reports of the official figures.
- Slovakia's tax figure is for the end of 2020, and debts passed to the state collection agency are not in it. One health insurer's figure
  is from a press report.
- Austria's figure is for 2022; a later answer to parliament, not read, is reported to give EUR 9.0bn for 2024.
