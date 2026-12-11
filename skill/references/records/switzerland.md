# Switzerland: where the official record is and how to read it

Written in run R004 (2026-12-05). Nothing here is a source for a claim in the register; the register's own sources are.

Switzerland has no federal wealth tax. Every canton and commune levies one, so the record is split: federal proposals in the Federal Assembly, and cantonal initiatives, motions and laws in 26 cantonal parliaments. Federal Assembly members for seats come from `scripts/seats.py` (adapter `ch`).

## 1. Bills, motions and proposals

- **Federal:** the Parliament's OData service, `https://ws.parlament.ch/odata.svc/`. Send `Accept: application/json`. Business number 20.3174 is ID `20203174`.
  - `Business?$filter=ID eq 20203174 and Language eq 'DE'`: `SubmittedText`, `ReasonText`, `FederalCouncilResponseText`, status.
  - `BusinessRole?$filter=BusinessNumber eq 20203174 and Language eq 'DE'`: author (role 7), co-signatories (3), member who took over (4), spokesperson (2), by `MemberCouncilNumber`.
  - Curia Vista pages need JavaScript.
- **Cantonal (Geneva):** initiative texts and reports are PDFs at `https://ge.ch/grandconseil/data/texte/IN00185.pdf`, with `A` (government report) and `B` (committee report) after the number.
- **Cantonal (Vaud):** `https://www.vd.ch/gc/seances-du-grand-conseil` lists every sitting (`detail-seance/seance-gc/<id>`); each sitting page lists its agenda points with the decision (`point-seance/point/<uuid>/meeting/<id>`). An object debated over several sittings has a different point page each time: the one with the decision carries the debate. Object numbers read `25_MOT_51` (year, kind: MOT motion, INI initiative, POS postulate, INT interpellation; number). The object page `depute-e-s/detail-objet/objet/<number>/membre/<id>` gives the filing date and the last decision. vd.ch answers plain clients.
- **Cantonal (Vaud) documents:** deposited texts, committee reports (`RC ... maj.` and `min.`) and older debate PDFs sit on `sieldocs.vd.ch/ecm/app18/service/siel/getContent?ID=<n>`, which answers 403 to scripts. In Chrome the link downloads the PDF to Downloads: move it to the scratch folder at once and leave nothing in Downloads.
- **Cantonal (Ticino):** the Gran Consiglio's search, `https://www4.ti.ch/poteri/gc/ricerca-messaggi-e-atti/ricerca/risultati` (keyword box), lists motions, initiatives (IE = iniziativa elaborata, IG = generica) with filing date, status (`non evaso` = pending), author, co-signers and committee, and links a PDF (`user_librerie/php/GC/allegato.php?allid=<n>`). ti.ch answers 403 to scripts: use Chrome; the PDF opens in Chrome's viewer (read it by screenshot). Plenary minutes are PDFs under `www3.ti.ch/POTERI/legislativo/attivita/vgc/<year>/`.
- Other cantons: not mapped.
- **Search terms:** Vermögenssteuer, Vermögensabgabe, Solidaritätsabgabe, Millionärssteuer; impôt sur la fortune, contribution de solidarité, grandes fortunes; imposta sulla sostanza, imposta patrimoniale. Inheritance tax (Erbschaftssteuer, successions) is out of definition.

## 2. Debates and votes

- **Federal debates:** `SubjectBusiness?$filter=BusinessNumber eq <id> and Language eq 'DE'` gives `IdSubject`; then `Transcript?$filter=IdSubject eq <IdSubject>L and Language eq 'DE'` gives every contribution (speaker, group, date, text in the language spoken) and the result line. One contribution: `Transcript?$filter=ID eq <ID>L and Language eq 'DE'` (`checkquotes` reads this URL).
- **Federal named votes:** `Vote?$filter=BusinessNumber eq <id>` gives the vote ID; `Voting?$filter=IdVote eq <IdVote> and Language eq 'DE'&$top=200` gives each member (`Decision` 1 is yes).
- **Geneva debates (Mémorial):** `https://ge.ch/grandconseil/memorial/seances/<legislature><year><session>/<sitting>/`, for example `020509/51/`. `02` is the legislature, `05` its fifth year (2022-2023), `09` the session. The session page `.../seances/020509/` lists its sitting numbers; find the item by its number ("IN 185"). Speeches start `M. Name (party)`. The pages answer plain clients.
- **Geneva named votes:** the sitting page links "Vote nominal" PDFs (`ge.ch/grandconseil/data/courriers/AN-IN00185B-1.pdf`). Names are surname and initial with group, in three columns; read them with `pdftotext -raw`.
- **Geneva committee votes** are printed by party in the committee report, not by name. The committee minutes in a `B` report are written in the third person; the speakers at hearings are named, commission members are not ("un commissaire (S)"), but group positions ("Le groupe socialiste soutiendra cette initiative") are stated per group.
- **Vaud debates:** the point page carries the full transcript under "Transcriptions" for sittings since about 2021 (`M. Name (GROUP) —`); the 2020 debates are in the "Objet et développement" PDF on sieldocs. Group codes: SOC, VER, EP (Ensemble à Gauche et POP), PLR, UDC, V'L, IND.
- **Vaud votes** are electronic and published as totals only ("par 83 voix contre 54 et 4 abstentions"); no named list was found for any wealth-tax item.

