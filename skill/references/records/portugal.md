# Portugal: where the official record is and how to read it

One file per country, `skill/references/records/<folder>.md`. It covers the Assembleia da República (230 seats, unicameral) and what it has put on record about taxing wealth. The portal is `www.parlamento.pt` (SharePoint) with the debates site `debates.parlamento.pt` and the open-data host `app.parlamento.pt`. Everything is in Portuguese.

## 1. Bills, motions and proposals

- **Open data first.** `https://www.parlamento.pt/Cidadania/Paginas/DadosAbertos.aspx` lists the files; each page under `.../DAIniciativas.aspx`, `DAdar.aspx`, `DAOE.aspx`, `DAInformacaoBase.aspx` is a folder tree with one folder per legislature (I to XVII). Plain HTTP works, with retries (section 5). Files used:
  - `IniciativasXVI_json.txt` (and one per legislature): every initiative with its title, type, authors (`IniAutorDeputados`, with the member id `idCadastro`), every event (admission, committee, plenary debate with the list of speakers and the page links, vote). The vote entry (`Votacao.detalhe`) lists the groups for, against and abstaining.
  - `OEPropostasAlteracao2025Or_json.txt` (also 2026, 2027; the folders for earlier years hold the same): every amendment to the State Budget bill with its number, text file, proponents (`Proponentes`, one named deputy each), the committee or plenary vote by group and the result.
  - `InformacaoBaseXVII_json.txt`: deputies of the legislature, with parliamentary group dates and whether each sits (`DepSituacao`: `Efetivo` with no end date is sitting; `Suplente` is an alternate who is not seated).
- **Where the tax sits.** Resolutions (`Projeto de Resolução`, PJR) and bills (`Projeto de Lei`) are filed by the party groups; for the wealth tax the usual vehicle is an **amendment to the annual State Budget bill** (`Proposta de Alteração`, number like `1805C`). Every amendment has its own page: `https://www.parlamento.pt/OrcamentoEstado/Paginas/DetalhePropostaAlteracao.aspx?BID=<ID>` with the proponents, article, state and the group vote. Pre-2010 bills (BE, 2005 and 2008) exist but are outside the window.
- **Search terms.** `imposto sobre grandes fortunas`, `imposto de solidariedade sobre as grandes fortunas` (the BE name), `imposto sobre o património mobiliário` (PCP: shares and credits only), `imposto sobre a riqueza`, `imposto mínimo sobre grandes fortunas` (Livre, 2% minimum), `taxação dos super-ricos`, `ultrarricos`, `multimilionários`, `património de luxo`, `AIMI` / `adicional ao IMI` (property only: not a wealth tax). Beware: the left calls the AIMI "imposto sobre as grandes fortunas imobiliárias"; read the text.
- **Sponsors.** The initiative JSON and the amendment page name every signing deputy. A PDF of an amendment often shows only the group; take names from the Assembleia's page and quote the name as printed there.

## 2. Debates and votes

- **Plenary record (DAR I série).** Open data: `DAdar.aspx` > Série I > legislature > a zip with one JSON and one XML per sitting, full text by page (`NumeroOutProp.pages`). The XI to XVI zips are published; the XVII legislature (since June 2025) is not zipped yet, so read those sittings on the debates site. Speakers are labelled `O Sr. Name (PARTY): —`, `A Sr.ª Name (PARTY): —`. Pages are cited by the DAR number and the page; the site link is `https://debates.parlamento.pt/catalogo/r3/dar/01/<leg>/<session>/<number>/<publication date>/<page>?pgs=<page>&org=PLC`.
- **Which sitting.** The initiative JSON gives `Apreciação` (the debate date), the speakers (`deputadosOradores`) and the DAR page links. The sitting date is the debate day; the DAR number is dated the next day.
- **Votes are by party group.** A plenary or committee vote is printed as the groups for, against and abstaining (`A Favor: PS, BE, L, PAN`). No per-member list is published for a show-of-hands or electronic group vote, so name individuals only where the record names them (sponsors, speakers, signatories). Group votes give no rows (`source-playbook.md`, "Votes recorded by party"; only the Netherlands has an exception).
- **Budget votes.** Committee votes on amendments (`na especialidade`) and plenary votes are listed per group on the amendment page. Livre can call an amendment to plenary (`avocação`); the amendment page shows both votes.

