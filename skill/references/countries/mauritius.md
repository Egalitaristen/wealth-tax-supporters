# Mauritius

## Levels and geography
- National: the National Assembly (one chamber; 62 members elected in 21 constituencies plus best losers). Local: town councils (Port Louis and the four towns of Plaines Wilhems), seven district councils and the Rodrigues Regional Assembly. None has tax powers that reach net wealth.
- Register units are the 12 admin-1 areas of OCHA COD-AB (nine districts, Rodrigues, Agaléga, Saint Brandon), with the dataset's codes `MUS.001` to `MUS.012`. The town councils inside Plaines Wilhems are not loaded (no coded shapes).

## Map
HDX `cod-ab-mus` (Statistics Mauritius, CC BY-IGO), file `mus_admin1.geojson`; the download worked from a script. The outer islands are far away, so they are moved into insets:

```
python skill/scripts/topo_to_boundaries.py mus_admin1.geojson --project lonlat --name-prop adm1_name --code-prop adm1_pcode \
  --scale 1000 --simplify 1.2 --shift MUS.010:-5.2,-0.55 --shift MUS.011:0.36,-9.55 --shift MUS.012:-1.0,-3.55 \
  --licence CC-BY-IGO-3.0 --licence-url https://creativecommons.org/licenses/by/3.0/igo/legalcode \
  --source "Statistics Mauritius boundaries via OCHA COD-AB (HDX), CC BY-IGO; outer islands moved into insets" \
  --code-scheme "OCHA P-codes (COD-AB)" --out data/mauritius/boundaries.json
```

## Seats
No adapter in `seats.py`. The official list (`mauritiusassembly.govmu.org/mauritiusassembly/index.php/hon-members/`) is one page with every member's constituency and "Political Party" line, and answers scripts. It lists the Attorney General (not an elected member) and once showed one member twice. Members of the winning alliance are all printed as "Alliance du Changement", not by their own party.

## Sources that work
- Hansard: every sitting is a PDF linked from `/index.php/hansard/`; scripts are fine at a few requests at a time (some 502 errors, retry later). `pdftotext` reads them. See `references/records/mauritius.md`.
- Lalit (`lalitmauritius.org`) has a dated news archive by year, much of it in Kreol; search `tax lor larises` and `wealth tax`.
- allAfrica republishes L'Express and reads from scripts.

## Quirks and blocks
- `maurice-info.mu` and `ituc-csi.org` answered 403; `vote.papiyon.org` did not resolve. Not read around.
- The "solidarity levy" and the 2025-2028 "Fair Share Contribution" are income taxes, not wealth taxes. So is the permanent 35% band of 2026.
- A 2011 Hansard prints Cehl Meeah as "Mr C. Fakeemeeah".
- Terms: wealth tax, impôt sur la fortune, taxe sur les grandes fortunes, tax lor larises.
