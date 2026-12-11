# France: where the official record is and how to read it

Guide to French parliamentary and government records on wealth taxation. For the seat-chart adapter see [references/countries/fr.md](../countries/fr.md); for scope and run notes see `data/france/area_profile.md`.

## 1. Bills, motions and proposals

- **Assemblée nationale — Dossiers législatifs & textes**: `https://www.assemblee-nationale.fr/dyn/17/dossiers` (17th legislature, July 2024–) and `/dyn/16/dossiers` (16th legislature, 2022–2024). Bill PDFs follow `https://www.assemblee-nationale.fr/dyn/<leg>/textes/l<leg>b<num4>_proposition-loi.pdf` (e.g. `l17b0768_proposition-loi.pdf`) or `/17/pdf/propositions/pion<num4>.pdf`. Amendments follow `https://www.assemblee-nationale.fr/dyn/17/amendements/<dossier>/AN/<num>.pdf`.
- **Sénat — Dossiers législatifs & amendements**: `https://www.senat.fr/dossier-legislatif/<slug>.html` (e.g. `pjlf2026.html`, `pjlf2027.html`). Individual amendments follow `https://www.senat.fr/amendements/<session>/<bill_num>/Amdt_<num>.html` (e.g. `2025-2026/138/Amdt_I-643.html`).
- **Search terms (French)**: `impôt plancher`, `taxe Zucman`, `impôt sur la fortune`, `impôt de solidarité sur la fortune` (ISF), `impôt sur la très grande fortune`, `contribution exceptionnelle sur le patrimoine`, `ultrariches`, `patrimoine net`. Watch out for `IFI` (*impôt sur la fortune immobilière*, real estate only — excluded) and `CDHR` (*contribution différentielle sur les hauts revenus*, income tax — excluded).
- **Sponsors and co-sponsors**: printed on page 1–2 of Assemblée nationale proposition de loi PDFs (`présentée par Mme/M. ... et les membres du groupe ...`) and in the Assemblée open-data XML/JSON (`Dossiers_Legislatifs.json`).

## 2. Debates and votes

- **Assemblée nationale plenary debates**: `https://www.assemblee-nationale.fr/dyn/17/comptes-rendus/seance/`.
- **Assemblée nationale roll calls (scrutins publics)**:
  - Web pages: `https://www.assemblee-nationale.fr/dyn/17/scrutins/<N>` (HTML, directly fetchable). Each parliamentary group has a `<li class="relative-flex">` block starting with `Pour : <count>` containing `<a href="/dyn/deputes/PA...">Mme/M. Name</a>`.
  - Open data: `Scrutins.json` and `AMO30` actor files on `https://data.assemblee-nationale.fr/`.
