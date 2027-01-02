# Second pass over the country folders

The five pilot countries, Pakistan, Norway, Switzerland, Canada and Kenya, then the United States, the United Kingdom, Mexico, the Netherlands, Denmark, Finland, Iceland, Brazil, Argentina, Colombia, Chile, Peru, Ecuador, Thailand, Japan, South Korea and Sweden are done; the rest has not started. The plan covers `inequality/<country>/` only. **Decided** points are settled; **proposed** ones are open to change.

## Why

- No country folder has a front page, and some do not say what their own estimate is.
- The same facts are kept in several places, and some already disagree.
- The very top of the distribution is mostly missing, although [the standard](STANDARD.md) asks for it.
- We name the papers we rely on, but not the data under them, how often it appears or how to get it.

## Decided

| Question | Answer |
|---|---|
| Large raw tables | Kept, in subfolders |
| The top | Top 1%, 0.1% and 0.01%, and wealth above set amounts |
| Amounts | Round numbers in each country's own money |
| Sources | Traced to primary data, with frequency, blind spots and access |
| Unit | Adults aged 20 and over, each with an equal share of their household's wealth and debts |
| Revenue | The calculator will use our own figures, including modelled ones. The data comes first, and the calculator waits |
| Order | One country at a time, each researched as the pilots were. The countries with all ten tenths come first, starting with the United States and the United Kingdom. No folder is moved to the new layout without its research |
| Bottom-only countries | Per adult as well. One still counted by household says so until it is converted |
| README | As in the pilots, sources included |

## Proposed

### One folder per country

```
inequality/
  datasets.csv       every primary dataset, described once
  wid.csv            WID's figures for all countries
  <country>/
    README.md        everything in words
    country.json     currency, grade, what the source counts, GDP
    estimate.csv     our figures for every group we have, with ranges
    top.csv          shares and amounts at the top
    sources.csv      what we looked at, and the dataset under each
    figures.csv      only the source numbers we use
    extracts/        large raw tables
```

`method.md`, `differences.md`, `gaps.md` and `mapping.csv` go into the README and `country.json`. One shared check script replaces the copy in each folder. Notes on earlier versions and to-do lists leave the public text; git keeps the history.

### The README, in the same order everywhere

1. Our figures beside WID's, in one table.
2. What they rest on, and the grade.
3. How we got there, step by step.
4. What the source counts, against the standard.
5. Where and why we differ from WID, marked confirmed, likely or unknown.
6. What is missing, and who holds it.
7. Sources.

A script writes the tables from the data files, between markers. The text between them is written by hand.

### The top

| Evidence | When |
|---|---|
| Registers or tax statistics | The source covers every taxpayer |
| Survey plus a rich list | The survey misses the very rich |
| Rich list plus a fitted curve | Nothing measures the top; always marked as fitted |

- For each amount: how many units are above it, and the wealth they hold **in excess** of it. This is what the calculator reads.
- For the top 10%, 1%, 0.1% and 0.01%: share of all wealth and the amount where the group begins.
- Amounts run at 1 and 5 in each power of ten (1m, 5m, 10m, 50m, ...), starting below where the top 10% begins and reaching as high as anyone does. The thresholds of the country's own wealth taxes and proposals are added.
- Amounts stay fixed once set. Countries and years are compared by shares. Where wealth is mostly priced in US dollars, the amounts are in US dollars.
- Amounts keep the unit of the source or the tax (household, couple or person). Splitting a fortune among grown children would understate what a tax raises.
- From rich lists we keep totals and cut-offs, no names.

### Sources

`datasets.csv` gives, for each primary dataset: who holds it, what it measures, the unit, coverage, first and last year, how often it appears, what it misses, breaks in the series, access, terms (including use of AI tools) and address. Each country's `sources.csv` points to it and records the chain from paper to data, so that longer series can be built from the data itself. Source status is one of `used`, `checked`, `rejected` or `unavailable`.

| Access | Example met so far |
|---|---|
| Open download | Pakistan's household survey records |
| Short form | Bangladesh's rural household survey |
| Free registration | South Africa's income dynamics survey |
| Application with identification | The European Central Bank's household records |
| Letter from an institution | Thailand's survey records |
| Request to a person | Uruguay's 2017 survey wave |
| Terms bar AI tools | China Family Panel Studies records |

Where a contact could help, we note whom to ask and for what. Nothing is sent.

### Moving to adults

| Countries | How |
|---|---|
| We tabulate household records: Chile, Mexico, Pakistan, Russia, South Africa, United States, and the models for Argentina, Brazil, Colombia, Ecuador, Peru | Rerun the tabulation, where the records give each member's age |
| Already counted per adult: Denmark | No change |
| Published household tables only | An estimated conversion, marked as ours, with the household figure kept beside it |
| Published family tables with no types by quarter: Canada | Converted using the number, median and mean net worth of single people and families by age |
| Published household tables with quarter points by type and age by wealth band: United Kingdom | Types placed from their quarter points, adults per household set band by band |
| Published family tenths with each family type's number and total only: Iceland | Types spread smoothly along the ranking to give those totals, then couples split; tested on records |
| Published household tables with quarter points by type: Finland | Types placed from their quarter points, as for the United Kingdom |
| Published household tables with wealth classes by type: Netherlands | Each type's classes split by its number of adults, grown children and others placed so the total matches the population |
| Borrowed estimates: Kenya | Kept per household until the countries borrowed from are per adult, and the README says so |
| Published taxpayer tables: Switzerland | Married couples split, using how many in each wealth class are married. Grown children and cohabiting partners stay on their own for want of a source, and the README says so |

Debt we add from outside a survey (missed loans, unpaid tax) is then spread over adults, not households. The results will differ from WID where WID splits wealth only within couples, so where we have records we also show the couples split.

### What else changes

- `STANDARD.md`: the unit, the files, and where grades are kept.
- The site's links to method, differences and gaps point to the README.
- Scripts that read the folders, and the per-country text in `countries.json` and `europe.json`.
- The calculator reads `data/<country>/wealth.csv` today, for the United Kingdom and the United States. It would also read `top.csv`.

## Pilot

| Country | Why |
|---|---|
| Norway | Published register tables |
| Switzerland | Tax statistic by wealth class |
| Canada | Survey with a thin top |
| Kenya | Borrowed estimate |
| Pakistan | Household records, to measure what the move to adults changes |

The pilot should show whether the README reads well, how far the figures move on an adult basis, whether the top can be filled for each kind of country, and what one country takes.

A country is done when its folder has the layout above, figures per adult (or marked otherwise), the top filled or the gap named, every source traced to its data, its difference from WID traced to its causes with figures, and a passing check.

## The 68 folders

| Kind | Countries |
|---|---|
| All ten tenths from published tables | 10 |
| All ten tenths counted from records | 6 |
| All ten tenths from our own model | 8 |
| Bottom only, from a survey or official figures | 28 |
| Bottom only, modelled or borrowed | 16 |

## Later: revenue

Once the data is in place, the calculator moves to our own figures. Its rule that no figure is an estimate of ours changes then, and
each figure says whether it was measured or fitted. So that nothing has to be collected twice, `top.csv` keeps from the start what a
revenue estimate needs: units above each amount, wealth in excess of it, a low, central and high case, the unit, what is counted and the
method.
