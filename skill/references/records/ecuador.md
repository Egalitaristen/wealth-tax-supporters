# Ecuador: where the official record is and how to read it

Written on 10 December 2026 (run R008, issue #386) while reading the whole record of Ecuador's two laws with a contribution on net wealth: the 2016 Ley Orgánica de Solidaridad y de Corresponsabilidad Ciudadana (earthquake law, art. 4) and the 2021 Ley Orgánica para el Desarrollo Económico y Sostenibilidad Fiscal tras la Pandemia COVID-19 (Libro I, arts. 3-14). Every route below was tested that day from a Windows machine in Europe with `curl`, Python and the Claude in Chrome extension. Nothing here is a source for a claim in the register; the register's own sources are.

**What counts.** A contribution on the stock of net wealth: art. 4 of the 2016 law (0.90% once on individual net wealth of USD 1 million or more) and arts. 5 and 9 of the 2021 law (individuals 1% to 1.5% above USD 1 million, paid in 2022; companies 0.8% from USD 5 million, 2022 and 2023). Out of the definition: the 2016 levy of 1.8% / 0.9% on property in Ecuador held through tax havens or non-residents (art. 5, an anti-avoidance levy on one asset type), the 2016 contributions on pay and profits, the 2019 contribution on company revenue (X0001), the 2020 Ley de Apoyo Humanitario contributions (X0002), and the 2021 "régimen impositivo voluntario" for undeclared foreign assets (a regularisation charge, Libro II).

## 0. The short version

- **Everything official is reachable by script.** No captcha, no bot wall. Four hosts:
  - `leyes.asambleanacional.gob.ec/apiconsulta/api/...`: the Assembly's bill search (JSON). Gives each bill's tracking id and its file list.
  - `publico.asambleanacional.gob.ec/alfresco/d/d/workspace/SpacesStore/<uuid>/<name>`: the files themselves (bill, reports, approved text, Registro Oficial). The file name in the URL is ignored; the uuid is what counts.
  - `colabora.asambleanacional.gob.ec`, a public Nextcloud share `3HWYXRqyW4sx8dk` ("Votaciones Pleno"): every plenary roll call as a per-member PDF, 2013 to now, browsable by WebDAV.
  - `archivo.asambleanacional.gob.ec` (AtoM, "Histórico de Actas del Pleno"): plenary actas, verbatim transcripts, as PDFs. Coverage has gaps.
- **Old links are dead.** The `ppless.asambleanacional.gob.ec/alfresco/...` links printed on the Assembly's news and "Informes" pages return 404 (Tomcat). Replace the host with `publico.asambleanacional.gob.ec` and keep the uuid: that worked for every 2016 file. The Wayback Machine also has most 2016 files.
- **Many PDFs are scans.** 2016 bill, second-debate report, CAL memo and UTL report, and the 2021 bill and Registro Oficial 587 have no text layer (or only the cover memo). OCR with Tesseract (`spa`), at 200 dpi, via PyMuPDF; the actas have a poor OCR text layer already (`gazette_scan.py` reads it).
- **Votes are never on the wealth contribution alone.** Both laws were urgent economic bills from the President. The Assembly votes the whole bill in one go in the second debate (2016: one vote; 2021: five motions, each on a whole report or the whole bill). Committee reports are approved as a whole too. All block votes.

## 1. Bills, motions and proposals

| Source | Address | What it holds | Result on 10 Dec 2026 |
|---|---|---|---|
| Bill search (JSON) | `https://leyes.asambleanacional.gob.ec/apiconsulta/api/getProjectsByFilter?parPresentationDateFrom=2021-10-20&parPresentationDateTo=2021-11-05&parProcedure=&parDescription=&parFase=Todas&parCommission=0&parProposer=&parUnified=false` | title, proposer, committee, phase, trámite number (`procedure`), `idTracking` | Works with curl. `parDescription` filters the title. Narrow the dates: a two-year window takes long |
| Bill file list | `.../apiconsulta/api/getFilesListPpless1?parProcessInstanceId=<idTracking>` | one entry per stage: Proyecto de Ley, Avoco, Informe Técnico Legislativo, Calificación del CAL, Informe de Primer Debate, Informe de Segundo Debate, Texto aprobado por el Pleno, Objeción, Registro Oficial; each with `url` (uuid) and `nombreArchivo` | Works. Bills after the 2023 system change use `getFilesListPpless2?parIdProject=` (not tried) |
| Files | `https://publico.asambleanacional.gob.ec/alfresco/d/d/workspace/SpacesStore/<uuid>/<nombreArchivo>` | the PDF | Works |
| Front end | `https://leyes.asambleanacional.gob.ec/` | Angular app over the same API | Works in Chrome; scripts should use the API |
| Old "Informes" page | `https://www.asambleanacional.gob.ec/es/contenido/informes-ley-de-solidaridad` | links to the 2016 files on the dead `ppless` host | Page works with `curl -L`; take the uuids from it |

The two laws:

| Law | Trámite | idTracking | Committee |
|---|---|---|---|
| Ley de Solidaridad (2016) | 246241 | 20934 | Comisión del Régimen Económico y Tributario (chair Virgilio Hernández) |
| Ley de Desarrollo Económico (2021) | 411490 | 40069 | Comisión de Desarrollo Económico, Productivo y la Microempresa (chair Daniel Noboa; ponente Francisco Jiménez) |

**Search terms** (Spanish): `contribución solidaria sobre el patrimonio`, `contribución temporal al patrimonio`, `contribución temporal sobre el patrimonio de las sociedades`, `impuesto al patrimonio`, `impuesto a los grandes patrimonios`, `grandes fortunas`, `súper ricos` / `superricos`, `patrimonio neto`, `contribución especial única sobre grandes patrimonios` (the 2021 exposición de motivos), `tema patrimonial`. Warning: `patrimonio` also finds `patrimonio cultural`, `patrimonio natural`, `patrimonio público`, `declaración patrimonial` (asset declarations of officials) and `incremento patrimonial no justificado`.

**Sponsors.** Tax bills come from the President (art. 301 of the Constitution). The bill page names the proposer; there are no co-sponsors. Members put their own proposals as written "observaciones" to the committee, which the second-debate report prints in an annex table, article by article, under the member's name ("As. Milton Gualán: Incrementar en forma progresiva la contribución ..."). These are proposals on one article, so they can give rows.

**Government proposals.** The bill's exposición de motivos (inside the bill PDF) is the government's case; the ministers' committee appearances are summarised in the reports.

## 2. Debates and votes

- **Procedure for urgent economic bills (art. 140 of the Constitution, art. 62 LOFL).** Thirty days from filing. Committee report for first debate, plenary first debate (no vote), committee report for second debate, plenary second debate and vote. If the Assembly does not approve, amend or reject the bill in time, the President promulgates it as a Decreto-Ley. That is what happened in 2021: on 26 November no motion to approve or to archive the bill obtained the votes needed (the motion that carried only rejected the majority report), the Secretary-General certified it (Oficio AN-SG-2021-1020-A-O, 27 Nov), and Lasso's oficio T.132-SGJ-21-0180 at the head of Registro Oficial Tercer Suplemento 587 (29 Nov 2021) promulgated the bill as sent.
- **Plenary actas.** `https://archivo.asambleanacional.gob.ec/index.php/informationobject/browse?topLod=0&query=sesion+387` finds the record; its page links the PDF under `/uploads/r/.../AN-15-17-574.pdf`. Each record's "Alcance y contenido" lists the agenda and the motions. Speaker labels: `EL ASAMBLEÍSTA RIVERA LÓPEZ GABRIEL.`, `LA ASAMBLEÍSTA KRONFLE GÓMEZ MARÍA CRISTINA.`, `LA SEÑORA PRESIDENTA.` (surname first, in capitals). The 2016 actas are scans with an uneven text layer (`dólares` comes out as `dÓlares`, `c1e`, `rle`); search with short stems and check the page image before quoting.
  - Found: 384 (3 May 2016, first debate, AN-15-17-573), 387 (12 May 2016, second debate, AN-15-17-574), 743-A (26 Nov 2021, the votes, AN-21-23-052).
  - **Not found:** 739 (16 Nov 2021, first debate) and 743 (24 Nov 2021, start of the second debate), searched by session number, title and reference codes AN-21-23-051 to 055. For these, the only record read is the committee's summary in the 2021 second-debate report (pp. 24-38), which paraphrases each speaker.
- **Roll calls.** Public share `https://colabora.asambleanacional.gob.ec/s/3HWYXRqyW4sx8dk`, folders `Año <yyyy>/<m>. <Mes> <yyyy>/Sesión <n> del Pleno (<dd-mm-yyyy>)/`. List a folder by WebDAV: `curl -X PROPFIND -u 3HWYXRqyW4sx8dk: -H "Depth: 1" https://colabora.asambleanacional.gob.ec/public.php/webdav/<url-encoded path>` and download with the same `-u` and the `href` exactly as returned (the `href`s are already percent-encoded; re-encoding them gives 404). Each PDF has a summary page (TOTAL, PRESENTE, SI, NO, BLANCO, ABSTENCION) and then `Nro. Curul Asambleista Voto` lines, one per member, surname first (`RIVERA LOPEZ JOSE GABRIEL SI`). Text PDFs.
- **What each vote was on.** 2016, session 387: one vote, Virgilio Hernández's motion to approve the whole bill, 94-26-7 with 10 absent. 2021, session 743 (26 Nov): (1) approve the whole text, Jiménez, 30 SI; (2) reject the majority report, Torres, 90 SI, carried; (3) reconsider (2), 31 SI; (4) approve the minority text, Zambrano, 48 SI (that text deleted the wealth contributions, report section 6.2.1); (5) reject and archive the bill, Pazmiño, 53 SI. Every one is on a whole text: **no vote on the wealth contribution alone exists for either law.**
- **Committee records.** The reports print the committee vote on the whole report by name (2016 first report 9-1-1, second 9-2; 2021 first 6 votes, second 7-1). Block votes. The reports also summarise hearings and members' remarks, and the second-debate report has the annex of members' written observations per article. Committee session actas were not found in the archive catalogue.
- **Group votes:** none; the Assembly votes electronically by name.

## 3. Members, parties, seats

- Current plenary: `https://www.asambleanacional.gob.ec/es/pleno-asambleistas` (see `bodies.csv` B0001). Party icons, not text.
- Historic members: the roll-call PDFs give full legal names per session, the easiest way to identify a member named only by first name and surname in a report. Member blogs on the Assembly site (`/es/blogs/<name>`) give province and party for 2013-2017 and 2021-2023 members.
- Deaths: Oswaldo Larriva (backed the wealth taxes on 12 May 2016) died in January 2020 (X0012); Fausto Cayambe died in October 2016.

## 4. Other official records

- **Registro Oficial**: also on the bill file ("Registro Oficial" stage). `www.registroficial.gob.ec` answers scripts (200) but was not needed.
- **Corte Constitucional**: cases on the 2021 law exist on `esacc.corteconstitucional.gob.ec` (found by web search). Not read (M0020).
- **SRI** collection statistics for both contributions, Ministry of Finance material: not read.

## 5. Access notes

- Test order: (1) bill search API for the `idTracking`; (2) file list and files from `publico.asambleanacional.gob.ec`; (3) roll calls from the colabora WebDAV share for the session numbers named in the reports; (4) actas from the AtoM archive; (5) Wayback copies of dead `ppless` links if the uuid does not serve.
- `curl` gets a 301 from `www.asambleanacional.gob.ec/es/node/<n>` to `/es/noticia/<n>-<slug>`; use `-L`. Chrome may auto-translate the Assembly's pages; read the raw HTML instead.
- `datos.asambleanacional.gob.ec` (open data, voting PDFs via `apiapp.asambleanacional.gob.ec/votingsResource/generatePDF`) needs a login the app embeds in its JavaScript; not used. The colabora share has the same roll calls without a login.
- Language: Spanish. OCR needed for the scans listed above; quotes from OCR text were checked against the page image.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-11-20 | R007 | Roll call, Sesión 387 (12 May 2016) | 94 vote rows (H0001) | — |
| 2026-12-10 | R008 | 2016: bill Tr. 246241; UTL report; CAL memo SAN-2016-1560; committee reports for first (1 May) and second debate (9 May, with annex of observations); acta 384 (3 May) and 387 (12 May) in full; roll call 387; approved text; RO Suplemento 759. 2021: bill Tr. 411490 (OCR, 133 pp.); UTL report and CAL memo (skimmed); committee reports for first (13 Nov) and second debate (20 Nov, 401 pp., with the minority report); acta 743-A (26 Nov); the five roll calls of session 743; Oficio AN-SG-2021-1020-A-O; RO Tercer Suplemento 587 (OCR). Documents M0001-M0020 | 6 rows (E00119-E00124): Gabriel Rivera (speech, A), Santiago Montenegro and Milton Gualán (written proposals, A), Rafael Lucero, Wilma Andrade, Diego Ordóñez (B, committee summaries of the 16 Nov 2021 debate); 4 new actors (A0116-A0119); exclusions X0012 (Larriva, deceased), X0013 (8% tax-haven levy proposal). No article-specific vote exists for either law | Actas 739 and 743 (2021) not in the archive; committee session actas; Constitutional Court cases |

## 7. Known gaps and next steps

1. **The 94 vote rows of H0001 (12 May 2016).** That vote was on the whole law (VAT rise from 12% to 14%, contributions on pay, profits, wealth and offshore property). Under the block-vote rule it gives no rows; the rows predate the rule. Left in place for the maintainer to decide, as for Chile (records/chile.md, gap 3), where the decision went the other way because the wealth tax was the provision's main content; here it was one of four contributions next to a VAT rise, and not the main one.
2. Actas of sessions 739 (16 Nov 2021) and 743 (24 Nov 2021): check the archive again. They would give the verbatim words behind E00122-E00124 (now B, reported speech) and settle whether the suggestion to start the personal contribution at USD 500,000 and raise companies to 1% was Nathalie Viteri's (plenary summary, p. 36) or Yeseña Guamaní's (hearing table, p. 56).
3. Constitutional Court cases on the 2021 law (parties and arguments on the wealth contributions).
4. Committee session actas: Comisión del Régimen Económico sessions 095-098 (April-May 2016) and Comisión de Desarrollo Económico 051-054 (November 2021).
5. Other bills: the 2024 VAT bill debate (RC bloc alternatives with a tax on fortunes above USD 1 million, lead D0002) and any member bill for a wealth tax; search the bill API by title with the terms above.
