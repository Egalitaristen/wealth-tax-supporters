# Croatia: where the official record is and how to read it

Written in run R008 (2026-12-10) while reading the Hrvatski sabor record of the 2023 Radnička fronta net wealth tax conclusion. Every URL and method below was tested on that date; failures are stated. Nothing here is a source for a claim in the register.

Key fact for Croatia: the Sabor is unicameral, and its legislative database **e-Doc** (`edoc.sabor.hr`) holds an act card, the submitted text, and verbatim transcripts for every act since the 2000s. Plain scripts can read every page and PDF tested; only the two search forms need a browser.

## 1. Bills, motions and proposals

- **e-Doc act search:** `https://edoc.sabor.hr/Akti.aspx`. It is an ASP.NET/DevExpress form (postbacks, no GET query), so search in a browser: type in the box, press Enter, then **change the "Saziv" filter on the right** (it defaults to the current term, XI from 2024; choose "Svi sazivi" or "X (2020 - 2024)"). Search modes: Naziv akta (title, default), Sadržaj akta (content), Broj prijedloga zakona (P.Z. number), Po točnoj frazi. The right-hand filters include Područje "Porezni sustav".
- **Act card (stable URL, works by script):** `https://edoc.sabor.hr/Views/AktView.aspx?type=HTML&id=<id>`: area, procedure (Zakon / Zaključak), proposer with party, term and session, agenda item, **vote** (Način izglasavanja, Za/Protiv/Suzdržano), status, signature (e.g. `X-1414/2023`). Linked from it: the submitted text, `https://edoc.sabor.hr/DocumentView.aspx?entid=<id>` (a text PDF, cover letter + proposal + justification), and a one-page card PDF `https://edoc.sabor.hr/NewReports/GetReport.aspx?reportType=1&id=<id>&loggedInUser=False`.
- **sabor.hr:** `/hr/sjednice/novi-akti`, `/hr/sjednice/povuceni-akti`, `/hr/sjednice/dnevni-red`. The old path `/hr/prijedlozi-akata` and the site search `/hr/search/node?keys=` return 404.
- **Search terms:** `porez na neto bogatstvo`, `neto bogatstvo`, `porez na bogatstvo`, `oporezivanje bogatih` / `najbogatijih`, `porez na imovinu`, `imovina`. Read context: **`porez na imovinu` and `porez na nekretnine` almost always mean a property / real-estate tax** (Croatia introduced one from 2025), which is out. `Zakon o ispitivanju porijekla imovine` is an asset-origin (unexplained wealth) law, also out.
- **Instruments:** a member or club can file a *Prijedlog zakona* (bill, numbered P.Z. / P.Z.E.) or a *Prijedlog zaključka* (a conclusion instructing the Government, Poslovnik čl. 165). The only wealth-tax instrument found is a conclusion: `X-1414/2023`, Katarina Peović (Radnička fronta), 15 Sep 2023.
- **Sponsors:** printed in the submitted text (signature at the foot of the cover letter and the proposal) and on the act card ("Predlagatelj"). A club proposal names the club; a proposal by several members lists them (e.g. "37 zastupnika").
- **Government opinions:** for every member's proposal the Government sends a *mišljenje*. Find it on the Government session page `https://vlada.gov.hr/sjednice/<n>-sjednica-vlade-republike-hrvatske-<id>/<id>?lang=hr` under "Davanje mišljenja Hrvatskome saboru"; the opinion is a Word file under `vlada.gov.hr/UserDocsImages/2016/Sjednice/<year>/<month>/<n> sjednica VRH/` (`.doc`, read with `antiword`). For X-1414/2023: 263rd session, item 17a, opinion dated 16 Nov 2023.

## 2. Debates and votes

