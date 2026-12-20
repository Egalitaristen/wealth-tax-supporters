# Jamaica

## Levels and geography
- National: Parliament with a House of Representatives (63 members elected in single-seat constituencies) and an appointed Senate (21). Local: 14 parishes with municipal corporations (Kingston and St Andrew share one). None has tax powers that reach net wealth.
- Register units are the 14 parishes of OCHA COD-AB (admin level 1), codes `JAM.001` to `JAM.014`. The 63 constituencies are not loaded.

## Map
HDX `cod-ab-jam` (Jamaica Social Development Commission, CC BY-IGO), file `jam_admin1.geojson` from the `jam_admin_boundaries.geojson.zip` download:

```
python skill/scripts/topo_to_boundaries.py jam_admin1.geojson --project lonlat --name-prop adm1_name --code-prop adm1_pcode \
  --scale 1000 --simplify 1.2 --licence CC-BY-IGO-3.0 --licence-url https://creativecommons.org/licenses/by/3.0/igo/legalcode \
  --source "Jamaica Social Development Commission boundaries via OCHA COD-AB (HDX), CC BY-IGO" \
  --code-scheme "OCHA P-codes (COD-AB)" --out data/jamaica/boundaries.json
```

## Seats
No adapter in `seats.py`. The Parliament site (`japarliament.gov.jm`) has no member list that scripts can read, and the Electoral Commission (`ecj.com.jm`) answers 403. The register's seat counts are the final 2025 result (35 JLP, 28 PNP, International IDEA) and the Senate as sworn in on 18 Sep 2025 (13 government, 8 opposition; Jamaica Observer). Senators are appointed, so check for resignations and new appointments; by-elections were not checked. No member is matched to a seat, so none is lit.

## Sources that work
- The Gleaner and the Observer (some Observer articles are cut off by the login wall; the page text is still served). JIS and the UN in Jamaica.

## Quirks and blocks
- Preliminary results on election night (JLP 34, PNP 29) differ from the final count (35 and 28).
- The "asset tax" is a levy on financial institutions, not a wealth tax.
- `ecj.com.jm` answered 403; not read around.
