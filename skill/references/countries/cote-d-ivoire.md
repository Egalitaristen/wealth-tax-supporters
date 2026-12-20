# Côte d'Ivoire (data/cote-d-ivoire)

- **Levels:** National (National Assembly, 255 deputies; Senate, 99 senators, 66 elected by councillors and 33 appointed by the President). Sub-national: 31 regions plus the autonomous districts of Abidjan and Yamoussoukro, 108 departments (state-run, prefects), 201 communes with elected councils. None taxes net wealth.
- **Geography:** the 33 regions (OCHA admin level 1, `CIV.001` to `CIV.033`) and 108 departments (admin level 2, `CIV.001.001` ...) of OCHA's COD-AB set (HDX `cod-ab-civ`, CC BY-IGO, updated 2026-12-18). The 510 sub-prefectures and the 201 communes are not loaded; no open commune boundaries were found.
- **Map:** `civ_admin_boundaries.geojson.zip` from the HDX page. Units are `civ_admin2.geojson` (`--name-prop adm2_name --code-prop adm2_pcode`), regions `civ_admin1.geojson`:

```
python skill/scripts/topo_to_boundaries.py civ_admin2.geojson --name-prop adm2_name --code-prop adm2_pcode --project lonlat --scale 120 --simplify 0.3 \
  --licence CC-BY-IGO-3.0 --licence-url https://creativecommons.org/licenses/by/3.0/igo/legalcode \
  --source "Côte d'Ivoire administrative boundaries via OCHA COD-AB (HDX), CC BY-IGO" --code-scheme "OCHA P-codes (COD-AB)" --out units.json
python skill/scripts/topo_to_boundaries.py civ_admin1.geojson --name-prop adm1_name --code-prop adm1_pcode --project lonlat --scale 120 --simplify 0.3 \
  --licence CC-BY-IGO-3.0 --licence-url https://creativecommons.org/licenses/by/3.0/igo/legalcode --out regions.json
python skill/scripts/merge_boundaries.py units.json --regions regions.json --out data/cote-d-ivoire/boundaries.json
```
- **Seats:** no adapter in `seats.py`. The National Assembly's deputies page links an old PDF (`liste_des_depute_anci.pdf`) and gives no group head counts; the CEI publishes every winner with a party label (`EDAN_2025_RESULTAT_NATIONAL_DETAILS.pdf`, 35 pages, readable with pypdf: lines ending `ELU(E)` are single-seat winners, list constituencies elect several seats) and the party totals in article 3 of decision 003/CEI/EDAN/CC of 29 December 2025 (RHDP 197, PDCI-RDA 32, independents 23, FPI, UNPR, Le Buffle 1 each). Two constituencies (Toumodi, Dualla et Massala) were re-run on 21 February 2026 and confirmed on 13 March 2026. The Senate lists its senators at `https://www.senat.ci/les-senateurs` (97 names on 20 December 2026) and says its one group, RHDP, has 92 senators and 1 attached. Names are printed surname first in capitals. If a supporter is found, write an adapter that reads these two pages.
- **Wealth tax status:** never had a net wealth tax, so no row in `data/wealth_tax_status.csv`.
- **Sources that work:** koaci.com, abidjan.net, aip.ci, allafrica.com, cei.ci, senat.ci, assnat.ci, conseil-constitutionnel.ci. france24.com answers a script with 403.
- **Watch out:** *impôt sur le patrimoine foncier* and *impôt foncier* are property taxes. The Assembly site's dates on 20 December 2026 show the 2026-2030 legislature, whose groups are RHDP, PDCI, Solidarité and Agir plus 9 non-registered deputies.
