# Does WID cut home values in other countries, as it seems to in Ireland?

**Mostly not. Clearly in Ireland, very probably in Poland, probably in Estonia.**

For the countries whose WID figure is built from the household survey, the source paper multiplies each part of the survey to a national
total. National accounts often give **dwellings without the land under them**, far below what homes are worth. If that total were used, homes
would be cut while mortgages stayed whole, and the poorest tenth would sink.

## The test

`../scripts/wid_homes.py`: simulate households matching each country's 2017-wave survey tables, apply the recipe, and solve for what home
values must be multiplied by to give WID's share for the poorest tenth. Compare with the national accounts, as shares of the survey's home
values. **The households are simulated.**

| Country | WID's poorest tenth, x average | Homes needed to give it | Dwellings without land | With land | Reading |
|---|---|---|---|---|---|
| Ireland | -0.61 | **0.53** | 0.48 | 1.06 | Land left out |
| Poland | -0.96 | **0.22** | 0.13 | 0.37 | Homes cut to about a quarter |
| Estonia | -0.37 | **0.51** | 0.46 | 0.68 | Homes about halved |
| Slovakia | -0.41 | 0.74 | 0.57 | 0.80 | With land |
| Portugal | -0.18 | 0.76 | 0.51 | 0.73 | With land |
| Hungary | -0.17 | 0.85 | 0.53 | 0.90 | With land |
| Slovenia | -0.27 | 0.85 | 0.41 | 0.75 | With land |
| Malta | -0.03 | 0.91 | 0.11 | 0.75 | Not cut |
| Austria | -0.19 | 0.97 | 0.68 | 1.29 | Not cut |
| Croatia | -0.21 | 1.04 | 0.41 | 0.55 | Not cut |
| Greece | -0.97 | 1.10 | 0.73 | not given | Not cut: debts x3.9 explain it |
| Lithuania | -0.12 | 1.31 | 0.30 | 0.49 | Not cut |
| Cyprus | -0.08 | 1.60 | 0.27 | 0.58 | Not cut |
| Latvia | -0.07 | 2.04 | 0.52 | not given | Not cut |

Belgium (another study's series) and Luxembourg (WID gives no debt series) are not tested.

## Reading the three that stand out

- **Ireland.** The figure needs homes at about half. The official stock of dwellings without land is 0.48. See `ireland/differences.md`.
- **Poland.** WID's poorest tenth is -0.96 of the average; with homes as the survey records them the recipe gives -0.10. Even the national
  accounts' homes **with** land are only 0.37 of the survey's, so the fault would be the national housing total itself. The paper's source
  list for Poland names dwellings, business assets and farm land, and no land under homes. WID's own total net
  wealth for Poland implies homes at 1.03: its total and its distribution do not use the same houses.
- **Estonia.** Needs homes at 0.51, near the figure without land (0.46). The paper's source list for Estonia names dwellings and farm land
  only, and at 0.51 the simulation also follows WID's ten lowest percentiles closely. See `estonia/differences.md`.

## How sure

- The factors are good to about 0.15. Against the traces built by hand for single countries: Austria 0.97 here, 1.11 there; Portugal 0.76 and
  0.85; Greece 1.10 and 1.07; Ireland 0.53 and 0.50.
- A country is read as cut only where the needed factor is far below 0.7.
- The paper's wording is weak evidence by itself: it names "dwellings" for Lithuania too, where no cut shows.
- Lithuania is tested against 2018, the only year WID marks as data there; its other years are a fill-in (`lithuania/differences.md`).
- WID's file is not public. This shows what reproduces its figures, not what its authors typed.

## Sources

- Survey tables: ECB, HFCS statistical tables, wave 2017.
- Dwellings and land of households: Eurostat `nama_10_nfa_bs`, 2017; Ireland's dwellings from the Central Statistics Office's capital stock
  (2018), which Eurostat does not give.
- Households: Eurostat `lfst_hhnhtych`, 2017.
- Totals, price index, adults and WID's shares: WID data page. Ireland's debt and financial assets: ECB distributional accounts, end of 2018.
- What the paper takes from where: Blanchet and Martinez-Toledano, Table 1 and appendix A.11.

Inputs are in `wid_homes_inputs.csv`, results in `wid_homes.csv`.
