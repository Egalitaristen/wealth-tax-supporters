# Taiwan

Notes from the seed pass (R001, 20 December 2026). Check that URLs still resolve before relying on them.

## Levels and the geography register

| Level (`level`) | Units | Notes |
|---|---|---|
| region | 22 counties and cities | Six special municipalities, 3 provincial cities, 13 counties; Ministry of the Interior `COUNTYCODE` |
| council | 368 townships and districts | Rural townships, urban townships, county-administered cities and the districts of special municipalities; `TOWNCODE`; the map tier |

**Map:** Ministry of the Interior township boundaries (`data.gov.tw/dataset/7441`, Open Government Data License 1.0, "鄉鎮市區界線(TWD97經緯度)"). The ministry's download host (`tgos.tw`) answered 403 to scripts, so the shapes come from the `taiwan-atlas` npm package (MIT, `towns-10t.json`, a TopoJSON build of the same dataset, 2021 vintage; the 368 townships have not changed since). Recipe:

```bash
python skill/scripts/topo_to_boundaries.py towns-10t.json --object towns --name-prop TOWNENG --code-prop TOWNCODE --project lonlat --scale 100 --simplify 0.8 --licence ... --out units.json
python skill/scripts/topo_to_boundaries.py towns-10t.json --object counties --name-prop COUNTYENG --code-prop COUNTYCODE --project lonlat --scale 100 --simplify 0.8 --licence ... --out regs.json
# put regs.json's "units" into units.json as "regions"
```

`geo_units.csv` is built from the same file's properties (`COUNTYENG`, `TOWNENG`, codes).

## Seats

`python skill/scripts/seats.py data/taiwan --fix-status` (adapter `tw`): the Legislative Yuan's open data, `https://data.ly.gov.tw/odw/openDatasetJson.action?id=16&selectTerm=11&page=1`, lists every legislator of the 11th term with the date each left. Python's OpenSSL refuses the server's legacy TLS renegotiation, so `seats.py` falls back to `curl` on an SSL error. Supporters are matched on the Chinese name in brackets after the English one. The records carry sex, degree and career: none is read. Seats: 73 by constituency, 6 for Indigenous voters, 34 by party list.

## Research notes

- 富人稅 ("rich person's tax") is the everyday term and nearly always means an **income** tax: the 2015 to 2017 45% top bracket on income over NT$10 million, Hou Yu-ih's 2023 proposal, Terry Gou's 2019 one. Read the base each time. 財富稅 is the net wealth tax. 財產稅 is a property tax.
- Wealth-tax talk comes from KMT politicians; no DPP, TPP, NPP, Green Party or Social Democratic Party statement was found.
- The 2026 stock-market boom (AI and chip shares) revived the debate: the Finance Committee questioning of 15 June 2026 and the K-shaped economy hearing of 30 July 2026.
- United Daily News (udn.com) answers scripts; chinatimes.com answers 403.
