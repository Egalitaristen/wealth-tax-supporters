# Spain: where the official record is and how to read it

Written in run R036 (2026-12-05, issue #371). Methods below were tried on that date unless marked "earlier run".

## 1. Bills, motions and proposals

- **Bulletin of the Cortes (BOCG), Congress:** `https://www.congreso.es/public_oficiales/L<14|15>/CONG/BOCG/B/BOCG-<14|15>-B-<n>-<k>.PDF`. Series B is member and group bills (proposiciones de ley). `-1` is the text with signatures; later `-k` numbers hold amendments, committee drafting reports (informe de la ponencia) and the outcome (235-2: "Rechazada").
- **Search terms:** impuesto sobre el patrimonio, grandes fortunas, impuesto de solidaridad, impuesto a la riqueza, Gravamen sobre la Concentración de Riqueza. Catalan: impost sobre el patrimoni, grans fortunes. Basque: ondarearen gaineko zerga, aberastasun handiak. Galician: imposto sobre o patrimonio, grandes fortunas. `impuesto de patrimonio` alone also matches asset-transfer taxes.
- **Laws:** BOE, `https://www.boe.es/buscar/act.php?id=BOE-A-...` (consolidated). Plain clients work.
- **Basque provinces:** the official bulletins (Álava: BOTHA, `https://www.araba.eus/BOTHA/Boletines/<year>/<n>/...pdf`) print the norma foral and its approval date. Plain clients work.

## 2. Debates and votes

- **Diario de Sesiones, Congress plenary:** `.../L<14|15>/CONG/DS/PL/DSCD-<14|15>-PL-<n>.PDF`. Speaker labels are `El señor APELLIDO:` / `La señora APELLIDO:`. Numbers run by sitting day: 7 June 2022 is 191, 24 November 2022 is 226. Debate and vote of a bill on one day can be far apart in the file; read the voting block too.
- **Named public votes** (investiture-style, repeat votes) are printed by name in the Diario (DSCD-14-PL-226, DSCD-15-PL-16).
- **Electronic roll calls** (earlier run): `https://www.congreso.es/es/opendata/votaciones?...&targetLegislatura=XIV&targetDate=dd%2Fmm%2Fyyyy`; each vote has `.json`, `.xml`, `.pdf`. Prefer the XML for quoting.
- **Senate roll calls:** `https://www.senado.es/legis<n>/votaciones/ses_<s>_<v>.xml`, one file per vote, numbered in sequence through a sitting (Ley 38/2022: `ses_62_9241` to `ses_62_9294`). Each file names the bill (`num_exp`), what is voted (`tit_sec`: a veto, an amendment number, or "Resto de la proposición de ley"), the Diario number (`diario_sesiones`) and every senator's `voto`. The XML is ISO-8859-1: decode it as such. List all votes of a sitting before deciding none is article-specific (R040).
- **Senate bulletins and Diario:** `https://www.senado.es/legis14/publicaciones/pdf/senado/bocg/BOCG_T_14_<n>.PDF` (whole issue; amendments to Ley 38/2022 are in núm. 427, ponencia, dictamen and votos particulares in 429); Diario `.../pdf/senado/ds/DS_P_14_<n>.PDF` (21 Dec 2022 is 116). The initiative pages (`/web/actividadparlamentaria/iniciativas/...`) answer "Access Denied" even in Chrome; the PDFs and XML do not.
- **Article-specific votes found:** Senate, 21 Dec 2022, PP amendment 48 "Se suprime el artículo 3" (ses_62_9292), rejected 106-142-8: a NO keeps the tax. In the Congreso on 24 Nov 2022 no vote was on art. 3 alone (amendments voted by group, dictamen as a whole by public roll call).
- **Amendments:** a tax can enter by amendment to an unrelated bill (Ley 38/2022 came in as amendment 99). The vote on the final text is then the record of the tax; omnibus decrees extending it are grade C.
- **Court rulings:** Constitutional Court judgments in the BOE retell the parliamentary history with bulletin numbers (STC 149/2023, `BOE-A-2023-25631`).

## 3. Members, parties, seats

- Current deputies: `https://www.congreso.es/es/opendata/diputados` (earlier run). Former members: names in the same open data; party from Wikidata.

## 4. Other official records

- Regional parliaments publish their own journals (see the area profile for Catalonia, Galicia and the Basque assemblies). Not mapped here.

## 5. Access notes

- **congreso.es answered 403 to a plain client on the first request (2026-12-05)** and blocked a scanner mid-run on 2026-10-21. senado.es also answered 403 on 2026-10-21. Do not retry with scripts.
- **Claude in Chrome works for both sites (R040, 2026-12-11).** Open an HTML page of the site (`https://www.congreso.es/es/home`, `https://www.senado.es/web/index.html`), `fetch()` the PDF from the same origin and extract its text in the page (inflate the streams with `DecompressionStream`, map glyphs through each font's ToUnicode CMap; literal strings can hold nested parentheses such as "(Rumores)", so tokenise, do not regex). Put the text in the page inside an element marked `translate="no"` (Chrome otherwise machine-translates it) and read it with `get_page_text`, which saves long output to a file. Loading an outside PDF library into the page was refused, and so were Wayback downloads by script in this run.
- **Wayback Machine:** `https://web.archive.org/web/<timestamp>id_/<url>` returns the original PDF; find the timestamp with `https://web.archive.org/cdx/search/cdx?url=<url>`. Leave 20 seconds or more between downloads: quicker runs got connection failures.
- No Wayback copy of BOCG-15-B-361-1 as of 2026-12-05; read in Chrome in R040.
- Extract with `pdftotext -enc UTF-8` (without `-layout` for two-column speech text). Numbers use narrow no-break spaces (`234 000`).
- `wtdb.py checkquotes` would request congreso.es; check quotes against the downloaded archive copy instead.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-05 | R036 | See `data/spain/documents.csv`: debates DSCD-14-PL-191 and -226 (passages), BOCG 235-1, 235-2, 271-6, 53-1, STC 149/2023, Álava BOTHA 150, Ley 19/1991 | 9 speech rows for 7 members; no new actors | BOCG 271-5; BOCG 361-1; Senate debate of December 2022; debate of 10 January 2024; Álava Juntas debate |
| 2026-12-11 | R040 | In Chrome: BOCG 235-1, 53-1, 361-1, 271-1 to 271-8, DSCD-14-PL-191 and -226 in full; Senate BOCG 427 and 429, DS Senado 116, all 40 Senate votes on 624/000018; DSCD-15-PL-16; BOCG-15-A-23-3 and BOCG Senado XV 196 (2024 amendments); BOE consolidated Ley 38/2022 | 142 vote rows on Senate amendment 48; 7 speech rows; 3 amendment-sponsor rows; 11 new actors | STC 149/2023, Álava BOTHA 150, Ley 19/1991 still partial; votes on the 2024 amendments not checked |

## 7. Known gaps and next steps

1. Votes on the 2024 wealth-tax amendments to the Pillar Two law (Ley 7/2024): Congress amendments 11 (BNG) and 115 (Sumar) to 121/000023, Senate amendments 8 and 18 (BNG) to 621/000010. If any was voted by electronic roll call, a YES is an article-specific vote for a wealth tax.
2. The R033 rows on the whole-law votes (DSCD-14-PL-226 roll call, Senate `ses_62_9294`) and the grade-C rows on the RDL 8/2023 validation are block votes under the current rule; decide whether to keep them now that the article-specific Senate vote (`ses_62_9292`) is recorded.
3. STC 149/2023: legal reasoning and the dissent not read in full (a judgment gives no supporter rows).
4. Juntas Generales of Álava, Gipuzkoa and Bizkaia: debates and votes on the 2023 norma forales.
5. XVI legislature (from December 2026): watch for new wealth-tax bills (search terms in section 1).