- **Minutes (zapisnici):** one PDF per session on `https://www.sabor.hr/hr/sjednice-sabora/zapisnici/<n>-sjednica-hrvatskoga-sabora-10-saziv-hrvatskoga-sabora-2272020` (10th term; the 11th term slug ends `-11-saziv-hrvatskoga-sabora-16052024`), PDF under `/sites/default/files/uploads/sabor/2024-07-19/182044/`. Text PDFs, `pdftotext -layout` works (diacritics drop: č→c, ć/đ vanish). Each lists the agenda, every vote with totals, and a closing list **"AKTI O KOJIMA NIJE PROVEDENA RASPRAVA"** (acts not debated). The minutes of the 20th session (Dec 2023) were not found (the page slug 404s; its transcripts exist).
- **Transcripts (fonogrami):** `https://edoc.sabor.hr/Views/FonogramView.aspx?tdrid=<id>`, HTML, readable by script, one page per agenda item (joint debates share one page). Speaker labels: `Peović, Katarina (RF)`, `Jandroković, Gordan (HDZ)`; each sitting day starts with a `dd.mm.yyyy.` line, so date a passage by the last date before it. Search: `https://edoc.sabor.hr/Fonogrami.aspx` (browser form like Akti; "Riječi iz rasprave" mode with `neto bogatstvo` gave 23 hits for term X; "Po točnoj frazi" with `porez na neto bogatstvo` gave 0). Then fetch each tdrid by script and split by speaker label.
- **Votes:** the act card and the minutes give only totals, printed as `većinom glasova /38 „za", 77 „protiv"/` or `jednoglasno /143 „za"/`. Neither prints a per-member list. Whether a per-member record exists elsewhere (voting is electronic) was not checked in R008; until one is found, a member's vote cannot be quoted, so use sponsorship and speeches.
- **Block votes:** laws are voted in first and second reading (prvo / drugo čitanje); amendments (amandmani) are voted one by one and printed with totals in the minutes.

## 3. Members, parties, seats

- `https://www.sabor.hr/hr/zastupnici` (current members, mandate status, party); clubs at `/hr/kontakti/klubovi-zastupnika`. e-Doc has activity statistics per member (`Statistika/AktivnostZastupnika.aspx`). Earlier terms: Wikipedia lists and Wikidata (members of the 10th Sabor are covered).

## 4. Other official records

- Government opinions (section 1). Ministry of Finance: `mfin.gov.hr`; the Porezna uprava publishes no wealth statistics. Constitutional Court (`usud.hr`): no wealth-tax case known. Local councils: not checked.

## 5. Access notes

- Script access (curl/urllib with a browser user agent) worked for sabor.hr pages and PDFs, e-Doc act cards, documents and transcripts, and vlada.gov.hr. No CAPTCHA or 403 seen. Only the e-Doc search forms need a browser (Claude in Chrome worked).
- Documents are in Croatian. e-Doc transcripts are corrected verbatim text; the PDFs are text, not scans.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-12-10 | R008 | Prijedlog zaključka ... Zakon o porezu na neto bogatstvo, X-1414/2023 (text, act card), 15 Sep 2023; Government opinion, 16 Nov 2023; minutes of sessions 18, 19, 21 (10th term); 23 e-Doc transcripts matching "neto bogatstvo" (term X) | Conclusion never debated or voted (listed as not debated in sessions 18, 19, 21; Sabor dissolved 14 Mar 2024). No committee report. Only Peović spoke for a net wealth tax. E00006 moved to the official text; speeches E00033, E00034. No roll call exists to read. | Minutes of session 20 not found. Term XI (2024-) transcripts not searched. Minutes read only at the agenda, not-debated lists and term hits. |

## 7. Known gaps and next steps

- Run the e-Doc debate search for term XI (2024-) with `neto bogatstvo` and `porez na bogatstvo`; Radnička fronta has no seat, so look for Možemo, SDP and Nova ljevica speakers.
- Earlier terms (VIII, IX) for `porez na bogatstvo`, filtering out property-tax debates (2016-2017 tax reform).
- Find the minutes of the 20th session (December 2023).