## 3. Members, parties, seats

- Federal: `MemberCouncil` (party, canton, join and leave dates, `DateOfDeath`).
- Geneva, sitting: `https://ge.ch/grandconseil/gc/deputes/`. Past legislatures: `https://ge.ch/grandconseil/gc/histo-deputes/`, a form that posts to `?search` with `legislature=` (62 is 2023-2028, 61 is 2018-2023, 59 is 2013-2018) and empty `lastname`, `firstname`, `parti`. It prints birth years: do not record them. The seats script does not cover cantons.

## 4. Other official records

- Federal Tax Administration (ESTV) wealth-tax dossier: linked on the StHG resource entry.
- Cantonal vote results: Geneva publishes the Conseil d'État order on silgeneve.ch (linked on the IN 185 entry).
- Laws in force: the StHG wealth-tax chapter is chapter 4 (Art. 13-14a); Geneva's LIPP wealth-tax chapter is chapter IV (art. 46-60), rates in art. 59, deductions in art. 58, the 60% shield in art. 60. The LIPP still shows the 1% minimum yield and the old deductions, which confirms IN 185 was not enacted.

## 5. Access notes

- Pause between requests. Wikidata's search API refused a loop of lookups with HTTP 429; one SPARQL query with all names worked.
- `fedlex.admin.ch` consolidated texts need JavaScript; in Chrome, wait a few seconds after loading and read `document.body.innerText`.
- `sieldocs.vd.ch` and `ti.ch` refuse scripts (403); `vd.ch`, `ge.ch`, `silgeneve.ch` and `ws.parlament.ch` answer them.
- `pdftotext` on this machine writes Latin-1 by default; pass `-enc UTF-8` before matching quotes.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-10-31 | R001, R003 | Motions 20.3174, 20.3203, 23.3361, 20.3335: named votes and signatories; Geneva debate of 1 Sept 2022 | Vote, sponsorship and speech rows | Federal debates |
| 2026-12-05 | R004 | The four motions' business records and plenary debates; IN 185 text, 185-A, 185-B (votes and minority reports); Geneva sitting of 26 Jan 2023 and its named vote | 4 federal speeches, 5 Geneva speeches, 2 minority reports, 37 named votes | Hearings in 185-B; counter-proposal vote; StHG and LIPP texts |
| 2026-12-11 | R006 | Vaud 25_MOT_51 (text, cosigners, debate of 11 Nov 2025), 26_INI_13 (text, cosigners, development of 3 Nov 2026), 20_MOT_159 (text and debate of 1 Sep 2020, both committee reports, debate of 16 Mar 2021); Ticino IE857; four federal named votes re-read per member; Geneva debate of 1 Sep 2022, all of 185-B, counter-proposal vote; StHG ch. 4; LIPP ch. IV | 19 rows (13 speeches, 2 testimonies, 1 minority report, 5 group positions), 8 actors, Batou upgraded to A, 36 dates of 26_INI_13 rows corrected; every federal yes vote already recorded | 26_INI_13 committee report and vote; IE857 committee report; 20_MOT_159's four cosigners are not named |

## 7. Known gaps and next steps

- Federal business on a wealth tax other than the four motions, the Council of States, and legislatures before 2019 have not been searched in the debate records.
- The 1990 StHG and 2009 LIPP debates predate the register's 2010 start. Later amendments to LIPP art. 46-60 were not traced.
- Cantonal initiatives in Neuchâtel, Schaffhausen, Zurich and others: parliament records not read. Vaud publishes no named votes; Ticino's IE857 has not reached a vote.
- Vaud 26_INI_13: committee report (rapporteur Florence Gross) and plenary vote pending on 11 Dec 2026. Ticino IE857: pending with the Commissione gestione e finanze.
