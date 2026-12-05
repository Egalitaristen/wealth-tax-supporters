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
- **Senate** (earlier run): `https://www.senado.es/legis<n>/votaciones/ses_<s>_<v>.xml`.
- **Amendments:** a tax can enter by amendment to an unrelated bill (Ley 38/2022 came in as amendment 99). The vote on the final text is then the record of the tax; omnibus decrees extending it are grade C.
- **Court rulings:** Constitutional Court judgments in the BOE retell the parliamentary history with bulletin numbers (STC 149/2023, `BOE-A-2023-25631`).

## 3. Members, parties, seats

- Current deputies: `https://www.congreso.es/es/opendata/diputados` (earlier run). Former members: names in the same open data; party from Wikidata.

## 4. Other official records

- Regional parliaments publish their own journals (see the area profile for Catalonia, Galicia and the Basque assemblies). Not mapped here.

## 5. Access notes

- **congreso.es answered 403 to a plain client on the first request (2026-12-05)** and blocked a scanner mid-run on 2026-10-21. senado.es also answered 403 on 2026-10-21. Do not retry; use an archive copy.
- **Wayback Machine:** `https://web.archive.org/web/<timestamp>id_/<url>` returns the original PDF; find the timestamp with `https://web.archive.org/cdx/search/cdx?url=<url>`. Leave 20 seconds or more between downloads: quicker runs got connection failures.
- No Wayback copy of BOCG-15-B-361-1 as of 2026-12-05.
- Extract with `pdftotext -enc UTF-8` (without `-layout` for two-column speech text). Numbers use narrow no-break spaces (`234 000`).
- `wtdb.py checkquotes` would request congreso.es; check quotes against the downloaded archive copy instead.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-05 | R036 | See `data/spain/documents.csv`: debates DSCD-14-PL-191 and -226 (passages), BOCG 235-1, 235-2, 271-6, 53-1, STC 149/2023, Álava BOTHA 150, Ley 19/1991 | 9 speech rows for 7 members; no new actors | BOCG 271-5; BOCG 361-1; Senate debate of December 2022; debate of 10 January 2024; Álava Juntas debate |

## 7. Known gaps and next steps

1. BOCG 271-5: confirm who signed amendment 99.
2. Senate Diario de Sesiones for 21 December 2022 and the committee stage: speakers for the solidarity tax.
3. Congress debate of 10 January 2024 (DSCD-15-PL-16): speeches that defend the extension in their own words.
4. BOCG 361-1 signature page, from an archive copy or by hand in a browser.
5. Juntas Generales of Álava, Gipuzkoa and Bizkaia: debates and votes on the 2023 norma forales.
