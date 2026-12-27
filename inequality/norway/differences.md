# Norway: our figures and WID's

Compared for 2019 and 2022. WID ranks adults over 20 with a couple's wealth split equally; Statistics Norway ranks households. WID's own 2024
figures carry its lowest quality grade, so they are not used here. WID's figures are in `wid.csv`.

| Share of net wealth | Us 2019 | WID 2019 | Us 2022 | WID 2022 |
|---|---|---|---|---|
| Poorest tenth | -3.7% | +0.01% | -2.6% | +0.01% |
| Second tenth | -0.3% | +0.01% | -0.1% | +0.01% |
| Richest tenth | 53.5% | 75.0% | 51.7% | 74.2% |
| Top 1% | 23.1% | 39.4% | 22.3% | 39.1% |

## 1. No debt at the bottom. Confirmed: WID is wrong about Norway's poorest

WID's poorest tenth and second tenth are both +0.01% of all net wealth in every year we hold from 2010 to 2023. WID's data-quality flag on
these figures is 5, its highest.

Two Norwegian sources show debt there:

- Statistics Norway's register tables: 15.5% of households below zero in 2022, owing NOK 260bn more than they own.
- Iacono and Palagi (LSE III working paper 78), from the tax records of every resident aged 20 and over: net wealth turns positive only around
  the 25th percentile (2011-2018, p. 5). wid.world's own notes on Norway's wealth series name this study.

## 2. Where WID's zero comes from. Likely its own filling-in below the top tenth

- **Confirmed:** WID's technical note 2026/14 (Bajard and others, December 2026) takes only the **top 10%** from Aaberge and others (Statistics
  Norway Discussion Paper 1028) for 1912-2023 (table A1). "The rest of the distribution is imputed". The note does not say how for a country
  observed only at the top.
- **Confirmed:** DP 1028 sets negative wealth to zero after 1994 (p. 15), in its market-value series too (section 5).
- **Confirmed:** wid.world's notes on Norway, and the European study behind them (Blanchet and Martinez-Toledano, appendix A.7), name Iacono
  and Palagi. That study as published keeps negative wealth, so the zero is not in it. The European study used a version with couples' wealth
  split and pensions added, which we have not seen.
- **Confirmed** (figures): Japan and Canada, where WID also takes only a top group, show the same sliver above zero at the poorest tenth
  (0.01% and 0.02%). Japan has no Norwegian source.
- **Likely:** the zero is made by the way WID fills in below a top-only series. Its public code imports the finished figures, and we found no
  fill-in step there.

(An earlier version of this file said first that the zero was confirmed to come from DP 1028, then that WID takes nothing for Norway's bottom
from that paper. The first is not confirmed; the second rests on WID's note alone.)

## 3. A far richer top. Likely cause: tax values instead of market values

- DP 1028's main series is built on **tax-assessed wealth** (its Table A.1 is headed "Assessed wealth"). Its total for 2019 is NOK 3,555bn.
  Statistics Norway's market-value household total for 2019 is NOK 7,296bn.
- Its top 1% share for 2019 is 37%, close to WID's 39.4% and far from the 23.1% at market value.
- Tax value puts homes, which are most of what the middle owns, at a fraction of market value (about 25% in 1995), which raises the top's
  share. The paper itself builds other series with market values for homes and finds less inequality.
- Iacono and Palagi, at estimated market values, put the richest tenth at 50-55% and the richest 1% at 20-24% (2011-2018, p. 6). Statistics
  Norway's households give 49-53% and 18-22% for the same years. WID gives 73-75% and 36-40%.

**Status: likely, not confirmed.** WID ranks adults with a couple's wealth split, we rank households and Iacono and Palagi rank individuals.
The last two agree, so the unit is unlikely to explain a gap of 20 points. Nothing we have read says which of DP 1028's series WID took.

## What we have not shown

That WID's choice is wrong for its own purpose. A long series back to 1912 can only be built from tax values and cannot see debts in the early
years. The problem is using it as the picture of Norway today.

## To check

1. How WID fills in below a top-only series (WID could say; nobody has been contacted).
2. Read which DP 1028 series WID uses, from WID's Norway metadata or by asking WID or the authors.
3. Compare DP 1028's market-value-of-housing series with WID.
