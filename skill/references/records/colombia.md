# Colombia: where the official record is and how to read it

Written on 10 December 2026 (run R018, issues #375 and #407) while reading the whole record of Ley 2277 de 2022 and five other bills. Every route below was tested that day from a Windows machine in Europe with `curl` and Python. Nothing here is a source for a claim in the register; the register's own sources are.

**What counts.** The *impuesto al patrimonio* on individuals' net wealth: the permanent tax of Ley 2277 de 2022 (ET arts. 292-3 to 298-8, law arts. 35-37), its earlier temporary versions, proposals to widen it (PL 070/2020, PL 066/2021, PL 004/2026), and votes or reports against its repeal (PL 477/2026). Not: the 2020 *impuesto solidario* on public salaries (Decreto 568), the 2026 emergency wealth tax on companies (Decreto 0173 de 2026) unless someone defends it as a wealth tax, the property tax (*predial*), or *patrimonio cultural* bills (most hits for "patrimonio").

## 0. The short version

- **Use Congreso Visible's API first.** It needs no key and returns JSON: `https://apicongresovisible.uniandes.edu.co/apicliente/proyectoley/<id>` gives the bill's title, numbers, authors, every stage (`proyecto_ley_estado`) with its Gaceta number (`gaceta_texto`) and file (`gaceta_url`), and recorded votes (`proyecto_ley_detalle_votacion`). The files are at `https://apicongresovisible.uniandes.edu.co/uploads/<gaceta_url>` (URL-encode the path; ", " becomes `%2C%20`). For older bills `gaceta_url` is often empty: take the number and get the PDF from Legibus.
- **Legibus** (`https://normograma.com/legibus/legibus/gacetas/<YYYY>/GC_<NNNN>_<YYYY>.pdf`, number padded to four digits) serves any Gaceta del Congreso by number to `curl`. This is the scripted route to 2020-2021 gazettes.
- The Congreso Visible website (`congresovisible.uniandes.edu.co/proyectos-de-ley/<id>`) returns HTTP 500 to `curl` (Next.js app); use the API instead. SIDN (`sidn.ramajudicial.gov.co`, the judiciary's Gaceta mirror) returned 403 to `curl`.
- `camara.gov.co` and `senado.gov.co` home pages and Cámara bill PDFs answered `curl` with 200 on 10 Dec 2026 (an earlier run found camara.gov.co refusing connections, so it varies).
- All gazettes read were text PDFs (pypdf works); some signature blocks are images only: render the page (PyMuPDF `get_pixmap`) and read the image.

## 1. Bills, motions and proposals

| Source | Address | What it holds | Result on 10 Dec 2026 |
|---|---|---|---|
| Congreso Visible bill record | `.../apicliente/proyectoley/<id>` | authors, stages with Gaceta numbers and files, votes recorded by Congreso Visible | Works. Ids used: Ley 2277 = 12558; PL 070/2020 C = 10745; PL 066/2021 C = 12041; PL 310/2020 S = 10579; PL 004/2026 C = 15379; PL 477/2026 C - 328/2026 S = 16139 |
| Congreso Visible search | `.../apicliente/proyectoley?corporacion=-1&cuatrienio=<n>&legislatura=-1&iniciativa=-1&tema=-1&estado=-1&tipo=-1&search=<term>&page=1&rows=40` | bills whose title matches | Works only with the `-1` placeholders (empty values return `[]`). Cuatrienio 8 = 2018-2022, 9 = 2022-2026, 10 = 2026-2030 |
| Gaceta del Congreso by number | `https://normograma.com/legibus/legibus/gacetas/2021/GC_1634_2021.pdf` | the official gazette: bill texts, ponencias, actas, conceptos | Works |
| Legibus bill record | `https://normograma.com/legibus/legibus/proyecto_ley_S0310_2020_legislatura_2019_2020.html` | author list and stages for older bills | Works |
| Cámara bill pages | `https://www.camara.gov.co/reforma-tributaria/` (named pages for major bills); PDFs under `camara.gov.co/wp-content/uploads/...` | authors, stage, bill text, ponencias | Works with `curl` on this date |
| Laws in force | `http://www.secretariasenado.gov.co/senado/basedoc/ley_2277_2022.html` | consolidated law text with notes on court rulings | Works |
| Imprenta Nacional gazette search | `http://svrpubindc.imprenta.gov.co/senado/` | gazette index | Answers; not used |

**Search terms** (Spanish): `impuesto al patrimonio`, `impuesto a la riqueza`, `grandes fortunas`, `grandes patrimonios`, `impuesto solidario` (2020 bills; mostly about public salaries), `renta básica` (S310/2020 tied it to a wealth tax), `Equidad Fiscal` (PL 066/2021), `rescate económico` (PL 477/2026), and the Estatuto Tributario article numbers `292-3`, `294-3`, `295-3`, `296-3`, `297-3`, `298-8` (`292-2` etc. for the 2019-2022 temporary tax). `patrimonio` alone mostly finds *patrimonio cultural* bills and `patrimonio autónomo` funds.

**Sponsors.** Printed in the filed bill (Gaceta) and repeated in the ponencias' "Antecedentes" (`H.S.` senator, `H.R.` representative). Congreso Visible lists them as `proyecto_ley_autor_legislativos_cliente`; for government bills the author is the minister. Signers of a ponencia are printed under the "Proposición"; the Secretaría's receipt note below it repeats who signed, which matters when only some of the designated ponentes sign.

**Government proposals.** Government bills are filed by the Minister of Finance (Ocampo for Ley 2277, Ávila for PL 004/2026, the De la Espriella government for PL 477/2026). DIAN statistics: see section 4.

## 2. Debates and votes

- **Ponencias.** Every bill gets one or more *informes de ponencia* per debate: positive (*positiva*, *favorable*), negative (asks for *archivo*) and alternative (*alternativa*: a different text). A rapporteur who signs a positive report on a bill that is mainly a wealth tax, or an alternative report that keeps or widens the wealth tax, gets an A row (formal act; quote the printed name). Reports on a whole tax reform are not wealth-tax support. Alternative reports are where opponents of a repeal show up (PL 477/2026: Gacetas 1885 and 1974 of 2026).
- **Actas.** Committee and plenary minutes are published in the Gaceta weeks or months after the sitting (the 2 Nov 2022 Senate plenary came out on 7 March 2023). Speaker labels: Senate `Palabras del honorable Senador X.` followed by `Con la venia de la Presidencia hace uso de la palabra...`; Cámara `Intervención del Representante a la Cámara X:` and `Dirección de Presidencia, X:`; Senate committee actas use `A continuación, hace uso de la palabra...`.
- **Named votes.** The Senate prints every electronic vote as `Votación nominal a ...` followed by `Por el Sí` / `Por el No` lists, one name per line, and a total line. `scripts/gazette_scan.py` finds them. The Cámara prints the Secretary reading the roll (`Bastidas vota sí`) and then manual votes by name, with electronic votes only as a total ("101 votos digitales"), so a Cámara vote list is often incomplete.
- **How articles are numbered.** The wealth tax was arts. 28-33 of the bill as filed and in the first-debate text; in the Senate plenary Senator Motoa placed it in arts. 28-32 of the report, and the vote to delete it was on art. 31; in the Cámara plenary it was art. 31 (Uscátegui: "ese tiene que ver con el impuesto al patrimonio"), and arts. 35-37 of the law. The presiding officer usually names the article and its subject aloud; check the ponencia's article list for each stage.
- **Block votes.** Both chambers vote articles "en bloque" (articles without proposals first). A block containing the wealth tax with other articles gives no rows. Proposals to delete the wealth-tax article are voted separately and are article-specific: Ley 2277's Senate vote on deleting art. 31 (Gaceta 121/2023, pp. 107-108) is the one such vote found. In the Cámara the art. 31 proposal was rejected without a named vote, and art. 31 then passed in a block with arts. 5, 6, 69 and 70 (Gaceta 175/2023).
- **Group votes:** not used; Colombian votes are electronic or nominal by member.

## 3. Members, parties, seats

- Cámara members: `https://www.camara.gov.co/representantes/<slug>` (profile with party and department). Senate: `senado.gov.co` member pages. The register's seat charts use the chambers' own lists (see `area_profile.md`).
- Parties of signatories are printed under their signature in ponencias and letters (e.g. "Representante a la Cámara por Bogotá, Partido Alianza Verde"); this is the quickest dated source.
- Former members: Congreso Visible's API has `congresista` records per cuatrienio (not used here).

## 4. Other official records

- DIAN wealth-tax statistics (Form 420 workbooks, `dian.gov.co/dian/cifras/...Impuesto-al-Patrimonio-<year>.xlsx`), read in R016.
- Constitutional Court: C-395/24 upheld arts. 35-37 of Ley 2277 (interveners named, see lead D0006). Court rulings on the 2026 emergency decree not read.
- *Conceptos institucionales* (opinions from ministries, unions, associations) are published in the Gaceta and listed on Congreso Visible; scan them for organisations' positions.

## 5. Access notes

- Test order: (1) Congreso Visible search for the project id; (2) its project record for gazette numbers and files; (3) Congreso Visible files, else Legibus by number; (4) `gazette_scan.py DIR --term "impuesto al patrimonio" --article <n>`; (5) render image-only signature pages.
- On Windows `python -I` ignores `PYTHONUTF8`; use `python -X utf8`.
- Combined files: Congreso Visible joins several gazettes of one stage into one PDF (e.g. `1380/22, 1387/22, 121/23.pdf`), and a vote record may link a second copy of the same gazette.
- Language: Spanish. No scans needing OCR were met.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-11-08 | R013 | Ley 2277: Gaceta 121/2023 (Senate plenary 2 Nov 2022), wealth-tax passages of Gacetas 175/2023 and 1616/2022 | 66 No votes on deleting art. 31 (65 rows), 3 speeches | The other gazettes of the bill |
| 2026-12-10 | R018 | Ley 2277: all 24 files on Congreso Visible project 12558 (bill 917/22; ponencias 1199, 1200, 1358, 1359, 1364, 1367/22; conceptos 1039, 1219, 1220, 1248, 1252, 1284, 1317, 1381, 1396/22; plenary actas 1380+1387/22+121/23 and 1385/22+137+175/23; committee actas 1283+1309+1616/22; conciliation 1412/22, 107/23, 1739/22; law 863/23). PL 070/2020: Gacetas 650, 977, 1402/2020. PL 066/2021: 948 and 1634/2021. S310/2020: 337, 366, 498/2020. PL 004/2026: 868 and 1721/2026. PL 477/2026: 1717, 1885, 1958, 1971, 1974, 1985, 1986/2026 | 12 evidence rows, 2 new actors (Juvinao, Vargas de la Hoz), 3 exclusions; no new vote rows: every other Ley 2277 vote on the wealth tax was a block. No Cámara Representative spoke for the tax. CUT's own statement found (cut.org.co). | Acta of the 3-4 Dec 2026 committee vote on PL 477 (not yet published); Gacetas 1935, 1936, 1972, 1973/2026 (no file on Congreso Visible); ponencias of Ley 2277 read by search only |

## 7. Known gaps and next steps

1. PL 477/2026: read the acta of the joint committees' first debate (3-4 Dec 2026) when published. A named vote on the repeal article alone (or on a proposal to strike it) would give rows. Then follow the bill to the plenaries.
2. The four 2026 companion gazettes without files on Congreso Visible (1935, 1936, 1972, 1973) via Legibus.
3. Earlier wealth-tax laws (Ley 2010 de 2019, Ley 1739 de 2014, Ley 1370 de 2009) and the 2024-2025 financing bills (lead D0005) have not been read.
4. Departmental assemblies and municipal councils: not searched.
