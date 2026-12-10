# Costa Rica: where the official record is and how to read it

Written on 10 December 2026 (run R006, issue #385) while reading the record of expedientes 22.113 and 21.883, the two 2020 COVID-era bills with a wealth levy. Every route below was tested that day from a Windows machine in Europe with `curl`, Python and the Claude in Chrome extension. Nothing here is a source for a claim in the register; the register's own sources are.

**What counts.** A tax on the stock of wealth, annual or one-off: 22.113 (a one-off 1% on declared assets above US$2.5 million for individuals, US$5 million for companies and trusts) and article 23 of 21.883 (a one-off 0.1% on the net equity of commercial companies above CRC 95 million). Costa Rica's existing *impuesto solidario para el fortalecimiento de programas de vivienda* (Ley 8683, the "luxury homes" tax on high-value residences) is a property tax and does not count. Neither do the income-tax surcharges in 21.883 and 22.034 (Paola Vega's "Ley de justicia fiscal", income only).

## 0. The short version

- **The Asamblea's own site did not answer.** `www.asamblea.go.cr` (SIL, actas, the `/sd/` document library) timed out to `curl` (TCP connect to 196.40.23.181:443 and :80, 21 s) and to Chrome (the tab fell back to a blank new tab) on 10 December 2026. DNS lookups for the domain also timed out. Earlier runs (R002-R004, November 2026) had the same result. It may block or drop foreign traffic; try again from another network before assuming it is down.
- **Bill texts are reachable through mirrors:** Delfino.cr's bill pages (`https://delfino.cr/asamblea/proyecto/<number>`, plain HTML, scripts fine) carry SIL's status, principal signatory and a "Histórico de Textos" with links to the SIL PDFs on Delfino's file server `d1qqtien6gys07.cloudfront.net`. CONARE keeps a partial mirror at `https://proyectos.conare.ac.cr/asamblea/<number>.pdf` (21883 yes, 22113 no; no directory index).
- **Committee minutes, subcommittee reports, dictámenes and plenary actas were not reachable** by any route tried. That is the gap to close.

## 1. Bills, motions and proposals

| Source | Address | What it holds | Result on 10 Dec 2026 |
|---|---|---|---|
| SIL (Sistema de Información Legislativa), bill detail | `https://www.asamblea.go.cr/Centro_de_Informacion/Consultas_SIL/Pginas/Detalle%20Proyectos%20de%20Ley.aspx?Numero_Proyecto=21883` | SharePoint page with tabs: Proyecto de ley, Dictámenes, Textos sustitutivos, Proponentes, Trámites, Ley, Acuerdos, Servicios Técnicos | Host unreachable. A Wayback copy of 20 Oct 2020 exists for 21883, but the tabs load by script from list endpoints that were not archived; the copy shows only the tab names |
| SIL search | `https://www.asamblea.go.cr/Centro_de_informacion/Consultas_SIL/SitePages/ConsultaProyectos.aspx` | search by number, title, proponent | Host unreachable; Wayback copy (July 2026) is the empty form |
| Asamblea document library | `https://www.asamblea.go.cr/sd/referencia_cedil/Inv_03_22DatosCovid/Proyectos/<number>.pdf` | a CEDIL collection of COVID-era bill texts (Wayback lists 21838 to 21875 and more) | Host unreachable; Wayback holds part of the set (not 22113). Found by web search |
| Delfino.cr bill page | `https://delfino.cr/asamblea/proyecto/22113` | SIL status (Rechazado, Archivado, Aprobado...), committee, filing date, principal signatory ("Firma Principal"), purpose summary, text history with PDF links, "Histórico de Votaciones" | Works with curl. The PDF links are the SIL files. For 22113 only the base text; for 21883 the base text and the Servicios Técnicos report |
| CONARE mirror | `https://proyectos.conare.ac.cr/asamblea/<number>.pdf`, also `<number> DICTAMEN ...pdf` names for some bills | bill texts and some dictámenes, named by hand | Works with curl where the file exists; names are irregular (`22174 DICTAMEN MAYORIA NEGATIVO.pdf`, `20179 negativo de minoría.pdf`). No index; find files by web search |

**Search terms** (Spanish): `impuesto a la riqueza`, `impuesto solidario`, `grandes fortunas`, `grandes capitales`, `impuesto al patrimonio`, `patrimonio de las personas jurídicas`, `contingencia fiscal`, `por una única vez`. Warning: `impuesto solidario` mostly finds Ley 8683 (luxury homes) and the 2020 government's withdrawn "impuesto solidario" on salaries; `patrimonio` finds cultural and natural heritage bills.

**Sponsors.** The signed list is the last page of the bill text (name and "Diputado/a" under each signature) and the SIL "Proponentes" tab. Delfino shows only the principal signatory. 22.113 is signed by Franggi Nicolás Solano alone; 21.883 by José María Villalta Flórez-Estrada alone (its exposición de motivos says "las diputadas y los diputados firmantes", but only his signature is printed).

