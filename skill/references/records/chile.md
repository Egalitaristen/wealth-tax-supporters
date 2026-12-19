# Chile: where the official record is and how to read it

Written on 10 December 2026 (run R011, issue #388) while reading the whole Chamber record of Boletín 13555-07, the 2020 constitutional reform for a one-off tax on large fortunes. Every route below was tested that day from a Windows machine in Europe with `curl`, Python and the Claude in Chrome extension. Nothing here is a source for a claim in the register; the register's own sources are.

**What counts.** A tax on the stock of wealth, annual or one-off: Boletín 13555-07 (2.5% one-off levy, 2020-2021), the 2022 committee amendment for an annual tax (H0004), the 2026 minimum-tax amendment (H0002), resolution 1088 of 2020 (a request to the President, H0003). Chile's existing *impuesto territorial* (property tax), inheritance tax and the 2020 surcharge on high-value property are not wealth taxes.

## 0. The short version

- **Scripts work on two official hosts:** the Chamber's open-data web service `opendata.camara.cl` (bills, authors, named votes, sessions, members, and the bill's own PDF) and the Congress Library's file server `obtienearchivo.bcn.cl` (the full Diario de Sesiones of the Chamber as text PDFs).
- **Scripts are refused on** `www.camara.cl` (HTTP 403 to `curl`, including `verDoc.aspx` documents), `www.bcn.cl/obtienearchivo` (HTTP 401; use the `obtienearchivo.bcn.cl` host instead) and `tramitacion.senado.cl` / `senado.cl` (Cloudflare "Just a moment"). Do not fake browser headers to get round these; that was refused here.
- **In Chrome**, camara.cl pages load (Chrome may auto-translate them; read the DOM, not a screenshot). A `verDoc.aspx` document either opens in Chrome's PDF viewer (the motion did; read it by screenshots, the viewer gives no text) or starts a download (both committee reports did). A download needs the maintainer's go-ahead. The Senate's Cloudflare check did not clear in Chrome after 10 seconds; it was left alone.

## 1. Bills, motions and proposals

| Source | Address | What it holds | Result on 10 Dec 2026 |
|---|---|---|---|
| Chamber bill page | `https://www.camara.cl/legislacion/ProyectosDeLey/tramitacion.aspx?prmID=14094&prmBOLETIN=13555-07` | authors, stage, the table of trámites with a `verDoc` link per document (motion, reports, oficios) | Chrome only. The table rows are in the page's HTML (`table tr`); `verDoc.aspx?prmID=<n>&prmTipo=<INICIATIVA\|INFORMEPLEY\|OFICIOPLEY>` |
| Chamber documents | `https://www.camara.cl/verDoc.aspx?prmID=13876&prmTipo=INICIATIVA` | the motion, committee reports, oficios | 403 to scripts. Chrome: motion opened in the PDF viewer; reports 23547 and 23592 started downloads (not read) |
| Open data: bills by year | `https://opendata.camara.cl/camaradiputados/WServices/WSLegislativo.asmx/retornarMocionesXAnno?prmAnno=2020` (also `retornarMensajesXAnno` for government bills) | every motion of the year with boletín, title, date | Works with curl (2020: 727 motions). Filter titles by the terms below; only 13555-07 matched in 2020 |
| Open data: one bill | `.../WSLegislativo.asmx/retornarVotacionesXProyectoLey?prmNumeroBoletin=13555-07`; `.../retornarProyectoLey?prmNumeroBoletin=` | title, date, authors with Chamber IDs and full names, every vote on the bill with totals and the article voted | Works |
| Open data: bill PDF | `.../WSLegislativo.asmx/retornarDocumentoIngresoProyectoLey?prmNumeroBoletin=13555-07` | the motion as filed, base64 PDF inside XML | Works (223 KB). The scripted route to a bill's text. Reports are not served here |
| Senate bill record | `https://tramitacion.senado.cl/wspublico/tramitacion.php?boletin=13555`; `senado.cl` | second constitutional stage, Senate reports and votes | Cloudflare check, 403 to scripts, did not clear in Chrome (tried again on 11 Dec 2026: the check page stayed up after 8 s and was not clicked through). Not read. The oficio shows the Senate received only the VAT provision, not the wealth tax |

**Search terms** (Spanish): `impuesto al patrimonio`, `patrimonio neto`, `grandes fortunas`, `súper ricos` / `superricos` / `super ricos`, `altos patrimonios`, `impuesto a la riqueza`, `por única vez`, `renta básica de emergencia` (the 2020-2021 bills tie the levy to it), `impuesto mínimo`, `Impuesto X la Dignidad` (the 2020 campaign). Warning: `patrimonio` mostly finds cultural-heritage bills (`patrimonio cultural`, `patrimonio material`); exclude those.

