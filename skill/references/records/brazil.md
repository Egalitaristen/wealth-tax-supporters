# Brazil: where the official record is and how to read it

Two houses, two separate systems. Both open-data services answered a plain script on 5 December 2026, with no key; requests were spaced 1.5 to 3 seconds apart and nothing was blocked.

## 1. Bills, motions and proposals

**Câmara dos Deputados** (`https://dadosabertos.camara.leg.br/api/v2`, send `Accept: application/json`)

- Find bills: `/proposicoes?siglaTipo=PLP&keywords=...`. It matches the summary and keywords only. Amendments, requests and opinions are not found this way; reach them from the main bill.
- `/proposicoes/{id}`: status and `urlInteiroTeor` (the text). `/autores`: authors. `/tramitacoes`: every step, with a `url` to the document of that step. `/votacoes`: votes. `/relacionadas`: attached bills (PLP), opinions (PRL, PAR), substitutes (SBT), amendments (EMR), separate votes (VTS), requests (REQ).
- Documents: `https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor={n}`, mostly PDF with a text layer (`pdftotext -layout`). Some step links return a short HTML page that points to the Diário da Câmara instead.
- Co-signers: bills filed electronically since 2020 can end with "Assinaram eletronicamente o documento". The older files checked had no such annex. Compare the printed signature block too: PLP 193/2020 prints ten names, the electronic list and the API give nine.
- A bill's justification can name the outside bodies that drafted or led it (PLP 130/2021 does).
- `/relacionadas` of PLP 277/2008 covers the bills attached to it and their opinions. Other bills need their own `/relacionadas`.
- Text PDFs carry stamps and page numbers in the margin that split sentences. Run `checkquotes` and shorten the quote to an unbroken stretch.

**Senado Federal** (`https://legis.senado.leg.br/dadosabertos`)

- `/processo?codigoMateria={code}` gives the process id; `{code}` is the number in the `www25.senado.leg.br/web/atividade/materias/-/materia/{code}` page.
- `/processo/{id}`: status and proceedings (`autuacoes[].informesLegislativos[]`), where the designation and reports of rapporteurs appear.
- `/processo/documento?codigoMateria={code}`: every document with author, date (`dataDocumento`) and `urlDocumento`. Reports (`RELATORIO`) and amendments (`EMENDA`) are listed here.
- Downloads are PDF **or RTF** whatever the link looks like: check the first bytes. `checkquotes` found the quote in an RTF report.
- `materia/...` endpoints answer but say they are deprecated.
- Text files: `pdftotext -enc UTF-8 -layout`; without `-enc UTF-8` the Windows build writes Latin-1 and the accents come out broken. RTF files need their `\'xx` escapes decoded (cp1252).
- Besides texts and reports, a Senate bill's document list holds requests (referral, joint processing, urgency, revival), agenda letters from the author or party leaders, filing e-mails, and letters from outside bodies. Most are procedure. Letters from outside bodies can point to a motion elsewhere: the Senate's reply to Campinas (PLP 101/2021) led to a city-council motion (section 4).

**Search terms:** "imposto sobre grandes fortunas", "IGF", "grandes fortunas", "contribuição social sobre grandes fortunas", "CSGF", "patrimônio líquido", "super-ricos", "art. 153, inciso VII".

## 2. Debates and votes

- Rapporteurs' opinions are the richest source: they name one member and argue a position. An opinion in the Câmara's Constitution committee (CCJC) normally covers constitutionality only; count it only where the rapporteur argues for the tax itself.
- Check the date: an opinion from before 2010 does not count.
- "Parecer do Relator ... pela rejeição" in `/relacionadas` can be about an appeal (REC), not about the bill: codteor 997540 is the committee president's reply to two appeals. Open the document.
- Committee approvals can be recorded as unanimous with no names (CCJC, 9 June 2010, `/votacoes/388149-64`).
- Plenary roll calls: `/votacoes/{id}/votos`. The one found on a wealth tax is `2438459-77` (30 October 2024).
- Plenary speeches: `/deputados/{id}/discursos` (not yet used). Senate speeches are under `www25.senado.leg.br/web/atividade/pronunciamentos` (not yet used).
- Requests to put a bill on the agenda, for urgency or to revive it are procedure. They are not recorded as support.

## 3. Members, parties, seats

- `/deputados/{id}`: latest party and state, and `dataFalecimento`. That field can be empty or the person may never have been a deputy, so check senators and former members for a death separately (Senator Benedito de Lira, died 2025).
- `skill/scripts/seats.py data/brazil` reads both houses.

