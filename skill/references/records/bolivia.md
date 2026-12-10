# Bolivia: where the official record is and how to read it

Written on 10 December 2026 (run R017, issue #384) while reading the record of Ley 1357 (Impuesto a las Grandes Fortunas, IGF) and of the 2025-2026 bill to repeal it. Every route below was tested that day from a Windows machine in Europe with `curl`, Python, Tesseract OCR and the Claude in Chrome extension. Nothing here is a source for a claim in the register; the register's own sources are.

**What counts.** The IGF: an annual tax on the net fortune of individuals above Bs 30 million, at 1.4%, 1.9% and 2.4% with fixed deductions (Ley 1357 of 28 December 2020, regulated by DS 4436), and every attempt to repeal or change it. The financial transactions tax (ITF, Ley 3446) is not a wealth tax; it shows up because the 2025 repeal bill bundled the two.

## 0. The short version

- **The Chamber of Deputies site works with scripts.** `diputados.gob.bo` is WordPress with an open REST API: bills (`/wp-json/wp/v2/ley`), news (`/noticias`), files (`/media/<id>`), pages. Its own PDFs download with `curl`.
- **The Chamber's bill API starts in December 2020** (site relaunch) and does **not** hold PL 033/2020-2021, the IGF bill. Its files survive only on the old host `www.diputados.bo`, through the Wayback Machine.
- **The Chamber's plenary record (El Redactor) is online only from November 2023.** The December 2020 debates on the IGF are not online.
- **The Senate** (`senado.gob.bo`) did not answer `curl` (connection failure) but loads in Chrome; it is a Nuxt app over JSON APIs and shows legislation from 2025-2026 only. Calling its APIs from the page was refused here; do not try.
- **The Gaceta Oficial** (`gacetaoficialdebolivia.gob.bo`) did not answer `curl` and did not load in Chrome. Use Lexivox (`lexivox.org`, text with signatures) and the tax authority's copies (`impuestos.gob.bo`, which serves its PDFs to scripts).
- **Most bill documents are scans.** Render with PyMuPDF at 200 dpi and OCR with Tesseract (`-l spa`, installed at `C:\Program Files\Tesseract-OCR`); check signature pages on the image itself.

## 1. Bills, motions and proposals

| Source | Address | What it holds | Result on 10 Dec 2026 |
|---|---|---|---|
| Chamber bills API | `https://diputados.gob.bo/wp-json/wp/v2/ley?per_page=100&page=N&_fields=id,date,link,acf,class_list` (55 pages, 5,480 entries) | One entry per bill or law: `acf.descripcion` (full title), `acf.estado_de_ley`, `acf.archivo_ley` (media id of the PDF), file fields for initial text, committee reports, approved and sanctioned text (mostly empty), `class_list` with committee and legislature | Works. `?search=` only searches title and content, which are mostly empty, so download all pages and grep `acf.descripcion`. Only PL 115/2025-2026 mentions the IGF |
| Chamber file | `https://diputados.gob.bo/wp-json/wp/v2/media/<archivo_ley>` gives `source_url` | The bill PDF | Works. PL-115-2025-2026.pdf is a 4-page scan |
| Old Chamber site (to Nov 2020 / early 2021) | `http://www.diputados.bo/sites/default/files/leyes/2021/{inicial,informes,aprobado,modificado}/...` | Initial bill (`PL-033-2020.pdf`), committee report (`INF-PL-033-2020.pdf`), Chamber-approved text (`PLA-033-2020.pdf`), Senate-modified text (`PL-CM-033-2020-2021.pdf`) | Host gone; Wayback only. List with `http://web.archive.org/cdx/search/cdx?url=diputados.bo/sites/default/files/leyes/*&collapse=urlkey` and fetch with the `id_` suffix. **The 2021 captures of the report and the Senate text are cut at 1 MiB**; check `x-archive-orig-x-crawler-content-length` and use the 30 April 2022 captures, which are complete |
| Senate | `https://www.senado.gob.bo/` (Chrome) | Legislation 2025-2026 and 2026-2027: sanctioned laws, bills approved, in revision, returned with modifications, rejected | Loads in Chrome only. Nothing from 2020 |
| Laws | `https://www.lexivox.org/norms/BO-L-N1357.xhtml`; SIN listing `https://www.impuestos.gob.bo/index.php/leyes/` | Final text with signatures; list of tax laws in force | Both work with scripts |

**Numbering.** The Chamber numbers bills `PL N° NNN/YYYY-YYYY` by legislative year (which runs from November): the IGF bill is **PL 033/2020-2021** (the Executive's note is MP-VCGG-DGGLP-N° 437/2020); the repeal bill is **PL 115/2025-2026** (stamped PL-115/25). The Senate keeps the Chamber's number when it revises a bill. Files add a prefix: `PL-` initial, `INF-PL-` committee report, `PLA-` approved by the Chamber, `PL-CM-` returned by the Senate with modifications. The issue's search term "PL 151/2020" matched nothing on either site.

**Search terms** (Spanish): `Impuesto a las Grandes Fortunas`, `grandes fortunas`, `IGF`, `Ley 1357` / `Ley N° 1357`, `fortuna neta`, `abroga la Ley N° 1357`, `PL 033/2020-2021`, `PL 115/2025-2026`. Warning: `fortunas` also finds the anti-corruption law `Investigación de Fortunas` (Ley 004) and people named Fortunato; `patrimonio` finds heritage declarations.

**Sponsors.** Both IGF bills are Executive bills (President Luis Arce in 2020, President Rodrigo Paz in 2025, under art. 162.I.3 of the Constitution), so there is no sponsor list. The named support is in the committee reports' signature pages.

**Government material.** The exposición de motivos is inside the bill PDF. The tax authority (SIN) publishes the regulations (DS 4436), deadline resolutions (RND 102600000009) and annual reports with IGF collections and taxpayer counts (M0002, M0004, M0005, M0009-M0012).

## 2. Debates and votes

- **Committee reports** (`INF-CPPEyF - N° NNN`, Comisión de Planificación, Política Económica y Finanzas) end with the members' names and handwritten signatures, by committee (comité). Members on leave are marked `LICENCIA`; members who did not sign leave the line blank or `(no firma)`. A signature on a report that recommends approval of a bill whose only subject is the wealth tax is the member's own act, recorded as `report`, grade A. For PL 033/2020-2021 (7 December 2020) 8 of 13 signed. The 2026 reports are printed in El Redactor with `Firman:` and the names in text.
- **Plenary record (El Redactor).** Monthly PDF volumes, text (not scans), 280-800 pages, published about six months later. Index: the page `https://diputados.gob.bo/el-redactor-camara-de-diputados/` embeds them as flipbooks; the PDF URLs are in the page content (`/wp-json/wp/v2/pages?slug=el-redactor-camara-de-diputados`, field `"source"`). November 2023 to September 2026 were online. Speaker labels: `DIP. CLAROS LORA LISSA AMANDA:` (surnames first, capitals), `PRESIDENTE:`, `SECRETARIO:`. Each sitting opens with `SESIÓN ORDINARIA` and the date (`LA PAZ, MIÉRCOLES 11 DE FEBRERO DE 2026`).
- **Votes.** Plenary votes are by show of hands (`sírvanse a levantar la mano`); the Secretary reports only `Unanimidad`, `Mayoría absoluta` or `Más de dos tercios (2/3)`. No names and no party breakdown are printed, so a vote gives no rows. Bills are voted `en Grande` (whole) and `en Detalle` (each article).
- No per-member tally was found for any IGF vote, in 2020 or 2026.
- **What happened to the IGF repeal.** The committee (10 February 2026) cut the IGF from PL 115/2025-2026 and kept only the ITF repeal; the plenary of 11 February 2026 passed that single article (Ley 1717 of 10 April 2026 repealed the ITF). The IGF is still in force (SIN RND of 24 March 2026, M0004).
- **The 2020 debates.** The Chamber approved the bill on 9 December 2020 (with a 2020-2021 time limit); the Senate on 17 December 2020 made the tax permanent and returned it; the Chamber then had to accept the changes before promulgation on 28 December (no document of that step was found). The transcripts are not online.

## 3. Members, parties, seats

- Current Chamber (2025-2030): `https://diputados.gob.bo/diputados/` and `/wp-json/wp/v2/diputados`; see `bodies.csv` B0001 for how titulares are told from suplentes. Current Senate: the Senate site in Chrome (B0002).
- Members of 2020-2025 have no list on either site now. Use Chamber news (`/wp-json/wp/v2/noticias?search=<surname>&before=2025-11-01T00:00:00`), which usually gives the party in brackets (`(MAS-IPSP)`, `(CC)`, `(Creemos)`), and the OEP candidate lists of 2020 (`fuentedirecta.oep.org.bo`).

## 4. Other official records

- SIN annual reports (memorias) carry the IGF yield and the number of registered taxpayers each year (read for 2021-2025).
- The Ministry of Economy (`economiayfinanzas.gob.bo`) did not answer `curl`.
- No Constitutional Court ruling on Ley 1357 was looked for in this run.

## 5. Access notes

- Order that worked: (1) Chamber bills API, all pages, grep the titles; (2) Wayback CDX on `diputados.bo/sites/default/files/leyes/*` for bills before 2021, checking capture sizes; (3) El Redactor PDFs for the months after a bill entered, searched with PyMuPDF for `fortuna|IGF|1357`, then the item read in full; (4) Chrome for the Senate.
- Scans: PyMuPDF `page.get_pixmap(dpi=200)`, then `tesseract page.png - -l spa`. OCR reads names on typed signature blocks well; always look at the image to see who actually signed.
- Language: Spanish (El Redactor lists a Quechua translation and transcription officer among its staff).

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-11-08 | R014 | Ley 1357 (28 Dec 2020), DS 4436, PL-033 pages 1-5, RND 102600000009, SIN memoria 2025, Chamber release of 11 Feb 2026, SIN law list, Ley 1733 (searched) | M0001-M0008; no vote lists | Gaceta search; December 2020 votes |
| 2026-11-29 | R016 | SIN memorias 2021-2024 (IGF sections), Ley 1717 | M0009-M0013 | December 2020 per-member votes |
| 2026-12-10 | R017 | PL 033/2020-2021 in full (9 pp.); committee report INF-CPPEyF N° 002 (7 Dec 2020, 18 pp.); Chamber-approved text (9 Dec 2020); Senate-modified text (17 Dec 2020); PL 115/2025-2026 (15 Dec 2025); El Redactor Feb 2026, sitting of 11 Feb 2026, IGF item pp. 164-188 (all speeches); El Redactor Dec 2025, Jan and Mar 2026 (searched) | 6 signature rows (Yujra, Zenteno, Tarifa, Hinojosa Rojas, Santos Mamani, Mayta), 1 plenary speech row (Claros); 5 new actors; 2 leads (Choque Ayca, Morales Ríos); M0014-M0021. Plenary votes by show of hands, no names | 2020 plenary transcripts of both chambers; Senate committee report of Dec 2020; El Redactor Apr-Sep 2026 not searched |

## 7. Known gaps and next steps

1. The December 2020 plenary debates (Chamber 9 December, Senate 17 December, the Chamber's acceptance of the Senate changes): the printed Redactor of the 2020-2021 legislature, or the Chamber's and Senate's archives on request. Speeches there would name the MAS deputies who defended the bill.
2. The Senate's committee report on PL 033/2020-2021 (Comisión de Planificación, Política Económica y Finanzas of the Senate): not found online.
3. Leads D0012 (Elías Choque Ayca) and D0013 (Dora Lizeth Morales Ríos): signed the 2020 report; add once party and whether alive are established.
4. Search El Redactor April to September 2026 and later volumes for any new IGF repeal or reform bill; check the Chamber bills API for a new bill with `1357` in its title.
5. The Gaceta Oficial: try again in a browser; if it loads, record its search URL here.
