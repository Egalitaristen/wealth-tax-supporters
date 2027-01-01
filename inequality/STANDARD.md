# The standard every country is measured against (draft 1)

Norway is the reference for what good data looks like. It does not meet the standard fully either.

## What is measured

**Net wealth** = deposits + securities and fund units + business equity + dwellings and other property + cars and other vehicles, minus all
debts, car loans included.

- **Cars** count at market value when the household owns them. A car loan counts as debt.
- **Leased cars** are not an asset. Record how many households lease and what they are committed to pay, and keep both out of the headline:
  the commitment pays for future use of the car, much as a tenancy does.
- Recorded separately and **left out of the headline**: pensions of every kind, and household goods, which include jewellery, art and other valuables.
- Assets at market value. Where a source uses tax value or face value, say so and say which way it pushes the figure.
- Unit: **adults** aged 20 and over, each with an equal share of their household's wealth and debts. Where a source publishes only household
  or family figures, say so; convert them only by a stated method, marked as ours, and keep the source's figure beside it. Thresholds and
  amounts at the top stay in the unit of the source or the tax. Countries not yet converted still show the source's unit. Household tables are converted with `scripts/per_adult.py`, which
  `scripts/test_per_adult.py` tests against household records. Where the source counts taxpayers and nothing says who
  lives with whom (Switzerland), only married couples are split, and the country's files say so.
- Year: the date the wealth is measured.

## Groups

Ten tenths at least. Percentiles where household-level files or published tables allow it. Only the detail that exists is drawn.

## The top

Every country also gets the top 10%, 1%, 0.1% and 0.01% shares, and households and wealth above set sums including 1 billion, as far as the
data allow. Where a survey or register does not reach the very rich, a rich list is added, both figures are shown, and the list's values are
marked as estimates. A rich list is added only where the source leaves those families out, so that nobody is counted twice.

## Debt

Never netted away, never set to zero. Debts a source does not record are estimated as a low, central and high case, step by step.

## Grades for a figure

| Grade | Meaning |
|---|---|
| A | Computed to the standard from registers or household-level files |
| B | A published register or survey table within the standard, or adjusted to it, with every deviation listed |
| C | A published figure with known deviations we cannot remove |
| D | A block wider than a tenth, another database's summary, or our own model where no source measures wealth |

A country page shows the grade beside each figure.

## The files for each country (`inequality/<country>/`)

A converted country has `README.md` (everything in words, its tables written from the data), `country.json` (currency, grade, what the source
counts), `estimate.csv`, `top.csv`, `sources.csv` and `figures.csv`, with large raw tables in `extracts/`. Where only the poorest groups are estimated, `country.json` says `"coverage": "bottom"`. The others
still have the files below; see `PLAN.md`.

| File | What it holds |
|---|---|
| `sources.csv` | Every publication looked at: used, kept as a check, or rejected, and why |
| `figures.csv` | Every number, by year and breakdown, tied to its table |
| `mapping.csv` | What the source counts and how it values it, set against this standard |
| `method.md` | How our figures follow from the sources |
| `wid.csv` | The World Inequality Database's figures for the same country |
| `differences.md` | Why our figures differ from WID's, with the evidence and how sure we are |
| `gaps.md` | What is missing and who holds it |

In `differences.md` each claim is **confirmed** (a source says so), **likely** (the numbers fit and nothing else we know explains them) or
**unknown**. "WID is wrong" is only written where the claim is confirmed.
