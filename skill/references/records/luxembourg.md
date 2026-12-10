# Luxembourg: where the official record is and how to read it

Written in run R012 (2026-12-10) for issue #400, by reading the Chambre des Députés record on Motion 4406 (13 November 2024) in full and testing the Chamber's site and open data. Every URL and method below was tested on that date; failures are stated.

Key facts for Luxembourg: one chamber of 60 deputies (Chambre des Députés, `chd.lu`). The tax on the net wealth of individuals was repealed with effect from 2006 (law of 23 December 2005; `documents.csv` M0001, M0002); the corporate wealth tax still exists. **Every plenary vote is electronic and named**: the Compte rendu prints the full list of names under "Ont voté oui / non / Se sont abstenus", and the open data repeats it per member. No group-vote rule is needed here. Debates are mostly in Luxembourgish; motions, bills and written questions are in French.

## 1. Bills, motions and proposals

**Local terms** (use all, French, German and Luxembourgish): French `impôt sur la fortune`, `impôt sur la fortune des personnes physiques`, `impôt minimal mondial sur la fortune`, `milliardaires`, `ultra-riches`, `personnes très fortunées`, `grandes fortunes`, `taxation des fortunes`; German `Vermögensteuer`, `Vermögenssteuer`, `Milliardärssteuer`, `Reichensteuer`; Luxembourgish `Verméigenssteier`, `Milliardärssteier`, `Ultraräich`, `Mindeststeier fir Milliardären`. Read context every time: `impôt sur la fortune` in a title is usually a **double-tax treaty** ("en matière d'impôts sur le revenu et sur la fortune") or the **corporate** wealth tax (impôt sur la fortune des sociétés, paid by companies; it is not a tax on individuals and does not count). `Ierfschaftssteier` (inheritance tax) and `Quellesteier` (withholding tax on interest) are out.

**Motion and bill pages** (tested, HTML, scripts get 200 with a browser User-Agent):
- Motion or resolution: `https://www.chd.lu/<lang>/motion_resolution/<n>` (`fr`, `de`, `lb`, `en`). Shows status ("Refusé(e)"), the deposit (session number, depositor), the vote total ("Rejetée par 40 voix contre 20 voix") and a link to the deposit document. **No per-member list on this page**; that is in the Compte rendu (section 2).
- Deposit document: `https://wdocs-pub.chd.lu/docs/Motions_Resolutions/Motion_<n>/<yyyymmdd>_Depôt.pdf`. The file name contains a non-ASCII `ô` (in the page HTML it is `Dep%C3%B4t`); a URL with `D%C3%A9p%C3%B4t` returns 404. The deposit is a **scan** (no text layer): OCR with PyMuPDF (render at 250 dpi) and Tesseract (`-l fra`) reads the typed text well; the signatures are handwritten and illegible. The motion text and the signers are printed in the Compte rendu under "(s.)", so read them there.
- Bill dossier: `https://www.chd.lu/fr/dossier/<n>` (activity list, parliamentary documents, opinions, votes); documents at `https://wdocs-pub.chd.lu/docs/Dossiers_parlementaires/<n>/...` (PDF with text).
- Older documents ("exped" series): `https://wdocs-pub.chd.lu/docs/exped/<path>.pdf` (committee minutes, answers to questions, older reports).
- Lists of motions and of bills as open data: datasets 111 (motions, resolutions, interpellations) and 112 (bills) on data.public.lu (section 5). **Stale**: both were last refreshed on 15 July 2024, so Motion 4406 is not in them.
- Site search (`/fr/search`, `/fr/searchfolders`, `/fr/searchactivities`) is JavaScript only: a script gets the empty page. The interventions search has a JSON endpoint (section 2).

**Sponsors:** the depositor is named on the motion page ("Déposé(e) en séance publique n°43 · Sam Tanson") and on the deposit ("Dépôt : Sam Tanson"); co-signers only in the Compte rendu signature line, e.g. "(s.) Sam Tanson, Djuna Bernard, Joëlle Welfring." A motion filed in an heure d'actualité is printed in full in the Compte rendu where it is filed ("Motion 1").

