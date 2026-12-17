# Lithuania: where the official record is and how to read it

Written in run R016 (2026-12-16) by searching the Seimas record for a tax on net wealth. Every route below was tried on that date; failures are stated.

Key fact: **no Seimas bill, proposal or vote on a tax on net wealth was found.** "Turto mokestis" in Lithuanian almost always means the real estate tax (`nekilnojamojo turto mokestis`), which is out of definition. The "millionaires' tax" (`milijonierių mokestis`) has meant both the 2011 high-value real estate tax and G. Paluckas's 2021 inheritance bill (XIVP-236).

## 1. Bills, motions and proposals

**Open data (official, no key, JSON), tested and works:** `https://get.data.gov.lt/datasets/gov/lrsk/` (Seimas Office datasets). Append `/:ns` to list models.

- `pasiulyti_ta/Pasiulymas`: proposals, conclusions and submitted drafts, with title, date, number and the Seimas member (`seimo_narys`).
- `balsavimai/Balsavimas` and `IndividualusBalsavimai`: every vote since the 1990s, with the question title and each member's result.
- `teises_aktai/Dokumentas`: registered legal acts with full text (not transcripts, not consultation responses).
- `interneto_tekstai/Straipsnis`: texts published on lrs.lt since 1999, including faction press releases.
- Query syntax: `?contains(tekstas_lt,"grynojo turto")&limit(1000)`, joined with `|`; page with `_id>"<last>"&sort(_id)` and include `_id` in any `select()`. `contains` is case-sensitive. A very large unpaged query returns HTTP 500.

**Document portal (includes transcripts and consultation responses):** `https://e-seimas.lrs.lt/portal/documentSearch/lt`. Fill "Žodžiai tekste", choose "Tiksli frazė". "Visi žodžiai" matches words anywhere and is useless here (22,000 hits). The page is JavaScript; wait for each search to finish before reading the count. A document's text is at `https://e-seimas.lrs.lt/rs/legalact/<TAK|TAP|TAR>/<id>/` (plain HTML, fetches with a script). Transcript text is full of soft hyphens (U+00AD): strip them before matching.

**Search terms** (tried as exact phrases): `grynojo turto mokestis` (and `mokestį`, `mokesčio`), `grynojo turto apmokestinimas`, `mokestį nuo grynojo turto`, `turtingųjų mokestis`, `turtingųjų mokesčius`, `milijonierių mokestis` (`mokestį`, `mokesčio`, `mokesčiu`), `milijardierių mokestį`, `turtuolių mokestis`, `visuotinis turto mokestis` (`visuotinio`, `visuotinį`), `progresinis turto mokestis` (`progresinį`), `didelio turto mokestį`, `turtingiausių turto mokestį`, `finansinio turto mokestį`, `vienkartinis turto mokestis`, `solidarumo turto mokestį`, `pasaulinį turto mokestį`, `Europos turto mokestį`, `turtą virš milijono`, `Piketty`, `Zucman`.

**Government proposals:** Finance Ministry packages appear in the portal as draft projects with an explanatory note (`aiškinamasis raštas`); the real estate packages of 2023 cite Norway's wealth tax as a comparison, which is not support.

## 2. Debates and votes

- **Transcripts** (`stenograma`) are in the portal per sitting. Speaker labels are `INITIAL. SURNAME (FACTION).` in capitals; the chair is `PIRMININKAS` or `PIRMININKĖ`.
- **Roll calls** are electronic and per member (open data `IndividualusBalsavimai`). No vote title since 1997 names a wealth tax.
- **Party-group votes:** not needed; votes are individual.

## 3. Members, parties, seats

`https://www.lrs.lt/sip/portal.show?p_r=35299&p_k=1` (current members; see `references/countries/lithuania.md`). `apps.lrs.lt/sip/p2b.*` answered 503.

## 4. Other official records

Consultation responses filed with ministries are registered in the same portal, under `išvada` or `raštas`: the one item in the register from the official record is such a response (Lithuanian Association of Local Authorities, 2019, grade C). The State Audit Office, the Bank of Lithuania and municipal councils were not searched.

## 5. Access notes

- `www.lrs.lt/robots.txt` asks for a 20-second crawl delay and disallows `/pls/`; honour it.
- `www.e-tar.lt` answers scripts with a Cloudflare challenge: not used. The same acts are in the open data.
- europarl.europa.eu refuses scripts (European Parliament rows in this register came from earlier runs).

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-16 | R016 | Open data: title search of all votes and proposals containing "urto"; full-text search of registered acts and website texts for the phrases, plus every act and website text containing "turto mokes" (about 4,600 downloaded; passages with wealth wording reviewed by keyword, not read whole). Portal: the exact phrases above; 7 transcripts read at the hit passages; 1 consultation response read in full | No net-wealth-tax bill, proposal or vote. 1 new supporter (grade C). All transcript hits concern real estate or inheritance tax | Transcripts only at the hit passages; transcripts that argue for a wealth tax in other words; committee minutes; annexes of the Lithuania 2050 papers; councils |

## 7. Known gaps and next steps

1. Party election programmes (Laisvės partija, Žaliųjų partija, LSDP, LVŽS): lead D0002.
2. Transcripts of the debates on the 2009 crisis tax package, the 2011 and 2023 real estate packages and the 2025 tax reform, read whole.
3. Committee minutes; Bank of Lithuania and State Audit Office reports.
