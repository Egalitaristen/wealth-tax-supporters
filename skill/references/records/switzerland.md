# Switzerland: where the official record is and how to read it

Written in run R004 (2026-12-05). Nothing here is a source for a claim in the register; the register's own sources are.

Switzerland has no federal wealth tax. Every canton and commune levies one, so the record is split: federal proposals in the Federal Assembly, and cantonal initiatives, motions and laws in 26 cantonal parliaments. Federal Assembly members for seats come from `scripts/seats.py` (adapter `ch`).

## 1. Bills, motions and proposals

- **Federal:** the Parliament's OData service, `https://ws.parlament.ch/odata.svc/`. Send `Accept: application/json`. Business number 20.3174 is ID `20203174`.
  - `Business?$filter=ID eq 20203174 and Language eq 'DE'`: `SubmittedText`, `ReasonText`, `FederalCouncilResponseText`, status.
  - `BusinessRole?$filter=BusinessNumber eq 20203174 and Language eq 'DE'`: author (role 7), co-signatories (3), member who took over (4), spokesperson (2), by `MemberCouncilNumber`.
  - Curia Vista pages need JavaScript.
- **Cantonal (Geneva):** initiative texts and reports are PDFs at `https://ge.ch/grandconseil/data/texte/IN00185.pdf`, with `A` (government report) and `B` (committee report) after the number.
- **Cantonal (Vaud):** object and sitting pages under `vd.ch/gc/` (URLs on the Swiss resource entries). Other cantons: not mapped.
- **Search terms:** Vermögenssteuer, Vermögensabgabe, Solidaritätsabgabe, Millionärssteuer; impôt sur la fortune, contribution de solidarité, grandes fortunes; imposta sulla sostanza, imposta patrimoniale. Inheritance tax (Erbschaftssteuer, successions) is out of definition.

## 2. Debates and votes

- **Federal debates:** `SubjectBusiness?$filter=BusinessNumber eq <id> and Language eq 'DE'` gives `IdSubject`; then `Transcript?$filter=IdSubject eq <IdSubject>L and Language eq 'DE'` gives every contribution (speaker, group, date, text in the language spoken) and the result line. One contribution: `Transcript?$filter=ID eq <ID>L and Language eq 'DE'` (`checkquotes` reads this URL).
- **Federal named votes:** `Vote?$filter=BusinessNumber eq <id>` gives the vote ID; `Voting?$filter=IdVote eq <IdVote> and Language eq 'DE'&$top=200` gives each member (`Decision` 1 is yes).
- **Geneva debates (Mémorial):** `https://ge.ch/grandconseil/memorial/seances/<legislature><year><session>/<sitting>/`, for example `020509/51/`. `02` is the legislature, `05` its fifth year (2022-2023), `09` the session. The session page `.../seances/020509/` lists its sitting numbers; find the item by its number ("IN 185"). Speeches start `M. Name (party)`. The pages answer plain clients.
- **Geneva named votes:** the sitting page links "Vote nominal" PDFs (`ge.ch/grandconseil/data/courriers/AN-IN00185B-1.pdf`). Names are surname and initial with group, in three columns; read them with `pdftotext -raw`.
- **Geneva committee votes** are printed by party in the committee report, not by name.

## 3. Members, parties, seats

- Federal: `MemberCouncil` (party, canton, join and leave dates, `DateOfDeath`).
- Geneva, sitting: `https://ge.ch/grandconseil/gc/deputes/`. Past legislatures: `https://ge.ch/grandconseil/gc/histo-deputes/`, a form that posts to `?search` with `legislature=` (62 is 2023-2028, 61 is 2018-2023, 59 is 2013-2018) and empty `lastname`, `firstname`, `parti`. It prints birth years: do not record them. The seats script does not cover cantons.

## 4. Other official records

- Federal Tax Administration (ESTV) wealth-tax dossier: linked on the StHG resource entry.
- Cantonal vote results: Geneva publishes the Conseil d'État order on silgeneve.ch (linked on the IN 185 entry).

## 5. Access notes

- Pause between requests. Wikidata's search API refused a loop of lookups with HTTP 429; one SPARQL query with all names worked.
- `fedlex.admin.ch` consolidated texts need JavaScript.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-10-31 | R001, R003 | Motions 20.3174, 20.3203, 23.3361, 20.3335: named votes and signatories; Geneva debate of 1 Sept 2022 | Vote, sponsorship and speech rows | Federal debates |
| 2026-12-05 | R004 | The four motions' business records and plenary debates; IN 185 text, 185-A, 185-B (votes and minority reports); Geneva sitting of 26 Jan 2023 and its named vote | 4 federal speeches, 5 Geneva speeches, 2 minority reports, 37 named votes | Hearings in 185-B; counter-proposal vote; StHG and LIPP texts |

## 7. Known gaps and next steps

- Federal business on a wealth tax other than the four motions, the Council of States, and legislatures before 2019 have not been searched in the debate records.
- The 1990 StHG and 2009 LIPP debates predate the register's 2010 start. Later amendments to LIPP art. 46-60 were not traced.
- Cantonal initiatives in Neuchâtel, Schaffhausen, Zurich, Ticino and others: parliament records not read. Check Vaud and others for named votes like Geneva's.
