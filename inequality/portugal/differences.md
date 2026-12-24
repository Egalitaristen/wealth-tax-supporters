# Portugal: our figures and WID's

WID ranks adults with wealth split equally; the survey ranks households.

| | Survey 2024 | WID 2024 |
|---|---|---|
| Poorest tenth, average | -EUR 5,200 per household, modelled (limits -11,600 to +1,300) | -EUR 33,000 per adult |
| Second tenth, average | +EUR 9,600, modelled | +EUR 800 |
| Bottom half, share | 8.8% | 3.6% |
| Richest tenth, share | 50% | 60% |

## 1. WID's poorest tenth is far below anything the survey allows

**Confirmed:** WID shows it, and has had the tenth between -EUR 27,000 and -35,300 per adult in every year since 2010. It builds Portugal from
the household surveys of 2010, 2013 and 2017, multiplying each component by one factor until the totals match the national accounts (Blanchet
and Martinez-Toledano, the section on calibration and appendix A.11).

## 2. That scaling explains part of the depth, not all of it

**Likely** for the part. WID's totals are 4.2 times the survey's financial assets and 1.8 times its debt, against 1.06 times everything else
(2024, 2.05 adults per household). Debt is raised much less than in Austria (3.1 times).

We drew households that match the survey's published figures and applied the factors (`wid_scaling.csv`,
`../../scripts/wid_scaling_portugal.py`). **The households are simulated.**

| Average per adult | Poorest tenth | Range over variants with 2024 mortgages |
|---|---|---|
| Simulated households as the survey records them | -EUR 3,100 | -3,500 to -3,000 |
| The same, scaled as WID does | -EUR 9,200 | -10,300 to -8,200 |
| The same, with a cap on debt like the Austrian central bank's | -EUR 2,700 | -3,400 to -2,600 |
| WID | -EUR 33,000 | |

The fit is rougher than Austria's: the simulation puts the poorest fifth at -EUR 1,300 (survey +2,200), the second at 53,500 (59,400), P10 at
1,400 (1,300) and P20 at 6,500 (16,000).

**Unknown:** the rest of the gap. The likeliest candidate is that WID carries the 2017 pattern forward. **Confirmed:** in 2017, 13.8% of the
poorest fifth owned a home and 11.5% had a mortgage on it (median EUR 71,300); in 2024, 3.4% own one. Debts were then a median 31.5% of
assets among the indebted, against 21.0% in 2024. Assuming a median loan-to-value of 45% instead of 30%, the same scaling gives -EUR 21,500. That figure is an assumption; testing it
needs the ECB's 2017 survey tables.

## 3. The top

WID's richest tenth holds 60% against the survey's 50%. The survey has no list of the very rich, and WID raises financial assets 4.2 times.

## To check

1. The ECB's 2017 survey tables, to repeat the simulation on the year WID builds from.
2. The household records, to do it on households that exist.
