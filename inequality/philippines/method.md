# Philippines: how our figures follow from the sources

**This is a model, grade D.** The central bank's Consumer Finance Survey asks households what they own and owe, but releases no household
records, and its report publishes no tenths. `scripts/philippines_tenths.py` builds them from what it does publish; `check.py` rebuilds them.

| Pesos per household, 2022 | Poorest tenth | Second | Third | Richest tenth |
|---|---|---|---|---|
| Published net worth, modelled tenths | 3,405 | 13,435 | 32,964 | 2,547,089 |
| Debt the survey records | 4,028 | 4,028 | 4,028 | 7,058 |
| Debt the survey misses | 25,698 | 32,317 | 36,197 | 365,156 |
| **Our estimate** | **-26,813** | **-29,503** | **-25,732** | **2,008,425** |

The three poorest tenths owe more than they own. The second comes out below the first: **tenths are not re-sorted** after the steps.

## The steps

1. **Tenths of the published figure.** The report gives the percent of households in thirteen net worth bands, and the mean. Households are
   spread inside each band, a long tail is put on the open band so that the mean comes out, and the line is cut into ten. The report gives no
   amounts below zero (1% of households), which count as zero. The poorest three tenths average 16,600, against 18,500 for the report's
   bottom 30%, which ranks by net worth per person.
2. **Household goods out.** Appliances, equipment and valuables are 59% of what the poorest group owns, and insurance and pensions 2%. The
   standard leaves them out.
3. **Debt the survey misses.** Households report about PHP 4,700 of debt each on average. Banks' consumer loans were PHP 2,234bn at the end
   of 2022 and savings and loan associations' PHP 253bn: about PHP 94,000 a household. Each kind goes where what it follows is:
   - home loans (938bn) with property, vehicle loans (441bn) with vehicles: almost none of it at the bottom;
   - card debt (555bn) with high incomes: the poorest tenth has 4.7% of the top income group;
   - salary and other loans (about 511bn after what the survey records) with income: the poorest tenth has about 8%.

**Assumption:** every one of those placements. No source says which households hold the loans.

## The range

Each case changes one thing, and the ends add up what each does to a tenth.

- **Cards and salary loans where the survey's own debts are:** the bottom 30% report a quarter of all debt. The poorest tenth falls to -35,900.
- **Cards and salary loans where the assets are:** almost none reaches the bottom. The poorest tenth is about -1,800.
- **Half of card balances paid off each month:** -21,900.
- **Property and vehicles valued a quarter or 30% higher or lower:** little change at the bottom.

The poorest tenth's range runs from about -36,000 to +4,000. It crosses zero.

## Not done

- Loans of the state housing fund (Pag-IBIG) and the pension funds (SSS, GSIS) are not added: no balance was read. The bottom is likely
  lower for it.
- Money lenders, shops and relatives are only in what households report.
- Households are counted as in 2020, fewer than in 2022, so the debt per household is slightly high.
- The survey misses much at the top; no rich list is added.