**Government proposals.** Not searched in this run; R001-R004 found no government bill with a wealth tax.

## 2. Debates and votes

- **Committees.** Tax bills go to the Comisión Permanente Ordinaria de Asuntos Hacendarios. Its chair names a subcomisión to study a bill and report (30 working days is usual), and the committee sends the text out for consultation (Hacienda, Contraloría, MIDEPLAN, the Labour ministry). The committee then issues a dictamen afirmativo or negativo, by majority (with minority reports) or unanimous. Committee minutes (actas) are in SIL ("Actas"); none were reachable here.
- **What happened to the two bills (from secondary sources only).** The Asociación Bancaria Costarricense's weekly "Acontecer legislativo" bulletins (abc.fi.cr, scripts fine) report Hacendarios week by week: on 10 August 2021 22.113 went to a subcommittee (Nielsen Pérez, coordinator; Yorleni León, Harllan Hoepelman, Shirley Díaz, Eduardo Cruickshank) and 21.883 to another (María Inés Solís, coordinator; Gustavo Viales, Laura Guido); on 31 August 2021 the committee agreed to consult both texts. SIL now lists 22.113 as "Rechazado" and 21.883 as "Archivado"; the dates and votes are not known. The bulletins are good leads but are not the official record.
- **Plenary.** Plenary actas and votes are in SIL (not reached, so the vote format was not seen). Delfino has a "Votaciones" section and a "Histórico de Votaciones" box on each bill page, which suggests per-member votes are published; check that before relying on it. Delfino shows no recorded votes on 22.113 or 21.883. That does not prove neither reached the plenary, since Delfino's vote coverage of 2020-2022 was not checked.
- **Bills lapse after four years** (plazo cuatrienal) unless extended; "Archivado" for 21.883 probably means that, not checked.
- **Block votes.** 21.883 bundles the wealth levy (art. 23) with income surcharges (arts. 1-22); a vote on the whole bill would be a block vote and gives no rows. A motion to delete or amend art. 23 alone would be article-specific.
- **Group votes:** not seen.

## 3. Members, parties, seats

- Current and past deputies: SIL "Detalle Diputadas y Diputados" (unreachable here) and Delfino's `https://delfino.cr/asamblea/congresistas/<slug>` pages (works), which give party, province and term. The register's seat chart for the Asamblea is in `data/costa-rica/seats.csv` / `bodies.csv`.

## 4. Other official records

- Departamento de Estudios, Referencias y Servicios Técnicos reports (`AL-DEST-IEC-...` economic, `AL-DEST-IJU-...` legal): staff analysis, no supporters. Delfino links them as "Criterio Servicios Técnicos".
- Consultation replies (Hacienda, Contraloría, MIDEPLAN): filed in the SIL expediente; not found online.
- Contraloría's 2005 evaluation of the 2002 Ley de Contingencia Fiscal (DFOE-IP-15-2005) is the precedent 21.883 cites; not read.
- Sala Constitucional rulings: none on either bill.

## 5. Access notes

- Test order: (1) Delfino bill page for status, signatory and SIL PDFs; (2) the PDFs themselves (text PDFs, pypdf works, a few split words); (3) `asamblea.go.cr` in curl and Chrome, in case it answers; (4) Wayback (`web.archive.org/cdx/search/cdx?url=asamblea.go.cr/Centro_de_Informacion/Consultas_SIL/*`) for SIL copies, which carry no list data; (5) abc.fi.cr bulletins and press for the procedure, then look for the documents they name.
- Wayback was down for part of 10 December 2026 ("Temporarily Offline"); it came back later the same day.
- Language: Spanish. All documents found were text PDFs.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-12-10 | R006 | 22.113 texto base (29 July 2020, 13 pp.); 21.883 texto base (26 March 2020, 18 pp.); Servicios Técnicos informe económico AL-DEST-IEC-032-2021 on 21.883 (6 Sept 2021, 25 pp.) | Documents M0001-M0009. No new rows: each bill has one signer, both already in the register (A0001, A0003); the ST report names no supporters | Hacendarios minutes 2020-2022 on both bills, both subcommittee reports, the 22.113 rejection and any dictamen, consultation replies, plenary actas (none known) |

## 7. Known gaps and next steps

1. Reach SIL (another network, or ask the maintainer) and read, for both bills, the Trámites, Dictámenes and Acuerdos tabs, then the Hacendarios actas from August 2021 on: the subcommittee reports and the vote that rejected 22.113. A favourable minority dictamen or members speaking for the levy in committee would give new rows.
2. Check Delfino's vote coverage for 2020-2022 to confirm neither bill reached a plenary vote.
3. Look for later Costa Rican bills on wealth (2022-2026 and 2026-2030 terms) with the search terms above; none was found in R001-R004.
