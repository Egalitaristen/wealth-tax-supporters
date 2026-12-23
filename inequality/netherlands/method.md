# The Netherlands: how our figures follow from the sources

**Published tenths** are Statistics Netherlands' table 83835NED. **Grade C**: cars are missing, and so are credit card debt, arrears and
web-shop debts.

**Our estimate** for the poorest two tenths in 2024 adds cars and subtracts the missing debts. **Grade B** would need both to rest on data
split by wealth; neither does yet.

## Cars

No source we found splits car ownership or value by wealth. We use:

| | Share of the tenth with a car | Value of a car-owning household's vehicles | Added per household |
|---|---|---|---|
| Low | 30% | EUR 3,000 | EUR 900 |
| Central | 40% | EUR 5,000 | EUR 2,000 |
| High | 60% | EUR 6,400 | EUR 3,840 |

- The survey has 88.9% of all households with a vehicle, at a median EUR 6,400 among owners (HFCS 2023).
- KiM has 73% of households with a car, and much lower ownership at low incomes.
- The shares and the two lower values are **our judgement** between those points. Poorer households buy older cars.
- Car loans are already inside consumer credit, so only the asset is added.
- For comparison, 61% of the poorest tenth of US families have a vehicle (SCF 2025, `../united-states/figures.csv`). Another country, so it
  is a check on the range, not a source for it.
- In Finland the poorest tenth's vehicles average EUR 3,652 (2023) and in Iceland about ISK 736,000 (2025), both from registers. This points to
  the upper end of the range.

## Missing debts

See `../adjustments.csv`: card balances, pay-later and arrears on bills, each with its sources.

## Not done

The tenths are not re-ranked after cars and debts are added.
