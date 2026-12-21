# Senegal: sources and geography

Seed pass R001 (2026-11-13). 1 supporter, 1 evidence row. Check that URLs still resolve.

## Levels and geography
| Level | Units | Notes |
|---|---|---|
| national | Assemblée nationale (165, single chamber since the Senate's abolition in 2021) | Tax law is national. |
| region | 14 régions (`SN01`...) | OCHA COD-AB admin 1 |
| county | 46 départements (`SN0101`...) | admin 2 |
| council | 125 arrondissements (`SN010101`...) | admin 3, the lowest tier with an open map and official codes; the ~550 elected communes are not loaded |

**Map:** OCHA / HDX "Senegal - Subnational Administrative Boundaries" (COD-AB, CC BY-IGO 3.0), `sen_admin_boundaries.geojson.zip`, updated 2026-01. Recipe as for Tunisia (`countries/tn.md`): `topo_to_boundaries.py` on `sen_admin3/2/1.geojson` with `--name-prop adm?_name --code-prop adm?_pcode --project lonlat --scale 120 --simplify 0.35`, then `merge_boundaries.py units --regions departments --upper regions`. `geo_units.csv` is built from the same files.

## Seats
`https://www.assemblee.sn/` shows "Législatives 2024, Les Chiffres exacts" by list (130 Pastef, 16 Takku Wallu, ...). The site is an Angular app: plain `curl` returns an empty shell, so read it in a browser. The chart follows the election lists; the site's parliamentary group page shows only Pastef (99 members). No member list with constituencies was read.

## Debate
No wealth tax exists or is proposed. Aminata Touré (Vatican/ICRICT, 13 February 2025) is the only statement found. The ICRICT release (`icrict.com/non-classe/its-time-to-tax-power-icricts-message-at-the-vatican/`) quotes her; `checkquotes` could not read it, so the quote was checked by hand. Search tools return mostly French (taxe Zucman) pages for Senegalese queries; use site searches of Senegalese outlets instead.

## Seats (15 November 2026)

`python skill/scripts/seats.py data/senegal --local https://www.assemblee.sn/fr/deputes=FILE` draws the Assemblée nationale (165 seats) from the Assembly's own list "Les Députés de la XVe Législature" (`/fr/deputes`, a card per deputy with name, age, profession and party). The site is an Angular app and `curl` gets an empty shell, so the list is read once in a browser (Claude in Chrome, no cookie banner choice beyond "Nécessaires uniquement"):

1. Open `https://www.assemblee.sn/fr/deputes` and let all the cards load.
2. In the console, build rows of `[name, party]` from the cards: for every link whose text is "Lien fiche", walk up to the card, take the line before "NN ans" as the name and the line "Parti: X" as the party, and save `JSON.stringify(rows)` to a file (a page cannot post to a local receiver in current Chrome, so copy the text out).
3. Run the command above with `FILE` the saved JSON.

On 21 December 2026 the list named 164 deputies (Pastef 129, Takku Wallu 16, Diam Ak Njarin 7, Samm Sa Kaddu 3, Andu Nawle 2, and seven lists with one each); the 165th seat shows as "not named". The card names are SURNAME GIVEN or GIVEN SURNAME in capitals; "N°1/N°2" tags that tell namesakes apart are dropped. Names are in Latin script, so no `native_tokens` are needed. Pastef is 129 here against 130 on the election-night list used before, because the Assembly's own list is the one that counts. Aminata Touré is not a deputy, so no seat is lit.
