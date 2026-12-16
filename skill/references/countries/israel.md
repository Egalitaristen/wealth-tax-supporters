# Israel (data/israel)

- **Geography:** 6 districts (ISO 3166-2), 14 sub-districts (CBS code, prefixed `SD`), local authorities (Interior Ministry code, prefixed `LA`). Authorities: data.gov.il dataset `municipal-authorities`; sub-district of each and English names: the CBS locality list on data.gov.il (resource `5c78e9fa-c2e2-4771-93ff-7f400a12f7ba`; regional councils are translated by hand). The CBS list codes Nazareth as 25 and splits Tel Aviv into 51-53; both are merged.
- **Occupied territories:** West Bank authorities and the Golan are left out of the register and the map; East Jerusalem sits inside the Jerusalem district as the source draws it.
- **Map:** geoBoundaries gbOpen `ISR/ADM2` (CC0), Golan feature dropped, district outlines dissolved with shapely, then `topo_to_boundaries.py --project lonlat` and `merge_boundaries.py`.
- **Seats:** `seats.py data/israel --local <mklobby URL>=FILE`, where FILE is the visible text of the Knesset's members page (name line, faction line).
- **Wealth tax status:** never had one, so no row in `data/wealth_tax_status.csv`.
- **Sources that work:** adva.org (WordPress search API), zoha.org.il, maki.org.il (`?s=`), ynet, Globes. Calcalist and Davar need a browser; TheMarker is paywalled.
- **Watch out:** מס עשירים usually means the income surtax (מס יסף); inheritance tax is often discussed in the same breath.
