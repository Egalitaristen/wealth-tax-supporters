# Area profile — Spain

First written 2026-10-21 (run R001). Seed pass, national level only. Lines marked *[verify]* come from a search summary or a secondary page and were not checked against the primary document.

## 1. Scope
- Area: Spain (Reino de España); unitary state with 17 autonomous communities and 2 autonomous cities. The communities run the Impuesto sobre el Patrimonio (ceded tax) and have their own rules; Navarre and the Basque provinces have their own tax regimes *[verify]*.
- Depth: **Seed** (SKILL.md 6.1). National level (Cortes, government, parties, unions, NGOs, tax professionals). The register holds the root, the Cortes Generales, the 19 communities (ISO 3166-2:ES codes) and the 52 provinces and autonomous cities (INE codes), and the 8,132 municipios (INE, 1 Jan 2026), which are the map tier. Deputies sit in the province they were elected for (Wikidata P768); three whose seat was not found stay at "Spain".
- Languages to search in: Spanish (main), Catalan, Basque, Galician, English. Only Spanish and English were used in R001.
- Date of first run: 2026-10-21.

## 2. Wealth tax history and live proposals (2010 onwards)
- The Impuesto sobre el Patrimonio dates from the Moncloa Pacts of 1977 and became permanent in 1991 ([Oxfam Intermón report, 2026](https://www.oxfamintermon.org/hubfs/Oxfam-Website/oi-informes/impuesto-patrimonio-siglo-XXI.pdf)). It is ceded to the communities, and several of them rebate it fully; Madrid and Andalusia charge nothing in practice *[verify, from search summaries]*.
- 7 June 2022: the Congreso rejected taking into consideration the Unidas Podemos bill for a state tax on fortunes over EUR 10m, complementing the wealth tax (58 yes, 277 no, 4 abstentions; roll call in [vote file](https://www.congreso.es/webpublica/opendata/votaciones/Leg14/Sesion184/20220607/Votacion001/VOT_20230302184833.xml); bill text [BOCG 235-1](https://www.congreso.es/public_oficiales/L14/CONG/BOCG/B/BOCG-14-B-235-1.PDF)). The PSOE voted no.
- 29 September 2022: Finance Minister María Jesús Montero announced the Impuesto Temporal de Solidaridad de las Grandes Fortunas ([PwC note](https://periscopiofiscalylegal.pwc.es/analisis-de-las-nuevas-medidas-fiscales-ii-impuesto-de-solidaridad-a-las-grandes-fortunas/)).
- 27 December 2022: [Ley 38/2022](https://www.boe.es/buscar/act.php?id=BOE-A-2022-22684) created it, as a state tax complementing the wealth tax on net wealth above EUR 3m, with rates of 1.7%, 2.1% and 3.5% ([Valencia Plaza](https://valenciaplaza.com/valenciaplaza/sumar-plantea-subir-el-irpf-a-rentas-de-mas-de-120000-euros-y-un-tipo-minimo-del-15-en-sociedades)). It entered the Congreso as an amendment by the PSOE and Unidas Podemos groups to a bill on bank and energy levies; the Congreso voted on it on 24 Nov 2022 (session 218) and the Senate on 21 Dec 2022 *[verify]*.
- Extension: Real Decreto-ley 8/2023 prolonged it, and the Congreso convalidated that decree on 10 Jan 2024 *[verify]*. The Constitutional Court upheld the tax (STC 149/2023) *[verify]*. Gestha reports EUR 623m collected for 2023, most of it in Madrid *[verify]*.
- 2023: Sumar's election programme proposes making it permanent with rates of at least 4% ([Valencia Plaza](https://valenciaplaza.com/valenciaplaza/sumar-plantea-subir-el-irpf-a-rentas-de-mas-de-120000-euros-y-un-tipo-minimo-del-15-en-sociedades)).
- 2025-2026: the Government pushes international taxation of large fortunes (Spain-Brazil paper at the UN financing conference in Seville, 1 July 2025: [El Salto](https://www.elsaltodiario.com/fiscalidad/espana-brasil-unen-proponer-mayores-impuestos-superricos-onu-sevilla)); Minister Bustinduy met Gabriel Zucman on 6 Feb 2026 to study a 2% tax above EUR 100m ([ministry release](https://www.dsca.gob.es/es/comunicacion/notas-prensa/bustinduy-se-reune-zucman-estudiar-como-funcionaria-su-impuesto)); Sánchez spoke for a global tax on wealth on 20 Feb 2026 ([Europa Press via Bolsamanía](https://www.bolsamania.com/noticias/economia/economia--sanchez-critica-los-regalos-fiscales-de-las-ccaa-a-las-elites-los-que-mas-tienen-deben-contribuir-mas--21774918.html)).
- Opposition (not recorded as actors): the PP and Vox; the Consejo General de Economistas and its REAF argue against making it permanent (`exclusions.csv`).
- Polls: two listed in the resources pass of 1 November 2026 (see its section).

## 3. Legislatures and where their records are
- **Congreso de los Diputados.** Roll calls with every deputy's vote are open data: list the votes of a day with `https://www.congreso.es/es/opendata/votaciones?p_p_id=votaciones&p_p_lifecycle=0&p_p_state=normal&p_p_mode=view&targetLegislatura=XIV&currentLegislatura=XV&targetDate=07%2F06%2F2022` (legislature in Roman numerals, date as dd/mm/yyyy); each vote has `.json`, `.xml` and `.pdf` files under `/webpublica/opendata/votaciones/Leg<n>/Sesion<n>/<yyyymmdd>/Votacion<nnn>/`. The XML (ISO-8859-1) holds the accents as plain text, so quotes taken from it can be checked; the JSON escapes them as `\uXXXX`.
- Bills and motions: BOCG PDFs at `congreso.es/public_oficiales/L14/CONG/BOCG/B/BOCG-14-B-<n>-1.PDF` (series B: proposiciones de ley, with the spokesperson's signature).
- Member register with party: `congreso.es/es/opendata/diputados` lists only the current deputies in `DiputadosActivos`; the other files carry names and legislatures. Party and the alive check came from Wikidata.
- **Senado:** not opened. **Parliaments of the communities:** not opened.

## 4. Parties
- Left of the PSOE: Podemos, Izquierda Unida, Sumar, Catalunya en Comú, Más País, Compromís, BNG, Galicia en Común; nationalists ERC, EH Bildu and the CUP. In the 2022 vote, 33 of the 58 yes votes came from Unidas Podemos, 13 from ERC, 5 from EH Bildu, 4 from Plural and 3 from Mixto.
- The PSOE opposed the 2022 Podemos bill and then enacted its own temporary tax three months later.
- In the database (R002): Sumar, PSOE (via press reports of their 2023 programmes), Podemos and the Unidas Podemos group (via the 2022 bill), and ERC, EH Bildu, Más País, CUP, Compromís and BNG (via a press report of the joint proposal of 17 Feb 2022, grade B). No programme PDF has been read yet.

## 5. Government below national level
- 17 autonomous communities (parliament, government) and 2 autonomous cities; 50 provinces; about 8,100 municipalities. The communities set rebates and scales for the wealth tax, so regional governments and parliaments matter more than councils here. Catalonia kept its 2022 wealth-tax scale (top rate 3.48% above EUR 20m) by Decree-law 10/2024 of 26 Nov 2024, convalidated by the Parlament on 11 Dec 2024 (text via [INAP](https://laadministracionaldia.inap.es/noticia.asp?id=1250026), DOGC original not opened).

## 6. Sources
- Congreso open data and BOCG; BOE; PwC Tax & Legal; Oxfam Intermón; Gestha; elDiario.es and Europa Press for the unions; Moncloa; Ministry of Social Rights; Maldita.es; Wikidata for party and death dates.

## 7. Blocked or hard to read
- Nothing blocked in R001. The news sites used were read with a plain client. Google-style search summaries were used only to find leads.

## 8. Map
- None. A map needs official codes: INE codes for communities and provinces, or the IGN/CNIG boundaries. Check the licence before downloading (SKILL.md section 5, map licence rule). Decide the tier first: provinces (50) or municipalities (about 8,100).

## 9. Run log
- R001 (2026-10-21): seed. 70 actors, 74 evidence rows (58 deputies from one roll call, plus parties, a parliament, ministers, former prime ministers, Oxfam Intermón, Gestha and the two big unions). All rows `verified=n`; `checkquotes` found every quote on its page.

- R002 (2026-10-21): gap-filling. +14 actors, +18 evidence rows (92 in all). The Club de Madrid letter was re-read in the original: it asks for a global deal and a minimum on billionaires' income, so the two Spanish signatories went from A to C. The Congreso blocked the vote scanner with HTTP 403 after about 10,000 requests; every Congreso item below is still open. The Senate site also answered 403.
- R003 (2026-10-21): broader search terms. +10 actors, +11 evidence rows (103 in all). Found the Madrid PSOE-Más Madrid motion, Izquierda Unida's 2025 fiscal plan, Economistas Frente a la Crisis, two tax-justice coalitions, the Economy Minister's G20 stance and an economist from 2011. Still no journalist, wealthy individual, business figure, faith body or cultural figure; searches for them returned only opponents or foreign cases. The Congreso still returned 403.
- R004 (2026-10-21): excluded opponent outlets from searches and followed organisation networks. +19 actors, +31 rows (134 in all, 113 actors). Key finds: the Plataforma por la Justicia Fiscal (19 member bodies; its proposals page backs a redistributive wealth tax), Oxfam Intermón's May 2026 report (a 3% minimum tax above EUR 50m) and its 25 May 2026 event where the finance-committee spokespeople of PSOE, Sumar and the PP all spoke for a Zucman-style tax, Sumar's Sept 2026 bill, Attac and Economistas Frente a la Crisis. Spain votes on 29 Nov 2026, so party programmes are due. Still no journalist, wealthy individual or business figure. The Congreso was still blocked.
- R005 (2026-10-21): the Wealth Cap Project and the authors of its Spanish report (Marina Alcázar, Olga Cantó, Francisco García-Rodríguez) were added, on the project lead's ruling that a wealth cap is a 100% levy above a threshold and counts. The earlier exclusion was removed.
- R006 (2026-10-21): more leads followed. The Catalan Parlament backed a Zucman-style 2% reform in Oct 2026 on a proposal of the Comuns; EH Bildu proposed a 3.5% band above EUR 11m in the Basque Juntas Generales (Nov 2023); a press report lists the ten groups that voted for Ley 38/2022 (Junts and Coalición Canaria added as parties); the Economy and Finance ministers signed a 2024 open letter on taxing the super-rich; the Wealth Cap Project advisers and an EFC limitarian author were added.
- R007 (2026-10-21): foral bodies of Navarre and the Basque Country (their own versions of the large-fortunes tax), the European Citizens' Initiative "Tax the Rich" backers (CECU, Economistas sin Fronteras, a Catalan platform) and the Finance Minister. The Congreso open data has no vote on the whole of Ley 38/2022, so the 186 yes-voters cannot be listed by name from it.
- R008 (2026-10-21): the Spanish backers of the "Tax the Rich" citizens' initiative (ActionAid, Attac, CCOO, Ecologistas en Acción, the Madrid platform, the Madrid NGO network), one journalist (Yago Álvarez Barba, El Salto, grade C) and Gimeno's infoLibre interview. No wealthy individual or business figure supports a wealth tax in the sources found; Juan Roig and others who defend paying taxes are in `exclusions.csv`.

## 10. Plan for the next runs (by expected yield)
0. **Retry the Congreso first**, slowly (at most 2 requests a second, one thread). Open BOCG-15-B-53-1 and -65-1 (Podemos bills of 2024 in the Grupo Mixto; a press result says the first is a large-fortunes bill) and read the signatories; then the roll call of 17 Feb 2022 (H0007).
1. **Congreso roll calls, then the XV legislature (2023-2026).** Scan the votes of 24 Nov 2022 (final vote on Ley 38/2022; session 218 holds 39 amendment votes and a technical correction, the dictamen vote was not found), 10 Jan 2024 (decree extending the tax; omnibus, so weak) and any vote on Sumar, Podemos, ERC or Bildu bills and motions since 2023. Write a small scanner like the one in R001 only if the sample finds votes (it runs one request per vote file). Expect 50 to 150 more deputies, including PSOE deputies who voted for the tax itself (H0002, H0004, H0005).
2. **Party programmes and motions:** Podemos, Izquierda Unida, Sumar (read the programme PDF to upgrade), Más Madrid, ERC, EH Bildu, BNG, CUP, Compromís, Catalunya en Comú, and the PSOE (2023 programme; its congress resolutions). About 10 organisations, mostly grade A from primary documents.
3. **Unions, NGOs, tax professionals, think tanks:** CCOO and UGT primary pages (the 2019 rows rest on a news report), Economistas sin Fronteras, Attac España, Alianza Española contra la Pobreza, Fundación Alternativas, Fundación 1º de Mayo, Gestha reports, Tax Justice groups; Oxfam Intermón leaders.
4. **Economists and academics:** the Comisión de expertos on tax reform (2022 white paper, authors), Spanish economists in the EU Tax Observatory orbit, signatories of letters for the G20 billionaire tax; Spanish public finance professors who have written for the wealth tax.
5. **Club de Madrid letter (H0006):** open the primary letter and add other Spanish signatories if any.
6. **Regional:** Catalonia (decree-law 10/2024 and the Parlament), Asturias, Valencia, Navarre, the Basque provinces and the Canary Islands; then sample Barcelona and Madrid city councils. The communities decide the rate, so expect motions in their parliaments.
7. **Media:** opinion columns and editorials (elDiario.es, Público, La Marea, El Salto).
8. **Wealthy individuals and business:** none found; the Spanish names on the 2020 Millionaires for Humanity letter were removed as false (`exclusions.csv`). Check Patriotic Millionaires and Proud to Pay More for Spanish signatories.
9. **Map and register:** pick the tier, check the licence, load provinces or municipalities with INE codes.

## Resources pass (1 November 2026)

Listed on the Resources page after reading each document: the Podemos bill of 2022 (BOCG 235-1, with the Pleno's rejection in 235-2), the Podemos bill of January 2024 (BOCG 53-1), Sumar's bill of September 2026 for a 3% levy above EUR 50 million (BOCG 361-1), the Álava Norma Foral 23/2023, the Wealth Cap Project and Oxfam Intermón reports of 2026, Fedea's note of November 2022 and the Libro Blanco of March 2022; and two polls, read from the pages that publish them (elDiario.es for its own Simple Lógica poll of August 2022; Oxfam Intermón's release of the Glocalities poll for Millionaires for Humanity, April 2021). Ley 38/2022 was already listed. Polls: the registers' earlier line "none found" no longer holds.

Marked `lapsed` on an inference, not on a parliament page: the Cortes were dissolved on 6 October 2026, and the pages read show only that the Mesa admitted bills 122/000045 and 122/000303 for processing. Check the Congreso's initiative pages (congreso.es refuses scripts) once the new legislature meets.

Leads not yet listed:
- The 40dB poll for Oxfam Intermón (April 2024, about 4,000 online interviews): 62.1% say large fortunes pay too little tax. This is not a question on a wealth tax, so it is left out; the Oxfam release was not found.
- CIS 2026 survey on tax fairness (77.2% say the richest do not pay their share), known only from Xataka; also not a wealth-tax question.
- The Catalan Decreto ley 10/2024 and the Parlament resolution 30/XV, the Gipuzkoa and Bizkaia norma forales on the solidarity tax, and Navarre's 2023 levy on large fortunes: evidence rows exist but the original texts were not read in this pass.
- Sumar's May 2026 bill for a tax on large inheritances and gifts (BOCG 335-1) was read and left out: inheritance tax only.
- AIReF's revenue estimates for the solidarity tax (2022) and the Economistas Frente a la Crisis manifestos: known from press summaries only.

Cosponsor check (1 November 2026): bills 122/000213 and 122/000045 were read in full from the BOCG (Wayback copies); their signatories are all linked. The signatories of Sumar's bill 122/000303 (BOCG 361-1) could not be read: congreso.es refuses scripts, the PDF opens as a download in the browser and the Wayback Machine holds no copy. The three people linked came from the earlier pass.

## R012 update (7 November 2026)

Frente Amplio published a proposal for an annual tax on net wealth on 5 November 2026: 2% above EUR 1 million and 3% from EUR 50 million, with credit for existing wealth taxes ([coalition proposal](https://frenteamplio.info/noticias/frente-amplio-propone-subir-impuestos-grandes-fortunas-empresas-mejorar-servicios/)). Its candidate Ada Colau presented it. The Catalan Parliament’s [11 December 2024 debate](https://www.parlament.cat/document/trancripcio/425833420.pdf) identifies named speakers who defended the existing tax; the [parliament’s report](https://www.parlament.cat/web/actualitat/noticies/index.html?p_format=D&p_id=272034512) gives group totals, not individual votes. Searches in Spanish and Catalan; no local sweep. H0002–H0005 remain queued: the full 2022 law is an omnibus and cannot establish individual support for the wealth-tax amendment. Next: targeted amendment vote records and additional regional debate speakers, then primary union positions.

## R013 update (7 November 2026)

A Basque-language search found [ELA’s 2025 budget analysis](https://www.ela.eus/eu/albisteak/elak-aurkeztutako-aurrekontuen-azterketak-egiaztatu-du-pradalesen-politika-urkullurena-bezalakoa-dela/aurrekontuak-2025-1.pdf), which proposes doubling wealth-tax rates, and EH Bildu sources identifying specific supporters in Gipuzkoa and Navarre. A Madrid report identifies the deputy defending a 2023 wealth-tax motion. The [Constitutional Court judgment](https://www.boe.es/buscar/doc.php?id=BOE-A-2023-25631) identifies amendment 99 as introduced in the committee report before the plenary; [session 218 vote 24](https://www.congreso.es/webpublica/opendata/votaciones/Leg14/Sesion218/20221124/Votacion024/VOT_20230302163222.pdf) concerns amendments 69, 70, 79 and 83, not amendment 99. No voters were inferred from the omnibus final vote. Searches used Basque, Spanish and Catalan; regional coverage remains partial and no local sweep was performed.

## R014 update (7 November 2026)

The [Catalan Parliament’s 24 January 2013 transcript](https://www.parlament.cat/document/dspcp/57793.pdf) records individual positions on validation of Decree-law 7/2012, which lowered the wealth-tax exemption and increased rates. Four speakers were added individually, including a supporter who described the measure as reluctant and reversible. Primary union reports were added for [UGT](https://www.ugt.es/sites/default/files/220930_comentarios_medidas_fiscales_gobierno_29-09-22.pdf) and [CCOO](https://docpublicos.ccoo.es/cendoc/070271ValoracionRDLey8_2023yRDL7_2023.pdf). A LAB union page timed out and remains an open lead, not evidence. Searches used Spanish and Catalan. Local areas remain unswept.

## R015 update (7 November 2026)

Galician-language research identified the four signers of a [27 September 2022 BNG parliamentary motion](https://www.parlamentodegalicia.es/sitios/web/BibliotecaBoletinsOficiais/B110390_1.pdf) calling for a wealth-tax increase with a EUR 300,000 exemption (excluding the primary home). The motion also contains other fiscal measures; no vote on a broader package was used as evidence. The [2023 parliamentary debate](https://www.parlamentodegalicia.es/sitios/web/BibliotecaDiarioSesions/D110153.pdf) identifies a further speaker, and the [2024 BNG programme](https://www.bng.gal/media/bnggaliza/files/2024/01/24/24_bng_galegas_programa_goberno.pdf) supplies primary party evidence. One Catalan signed op-ed was also added. LAB’s source timed out again and remains open. Searches used Galician, Catalan and Spanish; local areas remain unswept.

## R016 update (7 November 2026)

A [December 2023 Ipar Hegoa report](https://www.iparhegoa.eus/wp-content/uploads/2023/12/Ikusmiran15_2023_12_CAS.pdf) reproduces LAB’s proposal for a more effective wealth tax; an independently opened 2015 report also quotes its opposition to weakening the Gipuzkoa tax. The original LAB lead remained blocked but was resolved from these alternative sources. A Catalan tax-justice campaigner’s [signed 2020 proposal](https://directa.cat/propostes-per-la-nova-normalitat-fiscal/) specifies a lower wealth-tax exemption and the removal of rebates. A [Galician parliamentary question](https://www.parlamentodegalicia.es/sitios/web/BibliotecaBoletinsOficiais/B110478_2.pdf) identifies two Socialist authors criticising wealth-tax rebates. Searches used Spanish, Galician, Catalan and Basque sources; local areas remain unswept.

## R017 update (7 November 2026)

The [21 July 2010 Senate debate](https://www.congreso.es/public_oficiales/L9/SEN/DS/PL/PS0089.PDF) on bill 622/000017 identifies two speakers supporting the restoration of wealth taxation. The bill was rejected 7–243 with two abstentions; no individual votes were inferred from this aggregate. Its proponent Pere Sampol died in 2025 and is recorded in exclusions. A [La Rinconada council debate](https://www.larinconada.es/es/ayuntamiento/actividad-de-plenos/pleno/349/punto/4) identifies a councillor opposing the Andalusian abolition; it is one opportunistic sample, not a completed local sweep. A Galician parliamentary statement was also added.


R018 (2026-11-07): Examined Galician parliamentary debates and the 2019 motion 58119. Two individually signed sponsors sought restoration of the 2018 wealth-tax rates; two further speakers expressly supported increasing rates or a bill to do so. The 2018 motion calling for a review was not treated as sufficient evidence of a tax increase. This is a targeted sample, not a completed regional or municipal sweep.


R019 (2026-11-07): Sampled Spanish economists, fiscal justice organisations and journalists. Added signed commentary defending the wealth tax and a Spanish journalist’s affirmative argument for a specific minimum tax; added a primary Oxfam report by a named author already in the register. Comparative tax simulations were not treated as endorsements without a separate recommendation. International authors were not attributed to Spain solely because their European commentary was translated there.


R020 (2026-11-07): Examined signed Basque and national fiscal-justice commentary and the Gipuzkoa fiscal reform inquiry. Added two named advocates with direct wealth-tax proposals. A member’s byline was not treated as a formal policy of the organisations to which he belongs. The inquiry remains a lead, not a completed sweep.


R021 (2026-11-07): Sampled Bizkaia General Assemblies records and a Basque party policy. Recorded the assembly’s 2013 adoption of a wealth-tax law and an individually attributed 2022 call to remove a wealth-tax shield. A separate 2025 regional party proposal provides explicit rates and thresholds. Opponents of the 2013 law advocated a stronger tax; no individual votes were inferred from party membership. The Gipuzkoa inquiry remains to be examined; neither province has been swept.


R022 (2026-11-07): Sampled Gipuzkoa’s 2012 wealth-tax adoption and later commentary. The assembly adopted a tax on net wealth that replaced the prior wealth tax; it was replaced in 2018. Two directly attributed supporters and a retired tax inspector were also added. This was a targeted search, not a completed local or provincial sweep.


R023 (2026-11-07): Examined the Gipuzkoa fiscal inquiry and an Álava large-fortunes tax debate. Added three individually attributed statements and one additional signed commentary. The Gipuzkoa inquiry was not treated as evidence merely because an expert appeared. This was a sample, not a provincial sweep.


R024 (2026-11-07): Examined 2023 Bizkaia wealth-tax amendment texts and Gipuzkoa and Bizkaia debates. Added two named amendment sponsors and three directly attributed speakers. Sources were sampled; no comprehensive provincial sweep or inference from group membership was made.


R025 (2026-11-07): Sampled tax-law scholarship and public commentary. Two scholars’ original publications recommend wealth taxation, a journalist opposed its abolition in 2022, and a former minister advocated restoration in 2011. The former dean’s current role was checked separately against a 2026 university announcement. This is a targeted sample, not exhaustive coverage.


R026 (2026-11-07): Sampled published tax scholarship, an economics debate and a congressional hearing. Added a state tax inspector and an economist/former MP, plus direct testimony for an existing supporter. The economist’s stance is reported by the broadcaster. The search was targeted, not exhaustive.


R027 (2026-11-07): Sampled recent economics interviews and a historical regional president’s national tax proposal. Menéndez favoured retention with exemption changes; Monago’s support was for a nationally allocated tax and he opposed the later regional design. An official Senate profile shows permanent-committee membership during the dissolution. This was a targeted search.


## Review corrections

E00214 (journalist narration), E00244 (describes Zucman proposal), E00232/E00233 (name-only signature on a question) regraded A to B; E00263 (two-word narrated assessment) A to C.


## R028 update (14 November 2026): economists' letters and manifestos

Searched in Spanish and English for open letters or manifestos of Spanish economists for a wealth tax or a billionaire minimum tax (G20 and Davos letters, the "Tax the Rich" citizens' initiative, Economistas Frente a la Crisis, Economistas sin Fronteras, the 2022 white paper). **No "letter of many Spanish economists" for a wealth tax was found**; the Club de Madrid letter has two Spanish signatories who are former leaders, not economists (H0006). The one manifesto of Spanish economists that names the tax is the [Economistas Frente a la Crisis founding manifesto](https://economistasfrentealacrisis.com/firma-el-manifiesto/) (2011): it lists "implantar un impuesto sobre las grandes fortunas" among the axes of a structural tax reform. The page lists 30 named first signers and an open sign-up table of about 618 further rows (H0013). Added the association, two economists (Natalia Fabra, Antonio Gutiérrez Vegara) and a row for Jorge Fabra Utray, all grade B (tax named, no rate). The open table (ordinary signers) is not recorded; the other first signers are handled in R029 below. The ODG letter of July 2024 to the Spanish government answered 403 (D0004). Not found or not read: signed economists' appeals around Sumar's 2026 bill, and any statement by the white-paper authors beyond Ruiz-Huerta (already in). Seats and profile scripts were not rerun: no politician office or profile link was added.


## R029 update (14 November 2026): the other first signers of the EFC manifesto

The page lists 30 named first signers (the R028 text above said 28). Fifteen more were first added from the EFC candidacy slate for the Colegio de Economistas de Madrid (October 2011), which gives full names and roles; on review, only those with a source dated 2024 to 2026 showing they are alive and active were kept. In the register from the manifesto: the association, Jorge Fabra Utray (already in, with 2026 evidence) and five economists: Natalia Fabra (El Independiente, 3 June 2025), Antonio Gutiérrez Vegara (a CCOO programme of 29 April 2024; the weakest source), José Moisés Martín Carretero (Ministry of Science, 30 January 2024), Isabel Figuerola-Ferretti (Comillas conference, May 2025) and Bruno Estrada (Público columns to 3 November 2026). Twenty-four signers are lead D0002 with their rows removed; Carlos San Juan Mesonada is one of them. The about 618 open-table signers are private individuals and are not listed. No Wikidata item was confirmed for the new actors. "Cristina Norbona Ruiz" may be Cristina Narbona, but nothing opened ties her to the list, so she is not added.

## R036 update (5 December 2026): the official record of six bills

Read from the BOE, the Álava bulletin and Wayback copies of Congress documents (congreso.es answered 403). Added nine speech rows for seven members from the plenary records of 7 June 2022 (the Podemos bill) and 24 November 2022 (the solidarity tax); all were already in the register. The nine quotes were checked against the text of the archive copies, not by fetching congreso.es. The rejection vote of 7 June 2022 (58 for, 277 against, 4 abstentions) is now read in the official record. Sumar's 2026 bill could not be re-read. What was read and what was not is listed per document in `documents.csv`; the method is in `skill/references/records/spain.md`.