**Sponsors.** Listed on the bill page and in open data (`<Autores>`, with the Chamber's deputy ID). The motion PDF itself prints no signatures, only the Oficina Virtual stamp with the filing date.

**Constitutional reform as the vehicle.** Deputies cannot initiate tax bills (exclusive initiative of the President), so the 2020-2021 opposition put the levy in a *disposición transitoria* of the Constitution (the motion's "trigésimo octava", renumbered "quincuagésima primera" by the Constitution Committee). Quorum: three fifths of members in office (92 of 155 in 2021).

**Government proposals.** Not read here. The 2022 tax reform (Boletín 14847-05, Hacienda) is the one government bill with an annual wealth tax; see H0004 and the Resources page.

## 2. Debates and votes

- **Plenary record (Diario de Sesiones).** One PDF per sitting on BCN: `https://obtienearchivo.bcn.cl/obtienearchivo?id=recursoslegales/10221.3/<handle>/1/C<YYYYMMDD>_<sesión>.pdf`. Text PDFs (pypdf works; hyphenation at line ends splits words, e.g. `i m-puesto`, so search with short phrases). The handle is not predictable: 21 April 2021 sesión 22 is 64638, 18 May 2021 sesión 32 is 64648. Find it by probing handles just below a known one with a one-byte range request (`curl -r 0-0`), as was done here. Session numbers and dates come from open data: `.../WSSala.asmx/retornarSesionesXAnno?prmAnno=2021`.
- **Speaker labels:** `El señor WALKER.-`, `La señorita VALLEJO (doña Camila) [vía telemática].-`, `El señor PAULSEN (Presidente).-`. The bill item starts under `V. ORDEN DEL DÍA` with the bill title in capitals and `(PRIMER TRÁMITE CONSTITUCIONAL. BOLETÍN N° 13555-07)`; it ends with `Cerrado el debate.` and the votes follow under `-Con posterioridad, la Sala se pronunció ...`. Speeches not delivered can be inserted (`Se insertarán los discursos ...`); none were for 13555-07.
- **Roll calls.** Every electronic vote is named. The Diario prints `-Votaron por la afirmativa / por la negativa / Se abstuvieron los diputados señores:` lists in four columns (pypdf output interleaves the columns, so names break across lines). Open data has the same per member: `.../WSLegislativo.asmx/retornarVotacionDetalle?prmVotacionId=37527` (`<Voto>` with name and `OpcionVoto` Afirmativo / En Contra / Abstención). For 37526 and 37527 the open-data names match the Diario name by name. Votación 24223 (general vote, 21 April 2021) returned HTTP 500 in R008; the Diario list was used instead.
- **What each vote was on (13555-07):** 24223 general vote, 105-18-26, on the whole text (wealth tax plus a corporate surtax and the end of two exemptions); 37526 Chile Vamos substitute for the 51st provision (FUT tax and capital repatriation), rejected 59-74-3; 37527 the 51st provision as reported (wealth tax, corporate surtax, exemptions), 79-47-10, rejected for want of 92 votes; 37528-37529 the VAT cuts in the 52nd provision; 37530 a further Chile Vamos provision. In the Chamber the wealth tax was never voted alone: every vote on it also carried the corporate surtax and the end of the exemptions. The one exception is the Constitution Committee's general vote of 1 April 2021 (7-5-1), taken on the bill as moved, which was the wealth tax alone.
- **Committee records.** The Constitution Committee's reports (`INFORMEPLEY`, verDoc 23547 and 23592) are Word files (`.doc`, OLE format), 12 MB and 194 KB. Chrome downloads them when the verDoc URL is opened (the 12 MB one takes about a minute and shows as a `.crdownload`/`.tmp` first); `antiword -m UTF-8.txt file.doc` extracts the text, with stray bytes that need `errors='replace'`. They hold the hearing list, the hearings summarised session by session, the slides witnesses attached, and every named committee vote, printed as one sentence per vote (names, not a per-member list). The oficio (verDoc 28526) is a 149 KB Word file of one page. Committee session minutes and video are on camara.cl committee pages (not tried).
- **What the committee voted (read 11 Dec 2026):** general vote 1 Apr 2021, 7-5-1 (for: Ilabaca, Ibáñez, Jiles, Saffirio, L. Soto, Vallejo, Walker; against: Alessandri, Coloma, Cruz-Coke, Fuenzalida, Morán for Núñez; abstaining: Durán for Flores); Vallejo-Walker indicación 14 Apr, 7-6-0; the Fuenzalida/Cruz-Coke/Santana FUT substitute 20 Apr, 6-6-1 (Walker abstaining); second report 28 Apr: Cruz-Coke/Fuenzalida/Pérez Lahsen substitute 6-5-2, rate 2.5% to 5% 5-6-2, VAT cut 10-0-3. The 20 Apr substitute is the 6-6 tie the first report's discussion refers to; Cruz-Coke's own speech names it.
- **Group votes:** none; the Chamber votes electronically by name.

## 3. Members, parties, seats

- Current Chamber: `.../WSDiputado.asmx/retornarDiputadosPeriodoActual` (155 members, party periods; the current-period `FechaInicio` is a future date, so take party dates from the membership periods). Former deputies: camara.cl biography pages `https://www.camara.cl/diputados/detalle/biografia.aspx?prmId=<id>` (Chrome) and BCN `historiapolitica/resenas_parlamentarias` (401 to scripts).
- Senate: senado.cl is behind Cloudflare and its web service lists only the 2022 cohort; the register's Senate chart uses the Spanish Wikipedia list of current senators (secondary, see `bodies.csv` B0003).
- Deaths: check before adding a former member. Pedro Velásquez Seguel (spoke for the tax on 21 April 2021) died in 2023, Guillermo Teillier in 2023, Pablo Lorenzini in 2025.

## 4. Other official records

Not read in this pass: Servicio de Impuestos Internos statistics, the Ministry of Finance's 2022 study on the wealth tax (hacienda.cl refused scripts in an earlier run), the Tribunal Constitucional (the government threatened a challenge in 2021; none was filed on 13555-07 as far as the Chamber record shows), regional councils.

## 5. Access notes

- Test order: (1) open data for the bill (`retornarVotacionesXProyectoLey`), which gives authors and every vote ID; (2) `retornarSesionesXAnno` for the session numbers on the vote dates; (3) BCN Diario PDFs by handle probing; (4) Chrome for the camara.cl bill page and its `verDoc` documents; (5) the Senate only if the Cloudflare check clears in Chrome on its own.
- The PDF viewer in Chrome gives no text to `get_page_text`; loading a PDF library into the page was refused. Read short PDFs by scrolling screenshots, or ask the maintainer to allow the download.
- Open data XML is UTF-8; print with `PYTHONUTF8=1` on Windows.
- Language: Spanish. All documents found are text PDFs; no OCR needed.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-11-20 | R008 | Diario de Sesiones 32ª (18 May 2021), roll call 37527 | 79 vote rows (H0001) | Debate, other votes |
| 2026-12-11 | R012 | Constitution Committee first report (verDoc 23547, 20 Apr 2021, all sessions 12 Aug 2020 to 20 Apr 2021) and second report (23592, 28 Apr 2021); oficio 16.591 to the Senate (28526, 18 May 2021) | 29 rows (H0006, E00184-E00212): 23 committee-vote rows for the seven supporters on the committee, 6 hearing-testimony rows (4 new actors A0112-A0115, CENDA A0116, CUT A0015) | Senate record (Cloudflare check did not clear); hearings of the critical witnesses skimmed for stance, not read slide by slide |
| 2026-12-10 | R011 | Motion of Boletín 13555-07 (1 June 2020, all 4 pages); open-data record of the bill and votes 37526-37530; Diario de Sesiones 22ª (21 April 2021, whole item: report, all speeches, general vote 24223) and 32ª (18 May 2021, whole item: report, all speeches, votes 37526-37530) | 51 speech rows (E00133-E00183), 1 new supporter (Vlado Mirosevic, A0111), 1 exclusion (Pedro Velásquez Seguel, deceased); 37526 No voters checked, no new supporters; documents M0001-M0008 | Constitution Committee first and second reports (verDoc 23547, 23592), oficio to the Senate (28526), the whole Senate stage |
| 2026-12-19 | R013 | Tried the Senate record of 13555-07 in Chrome (`tramitacion.senado.cl`) | None: the Cloudflare check stayed up after 18 s and was not clicked through | Senate stage (VAT provision only, see section 7) |

## 7. Known gaps and next steps

1. Done 11 Dec 2026 (R012): both committee reports and the oficio read; see section 6. Open: the ten committee members who voted against or abstained are not recorded (no support), and Galdámez, Saffie, Riquelme and Veliz gave legal or technical testimony without a clear stance.
2. The Senate stage of 13555-07 is not needed for the wealth tax: the oficio of 18 May 2021 sent the Senate only the VAT cut (the wealth-tax provision failed the 3/5 quorum in the Chamber). The Senate record itself is still unread because the senado.cl Cloudflare check does not clear in Chrome; try again only if someone needs the VAT stage.
3. The 79 vote rows from 37527 (H0001) stay (maintainer decision, 2026-12-10). The provision held the wealth tax together with a corporate surtax and the end of two exemptions, but the wealth tax was its main content, so this vote is not treated as a block vote. Do not re-flag it. The general vote 24223 on the whole bill stays excluded.
4. Read the record of the other Chilean texts the same way: the 2022 committee amendment (H0004, Boletín 14847-05), the 2026 indicación (H0002) and resolution 1088 (H0003).