## 4. Other official records

**Municipal councils on SAPL.** Many câmaras municipais run SAPL (Interlegis), with an open REST API: `https://sapl.{city}.sp.leg.br/api/materia/materialegislativa/?numero=169&ano=2021` (motions are tipo "Moção"), `/api/materia/autoria/?materia={id}`, `/api/sessao/registrovotacao/?materia={id}` (totals; `/api/sessao/votoparlamentar/?votacao={id}` for names, empty for Campinas), `/api/sessao/sessaoplenaria/{id}/` (links the minutes PDF). Read the minutes for the outcome: in Campinas the SAPL vote record says "Aprovado" 24 to 1, while the minutes show the vote archived the motion on the legality committee's contrary opinion. A failed motion goes on its proposer only.

Not yet worked: Consultoria Legislativa studies (Senate and Câmara), Receita Federal data on declared wealth, STF case ADO 55.

## 5. Access notes

On 5 December 2026 everything above worked by script. On 11 December 2026 `camara.leg.br` and `dadosabertos.camara.leg.br` were unreachable: DNS resolved (200.219.133.190-192) but connections timed out or were refused from script, from Chrome on the same machine, and from a remote fetcher, so the outage was on the Câmara side. Fallback: the Wayback Machine has some bill files; look them up by exact URL with `https://web.archive.org/cdx/search/cdx?url=www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor={n}` (a wildcard query returned nothing) and download with the `id_` suffix (`/web/{timestamp}id_/{url}`). It had codteor 547712, 963421, 1727625 and 2246234, no API responses and no committee opinions. The Senate and Campinas SAPL answered normally. On 12 December 2026 the Câmara site and API answered by script again.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-12 | R010 | Câmara texts of PLP 26/2011, 188/2020, 193/2020, 130/2021, 203/2024, 5/2026 and 206/2024; all of M0021 and M0022; the CCJC committee opinion (M0028); Duda Ramos's opinion on PLP 206/2024; the PLP 188/2020 substitute; the appeals and hearing request on PLP 48/2011; `/relacionadas` of 45 Câmara bills and `/tramitacoes` of the main ones | 4 evidence rows, 2 new (Duda Ramos, Associação Nacional Vida e Justiça) | See section 7 |
| 2026-12-11 | R009 | All 31 Senate documents of the 8 Senate bills (texts, reports, requests, letters, e-mails); Câmara texts of PLP 277/2008, 130/2012, 9/2019, 69/2023 (Wayback copies); Campinas Moção 169/2021 and the minutes of 22 Sept 2021 | 1 evidence row, 1 new person (councillor Paolla Miguel); every bill author already recorded; all Senate bills are single-author | Câmara unreachable: 6 bill texts, rest of M0021/M0022, Câmara /tramitacoes and /relacionadas not re-read |
| 2026-12-05 | R007 | PLP 277/2008: opinions of João Dado (CFT) and Regis de Oliveira (CCJC). PLP 48/2011: Jandira Feghali's opinion (CSSF), Dr. Paulo César's separate vote in part. PLS 534/2011: Benedito de Lira's report. PLP 183/2019: Veneziano's report. PLP 50/2020: Rose de Freitas's amendment. Signature annexes of PLP 188/2020, 193/2020, 130/2021 | 4 evidence rows, 3 new people; no signer missing from the register | See section 7. Per document: `data/brazil/documents.csv` |

## 7. Known gaps and next steps

1. Public hearing on PLP 48/2011 (REQ 225/2012, approved 16 May 2012): the proceedings show no hearing before the bill was joined to PLP 277/2008 in September 2012. The committee's event list and stenographic notes were not searched.
2. Plenary and committee speeches in both houses, including the stenographic notes of the CSSF meetings of 9 and 16 May 2012.
3. The PL bills in `data/brazil/harvest.csv` (not PLP) may be attached to a bill on another subject whose opinions discuss them: their `/relacionadas` show none, and the principal bills were not opened.
4. PLP 206/2024: the education committee has not voted on Duda Ramos's opinion; check again, and the finance committee after it.
5. Senate requests whose co-signers are only in the Senate metadata (urgency for PLS 315/2015, RQS 98/2023): procedure, so not needed for rows; listed in `documents.csv` gaps.
6. Other city councils on SAPL: search motions for "grandes fortunas" (`/api/materia/materialegislativa/?ementa=...` where supported) beyond Campinas.
