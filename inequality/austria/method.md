# Austria: how our figures follow from the sources

**Published tenths** are the household survey of 2023 (Austrian National Bank). The poorest tenth averages **-EUR 4,800**, the second
+EUR 8,300. **Grade C**: debt is probably under-reported, and the figures count savings life insurance, private pension plans and valuables,
which our standard leaves out.

**Our estimate** (`estimate.csv`) for the two poorest tenths. **Grade C**.

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -17,600 | **-12,400** | -7,200 |
| Second tenth | -6,100 | **-700** | +4,800 |

Euros per household, 2023.

## Where the tenths come from

The 2023 report draws what each tenth owns and owes (chart 6) but prints no numbers for it. We measure the drawn bars, which is good to about
EUR 100. Three checks:

- The ten secured debts average EUR 15,710; the report's table gives EUR 15,700 per household. Unsecured: 1,950 against 1,800.
- The ten net figures average EUR 340,600; the report says about 336,000.
- The 2021 report prints the tenths as a table: poorest -EUR 5,500, second +5,600. The 2023 readings are close.

The poorest tenth also falls inside the limits we had worked out from the European tables, -EUR 9,400 to -1,700 (`../tenth_limits.csv`).

## Pensions and valuables out

Per household: voluntary private pension plans EUR 1,500, life insurance EUR 5,600, other valuables EUR 1,800. No split by wealth group is
published. **Assumption**, as in the Belgian file: the poorest tenth holds 4% to 5% of the average in pensions and life insurance and 12% in
valuables, the second 16% to 23% and 29%. This takes about EUR 500 from the poorest tenth and EUR 1,900 from the second.

## Debt the survey misses

- Survey, non-mortgage (unsecured) debt per household: EUR 1,800.
- ECB distributional accounts, end of 2023, loans other than for house purchase: EUR 14,000 per household, EUR 3,700 in the poorest half.

Two cases and their midpoint: the whole national gap spread evenly (EUR 12,200), or the poorest half's accounts figure less the survey's
average (EUR 1,900).

**The deep case is very deep.** The accounts' household sector includes the self-employed, whose business loans the survey nets inside the
value of the business. It should be read as a limit.

A second route gives a similar place: the accounts put the poorest tenth's debts at 239% of its assets (they leave cars and valuables out).
Applied to the survey's EUR 6,900 of assets, that is about -EUR 9,600.

## Not done

- No finer groups than tenths: they need the survey's household records, obtained from the ECB on application.
- Mortgages are not adjusted. The tenths are not re-ranked. No rich list is added.
- Leasing is not recorded here.
