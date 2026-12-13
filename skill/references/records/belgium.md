# Belgium: where the official record is and how to read it

Written 2026-12-05 (run R017, issue #373), extended 2026-12-11 (runs R020, R021). Only what is marked as tested was tested. The 56th legislature's plenary was searched in full by keyword (R017 from the Internet Archive, R020 the rest in a browser); the 55th legislature's revenue-budget votes and wealth-tax bills were read; 55th-legislature speeches and the 54th legislature are mostly unread.

## 1. Bills, motions and proposals

- Chamber documents: `https://www.lachambre.be/FLWB/PDF/<legislature>/<dossier>/<legislature>K<dossier><number, 3 digits>.pdf` (also on `www.dekamer.be`). Bills are bilingual, Dutch and French in two columns; `pdftotext -enc UTF-8 -layout` reads them. Signatures are printed after the explanatory note.
- Wealth-tax bills found: 54K0770 (PS, 2015), 54K1389 (PTB-GO! millionaire tax, 2015), 55K0036 (PS), 55K0397 (PVDA-PTB), 55K1169 (PVDA-PTB one-off 5% "coronataks" above EUR 3m, 2020, rejected in plenary 21 September 2023 by a named vote), 55K1416 (PS temporary crisis contribution on large fortunes, 2020, lapsed), 56K0323, 56K0901, 56K1298, 56K1838 (PS re-filing of 0901, 20 October 2026). 54K1389, 55K1169, 55K1416 and 56K1838 have no resource page yet.
- **Dossier pages** (`/kvvcr/showpage.cfm?section=/flwb&language=nl&cfm=/site/wwwcfm/flwb/flwbn.cfm?lang=N&legislat=<L>&dossierID=<NNNN>`) open in a normal browser. They list every subdocument with its type (AMENDEMENT, VERSLAG, AANGENOMEN TEKST), its authors and "NA VERSLAG / APRÈS RAPPORT" for plenary-stage amendments, plus the committee calendar, plenary incidents and an "Analyse van de interventies" link (database HAPA) that lists who spoke on the dossier.
- **Full-text search** works in a browser: Documents > "Zoeken in de volledige tekst" (`/kvvcr/showpage.cfm?section=none&language=nl&cfm=/site/wwwcfm/search/search_new.cfm?db=searchpdf`). Choose the collection (parliamentary documents, plenary full reports, committee reports) and tick the legislatures. The hit list names each PDF (for example `55K2291007.pdf`); snippets are machine-translated and garbled, so open the document. It is not complete: "miljonairstaks" missed the 2024 budget amendment (55K3646/008), found by reading the December 2023 vote headings.
- **Budget amendments carry the tax too.** The PTB tables a revenue-budget amendment (Voies et Moyens / Middelenbegroting) that books the millionaire tax's yield, usually EUR 8 billion on article 36.60.03/04 "Miljonairstaks / Taxe des millionnaires", citing its bill as legal basis. Found so far, each with a named plenary vote: 55K1577/007 am. 6 (2021 budget, 17 Dec 2020), 55K2291/007 am. 4 (2022, 22 Dec 2021), 55K2642/007 am. 8 (2022 adjustment, 23 Jun 2022), 55K2931/007 am. 8 (2023, 22 Dec 2022), 55K3272/006 am. 5 (2023 adjustment, 29 Jun 2023), 55K3646/008 am. 10 (2024, 21 Dec 2023), 56K0853/008 am. 10 (2025, 19 Jun 2025), 56K1279/008 am. 15 (2026, 19 Mar 2026). The same amendment is first tabled in committee (55K1577/003, 2291/004, 2642/004, 2931/003, 3272/003); committee votes are counts only.
- **PS revenue lines** called "Vermogensbelasting / Taxe sur la fortune" (56K0853/008 am. 14, 56K1279/008 am. 19) have no design of their own and were decided on the result of a neighbouring amendment, so they give no rows.
- Search terms: `miljonairstaks`, `miljonairsbelasting`, `vermogensbelasting`, `vermogenstaks`, `taxe des millionnaires`, `impôt sur la fortune`, `impôt sur les grands patrimoines`, `taxe sur le patrimoine`, `Zucman`. In speeches `vermogenstaks` can mean the securities-account tax.

## 2. Debates and votes

- Plenary reports (CRIV): `/doc/PCRI/pdf/<legislature>/ip<3 digits>.pdf`; an `x` suffix is a second version of the same sitting. Committee reports: `/doc/CCRI/pdf/<legislature>/ic<number>.pdf`. The number does not show the date.
- Speaker labels: `19.02 Paul Magnette (PS):`. The name labels are also the best source for a member's party.
- Urgency requests and bills taken into consideration are decided by sitting and standing ("bij zitten en opstaan"): no names.
- **Recorded votes have names.** The result reads `(Stemming/vote 7) Ja 29 Nee 104 Onthoudingen 8`; the annex at the end of the report lists `Vote nominatif - Naamstemming: 7`, then Yes, No and Abstentions as `Surname Given`.
- One result is often applied to the next amendment ("Mag de uitslag van de vorige stemming ook gelden?").
- **HTML text versions**: `https://www.dekamer.be/doc/PCRI/html/<legislature>/ip<NNN>x.html` opens in a browser and holds the same text as the PDF, including the vote annex (`DETAIL VAN DE NAAMSTEMMINGEN`, then `Naamstemming: 013`). Searching that page in the browser is the fastest way to read a sitting. Vote headings read `Stemming over amendement nr. 8 van Marco Van Hees op artikel 2. (2931/7)`.
- **Rejection votes**: when a committee proposes to reject a bill (article 88 of the Rules), the plenary votes on the rejection; the "Nee" list is the bill's support (55K1169, 21 September 2023).
- **Misvotes**: a lone member of a group that opposes the tax sometimes appears under Yes (Freilich N-VA and Sneppe VB on 17 Dec 2020; Reuter MR under No on rejecting 55K1169). The reports print no correction; R020 left them out and R021 searched the next sitting of each (CRIV 55 PLEN 082 of 7 Jan 2021 and PLEN 260 of 28 Sept 2023) for rectification notes and found none, so they stay out (flagged in `documents.csv`).
- Plenary sitting lists with dates: `/kvvcr/showpage.cfm?section=/cricra&language=nl&cfm=dcricra.cfm?type=plen&cricra=cri&count=all&legislat=<L>`.
- Committee bill discussions are published only in the written committee report (DOC .../002 and later), once the committee concludes; the committee CRIV (`ic`) covers questions and interpellations. 56K0901 was rejected in committee on 6 October 2026 but had no report by 11 December 2026.

## 3. Members, parties, seats

- `skill/scripts/seats.py` has a Belgian Chamber adapter that needs the member list read in a browser (`--local`). Run in R021 (2026-12-11): open `https://www.lachambre.be/kvvcr/showpage.cfm?section=/depute&language=fr&cfm=/site/wwwcfm/depute/cvlist54.cfm`, read each `tr` that holds a `cvview54` link in page JavaScript (name, party, `key=` number; the tool shows no hrefs with query strings, so pass the key out as a bare number), save `[["Surname Given", "Party", "key"], ...]` as JSON (150 rows; party names as `seats.py` lists them, `Les Engagés` in full) and pass it as `--local "<that URL>=<file>"`. Surnames of people not in the register can be filled with `(another member, PS #1)` rows. It flagged Laaouej and Ben Achour (no longer members) and Lutgen (sits, status `former_role`) for a decision.

## 4. Other official records

Not searched in R017: Court of Audit, Federal Planning Bureau, regional parliaments, councils.

## 5. Access notes (2026-12-05)

- **The Chamber blocks scripts.** `curl` on `www.lachambre.be` dossier pages, and header requests to both hosts, got "Request Rejected" (246 bytes) with HTTP status 200. Check the content, not the status, and stop at the first one.
- **Internet Archive** (used with the maintainer's permission):
  - List: `https://web.archive.org/cdx/search/cdx?url=lachambre.be/doc/PCRI/pdf/56/&matchType=prefix&filter=statuscode:200&collapse=urlkey&fl=timestamp,original` (repeat for `dekamer.be`; some documents exist on one host only).
  - File: `https://web.archive.org/web/<timestamp>id_/<original>`. Wait a few seconds between requests. It is sometimes offline.
  - 135 of 156 listed files for legislature 56 were downloaded.
  - No copy of DOC 56 1279/008 was found.
- **Browser (2026-12-11, R020)**: dossier pages, the sitting lists, the full-text search, the HTML plenary reports and the PDFs all open in Chrome. Chrome sometimes machine-translates the Chamber pages into English; take quotes only from untranslated text and check the language before copying. PDFs not in the Archive (56K1279/008, 56K1838/001, the leg-55 amendments, 55K1416/001, 54K0770/002) were read page by page in Chrome's PDF viewer. The PTB's own count ("11 keer" in the 55th legislature) matches six plenary and five committee votes on its budget amendment.
- The Internet Archive was slow on 2026-12-11 (about two plenary PDFs a minute, with failures), too slow for a full 55th-legislature sweep.
- **R021 (2026-12-11), what did and did not work in Chrome**: PDFs open in Chrome's viewer but `get_page_text` returns nothing for them and the viewer's find bar did not open from the automation, so they were read page by page in screenshots (zoomed on the Dutch/French columns); a long PDF cannot be searched, which is why the legislature-54 search hits stayed unread. A script `fetch` of a PDF from inside a Chamber page worked once and then failed ("Failed to fetch"); stop after the first failure. The full-text search page raised a JavaScript alert box on submit that no tool can dismiss (navigating away closes it). The HTML plenary reports are the exception: `document.body.innerText` on `/doc/PCRI/html/<L>/ip<NNN>x.html` gave the whole sitting, so a keyword scan with speaker labels (`19.02 Name (Party):`) takes one call per sitting. `wtdb.py checkquotes --run R021` fetched the five committee-report quotes without trouble.

**Sweeping a whole legislature (R022, 2026-12-13).** From a `lachambre.be` page open in Chrome, a loop that fetched `/doc/PCRI/html/55/ip<NNN>x.html` one at a time, 1.2 seconds apart, decoded `windows-1252`, and kept the passages matching the search terms with the last speaker label before each read 316 sittings without a refusal. Stop at the first "Request Rejected".

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-13 | R022 | 316 plenary reports of the 55th legislature (HTML, numbers 001 to 324) searched for wealth-tax terms, passages of speakers outside PVDA-PTB read | 2 speech rows (Bonaventure PS, Depraetere Vooruit) | 8 long PDFs; rest of 55K1169/002 and 55K1863/001; leg-54 plenary. PVDA-PTB speeches were not added again |
| 2026-12-11 | R021 | DOC 55 1169/002 (committee report: discussion, vote, hearings of 14 July 2020 and parts of 24 Jan 2023); the five committee-stage budget amendment documents (55K1577/003, 2291/004, 2642/004, 2931/003, 3272/003); DOC 55 1863/001 pp 1-26 (Piketty hearing); the resolution 54K3480/001 (pp 11-14); keyword scans of PLEN 081, 154, 190, 226, 259; PLEN 082 and 260 checked for rectification notes | 5 rows (Laaouej and Bertels speeches at the 2020 hearing, Piketty testimony, Hedebouw and Van Hees on the pensions resolution); 2 new people (Bertels, Piketty); 2 exclusions (Cornet, Leysen); misvotes stay out | 8 of the 11 search hits unread, 54K1180/003 skimmed; 1169/002 pp 17-21, 29-35, 40-45; 1863/001 pp 27-35; ~300 leg-55 sittings (speeches); PLEN 252 and 282; leg-54 budgets |
| 2026-12-11 | R020 | All seven PS/PTB/Ecolo-Groen bills of legislatures 54-56 plus 54K1389, 55K1169, 55K1416, 56K1838; DOC 56 0853/008 and 1279/008 in full; the six leg-55 plenary budget amendments and their vote annexes; 55 PLEN 259 (rejection of 55K1169); 54 PLEN 079; the 64 leg-56 sittings missing from the Archive (keyword search in the browser) and a re-check of the seven R017 sittings | 101 vote rows, 20 sponsorship rows, 8 amendment-author rows, 7 speech rows (136); 7 new people | 17 tracked documents unread (committee-stage amendments, 55K1169/002, 11 search hits in legislatures 54-55); leg-55 speeches; leg-54 budgets |
| 2026-12-05 | R017 | Signatures of the six bills; DOC 56 0853/008 (amendments 10 to 15); 135 plenary files of legislature 56 searched by keyword, wealth-tax passages read; vote lists of 19 June 2025 | 29 vote rows, 7 speech rows, 9 new people | 21 listed plenary files; sittings after the last archived one; all committee reports; legislatures 54 and 55; DOC 56 1279/008 |

## 7. Next steps

1. Open the 8 still unread full-text search hits in `documents.csv` (legislature 54 budget, pension and committee documents; 55K1174/002) in a reader with text search, for PTB-GO! amendments and remarks; finish 55K1863/001 pp 27-35 and 55K1169/002 pp 17-21, 29-35, 40-45.
2. The 55th-legislature plenary is swept by keyword (R022); the 54th is not.
3. When published, read the committee report rejecting 56K0901.
4. Give 54K1389, 55K1169, 55K1416 and 56K1838 resource pages.
5. Keep the three apparent misvotes (Freilich, Sneppe, Reuter) out unless a corrected vote line turns up; none was found in the next sittings.
6. Decide the three seat-refresh flags (Laaouej and Ben Achour no longer sit; Lutgen sits but is `former_role`).
