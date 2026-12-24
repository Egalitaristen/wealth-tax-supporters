# Spain: how our figures follow from the sources

**Published groups** are the Bank of Spain's 2024 household finance survey (EFF, wealth at the end of 2024): quarters by net wealth, the top
tenths, and **the poorest tenth's share of all net wealth, -0.22%**, which is about -EUR 7,600 per household. **Grade C**: cars are left out,
valuables and pensions are counted and debt is under-reported.

**Our estimate** (`estimate.csv`) for the poorest tenth and the poorest quarter. **Grade C**.

## Step 1: cars in

The Bank publishes vehicles apart: EUR 5,000 per household in the poorest quarter, over all households (63% own one). For the poorest tenth
there is no figure. **Our judgement:** between 40% and 100% of the quarter's, with 70% as the middle. **Assumption:** the published mean is
over all households, as it is for the parts of wealth the sums can check.

## Step 2: valuables and pensions out

About EUR 800 per household in the poorest quarter; the same is used for the tenth. Pension plans and savings life insurance are one line,
so life insurance goes out with them.

## Step 3: debt the survey misses

The ECB's distributional wealth accounts put loans other than for house purchase in the poorest half at about EUR 8,300 per household at the
end of 2024. The survey's unsecured and other secured debt for the two poorest quarters averages EUR 4,900. Missing: about EUR 3,400.

Three cases: that amount; the same in proportion to the debt each group reports (EUR 3,600); and nothing, since the accounts' line also holds
sole traders' business loans. **Our judgement:** the choice of cases.

## Step 4: unpaid tax

All debtors owed the tax agency EUR 48.8bn at the end of 2024 (a press report of the agency's data). We take individuals to owe 38% of it,
their share in Italy and Greece: EUR 1,000 per household. Added: deep -EUR 1,000, central -500.

**The rule, the same in every country** (`../arrears.md`): what individuals owe on record, less what the collector has written off, spread evenly
over all households, since nothing published says who owes it. Deep: all of it. Shallow: nothing. Central: the middle.

## What this gives

The poorest tenth: about -EUR 8,900 (-11,100 to -3,400). The poorest quarter: about +EUR 5,900. The quarter is too wide to show who is below
zero: in the European tables, 5.3% of households are (2022 survey).

## Not done

- Other tenths need the household records, which require a registration.
- The estimate is not on the site's page.
- No rich list is added. The survey's richest tenth holds 53%.

## The poorest tenth, limits

In the European tables (2023 wave) a tenth of households have less than +EUR 1,900 and a fifth less than +EUR 23,000. With the fifth's
average, the poorest tenth averages between **-EUR 19,600 and +EUR 1,500** (`../tenth_limits.csv`). These are limits on the
survey as published: pensions and valuables counted, missed debt not added. Sampling error is not in them. The Bank of Spain's own share for the tenth, above, is the better figure.
