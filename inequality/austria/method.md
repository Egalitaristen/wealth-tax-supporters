# Austria: how our figures follow from the sources

**Published tenths** are the household survey of 2023 (Austrian National Bank). The poorest tenth averages **-EUR 4,800**, the second
+EUR 8,300. **Grade C**: debt is probably under-reported, and the figures count savings life insurance, private pension plans and valuables,
which our standard leaves out.

**Our estimate** (`estimate.csv`) for the two poorest tenths. **Grade C**.

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -12,700 | **-9,700** | -6,700 |
| Second tenth | +2,400 | **+3,800** | +5,200 |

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

Non-mortgage debt per household of the poorest half, end of 2023:

- Survey (the five lower tenths of chart 6): EUR 2,200.
- ECB distributional accounts: EUR 3,700.

The gap of EUR 1,500 per household of the poorest half is placed three ways. **Shallow:** evenly over the poorest half. **Deep:** all of it on
the poorest tenth (EUR 7,400), or on the poorest fifth for the second tenth (EUR 3,700). **Central:** the midpoint.

**Why not the national gap.** The accounts hold EUR 14,000 of non-mortgage loans per household against about 1,800 in the survey, but they
put **79% of those loans on the richest tenth** and 13% on the poorest half. Most sit in the group without a work status, where the accounts'
simulated rich households are (OeNB Report 2024/3). Spreading the gap evenly over every household, as an earlier version of this file did,
gave the poorest half more debt than the accounts give it.

**Cross-check.** The accounts publish their own poorest tenth only as debts of 239% of assets. Splitting the poorest half's assets with the
survey's help gives it **-EUR 8,700 to -11,900** net (cars and valuables left out). Our central case falls inside.

**Mortgages are not adjusted.** The accounts put the poorest half's mortgages at EUR 9,900 per household against 3,500 in the survey, but they
raise house values too. The cross-check above includes both.

## Not done

- No finer groups than tenths: they need the survey's household records, obtained from the ECB on application.
- Mortgages are not adjusted. The tenths are not re-ranked. No rich list is added.
- Leasing is not recorded here.
