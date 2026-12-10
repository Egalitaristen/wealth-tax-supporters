# Venezuela: where the official record is and how to read it

Written in run R017 (2026-12-10, issue #397) after reading the Gacetas of the Impuesto a los Grandes Patrimonios (IGP) in full and testing the official sites. Country material for the story and seats: `data/venezuela/area_profile.md`. Nothing here is a source for a claim in the register; the register's own sources are.

Key facts: the IGP was **not passed by the Asamblea Nacional (AN)**. It was decreed by the **Asamblea Nacional Constituyente (ANC)** of 2017-2020, a parallel body elected in 2017 that most opposition parties boycotted and many governments do not recognise. It gave itself power to pass "leyes constitucionales". The ANC was dissolved in December 2020 and its website went with it.

| Date | Document | What it did |
|---|---|---|
| 2 Jul 2019 | ANC plenary, Ley Constitucional que crea el Impuesto a los Grandes Patrimonios, Gaceta Oficial 41.667 (3 Jul 2019), `documents.csv` M0001 | Created the tax: 0.25% to 1.5% of net wealth set by the Executive, 0.25% until changed; thresholds 36m tax units (individuals) and 100m (companies) |
| 15 Aug 2019 | ANC *Aviso Oficial*, law reprinted "por error material", Gaceta 41.696 (16 Aug 2019), M0002 | Rewrote 12 articles: one threshold of 150m tax units for *sujetos pasivos especiales*, accrual on 30 September, first period 30 Sep 2019 |
| 19 Aug 2019 | Seniat Providencia SNAT/2019/00213, Gaceta 41.697, M0004 | Implementing rules: filing and payment 1 Oct to 30 Nov each year |

No amendment, rate decree or repeal has been found since. The rate has stayed at 0.25% (Second transitional provision; no Executive decree changing it was found). The exemptions power in art. 14 has not been used for the IGP as far as searches show (the exoneration decrees of 2022-2025 are for the IGTF and ISLR). The Seniat's December 2026 reform package for the AN (Código Orgánico Tributario, IVA, ISLR, Ley de Armonización Tributaria) had no published text naming the IGP on 2026-12-10.

## 1. Bills, motions and proposals

- **ANC acts**: published only in the Gaceta Oficial. The ANC had no bill register, no published first or second readings, and no committee reports for this law. The text published is the law as approved; there is no statement of reasons (*exposición de motivos*) or preamble beyond the ANC's standard formula citing arts 347-349 of the Constitution.
- **Gaceta Oficial** (`http://www.gacetaoficial.gob.ve`, http only): each issue has a page `http://www.gacetaoficial.gob.ve/gacetas/<number>` (e.g. `/gacetas/41696`) whose HTML holds the PDF link `storage/<year>/T0287000xxxxx-0-<number>...pdf`. The file name contains an internal id, so get it from the issue page. On 2026-12-10 the issue pages answered 200 and the 41.667 PDF downloaded, but the next two PDF requests (41.696, 41.697) got a 403 "Forbidden" HTML page: pace requests or use a browser. The site has no full-text search usable by script (the search is a JavaScript app).
- **Copies that work by script** (all 200 with a browser User-Agent): law firms and chambers republish the Gaceta pages as PDFs: Travieso Evans (`traviesoevans.com/memos/GO-<number>-<ddmmyyyy>-<title>.pdf`; find the link through its WordPress API, e.g. `https://www.traviesoevans.com/travieso/wp-json/wp/v2/posts/5689`), Venamcham (41.696), finanzasdigital.com. Text layers are partly scrambled (two-column pages and overlaid watermarks): `pdftotext -enc UTF-8` reads the articles, but signature blocks and some Seniat pages are images, so render the page (PyMuPDF, 110 dpi or more) and read it.
- **Asamblea Nacional**: `https://www.asambleanacional.gob.ve/leyes/sancionadas`, `/leyes/proyectos` and `/leyes/vigentes` are server-rendered HTML (200 by script, paginated with `?page=<n>`); the site search (`/buscar?q=`) returns 403 to scripts. No AN bill on the IGP or any other net wealth tax was found in the lists checked on 2026-12-10 (the site shows only recent legislatures; the 2015-2020 AN's bills were not checked). The 2023 "Ley de Impuesto al Patrimonio" for Venezuelans abroad announced by Luis Eduardo Martínez was never filed (see `area_profile.md`).
- **Search terms (Spanish)**: `impuesto a los grandes patrimonios`, `IGP`, `Ley Constitucional que crea el Impuesto a los Grandes Patrimonios`, `impuesto al patrimonio`, `grandes fortunas`, `impuesto a la riqueza`, `sujetos pasivos especiales` (the taxed group), `patrimonio neto`, `unidades tributarias`, `reimpresión por error material`. Look-alikes to exclude: `Impuesto a las Grandes Transacciones Financieras` (IGTF, a payments tax, also abbreviated in search results as a "grandes" tax), `patrimonio cultural` (AN heritage laws), `declaración jurada de patrimonio` (asset declarations of officials), `impuesto sobre la renta`.
- **Government proposals**: President Maduro proposed a wealth tax in 2017 (E00013); the ANC economy commission chaired by Andrés Eloy Méndez brought the 2019 text. No ministry or commission document was published.

## 2. Debates and votes

- **No official session record was found.** The ANC did not publish a *Diario de Debates* or *actas* online that any search reaches (the 1999 Constituent Assembly's debates were printed in a *Gaceta Constituyente*; nothing equivalent for 2017-2020). `anc.gob.ve` and `www.anc.gob.ve` do not resolve. The Wayback Machine returned "Temporarily Offline" for every CDX and page request on 2026-12-10, so its copies of the ANC's press notes for 2 July 2019 are untested (M0003, unread).
- **How the vote was taken**: EFE (El Español, 3 Jul 2019) reports the plenary approved the bill **"en bloque"**, not article by article. No count, no roll call and no named vote is reported anywhere, and the Gaceta shows only the signatures of the board. Whether the block vote was by acclamation or by show of hands is not on any record found. **A block vote with no names gives no rows.** The ANC had 545 members, nearly all from the PSUV-led alliance, but no attendance list for 2 July 2019 has been found, so the party-group rule does not arise.
- **Named speakers** come only from the press: Andrés Eloy Méndez (chair of the economy commission, presented the law) and Orlando Camacho (who also presented it), quoted by EFE and El Universal (E00002, E00008, E00009).
- **Signatures**: the law (41.667) and the reprint notice (41.696) are signed under "Cúmplase" by Diosdado Cabello (president), Tania Díaz (first vice-president) and Gladys Requena (second vice-president), and attested by Fidel Vásquez (secretary) and Carolys Pérez (deputy secretary). The three officers are in the register for signing the law (E00005, E00050, E00051); a signature on the reprint notice is the same formal act and needs no second row (E00006 and E00015 predate this rule). The two secretaries attest and are not counted.
- **Articles across versions**: the reprint renumbers the end of the law (the old art. 25 on returns is dropped; arts 26-30 become 25-29; transitional provisions grow from six to eight). Cite the reprint (41.696) for the law in force and 41.667 for what was approved on 2 July 2019.

## 3. Members, parties, seats

- ANC (545 constituents, 2017-2020): no official member list was found online after the site closed; the board is known from the Gaceta signatures. `bodies.csv` B0001 therefore has no seat chart.
- Asamblea Nacional: current deputies at `https://www.asambleanacional.gob.ve/diputados` (HTML; principals and alternates, party as the AN shows it), read for `seats.csv` (B0002, 285 seats, January 2026).

## 4. Other official records

- Seniat: Providencia SNAT/2019/00213 (M0004); yearly filing calendars for *sujetos pasivos especiales* (2026: Providencia SNAT/2025/000091, art. 1(h), schedules IGP returns in October-November 2026); press releases on mppef.gob.ve (E00004). IGP yield figures were not searched in this run. The Seniat portal `declaraciones.seniat.gob.ve` timed out by script (K00003).
- Tax unit (sets the threshold in bolívares): Providencias SNAT/2023/000031 (Gaceta 42.623) and SNAT/2025/000048 (Gaceta 43.140), see `area_profile.md`.
- Courts: no ruling of the TSJ's Sala Constitucional or Sala Político-Administrativa on the IGP was found; challenges to the ANC's competence were made in the press and in a 2020 legal book (Meleán Brito), not in court records read here.

## 5. Access notes

- By script: `gacetaoficial.gob.ve` issue pages and (paced) PDFs, over http; law-firm copies; `asambleanacional.gob.ve` list pages.
- Blocked or gone: `anc.gob.ve` (no DNS); AN site search (403); Gaceta PDFs after a few quick requests (403); Wayback (offline on 2026-12-10); Aporrea and La Patilla answer bot checks (earlier runs).
- Claude in Chrome: the Wayback calendar pages navigated away on load ("page navigated to a different domain") while the Archive was offline; retry when it is back.
- Scans: Seniat providencias in the Gaceta are often images on the page; read them on a rendered page.
- Language: Spanish throughout.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-11-03 | R001-R002 | Gaceta 41.696 (signatures), Gaceta 41.667 (Díaz's signature), Seniat notice 2024 | Díaz, Cabello (reprint), Seniat | The 2 July 2019 session |
| 2026-11-29 | R016 | Gaceta 41.667 on the official site and the law-firm copy | Cabello and Requena signatures on the law (E00050, E00051) | Session record |
| 2026-12-10 | R017 | Gaceta 41.667 in full (M0001), Gaceta 41.696 in full (M0002), Gaceta 41.697 Providencia SNAT/2019/00213 (M0004); AN law lists | No new supporters: every signer is already in the register. No named vote exists: approved "en bloque" | ANC session record of 2 July 2019 (M0003): not found; Wayback offline |

Never write "no roll call" or "no statements" in the register's area profile unless this table shows the relevant sittings were read.

## 7. Known gaps and next steps

- Retry the Wayback Machine for `anc.gob.ve` press notes and any session summary of 2 July and 15 August 2019 (who spoke, whether a vote count was announced).
- State media (VTV, AVN, Correo del Orinoco, Últimas Noticias) coverage of the session may name further constituents who spoke for the law; their own words in the plenary would be grade A speeches.
- Watch the Seniat reform package in the AN (December 2026) and the Gaceta for any change to the IGP, its rate or the *sujetos pasivos especiales* rules.
