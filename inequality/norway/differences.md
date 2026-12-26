# Norway: our figures and WID's

Compared for 2019 and 2022. WID ranks adults over 20 with a couple's wealth split equally; Statistics Norway ranks households. WID's own 2024
figures carry its lowest quality grade, so they are not used here. WID's figures are in `wid.csv`.

| Share of net wealth | Us 2019 | WID 2019 | Us 2022 | WID 2022 |
|---|---|---|---|---|
| Poorest tenth | -3.7% | +0.01% | -2.6% | +0.01% |
| Second tenth | -0.3% | +0.01% | -0.1% | +0.01% |
| Richest tenth | 53.5% | 75.0% | 51.7% | 74.2% |
| Top 1% | 23.1% | 39.4% | 22.3% | 39.1% |

## 1. No debt at the bottom. Confirmed: WID does not observe Norway's bottom

WID's technical note 2026/14 (Bajard and others, December 2026) takes only the **top 10%** from Aaberge and others (2025) for 1912-2023 (table A1). "The rest of the
distribution is imputed". The note does not say how for a country observed only at the top.

So WID's Norwegian bottom half, poorest tenth included, is not Norwegian data. Statistics Norway's own tables show 15.5% of households below
zero in 2022, owing NOK 260bn more than they own. WID's data-quality flag on these bottom figures is 5, its highest.

**Correction (26 December 2026):** an earlier version of this file said it was confirmed that WID's zero came from Statistics Norway's Discussion
Paper 1028, which sets negative wealth to zero. That was wrong: WID does not take Norway's bottom from that paper.

## 2. A far richer top. Likely cause: tax values instead of market values

- DP 1028's main series is built on **tax-assessed wealth** (its Table A.1 is headed "Assessed wealth"). Its total for 2019 is NOK 3,555bn.
  Statistics Norway's market-value household total for 2019 is NOK 7,296bn.
- Its top 1% share for 2019 is 37%, close to WID's 39.4% and far from the 23.1% at market value.
- Tax value puts homes, which are most of what the middle owns, at a fraction of market value (about 25% in 1995), which raises the top's
  share. The paper itself builds other series with market values for homes and finds less inequality.

**Status: likely, not confirmed.** The unit (adults against households) also differs and we cannot separate its effect with public data.
Nothing we have read says which of the paper's series WID took.

## What we have not shown

That WID's choice is wrong for its own purpose. A long series back to 1912 can only be built from tax values and cannot see debts in the early
years. The problem is using it as the picture of Norway today.

## To check

1. Read which DP 1028 series WID uses, from WID's Norway metadata or by asking WID or the authors (nobody has been contacted).
2. Compare DP 1028's market-value-of-housing series with WID.
