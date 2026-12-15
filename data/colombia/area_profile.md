# Colombia: preliminary profile

This is an incomplete seed. National research has begun; regional and local coverage remains unsearched. Colombia uses Spanish. Search terms include impuesto al patrimonio, impuesto a la riqueza and grandes fortunas.

The [2022 tax-reform bill](https://www.camara.gov.co/reforma-tributaria-1769/) identifies José Antonio Ocampo as its author; [his August 2022 presentation](https://www.ugpp.gov.co/sites/default/files/Normas/Presentacion-Reforma-Tributaria-2022.pdf) proposes a permanent wealth tax. A [joint Oxfam Colombia and Dejusticia report](https://dialnet.unirioja.es/descarga/libro/1020592.pdf), dated December 2025, recommends strengthening the tax.

[DANE DIVIPOLA](https://www.dane.gov.co/index.php/sistema-estadistico-nacional-sen/normas-y-estandares/nomenclaturas-y-clasificaciones/nomenclaturas/codificacion-de-la-division-politica-administrativa-de-colombia-divipola) supplies official department and municipal codes; its [municipal dataset](https://www.datos.gov.co/Mapas-Nacionales/DIVIPOLA-C-digos-municipios/gdxc-w37w) remains to be imported. The bulk endpoint was inaccessible in R001; R002 obtained the register and an openly licensed map, as described below.

Next: import the full local register and an openly licensed matching map; inspect congressional bill texts and individual sponsorships; sample parties, unions, economists, media, business and local bodies. Continue expanding coverage and checking each new quotation and individual.

## Geography update (R002)

The register uses DANE’s 2024 DIVIPOLA dataset: 33 department-level units and 1,122 local units, including non-municipalized areas. The map uses [OCHA HDX 2020 boundaries](https://data.humdata.org/dataset/cod-ab-col), CC BY-IGO, derived from DANE MGN. It has 1,121 matching local shapes; current code 27493 has no shape and obsolete code 94663 was omitted. Boundaries are simplified and projected. Regional and local research remains pending.

## Legislative lead (R003)

A [13 May 2020 Senate proposal](https://www.senado.gov.co/index.php/el-senado/noticias/1170-ampliar-impuesto-al-patrimonio-proponen-mas-de-50-senadores) calls for increasing the existing wealth tax and lists 23 named signatories. All 23 named signatories have been entered under harvest H0001. A broader bill and signatory list requires separate examination. Party affiliations on those entries describe the 2020 proposal, not necessarily present affiliation.

## Bill 070/2020 (R004)

The [official first-debate report](https://www.camara.gov.co/wp-content/uploads/2025/10/proyectos-ley/publicaciones/proyecto-34324/ponencia_para_primer_debate_definitiva_pl_070_de_2020_camara_0-647c6e65.pdf) lists the bill’s authors and describes its permanent wealth tax. Existing signatories were deduplicated; newly added representatives need constituency and party refinement. Searches for unions and Bogotá local bodies did not yield individually qualifying sources in this pass.

## Party policies and constituency refinement (R005)

A [2021 Comunes legislative report](https://sidn.ramajudicial.gov.co/SIDN/PUBLICACIONES%20PERIODICAS/TEXTO%20COMPLETO%20Y%20TABLAS%20DE%20CONTENIDO/GACETA%20DEL%20CONGRESO/GACETA%20DEL%20CONGRESO%202021/GC%201061%20DE%202021.PDF) sets out a progressive wealth-tax proposal. A [contemporary report](https://www.infobae.com/america/colombia/2021/04/27/iva-a-los-mas-ricos-partido-alianza-verde-presento-su-propuesta-de-reforma-tributaria/) describes Alianza Verde’s personal and corporate wealth-tax proposal. Chamber sources identified nine representatives’ historical constituencies. Several others still require verification.

## Economists and a changed position (R006)

[Leopoldo Fergusson and Marc Hofstetter](https://www.uniandes.edu.co/es/noticias/economia-y-negocios/los-impuestos-en-colombia-que-como-cuanto-y-cuando-reformarlos) proposed progressive wealth-tax rates in 2022. ANDI president Bruce Mac Master supported a temporary tax in 2021 but [later supported its elimination](https://www.infobae.com/colombia/2026/08/08/presidente-de-la-andi-califico-como-positiva-la-decision-de-abelardo-de-la-espriella-de-eliminar-el-impuesto-al-patrimonio/); both statements are recorded so he does not appear as a current supporter.

## Parties and seats (R007)

Parties for nine senators of the 2018-2022 term come from the [Senate's 13 May 2020 article](https://www.senado.gov.co/index.php/el-senado/noticias/1170-ampliar-impuesto-al-patrimonio-proponen-mas-de-50-senadores) listing the signatories with their parties. Mauricio Toro's Bogotá seat and Alianza Verde party come from the Universidad del Rosario's congressional directory. The FARC party was renamed Comunes in 2021; the register uses Comunes throughout.

Senators and the special Indigenous seat are elected nationally, so they stay at the country root; `validate` warns about this, and the warning is expected here. Representatives for a department sit in that department. `positions.csv` records every legislator's office and term from the source that names it; none is marked `current=y` because the sitting list has not been read yet, so the Seats tab is not built.

Quote check (R007): all 65 evidence rows were found on their source pages by `checkquotes`; the 50 politician rows quote the source's own roster entry, so the quotes are short.

## Resources pass (1 November 2026)

Listed on the Resources page after reading each document: Ley 2277 de 2022 (articles 35 to 37, from the Senate's text page), the first-debate report on Bill 070 de 2020 Cámara (camara.gov.co refuses connections, so the Wayback copy was read), the positive report on Bill 066 de 2021 Cámara (Gaceta del Congreso 1634), the Institute for Policy Studies brief of August 2022, CELAG's regional estimate of June 2020 and the Uniandes *Nota Macroeconómica* 43 (read from the faculty's summary page; the PDF is in its repository, which returned a page and not the file). No poll on a wealth tax was found in searches in Spanish for Invamer, Guarumo, Datexco, Cifras y Conceptos and Oxfam.

Bills 070/2020 and 066/2021 are marked `lapsed` on an inference: the pages read show a report asking to archive the first and a positive report on the second, and not what happened next. Check SILEG/Congreso Visible for their outcome.

Leads not yet listed:
- The Oxfam Colombia and Dejusticia report of December 2025 (already evidence rows) was read, but wealth tax is one recommendation among many, so it is left out.
- José Antonio Ocampo's August 2022 presentation of the reform (UGPP): the wealth tax is one row of a table, not listed.
- Oxfam's *La ley del más rico* (January 2023): its Colombia proposal (2% / 3% above USD 50 million / 5%, USD 2.8 billion) is in a Latin America supplement that could not be opened; the global report page does not mention Colombia.
- The Senate proposition of 13 May 2020 (more than 50 senators) is a motion calling for the wealth tax to be raised, with no bill number or rates: left out.
- Proposals of 2026 to abolish the wealth tax (President De la Espriella) and the Constitutional Court ruling on articles 36 and 37 (Comunicado 42 of 2024): not read.

## Widening pass (R011, 7 November 2026)

**What was added:** 33 supporters and 53 evidence rows (46 grade A, 6 B, 1 C). The bulk are the 2020 Senate signers: the Senate's page lists 50 senators under "Firman" in two paragraphs, and the register had the first 23, so the remaining 27 were completed (15 new people and a signature row for the 12 already present as authors of Bill 070/2020). A second official list, the authors of Proyecto de Ley 310 de 2020 Senado (renta básica de emergencia, 53 senators, filed 27 May 2020), gave six more senators; its motives, written in the signatories' name, pledge a structural reform with a progressive wealth tax on net wealth from COP 2,000 million (Gaceta 257 of 2020). The authors of Bills 070/2020 (41) and 066/2021 were already all present.

**2026 debate:** Statements from August to November 2026 against abolishing the wealth tax or against Bill 477 de 2026 (softening it and ending it in 2030): Osorio, Palma, Petro and Ocampo (grade A, explicit), Carrascal (A), and Cepeda, Omaña, Ahumada and Flórez (B, they criticise the easing in their own quoted words but do not say "keep the tax"), and Ariel Ávila (C, a journalist's paraphrase). Germán Ávila is entered at B for filing the Petro government's last reform bill (Proyecto 004/2026 Cámara), whose text was not opened. Economists and legal scholars added: Luis Jorge Garay and Jorge Enrique Espitia (Sur, 2018 to 2021), Rodrigo Uprimny and Juan Sebastián Ceballos (La Silla Vacía column of 27 August 2024). Oxfam Colombia's January 2025 recommendation of a tax on undeclared offshore wealth is entered as a partial wealth tax; Dejusticia's intervention in sentence C-395 of 2024 is entered at B.

**Seats:** `skill/scripts/seats.py data/colombia` was run on 7 November 2026. The chambers come from the Senate's own list of senators (senado.gov.co, 102 named, one seat shown as Vacant) and the Cámara's own page (camara.gov.co/representantes, 181 named, two Vacant), so the party structure in `seats.csv` is the official one of that date. 16 supporters now sit and light a seat: 14 of 103 in the Senate and 2 of 183 in the Cámara. Matches are by name only (the registers use short names); every sitting match was read for plausibility. Other sitting members had no evidence of their own and are not lit; unlit seats mean nothing found, never opposition.

**Not added, on purpose:** members who only voted for or reported Ley 2277 de 2022 as a package (the roll calls on articles 35 to 37 were not found); members whose quoted words in the 2026 debate do not mention the wealth tax (Alejandro Ocampo, Bolívar, Mondragón, Erazo, a Bogotá councillor); the universities that intervened in C-395/24 (narrated by the Court only). See `exclusions.csv` and `leads.csv` for the reasons and for the open leads.

**Checks:** `checkquotes` found all 53 quotes on their pages (no row skipped; the six renta básica rows quote the author list on the Legibus record, and the wealth-tax pledge in Gaceta 257 was read in its PDF). Wikidata IDs came from `match_wikidata.py`; three of its 17 new matches were removed after reading the Wikidata entries (one was a minister who died in 1984, two had no usable description).


## Review corrections

E00121-E00126 (signed a basic-income bill whose motives, not its text, pledge a wealth tax) regraded A to B; E00103 (position implied) B to C; E00109 (tax on undeclared offshore wealth only) A to C; Ariel Avila removed (journalist paraphrase only, position implied), now an exclusion.

## Follow-up pass (R012, 7 November 2026)

- **Ley 2277 votes and ponentes:** the first note here (block votes only) was wrong; see the next section for the named vote that was then found in Gaceta 121 of 2023.
- **Unions:** El Tiempo (report of 2 November 2026 on the CUT strike call of 19 November) says the CUT questions the phase-out of the wealth tax; added for the CUT at grade B (the paper's report, not the union's words). Fabio Arias's own quoted words do not mention the tax. No CGT, CTC, CEDE, Universidad Nacional or Cepal statement was found.
- **Parties:** Édgar Díaz Contreras, Cambio Radical (Universidad del Rosario's 2018-2022 directory); Édgar Palacio Mizrahi, Colombia Justa Libres (Las2orillas, 21 April 2022); Edwin Palma, Partido del Trabajo de Colombia (La Silla Vacía, 18 March 2025). No page stating a party for Germán Ávila Plazas was found, so it stays blank.
- **Bills:** Proyecto 310 de 2020 Senado (renta básica): Blu Radio reported on 20 June 2020 that the last day of sessions ended with its archive, so it is listed as lapsed in `resources.json`; the Senate's tracking page was not read. Proyecto 004 de 2026 Cámara is on the Cámara's site (signed by Minister Germán Ávila Plazas, wealth-tax threshold cut to 40,000 UVT); press describes it as still in trámite, so it is listed as pending without a committee record. Ávila's row was upgraded to A on the signed bill.

## Ley 2277: the named vote on the wealth-tax article (R013, 8 November 2026)

**Record:** Gaceta del Congreso 121 of 7 March 2023 (https://apicongresovisible.uniandes.edu.co/uploads/proyecto-ley/12558/1380/22%2C%201387/22%2C%20121/23.pdf), the Senate plenary acta of 2 November 2022, pp. 107-108. The plenary took a named electronic vote on the proposal of Senator Miguel Uribe Turbay and Paloma Valencia to delete article 31 of the bill (the permanent wealth tax on individuals, arts. 35-37 of Ley 2277). The Secretariat reported Sí 18, No 68 (the Gaceta prints 18 and 66 names). The proposal failed. The presiding Senator (Roy Barreras) and the ponente (Clara López Obregón) asked for No. Each of the 66 senators printed under "Por el No" has a grade A `vote` row quoting their own entry on the list (never the result line); Piedad Córdoba, one of the 66, died in 2024 and is in `exclusions.csv`, so 65 are in the register (23 already there, 42 new). Parties of the new ones are the lists they were elected on in 2022 (Wikipedia's list of the 2022-2026 Senate, from the CNE results), not checked against the Senate roster; those who still sit take their party from the 2026 Senate list through the Seats tab.

**Retraction:** Juan Felipe Lemos (signer of the 2020 proposal) is printed under "Por el Sí", so he has a `retracted` row dated 2 November 2022 and leaves the site. The other 17 "Sí" names (Centro Democrático, Cambio Radical, Liberal, Conservador, U and one Nos Une Colombia senator) are opponents and are not in the register.

**Speeches in the same acta (own words):** Clara López Obregón (p. 107, A), Wilson Arias (pp. 70-71, A), Ana Carolina Espitia Jerez (pp. 38-39, B, the passage speaks of "el patrimonio" only by context).

**Not used:** the Cámara plenary (Gaceta 175/2023) voted articles 5, 6, 31, 69 and 70 as one block (136 Sí, 35 No), so no member's vote is article-specific; its speeches that mention the tax are against it (Uscátegui, Manzur). The committee record (Gaceta 1616/2022) has no article-specific vote on it. Nobody in the register is added from them.

**Checks:** the 65 vote rows and 3 speeches were checked with `checkquotes` against the PDF (69 of 69 found). Death check by Wikidata where the person has an entry; people without one were not found to have died, but no obituary search was made for each. Sandra Ramírez Lobo Silva on the list is the register's Criselda Lobo (same person, merged).

## DIAN figures and the repeal vote (R016, 5 December 2026)

- **Payers:** DIAN's wealth-tax workbooks (Form 420) count 32,118 returns for tax year 2023, 32,397 for 2024 and 34,229 for 2025. The 32,397 in bill 004's explanatory statement (p. 21) matches. A return is not always a payment: 2,164 returns for 2025 fall below 72,000 UVT of adjusted net wealth and declare no tax.
- **Returns and cash differ:** tax declared for 2025 is COP 1.218 trillion (1.220 balance due); cash collected during 2025 is COP 1.240 trillion (annual revenue series), 0.42% of DIAN's gross total.
- **El Tiempo's 29,033 legal entities and 275 individuals:** no DIAN table splitting by person type was found. The labels look swapped: domestic companies are not subject to the permanent tax, and La República (2 December 2026) gives 29,244 individuals and 231 legal entities as having made payments in 2025. Neither figure is used.
- **Bill 477:** approved on first debate on 3 and 4 December 2026 with a repeal from 2027 (Actualícese, El Espectador). Not law.
- **Bill 004:** the Cámara page read on 5 December still shows it in committee with a negative report. Its rates, 105,332 filers and COP 1.9 trillion for 2027 match the bill PDF.
- **Poll:** searches in Spanish for Invamer, Cifras y Conceptos and Oxfam Colombia found no wealth-tax poll.
- **Germán Ávila's party:** search results mention an M-19 past and a former Polo post; the Cambio profile returned 403 and no page read states a current party, so it stays blank. No CUT statement of its own on the tax was found.
- **documents.csv:** started with the documents identifiable from earlier runs and this one. It is not the full list of the 24 gazette PDFs of R013, whose URLs were not recorded.

## Full read of the official record (R018, 10 December 2026)

The records guide is `skill/references/records/colombia.md`, and every document read is logged in `documents.csv` (M0001-M0046). All 24 files listed for Ley 2277 on Congreso Visible were read by full-text search for the tax, speakers and votes. There are no new vote rows: every other vote touching the wealth-tax articles was a block, and no Representative spoke for the tax in the Cámara plenary. Minister Ocampo praised the tax by name in the Cámara conciliation session (Gaceta 1739 of 2022).

Rows from favourable reports:
- PL 070/2020: Carreño signed alone; the other five rapporteurs asked for the bill to be archived. It was archived on 28 April 2021.
- PL 066/2021: Carreño and Miranda signed, to match Racero's existing row.
- S310/2020: Marulanda, Hoyos and Bolívar signed, at B. The bill was archived on 20 June 2020 at the end of the legislature.

The 2026 repeal: two alternative reports on bill 477/2026 keep the wealth tax against the majority report's repeal from 2027.
- Johana Osorio, Andrea Camila Vargas de la Hoz and Santiago Osorio Marín would widen it.
- Catherine Juvinao would keep it through 2030.

The committee acta of the 3-4 December vote is not yet published. PL 004/2026 is still pending first debate, with a report asking for it to be archived (Gaceta 1721 of 2026). The CUT's own declaration of September 2026 criticises the elimination (B). Germán Ávila's party stays blank: no current party was found.

## Plenary stage (checked 15 December 2026)

- The majority report for the two plenaries on bill 477/2026 was signed on 14 December; the debate was due from 15 December (El Espectador, La República). Representative Jhon Edgar Pérez said it carries the text the committees passed, which repeals the wealth tax from 2027. The report itself was not read (the PDF is over 10 MB). No alternative report for the plenaries was found, and no plenary had voted early on 15 December.
- Next: check the Senate and Chamber votes, any conciliation and the sanction.
