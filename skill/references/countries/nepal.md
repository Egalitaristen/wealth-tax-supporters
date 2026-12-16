# Nepal

Notes from the seed pass (R001, 16 December 2026). Check that URLs still resolve before relying on them.

## Levels and the geography register

| Level (`level`) | Units | Notes |
|---|---|---|
| region | 7 provinces | OCHA P-codes `NPL.001` to `NPL.007` |
| county | 77 districts | |
| council | 753 local levels | Metropolitan cities, municipalities and rural municipalities; the map tier |

**Map:** OCHA COD-AB Nepal (`cod-ab-npl` on data.humdata.org; Survey Department of Nepal), CC BY-IGO 3.0. The file's admin 3 holds 775 shapes: the 22 protected areas are the ones whose `adm3_srcid` has `5` as its seventh character; drop them first. Recipe:

```bash
# unzip npl_admin1.geojson and npl_admin3.geojson, filter admin3 to adm3_srcid[6] != "5" into local.geojson
python skill/scripts/topo_to_boundaries.py local.geojson --name-prop adm3_name --code-prop adm3_pcode --project lonlat --scale 100 --simplify 0.8 --licence CC-BY-IGO-3.0 --licence-url https://creativecommons.org/licenses/by/3.0/igo/ --code-scheme "OCHA P-codes (Survey Department of Nepal)" --source "Survey Department of Nepal via OCHA/HDX COD-AB Nepal, CC BY-IGO" --out units.json
# same for npl_admin1.geojson with adm1_name / adm1_pcode, then copy its units into "regions" of units.json
```

## Seats

`python skill/scripts/seats.py data/nepal --fix-status` (adapter `np`): the House's own API, `https://hr.parliament.gov.np/api/v1/members`, lists every member of every term. The sitting House is `registered_date` 2082 with `tenure_end_date` 2031-03-08. The records carry birth dates, addresses and phone numbers: never copy them. `curl` fails on this site from this network; Python reads it.

## Research notes

- सम्पत्ति कर means both wealth tax and property tax. Read the context; most hits are the local property tax.
- "Wealth tax" support sits with civil society and unions, not parties.
- Foreign columns translated into Nepali (Ghosh, Sanders) and syndicated ones (Singer) are not Nepali support.
- News summaries can upgrade a report: the NGO Federation's 2026 inequality report does not ask for a wealth tax, though Ratopati's summary reads as if it does.
