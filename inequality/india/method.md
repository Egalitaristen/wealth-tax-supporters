# India: how our figures follow from the sources

**Published figures** are the All India Debt and Investment Survey (National Statistical Office, report 588): assets and debts at 30 June
2018. It ranks households by what they **own**, rural and urban apart, and publishes nothing ranked by net worth.

**Our estimate** (`estimate.csv`, rupees per household):

| | Deep | Central | Shallow |
|---|---|---|---|
| Poorest tenth | -143,200 | **-69,400** | -9,300 |
| Second tenth | +25,900 | **+64,400** | +88,300 |

Both tenths are modelled, **grade D**. For scale, the average household's net worth in the survey is INR 1,890,000.

## What the report shows directly

The tenth of households that own least (bottom asset tenth, rural and urban together) nets +INR 13,700. Any tenth ranked by net worth
averages less than this, so it is a ceiling. In the towns that group owes five and a half times what it owns (INR 9,900 against 1,800).

## Net worth tenths from tables ranked by assets

For each of the twenty published groups the report gives average assets and average debt (tables A11), how many households per thousand owe
an amount in each of ten size classes (A38) and how the group's debt divides between those classes (A39). `model.py` puts every household
at its group's average assets, gives it no debt or the average loan of a size class in the published proportions, ranks all households
again by what is left, and takes the poorest tenth. The size classes' limits are not printed; the ones used fit each class's average loan.

**Test.** Dvara Research computed net worth percentiles from the household records:

| Rupees | p1 | p5 | p10 | p25 | p50 |
|---|---|---|---|---|---|
| From the records | -41,261 | 10,115 | 56,200 | 260,400 | 767,500 |
| Our rebuild | -38,861 | 1,807 | 40,639 | 242,748 | 767,010 |

The rebuild is close at p1 and the median and somewhat low from p5 to p25. Its poorest tenth nets **-INR 13,100**.

**The other two cases** let assets vary inside each group and then give the larger debts to those who own least (**deep**, -30,600) or most
(**shallow**, -9,300). Letting assets vary with debt unrelated gives -18,900.

## Provident funds and insurance

They sit inside "deposits" and are not published apart. **Assumption:** a quarter of the deposits of the poorest tenth is removed in the
central case, half in the deep, none in the shallow. Gold, ornaments and household goods are already outside the survey's assets.

## Debt the survey misses

| INR trillion, 30 June 2018 | |
|---|---|
| Credit to households and NPISHs from all lenders (BIS) | 58.87 |
| Cash loans households report to the survey | 20.85 |
| Missing | 38.02 |

The survey finds about a third of the debt lenders report. The rebuilt poorest tenth holds 7.3% of the debt the survey records and gets
that part of the gap: **deep** all of it, **central** half, **shallow** none, as for South Korea. This is the largest step, INR 53,700 a
household in the central case, and nothing published says who owes the missing debt.

## Not done

- No household records, so no real tenths. They need a free account at microdata.gov.in.
- No unpaid tax. The Union Budget publishes tax raised but not realised; not read.
- Land is at official guideline values, which are commonly below market prices.
- No rich list is added: this file is about the bottom.

**The share of all wealth** sets the poorest tenth's average against an average household's net wealth of INR 1,891,000, the
survey's average.