## 3. Members, parties, seats

- `InformacaoBaseXVII_json.txt` (and one per legislature): `DepCadId` is the id used in `https://www.parlamento.pt/DeputadoGP/Paginas/Biografia.aspx?BID=<id>`; circle in `DepCPDes` (Lisboa, Porto, Setúbal, Madeira, Açores...). The register's `positions.csv` uses `member_ref` = `DepCadId`.
- Seat list as of 15 December 2026: PSD 89, CH 59, PS 58, IL 9, L 6, PCP 3, CDS-PP 2, BE 1, PAN 1, JPP 1, one non-attached (`seats.csv`). `python skill/scripts/seats.py data/portugal --fix-status` has an adapter.
- Wikidata covers most deputies (name search works; mind the rate limit, wait between queries).

## 4. Other official records

- State Budget bill, committee reports and hearings (Comissão de Orçamento, Finanças e Administração Pública), the Government's impact notes and the Tax Authority statistics were not read in the first run.
- Constitutional Court: the Constitution (art. 104) frames the tax as a policy choice; no ruling on a wealth tax in the period was searched.
- Local councils and the regional parliaments of Madeira and the Azores: not searched.

## 5. Access notes

- **www.parlamento.pt** answers 503 "The server is busy now. Try again later" at random, for minutes at a time. This is load, not a block: a script that waits 10 to 15 seconds and retries (up to 30 times) gets every page. Never hammer it; one request at a time.
- **debates.parlamento.pt** answers scripts with a "Verificação do navegador" page (JavaScript and cookies required). Do not work around it. Read those pages in a normal browser tab: the page shows one DAR page at a time, and the site's own export (`Descarregar`, text, "páginas" range) returns a page range as text inside the browser. For 2010 to 2025 use the open-data zips instead, which carry the same text.
- **app.parlamento.pt** document links (`doc.pdf?path=...`) redirect once (302) and sometimes reset the connection on a first try; follow redirects and retry. `http://` links need `https://`.
- Party sites (`pcp.pt`, `bloco.org`, `partidolivre.pt`) host the amendment PDFs and open to plain HTTP.
- **`checkquotes` cannot see debates.parlamento.pt rows** (the text appears only after the page script runs) and the amendment pages are skipped when the portal returns 503. Check those rows against the open-data text or by hand in a browser, and say so in the PR.
- Tools that worked: `curl -L` with retries, `pdftotext -layout`, Python `zipfile` on the DAR zips. `scripts/gazette_scan.py` was not needed because the DAR text comes as JSON.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-12-15 | R018 | `M0001` PCP 195C/XIII (2016); `M0002` PCP 1805C/XVI (2024); `M0003` PCP 215C/XVII (2025); `M0004` PJR 81/XVI (Livre); `M0005` PJR 199/XVI (PS); `M0006` PJR 282/XVI (PAN, partly); `M0007` plenary debate DAR I n.º 40 (25 Sept 2024); `M0008` vote of 27 Sept 2024; `M0009`-`M0015` BE, Livre and PCP amendments to the 2025, 2026 and 2027 budgets; `M0016` DAR I série XI to XVI searched; `M0017` PJR 801/XVII (BE, 2026) | 8 new people, 35 rows: amendment proponents (BE 2024, 2025, 2026; Livre 2025, 2026; PCP 2026) and plenary speeches 2010-2016 and 2024; 3 seats lit | XVII sittings after June 2025; amendments to the 2011-2024 budgets; committee reports; vote on 195C; draft text of PJR 282; plenary debate of 20 Nov 2026 |

Never write "no roll call" or "no statements" in the area profile unless this table shows the relevant sittings were read.

## 7. Known gaps and next steps

1. Search the XVII legislature sittings (June 2025 onwards) for the Livre and BE amendments' plenary debates and for speakers on 20 November 2026.
2. Run the amendment search above on the budget files for 2011 to 2024 (BE and PCP tabled the tax almost every year); each proponent is a row.
3. Read the committee reports and hearings on the three XVI resolutions and the budget amendments.
4. Passages where PCP or PEV speakers list "as grandes fortunas" among targets (2010 to 2023) were not turned into rows; look for the bills behind them (PCP bill 903/XV).
5. Two parties of the current left still have members without a position row: check Marisa Matias (BE) and the former BE deputies.
