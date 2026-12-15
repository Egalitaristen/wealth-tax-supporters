# Greece: where the official record is and how to read it

Written in run R016 (2026-12-15) from the Hellenic Parliament's own site (hellenicparliament.gr). Every URL and method below was tested on that date; failures are stated. Key fact for Greece: **no bill, amendment or motion for a net-wealth tax was found in the plenary record**. The record shows speeches (SYRIZA 2013 and 2025, New Left, Course of Freedom), not sponsored texts. Bill, amendment, question and committee records are not yet read (section 7).

## 1. Bills, motions and proposals

- **Register of bills** (laws, government bills, proposals): `https://www.hellenicparliament.gr/Nomothetiko-Ergo/Anazitisi-Nomothetikou-Ergou`. A GET search works: `?criteria=<word>&type=0_0_0_0_0_0`. It matches titles only, so a wealth-tax amendment inside a long bill is not found this way.
- **Site-wide full-text search**: `https://www.hellenicparliament.gr/search/?searchText=<words>&pageNo=N`. It reads bill, amendment and minutes text, is stemmed, ignores quotes, returns at most 3,000 hits ordered by relevance and labels each hit (Νομοσχέδιο, Τροπολογία, Πρακτικά). The result links are empty anchors in the page, so a hit cannot be opened from it. Use it to learn that a phrase occurs, not to cite.
- **Open data API**: `https://www.hellenicparliament.gr/api.ashx?q=laws|ministries|categories` (JSON or XML, `format=xml`). Documented at `/opendata/`. It lists only voted laws, with title, number, dates and ministry; no sponsors, no text, no votes.
- **Weekly bulletins** of filed bills, proposals (προτάσεις νόμου) and amendments: `/Nomothetiko-Ergo/Evdomadiaio-Deltio`, PDFs under `/UserFiles/55e06fed-08f7-40ca-93e3-c0902e4d0cee/deltio-D-M-YYYY.pdf`. They list sponsors. Not read yet.
- **Search terms (Greek)**: `φόρος περιουσίας`, `φορολογία/φορολόγηση περιουσίας`, `φόρος μεγάλης περιουσίας`, `φόρος μεγάλης ακίνητης περιουσίας` (the old real-estate levy, abolished 2007 and not a wealth tax), `φορολογία/φόρος πλούτου`, `φορολόγηση του πλούτου`, `φόρο στους πλούσιους`, `φόρος κεφαλαίου`, `περιουσιολόγιο` (property register, usually paired with the tax), `καθαρή περιουσία`, `πατριωτική εισφορά`, `Ζούκμαν`, `Πικετί`. Read context every time: `φόρος περιουσίας` mostly means ΕΝΦΙΑ, the unified real-estate tax, and `φορολογία κεφαλαίου` means taxes on capital transfers, inheritance and gifts. Neither is a wealth tax.
- **Sponsors**: printed in the bill or amendment text and in the weekly bulletin; not yet read.

## 2. Debates and votes

