# How missed debt falls on the two poorest tenths

Where a country publishes nothing finer than the poorest fifth, our two poorest tenths are modelled, and the debt the survey misses has to be
divided between them. It was divided evenly. Where debt can be seen by tenth of net wealth, it is not even:

| Country | Year | Debt | Source type | Poorest tenth's part of the two tenths' debt |
|---|---|---|---|---|
| Netherlands | 2025 | Debts other than home and study loans | Registers | 97% |
| Iceland | 2025 | Liabilities other than mortgages | Registers | 97% |
| Finland | 2023 | Consumer and other loans | Survey and registers | 96% |
| Germany | 2017 | Consumer loans | Household panel | at least 90% |
| Austria | 2023 | Unsecured debt | Survey | 82% |
| Sweden | 2007 | All debts | Registers | 81% |
| France | 2015 | Vehicle, refinancing and other consumer loans | Survey | 78% |
| Hungary | 2023 | All loans | Survey and accounts | 74% |
| United Kingdom | 2020-22 | Financial debt | Survey | 61% |
| Italy | 2022 | All debts | Survey records | 47% |

The figures are in `tenth_debt.csv`. The median is **81%**. These are debts that were recorded; **assumption:** the missed ones fall the same way.

**The rule** (`scripts/tenth_debt_step.py`), for modelled tenths with missed debt:

- **Deep:** the poorest tenth takes 81% of the two tenths' share of the deepest case. The second tenth takes no less than an even share.
- **Shallow:** the poorest tenth takes an even share of the shallowest case. The second tenth takes only its 19%.
- **Central:** halfway between an even split and 81/19. The two tenths still average to the fifth.

France and Germany use their own figures. Latvia, New Zealand and Taiwan add no missed debt, so nothing changes there. Switzerland, India and
China build their tenths another way.

Outside Europe the same comparison gives 100% in Chile, 99% in South Africa, 93% in Japan, about 90% in Mexico, 85% in the United States,
69% in Russia and 67% in Canada. They are not in the median.

The ECB's distributional accounts point the same way. They publish debts against assets for each of the lower tenths, and in seven of
the eight countries checked (Cyprus, Croatia, Latvia, Lithuania, Luxembourg, Slovakia and Slovenia, not Malta) the ratio is higher in
the poorest tenth than in the second.

## How much of the poorest half's debt sits in the poorest fifth

Where a national gap has to be placed, twelve of our fifths are built with two cases, the same for every household of the poorest half (40% of
it on the poorest fifth) and all of it on the poorest fifth, and the centre halfway, **70%**. The same countries show what is recorded, as the
part of tenths one to five's debt that tenths one and two hold:

| Country | Year | Debt | Poorest fifth | Poorest tenth |
|---|---|---|---|---|
| Sweden | 2007 | All debts | 89% | 72% |
| Iceland | 2025 | Liabilities other than mortgages | 72% | 70% |
| Finland | 2023 | Consumer and other loans | 71% | 69% |
| Austria | 2023 | Unsecured debt | 68% | 56% |
| Netherlands | 2025 | Debts other than home and study loans | 67% | 65% |
| France | 2015 | Vehicle, refinancing and other consumer loans | 47% | 37% |
| United Kingdom | 2020-22 | Financial debt | 41% | 25% |
| Italy | 2022 | All debts | 11% | 5% |

The medians are about 68% and 60%, so the central case's 70% is in line. All of it on the fifth, the deep case, goes beyond any of them.
