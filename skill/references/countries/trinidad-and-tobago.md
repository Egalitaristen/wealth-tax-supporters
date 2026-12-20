# Trinidad and Tobago

## Levels and geography
- National: Parliament with a House of Representatives (41 elected members in single-seat constituencies, plus the Speaker) and a Senate of 31 appointed members. Local: 14 municipal corporations (9 regional corporations, 3 boroughs, 2 cities) and the Tobago House of Assembly. None has power to tax net wealth; the Tobago House of Assembly Act bars the Assembly from imposing taxation.
- Register units are the municipal corporations and Tobago with ISO 3166-2:TT codes (`TT-ARI` to `TT-TUP`). The 41 constituencies are not loaded.

## Map
geoBoundaries gbOpen `TTO/ADM1` (OpenStreetMap, Wambacher, 2017, ODbL 1.0), 14 shapes with ISO 3166-2 codes. Arima (`TT-ARI`) has no shape. The OCHA COD-AB set (HDX `cod-ab-tto`) is labelled CC BY-IGO but says its boundaries come from GADM (non-commercial), so it was not used.

```
curl -L https://www.geoboundaries.org/api/current/gbOpen/TTO/ADM1/   # simplifiedGeometryGeoJSON
python skill/scripts/topo_to_boundaries.py geoBoundaries-TTO-ADM1_simplified.geojson --project lonlat --name-prop shapeName --code-prop shapeISO \
  --scale 150 --simplify 0.2 --licence ODbL-1.0 --licence-url https://opendatacommons.org/licenses/odbl/1-0/ \
  --source "geoBoundaries gbOpen TTO ADM1 (OpenStreetMap, Wambacher, 2017), ODbL 1.0" --code-scheme "ISO 3166-2:TT" --out data/trinidad-and-tobago/boundaries.json
```

## Seats
`seats.py data/trinidad-and-tobago --fix-status` reads `https://www.ttparliament.org/members/current-members/` (static HTML; each member has name, party class and member page). The House list has 42 rows: 41 party members (UNC, PNM, TPP) and the Speaker with no party. The Senate list has 31 rows: UNC, PNM, Independent and the President of the Senate with no party. The page gives no constituency. Re-run after every by-election, Senate appointment and run that adds politicians.

## Wealth tax status
Never had a net wealth tax, so no row in `data/wealth_tax_status.csv`.

## Sources that work
- guardian.co.tt (opinion and news), ttparliament.org (member pages and Hansard PDFs), finance.gov.tt (budget statements), KPMG, PwC and EY budget notes.

## Quirks and blocks
- `newsday.co.tt` did not resolve from this machine on 20 Dec 2026 (DNS error); it holds most of the MSJ coverage. `trinidadexpress.com` answers some pages with a security check (not read around).
- Guardian pages carry soft hyphens in the text: strip U+00AD before copying a quote.
- "Wealth tax" in Trinidad press also means the 2023 income surtax on incomes over $1 million, the property tax, and the 0.25% asset levy on banks and insurers; none counts.