**Known wealth-tax motions and bills:** Motion 4406 "Impôt minimal mondial sur la fortune des milliardaires" (déi gréng, 13 November 2024, rejected 40 to 20): asks the government to press at OECD and EU level for a global annual minimum tax on billionaires and holders of more than USD 100 million. Motion 4799 (20 May 2026) is about income tax brackets, not a wealth tax (M0007). No bill to reintroduce an individual wealth tax has been found. The repeal bill is 5504 (2005).

**Government proposals and consultations:** the finance minister's answers to parliamentary questions (QP 1174 of 2024, QP 4367 of 2026) and committee minutes (Commission des Finances) give the government line and receipts of the corporate wealth tax. The professional chambers' opinions on tax bills (Chambre des salariés, Chambre de commerce) are filed in the bill dossier, e.g. CSL opinion on bill 8676 (M0008).

## 2. Debates and votes

- **Compte rendu des séances publiques** (the official report, "Chamberblietchen"): one PDF per batch of sittings, `https://www.chd.lu/sites/default/files/<yyyy-mm>/CRO_<n>_2023-2028_Internet.pdf` (n° 19 = sittings of November 2024, published in December 2024, about a month after the sitting). Text PDF, three columns; `pdftotext -enc UTF-8` **without** `-layout` gives clean reading order (with `-layout` the columns interleave). Strip soft hyphens (U+00AD) before matching quotes. The page header reads "43e séance · mercredi 13 novembre 2024 · 19 · 27" (CRO number, page). The summary of each sitting (first pages) lists the items and the speakers in order. Speaker labels: `Mme Sam Tanson (déi gréng) |`, `M. Franz Fayot (LSAP) |`, `M. Gilles Roth, Ministre des Finances |`. Speeches are in Luxembourgish, motions in French. The same CRO also prints the written questions and answers of the period at the end (QP 1174 on pp. 94-95 of CRO 19).
- **Named votes:** after "Vote sur la motion 1" the result line ("Jo: 20, Nee: 40") is followed by "Ont voté oui :", "Ont voté non :" and "Se sont abstenus :" with every name, grouped by party in a fixed order (CSV; DP; LSAP; ADR; déi gréng; Piraten; déi Lénk). A proxy vote is printed as "Claude Haagen (par M. Georges Engel)": the vote belongs to the named member, not the proxy holder. Quote the member's name as printed.
- **Open data votes** (dataset 109, `109-votes.csv`, refreshed with each update; the version of 10 December 2026 covers 13 July 2021 to July 2026, 89,433 rows, encoding cp1252): columns `meeting_date, vote_name, vote_type, person_title, lastname, firstname, rattachement_abrv, rattachement_type, vote_result`. Motion 4406 is `vote_name` "MO 1 - HA impôts milliardaires" (MO = motion, HA = heure d'actualité). **Use it to find votes, not as the source of a row:** it files proxy votes under the proxy holder (Georges Engel appears twice and Claude Haagen is missing for Motion 4406), so the printed Compte rendu is the source.
- **Interventions search** (speeches by agenda item): the page `https://www.chd.lu/fr/searchinterventions?searchTerm=<term>` loads its results from `https://www.chd.lu/fr/ajax/searchinterventions?searchTerm=<term>&dDateF=2008-01-01&dDateT=<today>&bFacets=true&bHighlights=true&iStart=0&iSize=50&order=DATE_DESC` (JSON, works by script with a browser User-Agent: `numReg`, `contents[]` with `title`, `subtitle`, `datecreation`, `numseance`, `contributors`, `urlseancesequence`, `urldossier`). It searches the **titles of agenda items, not the spoken text**: `milliardaires` finds the 13 November 2024 debate (35 interventions), `impôt sur la fortune` returns 345 interventions, almost all on tax treaties, and the Luxembourgish and German terms return 0. Large pages (`iSize=100`) are slow (over 2 minutes for four pages). To find words inside speeches, read the CRO PDFs.
- **Attendance:** dataset 107 (presences, since 2018; last refreshed March 2025); the vote list itself shows who took part.
- **Block votes:** a bill is voted as a whole ("Vote sur l'ensemble"); amendments and motions are voted separately and by name. The annual budget law is not evidence.

## 3. Members, parties, seats

- Current deputies: `https://www.chd.lu/en/deputies` (HTML, party group or "sensibilité politique"; groups need 5 seats, so déi gréng, Piraten and déi Lénk are sensibilités); person pages `https://www.chd.lu/en/deputy/<id>` (the id is the `member_ref` in `positions.csv`). Open data: dataset 105 (current deputies) and 106 (former deputies since 1998).
- Term 2023-2028 (elected 8 October 2023): at the vote of 13 November 2024 the vote list shows CSV 21, DP 14, LSAP 12, ADR 5, déi gréng 4, Piraten 2, déi Lénk 2 (current seats in `seats.csv`). A minister's seat is taken by a substitute; deputies who left after that vote (Paulette Lenert, Joëlle Welfring, Marc Baum, David Wagner) are listed as former in `actors.csv`.
- Wikidata covers all deputies; verify by label.

## 4. Other official records

- Answers to parliamentary questions: printed in the CRO and as PDFs under `wdocs-pub.chd.lu/docs/exped/` or `/docs/exped/<yyyy>/<mm>/QP_<id>.pdf`; open data dataset 103.
- Commission des Finances minutes (P.V. FIN) and committee reports in the bill dossiers; the 2005 committee report on the repeal (M0001).
- Administration des contributions directes annual reports (receipts of the corporate wealth tax, M0005); the law of 23 December 2005 in the Mémorial (M0002).
- Professional chambers (Chambre des salariés) file opinions on tax bills; they are public bodies and their adopted opinion is their own evidence (E00009).
- Municipal councils: not searched.

## 5. Access notes

- `chd.lu` HTML pages, the CRO PDFs, `wdocs-pub.chd.lu` and the `ajax/searchinterventions` JSON all answered 200 to `curl` with a browser User-Agent; no captcha. The search pages themselves need a browser (JavaScript).
- Open data: `https://www.chd.lu/fr/open-data` lists the datasets; the data.public.lu API gives the current file URL, e.g. `https://data.public.lu/api/1/datasets/la-liste-des-votes/` (follow redirects, `curl -L`). Several datasets were last refreshed in 2024-2025 despite the page's "every two months".
- Scans: motion deposit documents (OCR needed). CRO, bill documents and question answers are text PDFs.
- Language: debates in Luxembourgish (quote them in Luxembourgish, `quote_lang` `lb`), documents in French; the website also runs in German and English, but the documents are not translated.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-11-09 | R003 | Repeal report and law 2005 (M0001, M0002), FIN minutes 2024 (partial), QP 4367, ACD report (receipts), Motion 4406 page, Motion 4799, CSL opinion on bill 8676 (partial), bill 8676 (skimmed) | 1 actor (CSL), 1 row | Member vote on Motion 4406; plenary vote of December 2005 |
| 2026-11-20 | R007 | CRO 19, vote list on Motion 4406 (pp. 35-36) | 20 grade A vote rows (E00016-E00035) | The debate itself |
| 2026-12-10 | R012 | Motion 4406 deposit (OCR, M0010); CRO 19 pp. 26-36, the whole heure d'actualité and the vote (M0011, M0012); QP 1174 and its answer (M0013); open data 109-votes cross-check | 2 co-signer rows (Bernard, Welfring), 3 speech rows (Tanson, Fayot, Wagner); all yes votes already in | See section 7 |

Never write "no roll call" or "no statements" for Luxembourg without this table: every plenary vote is named.

## 7. Known gaps and next steps

1. The plenary debate and named vote of December 2005 on the repeal (bill 5504): the CRO of that session (archives); déi gréng and ADR voted against the repeal (minister Roth, CRO 19 p. 32), so their deputies of 2005 may have spoken for keeping the tax.
2. Term 2018-2023: déi Lénk and déi gréng motions or questions on a wealth tax (open data 111 and 103, then the CRO); the two votes of the "Débat fiscalité" of 14 July 2022 (open data 109) have not been read (déi Lénk voted against both, so they are probably not wealth-tax motions).
3. Debates after November 2024 in which a wealth tax comes up (budget debates, bill 8676 on the single tax class, Motion 4799): read the CRO text, since the interventions search does not search spoken text.
4. Written questions of LSAP, déi gréng and déi Lénk on taxing the very wealthy since 2024 (open data 103 by keyword).
