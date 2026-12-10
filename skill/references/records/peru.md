# Peru: where the official record is and how to read it

Written on 10 December 2026 (run R013, issue #382) while reading the Congress record of every Peruvian wealth-tax bill found: 5163/2020-CR, 06615/2020-CR and 3060/2022-CR. Every route below was tested that day from a Windows machine in Europe with `curl`, Python and the Claude in Chrome extension. Nothing here is a source for a claim in the register; the register's own sources are.

**What counts.** A tax on the stock of personal wealth: 5163/2020-CR (Frente Amplio, net wealth above 400 UIT, 1-5%), 06615/2020-CR (Somos Perú, "Impuesto de Solidaridad sobre la Fortuna", net wealth above 250 UIT, 0.5-4%), 3060/2022-CR (Perú Libre, "impuesto a la fortuna", total assets above 3,500 UIT, 1-2.8%). Bill 4887/2020-CR uses income or real-estate thresholds and is excluded (X0001). The municipal *impuesto al patrimonio vehicular* and *impuesto predial* are property taxes, not wealth taxes.

## 0. The short version

- **No Peruvian wealth-tax bill has ever had a dictamen, a debate or a vote.** All three stayed in committee. The two 2020 bills were archived on 17 August 2021 by Acuerdo del Consejo Directivo 19-2021-2022/CONSEJO-CR, and 3060/2022-CR went to the Archivo General on 6 March 2026. So the record is the bill text, its signatures and its status page. There are no roll calls to read.
- **Scripts work on** `www.leyes.congreso.gob.pe` (bill PDFs, 2016-2021), `www2.congreso.gob.pe/Sicr/...` (the Lotus Domino register and expedientes for 2016-2021) and `api.congreso.gob.pe/spley-portal-service/...` (the JSON API behind the 2021+ register, including bill PDFs).
- **Scripts are refused (HTTP 403) on** `wb2server.congreso.gob.pe/spley-portal/`, the Angular front end of the 2021+ register. It loads in Chrome. Its API host answers `curl` directly, so the browser is needed only to find a bill's opaque detail token.
- **Bill PDFs are scans.** They have no text layer. Pull the page images with pypdf (`page.images`) and OCR them with `tesseract -l spa`; read signature pages and rate tables as images.

## 1. Bills, motions and proposals

| Source | Address | What it holds | Result on 10 Dec 2026 |
|---|---|---|---|
| Bill PDFs 2016-2021 | `https://www.leyes.congreso.gob.pe/Documentos/2016_2021/Proyectos_de_Ley_y_de_Resoluciones_Legislativas/PL05163-20200512.pdf` (`PL<5 digits>-<YYYYMMDD>.pdf`; some use `_` instead of `-`) | the filed bill: fórmula legal, exposición de motivos, signature page, sometimes the decree sending it to committee | curl works. Scanned images |
| Status page 2016-2021 | `https://www2.congreso.gob.pe/Sicr/TraDocEstProc/CLProLey2016.nsf/f7fff46988ca05b1052578e100829cc7/<unid>?OpenDocument` | authors, group, title, object, committee decrees, archive date | curl works (ISO-8859-1). The `<unid>` comes from the view `CLProLey2016.nsf/Local%20Por%20Numero%20Inverso?OpenView` or from the mirror below |
| Expediente digital 2016-2021 | `https://www2.congreso.gob.pe/Sicr/TraDocEstProc/Expvirt_2011.nsf/visbusqptramdoc1621/05163?opendocument` | every document filed on the bill: dictámenes, oficios, opinions from ministries | curl works. For 5163 and 06615 it holds only the bill PDF (5163 also links PL04675, an unrelated police bill: a filing error) |
| Register 2021-2026 and 2026-2031 | `https://wb2server.congreso.gob.pe/spley-portal/#/congreso/expediente/2021/3060` | authors, co-authors (behind "Ver más"), adherents, seguimiento with a document per step, accumulated bills, annexes, committee study, citizen opinions | 403 to scripts; works in Chrome. Read the DOM with `document.body.innerText`, since `get_page_text` sees nothing before the app renders |
| Register API (search) | `POST https://api.congreso.gob.pe/spley-portal-service/proyecto-ley/lista-con-filtro` with JSON `{"perParId":2021,"codTipoParl":"C","palabras":"fortuna","pageSize":50,"rowStart":0}` | number, date, title, state, author list, `rowsTotal` | curl works. `pageSize` above 50 returns nothing. For 2026-2031 use `perParId` 2026 and `codTipoParl` `D` (Diputados) or `S` (Senado). `palabras` matches title and summary words, not the full text |
| Register API (one bill) | `GET https://api.congreso.gob.pe/spley-portal-service/expediente/<token>` | the detail behind the bill page | the token is opaque and expires ("La consulta venció"); get it from the page's network requests |
| Bill PDFs 2021+ | `https://api.congreso.gob.pe/spley-portal-service/archivo/<base64 id>/pdf` (3060/2022-CR is `NDUwNjI=`, i.e. id 45062) | the filed bill | curl works once the id is known (from "Ver documento" on the bill page) |
| Third-party mirror | `https://jeqo.github.io/peru-congreso/proyectos-ley/2016-2021/05100/05163/` | static copy of the 2016-2021 register with the official links | handy for finding the `<unid>`; cite the official page, not the mirror |

**Search terms** (Spanish): `fortuna`, `grandes fortunas`, `impuesto a la riqueza`, `riqueza`, `impuesto al patrimonio`, `patrimonio neto`, `solidaridad` (`Impuesto de Solidaridad sobre la Fortuna`), `millonarios`, `impuesto extraordinario`, `contribución solidaria`. Warnings: `patrimonio` mostly finds penal bills (`delitos contra el patrimonio`) and cultural heritage (`patrimonio cultural`); `riqueza` finds the 2026 sovereign wealth fund bills (`fondo soberano de riqueza`); `impuesto al patrimonio vehicular` is municipal. On 10 December 2026, all of these over the 2021-2026 and 2026-2031 periods found only 3060/2022-CR.

**Sponsors.** The filed bill names the initiating member(s) in its preamble ("a iniciativa del Congresista ...") and carries handwritten signatures of the group's members after the final provisions, often with the name written beside each. The group spokesperson sometimes signs twice, as author and as *vocero*. The register lists `Autores` (2016-2021) or `Autor principal`, `Coautores` and `Adherentes` (2021+). Adherents are members who join after filing; none of the three bills had any.

**Executive opinions.** The Ministry of Economy (MEF) answers committee requests by oficio; these would be in the expediente. None was filed for any of the three bills.

## 2. Debates and votes

- **Committee stage.** A bill is decreed ("Decretado a...") to one or more committees, here Economía, Banca, Finanzas e Inteligencia Financiera (all three), Defensa del Consumidor (5163) and Constitución y Reglamento (3060). A committee that takes it up issues a *dictamen* (favourable, negative or archive; majority and minority dictámenes are separate documents), filed in the expediente and listed in the seguimiento as "Dictamen". None exists for any wealth-tax bill.
- **Plenary.** The *Diario de los Debates* (transcripts) and the plenary *actas* with *votaciones nominales* are on `www.congreso.gob.pe` (Diario de los Debates and "Asistencias y votaciones" sections). Since 2011 the plenary votes electronically, and the named vote lists are published as PDF annexes to each session. Not needed here, since no wealth-tax bill reached the floor. Test these routes before relying on them in a future run.
- **End of a bill.** At the end of a term, bills without a dictamen are archived by agreement of the Consejo Directivo ("Al Archivo"). A later archive note ("Cargo de expedientes enviado al Archivo General") is procedural.
- **Group votes:** none in the record read here.

## 3. Members, parties, seats

- 2021-2026 member pages: `https://www3.congreso.gob.pe/congresistas2021/<NameSurname>/` (linked from the bill page). From 2026 Congress is bicameral (Senado, Cámara de Diputados).
- Bill author lists in the API give names as `Surname Surname, Given names`; match them to the register's actors by both surnames.
- To check a former member is alive, look for bills they filed recently with the search API (fetch the latest few hundred bills and filter `autores`). Use this only as a recent-activity check, not proof.

## 4. Other official records

Not read: SUNAT statistics, MEF studies, the 1980s-1990s *impuesto al patrimonio personal* (Decreto Legislativo 451, cited in 5163's motives) and its repeal, and regional or municipal councils.

## 5. Access notes

- Test order: (1) the search API for bill numbers; (2) the 2016-2021 Domino status page and expediente by curl, or the spley page in Chrome for 2021+; (3) the bill PDF by curl; (4) OCR with tesseract `spa`, signature pages read as images.
- The Domino pages are ISO-8859-1; convert before searching. The spley app keeps state in memory, so changing the period resets the search box.
- Citizen opinions (Foro "Opiniones ciudadanas") are from private individuals; never add them.
- Language: Spanish. All three bills are image scans.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-11-20 | R012 | Register entries of 05163/2020-CR and 06615/2020-CR (mirror) | Authors confirmed, 0 rows; no dictamen or vote | Bill texts, official status pages |
| 2026-12-10 | R013 | 05163/2020-CR text (12 pp), status page, expediente; 06615/2020-CR text and decree (8 pp), status page, expediente; 3060/2022-CR text (12 pp) and spley bill page; search of the 2021-2026 and 2026-2031 registers | 5 co-authors of 3060 added (E00033-E00037), E00004 upgraded to A; documents M0001-M0008; no dictamen, debate or vote on any bill | One unnamed signature on 06615 p. 3; the 3060 decree document (16 Sep 2022) not opened |

## 7. Known gaps and next steps

1. Rerun the search after each legislative year of the 2026-2031 Congress (`perParId` 2026, `codTipoParl` D and S).
2. If a future bill gets a dictamen or reaches the floor, read the dictamen (signing members of a favourable one count), the Diario de los Debates for that session and the votación nominal, and add the plenary routes to this guide.
3. Constituencies of A0030-A0034 are not yet set (`geo_unit_id` blank).