- **Plenary minutes (Πρακτικά Ολομέλειας)**: list and search at `https://www.hellenicparliament.gr/Praktika/Synedriaseis-Olomeleias`. The keyword search is a GET: `?search=on&keywords=<phrase>&pageNo=N`, ten sittings a page, with the count ("Βρέθηκαν N συνεδριάσεις") and, for each sitting, the PDF and Word links. It searches the full text of 3,668 sittings, is stemmed (`φόρος`, `φόρο`, `φόρου` give identical counts), and quoted phrases are matched loosely, so always read the passage. `"φόρος περιουσίας"` returns 67 sittings, `"φορολογία πλούτου"` 6, `"φόρος μεγάλης περιουσίας"` 9, `"φόρο στους πλούσιους"` 19. Phrases with a short function word (`φόρο στον πλούτο`) return 0 although the words occur, so also search the bare nouns.
- **Format**: sittings to mid-2025 are PDFs at `/UserFiles/a08fc2dd-61a9-4a83-b09a-09f4c564609d/es<YYYYMMDD>.pdf` (some suffixed: `es20131219ap.pdf`, `es20220323_1.pdf`), with searchable text. Later sittings (October 2025 onward) are Word files (`<YYYYMMDD><number>_1.docx`) and carry a PDF later or never. A few old ones are `.doc`/`.txt` and did not open.
- **Speaker labels**: `ΕΥΚΛΕΙΔΗΣ ΤΣΑΚΑΛΩΤΟΣ:` (name in capitals; the role in brackets appears at the speaker's first turn) and `ΠΡΟΕΔΡΕΥΩΝ (Ιωάννης Πλακιωτάκης):` for the chair. Parties are named by the chair ("από το ΠΑΣΟΚ"). In the PDFs older than 2015 the text layer inserts spaces around `μ` (`δη μ οσιονο μ ικό`) and breaks words with hyphens at line ends; compare quotes with all whitespace removed and cut quotes at the line break.
- **Named votes (ονομαστική ψηφοφορία)**: announced in the sitting and printed as name lists in the minutes. Roll calls on tax articles are requested by parties (SYRIZA, PASOK) but **none was read in this run**; no per-member vote on a wealth tax is known. Votes on the Property Taxation Code were by party (KKE, Greek Solution and New Left against, 16 July 2025), as news reports; the minutes' vote result was not read.
- **Block and package votes**: tax bills are voted article by article after a vote in principle; amendments are voted separately. The 16 July 2025 Property Taxation Code was a code, voted in one sitting under article 76 of the Constitution.
- **Where the tax is mentioned**: budget debates (December: 2013, 2016, 2017, 2024, 2025), tax bills (January 2013, November 2025), the Property Taxation Code (16 July 2025).

## 3. Members, parties, seats

- Members by parliamentary group, with the group's own page for each: `https://www.hellenicparliament.gr/Vouleftes/Ana-Koinovouleftiki-Omada?partyId=<guid>&pageNo=N` (ten a page; names printed `Surname Father'sname Firstname`). The member page is `…?MPId=<guid>` and shows the constituency ("ΒΟΥΛΕΥΤΗΣ ΚΟΖΑΝΗΣ"). The `MPId` is the position's `member_ref`.
- Independents (including members who left their group, for example the SYRIZA president) are under `ΑΝΕΞΑΡΤΗΤΟΙ` (`partyId=d14ba599-f806-478c-92c3-8b89cf467ba2`). Record them as Independent in the position row, even when they lead a party.
- Historic members: `Κοινοβουλευτική Θητεία Βουλευτών Από Τη Μεταπολίτευση Ως Σήμερα` (menu "Βουλευτές"). Wikidata covers the better-known ones.

## 4. Other official records

- Committee minutes and reports (`Επεξεργασία στις Επιτροπές`, `Εκθέσεις - Πορίσματα`), parliamentary questions and interpellations (`Κοινοβουλευτικός Έλεγχος`), the Bank of Greece, the Independent Authority for Public Revenue (ΑΑΔΕ) tax expenditure report and the Ministry of Finance: not read in this run.

## 5. Access notes

- **Plain HTTP is refused.** `curl` and scripts get `403 Access Denied` (Akamai) on every page and PDF of hellenicparliament.gr, also with a browser user agent. `scripts/fetch_page.py` and `wtdb.py checkquotes` therefore skip these quotes. Do not try to get round it.
- **A normal browser works.** Open any page of the site in the browser pane (`navigate`), accept nothing special; the site sets a cookie banner that can be ignored. From a page of the site the page's own session can then load the search pages, PDFs and Word files with `fetch('/UserFiles/…')` and the search pages above.
- **Reading a sitting without downloading it**: in the same page load pdf.js (`pdf.min.js` and its worker from cdnjs), turn each PDF into text page by page, and search it in the page for stemmed word forms with spaces and accents removed. For Word sittings unzip `word/document.xml` in the page (`DecompressionStream('deflate-raw')`) and strip the tags. Return only the matching passages. A 600-page sitting takes minutes; the pane runs slowly when it is hidden. A local web server cannot receive files from the page (the browser blocks the call).
- Quote checks for this country are done by hand against the extracted text, as above; each evidence row says so in `grading_note`.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-12-15 | R016 | 94 plenary sittings from 2010-01-19 to 2026-11-12 that the Parliament's keyword search returns for the phrases in section 1 (M0001–M0094, `documents.csv`); full-text phrase scan, speaker of each hit identified; core: 11 Jan 2013 (tax bill), 16 Jul 2025 (Property Taxation Code, 638 pages), 2 Oct 2025, 6 Nov 2025 | 4 new supporters (Syrmalenios, Vetta, Konstantopoulou, Famellos) and 1 new row for Charitsis, all grade B speeches; 2 exclusions; no sponsor list, no named vote | 2 sittings that would not open (14 Apr 2014, 13 Jun 2016); sittings the phrase search does not list; bills, amendments, bulletins, questions, committee minutes, named-vote lists |

## 7. Known gaps and next steps

1. **Weekly bulletins** (`deltio-…pdf`) from 2012 on: every proposed law and amendment with its sponsors. Search each for the Greek terms in section 1. This is the most likely place to find sponsors.
2. **Amendments (τροπολογίες) and bill texts** for the budget laws of December and for the 2025 Property Taxation Code and income-tax bill: find the text through the bulletins and the committee reports; the site search shows they exist but gives no link.
3. **Questions and interpellations** (SYRIZA, New Left, KKE, PASOK) with the word list above.
4. **Committee minutes** of the Standing Committee on Economic Affairs for the same bills; the opposition rapporteurs speak there first.
5. **Named votes**: for any roll call on a tax article, the name list in the minutes. Check whether a wealth-tax article was ever put to one before adding rows.
6. Widen the phrase list (`φορολόγηση των υπερπλούσιων`, `υπερκέρδη` combined with `περιουσία`) and run the sittings of 2024 and 2025 that the current list leaves out.
