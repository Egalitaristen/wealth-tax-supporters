# Brazil: where the official record is and how to read it

Two houses, two separate systems. Both open-data services answered a plain script on 5 December 2026, with no key; requests were spaced 1.5 to 3 seconds apart and nothing was blocked.

## 1. Bills, motions and proposals

**Câmara dos Deputados** (`https://dadosabertos.camara.leg.br/api/v2`, send `Accept: application/json`)

- Find bills: `/proposicoes?siglaTipo=PLP&keywords=...`. It matches the summary and keywords only. Amendments, requests and opinions are not found this way; reach them from the main bill.
- `/proposicoes/{id}`: status and `urlInteiroTeor` (the text). `/autores`: authors. `/tramitacoes`: every step, with a `url` to the document of that step. `/votacoes`: votes. `/relacionadas`: attached bills (PLP), opinions (PRL, PAR), substitutes (SBT), amendments (EMR), separate votes (VTS), requests (REQ).
- Documents: `https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor={n}`, mostly PDF with a text layer (`pdftotext -layout`). Some step links return a short HTML page that points to the Diário da Câmara instead.
- Co-signers: bills filed electronically since 2020 can end with "Assinaram eletronicamente o documento". The older files checked had no such annex.

**Senado Federal** (`https://legis.senado.leg.br/dadosabertos`)

- `/processo?codigoMateria={code}` gives the process id; `{code}` is the number in the `www25.senado.leg.br/web/atividade/materias/-/materia/{code}` page.
- `/processo/{id}`: status and proceedings (`autuacoes[].informesLegislativos[]`), where the designation and reports of rapporteurs appear.
- `/processo/documento?codigoMateria={code}`: every document with author, date (`dataDocumento`) and `urlDocumento`. Reports (`RELATORIO`) and amendments (`EMENDA`) are listed here.
- Downloads are PDF **or RTF** whatever the link looks like: check the first bytes. `checkquotes` found the quote in an RTF report.
- `materia/...` endpoints answer but say they are deprecated.

**Search terms:** "imposto sobre grandes fortunas", "IGF", "grandes fortunas", "contribuição social sobre grandes fortunas", "CSGF", "patrimônio líquido", "super-ricos", "art. 153, inciso VII".

## 2. Debates and votes

- Rapporteurs' opinions are the richest source: they name one member and argue a position. An opinion in the Câmara's Constitution committee (CCJC) normally covers constitutionality only; count it only where the rapporteur argues for the tax itself.
- Check the date: an opinion from before 2010 does not count.
- "Parecer do Relator ... pela rejeição" in `/relacionadas` can be about an appeal (REC), not about the bill. Open the document.
- Committee approvals can be recorded as unanimous with no names (CCJC, 9 June 2010, `/votacoes/388149-64`).
- Plenary roll calls: `/votacoes/{id}/votos`. The one found on a wealth tax is `2438459-77` (30 October 2024).
- Plenary speeches: `/deputados/{id}/discursos` (not yet used). Senate speeches are under `www25.senado.leg.br/web/atividade/pronunciamentos` (not yet used).
- Requests to put a bill on the agenda, for urgency or to revive it are procedure. They are not recorded as support.

## 3. Members, parties, seats

- `/deputados/{id}`: latest party and state, and `dataFalecimento`. That field can be empty or the person may never have been a deputy, so check senators and former members for a death separately (Senator Benedito de Lira, died 2025).
- `skill/scripts/seats.py data/brazil` reads both houses.

## 4. Other official records

Not yet worked: Consultoria Legislativa studies (Senate and Câmara), Receita Federal data on declared wealth, STF case ADO 55.

## 5. Access notes

Everything above worked by script. No browser was needed.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-05 | R007 | PLP 277/2008: opinions of João Dado (CFT) and Regis de Oliveira (CCJC). PLP 48/2011: Jandira Feghali's opinion (CSSF), Dr. Paulo César's separate vote in part. PLS 534/2011: Benedito de Lira's report. PLP 183/2019: Veneziano's report. PLP 50/2020: Rose de Freitas's amendment. Signature annexes of PLP 188/2020, 193/2020, 130/2021 | 4 evidence rows, 3 new people; no signer missing from the register | See section 7. Per document: `data/brazil/documents.csv` |

## 7. Known gaps and next steps

1. Bill texts and justifications: the ten Câmara files were only compared for signatures; the eight Senate texts were not opened.
2. The other attached Câmara bills in `data/brazil/harvest.csv`: look in `/tramitacoes` of each for rapporteurs' opinions.
3. Public hearing on PLP 48/2011 requested by REQ 225/2012: whether it was held, and any notes.
4. Plenary and committee speeches in both houses.
5. Not read: Major Olimpio's report on PLP 183/2019 (author deceased) and the requests filed on PLS 315/2015.