- **Sénat plenary debates**: `https://www.senat.fr/seances/s<YYYYMM>/s<YYYYMMDD>/s<YYYYMMDD>_mono.html` (single-file HTML for the whole day's sitting, speaker tags `<!--cri:intervenant mat="..." nom="..."-->`).
- **Sénat roll calls (scrutins publics)**: `https://www.senat.fr/scrutin-public/<session_start_year>/scr<session_start_year>-<N>.html` (e.g. `2024/scr2024-322.html` for 12 June 2025; `2025/scr2025-63.html` for 28 Nov 2025). Note: amendments rejected *à main levée* (show of hands), such as the 28 Nov 2025 Zucman fallback amendments (`I-185 rectifié`, `I-1640 rectifié bis`), have no scrutin page.
- **Sénat session lists of scrutins**: `https://www.senat.fr/scrutin-public/scr<year>.html` (one page per session start year, every scrutin with its title; the directory listing is 403 but these pages load). A finance-bill amendment scrutin names the amendment and the article it follows ("après l'article 3"), not its subject, so open the amendment page (`https://www.senat.fr/amendements/<session>/<texte>/Amdt_<num>.html`, linked from the scrutin page) to see what it does. On a scrutin page, the alphabetical list under "Ont voté pour" has the names as printed.
- **How to find every wealth-tax amendment in a finance bill**: the Assemblée scrutin titles do not name the subject either. Download the open-data amendment file (`https://data.assemblee-nationale.fr/static/openData/repository/17/loi/amendements_div_legis/Amendements.json.zip`, about 390 MB; file names `PRJL<bill>/AMANR5L17PO838901B<texte>P1D1N<num>.json`, `PO838901` is the séance publique, `P1` the first part, texts 324 = PLF 2025, 1906 = PLF 2026, 3210 = PLF 2027), keep the amendments whose dispositif mentions `885 A`, `impôt plancher`, `solidarité sur la fortune`, `ultrariches`, and match their numbers to the scrutin titles from `Scrutins.json`. Identical amendments (same dispositif) are covered by the one scrutin "et les amendements identiques". The 16th-legislature file is served truncated; for PLF 2023 (texte 273) open each amendment page (`/dyn/16/amendements/0273A/AN/<num>`) instead.
- **Per-member names**: the Assemblée scrutin page prints names only for the groups that split; for the full "pour" list use `Scrutins.json` (`ventilationVotes` → `decompteNominatif` → `pours`) and the AMO30 actor file (`AMO30_tous_acteurs_tous_mandats_tous_organes_historique.json.zip`) for civility, first name, name, mandates and date of death. Read `miseAuPoint` in the same JSON: a deputy listed "pour" may have corrected to against or not voting, and one who was not counted may have meant to vote for.
- **How articles are numbered**: finance bill (`PLF`) wealth-tax amendments are typically tabled *après l'article 2*, *après l'article 3* or *après l'article 4* of Part 1, proposing new articles `885 A` onward of the *Code général des impôts*.

## 3. Members, parties, seats

- **Assemblée nationale**: `data.assemblee-nationale.fr` (active deputies + organs zip, 577 seats, grouped by abbreviation `LFI-NFP`, `SOC`, `EcoS`, `GDR`, `LIOT`, etc.). No Wikidata IDs in open data; matched by name in `skill/scripts/seats.py`.
- **Sénat**: `https://www.senat.fr/data/senateurs/ODSEN_GENERAL.csv` (348 active senators with `État = ACTIF` and group).

## 4. Other official records

- **France Stratégie**: *Comité d'évaluation des réformes de la fiscalité du capital* (`strategie-plan.gouv.fr`), final report Oct 2023 (ISF 2017 scale, IFI revenue, departures).
- **Conseil constitutionnel**: `https://www.conseil-constitutionnel.fr/decision/<year>/<ref>.htm` (e.g. `2026-901 DC` on the 2026 finance law; `2010-44 QPC` on ISF history).
- **DGFiP**: annual ISF statistical series (`impots.gouv.fr` / `data.economie.gouv.fr`).

## 5. Access notes

- `assemblee-nationale.fr`, `senat.fr`, `conseil-constitutionnel.fr`, and `strategie-plan.gouv.fr` all respond cleanly to standard HTTP requests (`urllib`/`requests`) without CAPTCHA or JS rendering.
- `https://www.senat.fr/scrutin-public/2025/` directory listing returns `403 Forbidden`, but individual `scr2025-<N>.html` pages load directly.
- `legifrance.gouv.fr` answers scripted requests with 403; use the browser (R021 read article 7 of the 2026 finance law that way). The Sénat member file `https://data.senat.fr/data/senateurs/ODSEN_GENERAL.csv` is cp1252 with `%` comment lines before the header.
- All documents are in French.

## 5b. How the votes and rows are kept (decided in R024)

- **One vote row per person per budget debate.** A deputy who voted for a dozen wealth-tax amendments in the same first reading gets one row, on the first scrutin of that debate in which they voted for (the debates are PLF 2023, 2025, 2026 and 2027 in the Assemblée, PLF 2024 in the Sénat). A different act (the vote on PPL 768, a signature on another amendment) is a different row. Co-signers of a voted amendment get a `motion_signature` row only if they have no vote row from the same debate. For a debate with no named vote (Sénat, PLF 2026) each named signer gets one signature row.
- **A vote on a deletion amendment** counts as support when the deputy's group backed the bill and the deputy did not vote on the article or the bill (scrutin 853, 26 rows). RN deputies also voted against that deletion but abstained on the article and the bill, so none is recorded.
- **Not counted**: scrutins on opponents' amendments to PPL 768 (854-877, 879-880), Dutreil, inheritance, life-insurance and IFI-allowance amendments, and sub-amendments that only change the thresholds of a text (3301, 3302, 3307-3313).
- **Open decision for the maintainer: IFI reforms.** Several amendments turn the real-estate IFI into a tax on more asset classes: the RN's *impôt sur la fortune financière* (same rates and thresholds as the old ISF, professional assets excluded; PLF 2023 scrutin 327, PLF 2025 91, PLF 2026 3292 and 5023, PLF 2027 864), Mattei's adopted *impôt sur la fortune improductive* (scrutin 3314, with sub-amendments 3307-3313), Sas's *impôt sur la fortune improductive / personnelle* (90 and 8863), Brun's amendments adding cash and unit-linked life insurance (92, 5024), and the Sénat's *contribution des hauts patrimoines* (2025 scrutin 66, adopted 204 to 135). `definition-and-grades.md` lists `partial_wealth` ("a recurring tax on net holdings of a broad asset class, e.g. financial assets") but excludes a tax on one type of property. These 11 scrutins are tracked as `related` documents with the decision in `gaps`, and no rows are added for them. If the maintainer decides they count, the RN and Dem members would qualify, which is a large change; do not add them without that decision.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-10-20 | R001 | PPL 768, 246, 2193, 648, 359, 2563, PPR 2164; AN scrutins 878, 881, 3295-3303; Sénat scrutin 322 | Initial register of deputies, senators, cosponsors | Full text of bills beyond page 1-2 |
| 2026-11-01 | R002 | AN bills 768, 246, 2193, 359, 648, 2563; Finance committee report 930; Sénat committee summary | 4 new actors, 37 cosponsor evidence rows | — |
| 2026-11-08 | R007 | France Stratégie 2023 report & avis; CC 2010-44 QPC, 2026-901 DC; PLF 2027 amendments I-471, I-38, I-2566; scrutins 8859-8861 totals | 18 documents tracked in `documents.csv` | Per-member rows for scrutins 8859-8861 |
| 2026-11-14 | R008 | AN scrutins 8859, 8860, 8861 (16 Oct 2026) per-member Pour lists; Sénat sitting 28 Nov 2025 (`s20251128_mono.html`) & scrutin 63/I-643 check | 3 new deputies (`A0393`-`A0395`), 35 `vote` rows (`E00771`-`E00805`); verified Nov 28 2025 Zucman fallback amendments were voted *à main levée* | Remaining partial annexes in France Stratégie 2023; PLF 2027 I-471/I-38/I-2566 full co-signatory lists |
| 2026-12-11 | R024 | PPL 768 dossier: text, report 930, compte rendu of 20 Feb 2025 (2e and 3e séance), scrutins 853 and 878, T.A. 58, Sénat report 689 and *L'essentiel*, compte rendu of 12 Jun 2025, Sénat amendments 1-8, PPL 1579; AN scrutins on wealth-tax amendments in PLF 2023 (322-332), 2025 (84-89), 2026 (3295-3315), 2027 (8856-8862); Sénat scrutins 2023-69, 2023-70; Sénat sitting 28 Nov 2025 floor-tax amendments; amendments I-38 and I-2566; PPL 246, 2193, 648, 2563; Elabe poll, CC commentary, France Stratégie avis, DGFiP ISF series | 13 new actors (A0634-A0646), 582 evidence rows: 331 votes, 142+83 co-signatures, 26 speeches; 6 exclusions | Résumé of the 2026 finance law beyond article 7 (Légifrance 403); France Stratégie report chapters on PFU, dividends, literature, OECD; commentary of report 930 and report 689; PPL 359 articles 885 C-885 T |

## 7. Known gaps and next steps

- **Decision needed**: do the IFI reforms listed in section 5b count as `partial_wealth`? Until decided, their 'pour' voters are not recorded (scrutins 327, 90, 91, 92, 3292, 3314, 5023, 5024, 8863, 8864 and Sénat 2025-66).
- Debates on the budget bills were read only where a scrutin or an amendment names the tax: the plenary speeches of the PLF 2023, 2025, 2026 and 2027 debates (AN, Sénat) were not read, so deputies and senators who spoke for the tax there without voting or signing are not yet recorded. Sénat PLF 2025 (Nov 2024) has no scrutin on a wealth-tax amendment in the session list; its ISF amendments fell on a show of hands and their signers were not harvested.
- Second reading of PPL 768 (no. 1579) and the PLF 2027 *nouvelle lecture* (texte 3609, amendments filed 10 Dec 2026) have no vote yet; re-check the AN dossier and `Scrutins.json`.
- The Sénat compte rendu of 28 Nov 2025 calls the RDSE 1% amendment `I-1640 rectifié bis` once; the Sénat's own page shows it is `I-2640 rectifié bis` (`I-1640` is an unrelated amendment on regional grants).
- Open documents: the 2026 finance law beyond article 7 (browser needed), the France Stratégie 2023 report chapters on the PFU, dividends and the OECD comparison (no recommendation on wealth taxation anywhere in its 316 pages), the commentary pages of reports 930 and 689, and the articles 885 C-885 T of PPL 359.
