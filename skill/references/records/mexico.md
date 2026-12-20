# Mexico: where the official record is and how to read it

Written in run R020 (2026-11-12). Every route below was tested on that date from one Windows machine in Europe (a residential connection). Mexico's parliament publishes a lot, but its own sites mostly cannot be opened from outside Mexico by scripts or by an ordinary browser here, so **the reliable route is the Wayback Machine's raw copy of the Gaceta Parlamentaria**. Mexico has no national wealth tax. The Congress of the Union has two chambers (Cámara de Diputados, Senado de la República); the legislatures are numbered LXI (2009-12) to LXVI (2024-27).

## 1. Bills, motions and proposals

- **Gaceta Parlamentaria of the Cámara de Diputados**, `https://gaceta.diputados.gob.mx/`. Holds every initiative, with the full text. **Direct access failed** (connection times out after 20 s, from `curl` and from Chrome, 12 Nov 2026). **Works through Wayback**, with the `id_` flag (raw bytes, no toolbar): `https://web.archive.org/web/2026id_/https://gaceta.diputados.gob.mx/<path>`. Add `--compressed` to `curl`. Not every file was archived (a 404 means this one was not captured; try another form of the same document: the day's `.html` page, the `.pdf`, a numbered part such as `-II-4`).
  - Day page: `/Gaceta/66/2026/mar/20260303-II-4.html` (legislature 66, year, month abbreviation, date, annex `-I`, `-II-1` ... ). Each page lists at the top the titles of that annex and holds the full text of every initiative in it, with `#Iniciativa3` anchors. Text is HTML, in UTF-8, and a Gaceta page is cleanly searchable.
  - PDF of the same annex: `/PDF/66/2026/mar/20260303-II-4.pdf` (text PDFs; `pymupdf` reads them). The `-I` annex holds the communications and the summary of the day, the initiatives are in the `-II-n` annexes.
- **Index of initiatives per period, the best entry point.** `/Gaceta/Iniciativas/<legislature>/gp<legislature>_a<year><period>.html`, for example `/Gaceta/Iniciativas/66/gp66_a2segundo.html` (second ordinary period of the second year). One block per initiative: title, `Presentada por ... (party); y suscrita por ...`, `Turnada a la Comisión de ...`, any `Prórroga`, `Dictamen` or `Aprobada` line, and the Gaceta number it appeared in. Encoded **windows-1252**: decode with `cp1252` or accents break. Pages are large (0.4 to 1.2 MB) and one request per 10 seconds or slower is needed: Wayback answers 429, then refuses connections, after about 30 quick requests. `a1primero` returned 200 for legislatures 61 to 66; the `_a3primero` of the 66th exists. Search the text for `riqueza`, `fortuna`, `patrimonio`, `multimillonari`, `Impuesto sobre la Renta`.
- **Sistema de Información Legislativa (SIL)**, `sil.gobernacion.gob.mx`. The Interior Ministry's tracking system, and **the working route to the Senate's own record** (tested 30 Nov 2026). Use **plain `http://`**: `curl` fails the TLS check on `https://` (the server does not send its intermediate certificate), while `http://` answers without it. SIL is the ministry's copy and summary; the document it files is a scan or PDF of the Gaceta text.
  - Session list: POST `LEGISLATURA=66&FECHA_INIC=dd/mm/yyyy&FECHA_FIN=dd/mm/yyyy` to `http://sil.gobernacion.gob.mx/Reportes/Sesion/ResultadoSesiones3.php?Camara=2` (`2` Senate, `5` Comisión Permanente, `1` Chamber). The reply links each session as `ReporteSesion.php?CveSesion=<id>&Origen=BS&Camara=<n>`.
  - Session report: every item of the day, with type, title, a summary ("Aspectos Relevantes", not on all), presenter, last step, the date it was published in the Gaceta and a "Ver archivo" link `.../Archivos/Documentos/<year>/<month>/asun_<id>_<date>_<n>.pdf`. About 1 MB a page, windows-1252, 3 to 6 seconds each.
  - The summary may not name the tax: Sen. García Medina's initiative has a neutral title ("Que reforma diversas disposiciones de las leyes del Impuesto Sobre la Renta, ...") and its summary mentions trusts, inheritances and an exit tax, not the net-wealth chapter. Open every broad income-tax reform, not only the keyword hits.
  - Many PDFs are page images: `pypdf` extracts the images and `tesseract -l spa` reads them; check each quote and rate table by eye.
  - **Rate limit:** on 30 Nov 2026, after about 90 session pages in some seven minutes (two scripts at once, each pausing 2 seconds between requests), the site's firewall started answering "This page can't be displayed ... incident ID" with status 200. Stop when it appears, and read in small batches well below that pace. Check for the error text: a script that counts items sees only an empty session.
  - **Keyword searches (tested 14 Dec 2026), much cheaper than reading every session, but not complete.** (a) Form search across all legislatures, both chambers and the Comisión Permanente: POST `LEGISLATURA=TODAS&OPCION_TEXTO=2&VALOR_TEXTO=<phrase>&FECHA_INIC=dd/mm/yyyy&FECHA_FIN=dd/mm/yyyy&PAGINAS=200` to `http://sil.gobernacion.gob.mx/Busquedas/Basica/ProcesoBusquedaBasica.php`, follow the redirect with a cookie jar, page with `&pagina=2`. `TASUNTO_AR[]` filters by type (11 initiative, 133702 initiative to start in the Chamber, 17 minuta). It matches an exact phrase in the title and often the summary; **it missed García Medina's 22 April 2026 initiative for every phrase from that item's own summary**, so a zero is not proof. (b) `Librerias/Search/search_UTF.php?Valor=<words>`: ranked any-word search, legislature LXVI only. Single words such as `riqueza` and `patrimonio` catch more than long phrases. Item text: `Librerias/pp_ContenidoAsuntos.php?SID=<from a search>&Clave=<asunto id>`. Result rows link legislator profiles; do not follow them.
  - `robots.txt` disallows the legislator profile pages (`/Librerias/pp_PerfilLegislador.php`); do not fetch them. The basic search page returned an empty reply.
- **Sponsor group pages** work directly: `https://www.ptdiputados.org.mx/iniciativa.php?id=406` (PT) lists each initiative with a link to the Gaceta page. Other groups' pages were not tested.
- **Search terms (Spanish)**: `impuesto a las grandes fortunas`, `impuesto a las grandes riquezas`, `impuesto a la riqueza`, `impuesto sobre el patrimonio`, `impuesto al patrimonio neto`, `contribución a las grandes fortunas`, `impuesto a los multimillonarios`. Look-alikes to exclude: `impuesto a las herencias` (inheritance), `impuesto predial` and `impuesto a la propiedad` (property), `impuesto a bienes de lujo` (luxury goods), `sobretasa del ISR` or `tasa máxima` (income).
- **Sponsors and co-signers**: the index prints `Presentada por ... ; y suscrita por integrantes del Grupo Parlamentario de ...` (a whole group signs, names not listed) or `y suscrita por los diputados ...` in the initiative text; the last page of the initiative has the signatures (`(rúbrica)`).
- **Government proposals**: the annual package (Paquetes Económicos, Ley de Ingresos, Miscelánea Fiscal) from the Treasury (`hacienda.gob.mx`, `ppef.hacienda.gob.mx`) is voted as a block and does not count as wealth-tax evidence.

## 2. Debates and votes

- **Diario de los Debates**: `cronica.diputados.gob.mx/PDF/<leg>/<year>/<month>/<yymmdd>-<n>.pdf` (a web search returns these). Not opened here.
- **Committee turn and report**: the index above gives the turn and, once there is one, the `Dictamen`; the Comisión de Hacienda y Crédito Público publishes its own agenda and minutes (`diputados.gob.mx/LeyesBiblio/..` and the committee pages): not read.
- **Roll calls**: the Cámara publishes nominal votes at `sitl.diputados.gob.mx`; not reachable in this run. Wealth-tax initiatives have not reached a floor vote in the cases read so far.

## 3. Members, parties, seats

- `sitl.diputados.gob.mx`, `diputados.gob.mx` and `senado.gob.mx` rosters time out or answer 403 to scripts; the seats adapter reads the English Wikipedia article for the legislature (see `references/countries/mx.md`).

## 4. Other official records

- INEGI (geostatistics, open licence), SAT statistics (`sat.gob.mx`, not tested), Supreme Court rulings (`scjn.gob.mx`, not tested).

## 5. Access notes (summary of what was tried, 12 Nov 2026)

| Route | Result |
|---|---|
| `gaceta.diputados.gob.mx` direct (curl, Chrome) | Times out |
| `web.archive.org/web/2026id_/https://gaceta.diputados.gob.mx/...` (curl, with `--compressed`) | Works: day pages, PDFs and period indices; some files not archived; 429 under fast sweeps |
| `sil.gobernacion.gob.mx` curl, https | TLS error (no intermediate certificate) |
| `sil.gobernacion.gob.mx` curl, http (30 Nov 2026) | Works: session lists, session reports, documents; firewall error page after a fast scan |
| `sil.gobernacion.gob.mx` Chrome | Portal loads, search page blank; not read |
| `senado.gob.mx`, `comunicacionsocial.senado.gob.mx`, `infosen.senado.gob.mx` | 403, Incapsula |
| `gaceta.senado.gob.mx` | No connection |
| Wayback of Senate pages | `senado.gob.mx/66/gaceta_del_senado` 200 (menu only); home page 403; documents hit and miss |
| `ptdiputados.org.mx` | Works with curl |
| Web search | Indexes Gaceta pages and PDFs, useful to find a document before fetching it via Wayback |
| `fetch_page.py` (Playwright) | Not tried: no Chromium installed on this machine |

Never write a number or name from a press report: Mexican press summaries of wealth-tax initiatives differ on the articles and on whether debts are deducted. Read the Gaceta text.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-11-12 | R020 | Gaceta 6987-II-4 of 3 March 2026, initiative 3 (PT, Sánchez González, impuesto a las grandes riquezas), full text; Gaceta index of initiatives `gp66_a2segundo` (copy of 14 Oct 2026) for turn and status | PT bill page rebuilt from the text; evidence E00008 re-sourced to the Gaceta; document M0001 | Diario de los Debates 3 March 2026; committee agendas; SIL record; Senate Gaceta |
| 2026-11-30 | R022 | SIL: García Medina initiative of 22 April 2026 (asunto 5077060, scan, OCR); session reports of the Senate, 11 Feb to 25 Nov 2026 (57 reports, 11,817 items) and 7 Feb to 30 Apr 2012 (26 reports, 1,509 items), titles and summaries; her second-year activity report (asunto 5170638, searched: the initiative was not found in it); Chamber index `gp66_a2segundo` (copy of 14 Oct 2026) | E00016 re-sourced and rate corrected; Senate bill page added; no other wealth-tax item in the sessions read | Senate sessions before 11 Feb 2026 other than Feb-Apr 2012; Comisión Permanente; attached PDFs; Diario de los Debates |
| 2026-12-14 | R024 | SIL session reports of the Senate and the Comisión Permanente, 5 January 2010 to 10 December 2026, apart from the Senate windows read in R022 (1,607 reports, 202,422 items; 50 reports list none), titles and summaries, by script; SIL phrase searches over all legislatures | No other Senate or Permanente initiative for a wealth tax. One new supporter (A0113, E00114), found through a 2020 Permanente motion asking Maximiliano Reyes Zúñiga to explain his proposal (asunto 4055506) | Attached PDFs, including those of 275 broad income-tax initiatives whose summaries name no wealth tax; Chamber sessions; Diario de los Debates |
| 2026-12-19 | R025 | SIL title search "Impuesto Sobre la Renta", initiatives, all legislatures (1,386 items); attached documents of the 277 Senate and Comisión Permanente items (273 PDFs, text or OCR) | No wealth-tax initiative; no new supporter. A 2018 inheritance-tax initiative and a 2011 PRD fiscal package (both Chamber) excluded | 5 items without an attached file and 1 near-empty file (`leads.csv`); initiatives whose titles do not name the ISR; Chamber PDFs |

## 7. Known gaps and next steps

- Scan the period indices for legislatures 61 to 66 (`a1primero` to `a3segundo`) for wealth-tax titles, then open each hit's Gaceta page. Record in section 6 which indices were scanned.
- Senate and Comisión Permanente: the session reports up to 10 December 2026 are read (R022, R024) and the attached documents of the 277 income-tax-titled initiatives (R025; the SIL form search also lists them: `LEGISLATURA=TODAS&OPCION_TEXTO=2&VALOR_TEXTO=Impuesto+Sobre+la+Renta&TASUNTO_AR[]=11`, page with `ResultadosBusquedaBasica.php?...&pagina=N`; the SIL firewall refused item pages after about 50 to 90 requests at 3 to 5 seconds, so pause 25 minutes and resume). Read only new sessions from here, `Camara=2` and `Camara=5`; R024 read its 1,607 reports one at a time, 10 seconds apart, with no refusal (R022's faster run was refused).
- García Medina's 22 April 2026 initiative: find whether the Chamber received it and which committee has it (not in the Chamber index copy of 14 October 2026).
- Dip. Alfonso Ramírez Cuéllar (Morena), February 2021: press says he proposed a tax on large fortunes; find the initiative in the 64th legislature's index.
